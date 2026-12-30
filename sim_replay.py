"""Headless recording of a seeded harness match, for the replay viewer (Q79).

The match view's clock follows real time, so a seed played there is not the
match the harness reports. This module plays the harness's own match for a
seed (``sim_match_harness.build_match``: the same settings, the fixed
per-decision clock allowance, planning in step) and records every update as a
frame: where each body is, the clock, the score, which way the picture
faces, the piece to play and its touches used, the team in possession,
the statistics so far (``sim_stats``) and any dummy goalkeeper slide, plus the
match events and the frame each came in. The viewer (``demo_match --replay``)
only draws these frames; it never runs the match itself, so what it shows
is exactly the harness match, whatever the speed or jumps.

Recording can run on a background thread (``start``) while the viewer plays
the frames already recorded. Frames are only ever added, so the viewer may
read them while the recorder works.

Playback time: each frame has a replay time that grows by the update step
(1/60 s), or by the clock's own advance when that is larger (the fixed
allowance for an AI decision), so decisions show as short pauses and play
running out after time up (clock held) still moves on.
"""

from __future__ import annotations

import threading
from array import array
from bisect import bisect_right
from dataclasses import dataclass, field
from math import isnan, nan

from sim_match import DEFAULT_STEP_SECONDS, Match, MatchEvent
from sim_match_harness import MatchSettings, build_match
from sim_physics import (
    AWAY,
    DUMMY_GOALKEEPER_KIND,
    HOME,
    PIECE_RADIUS_MM,
    Body,
    Vector2,
    dummy_goalkeeper_id,
)
from sim_stats import MatchStats, TeamStats
from sim_traits import TeamRatings
from sim_turns import DummySlide

# Per-frame values kept in ``MatchRecording._meta``, in this order.
_META_FIELDS = (
    "replay_seconds",
    "clock_seconds",
    "half",
    "home_score",
    "away_score",
    "home_attacks_right",
    "active_index",
    "goal_count",
    "finished",
    "home_attacking",
    "active_touches",
    "goal_banner_alpha",
    "home_possession_seconds",
    "away_possession_seconds",
)
_META = len(_META_FIELDS)
(
    _REPLAY,
    _CLOCK,
    _HALF,
    _HOME,
    _AWAY,
    _RIGHT,
    _ACTIVE,
    _GOALS,
    _FINISHED,
    _HOME_ATTACKING,
    _TOUCHES,
    _BANNER,
    _HOME_POSSESSION,
    _AWAY_POSSESSION,
) = range(_META)

# Event kinds a viewer may jump to: the start of play, the end of each
# attack, and the other moments the match view reports.
KEY_TURN_KINDS = frozenset(
    {"possession_lost", "block_illegal", "goalkeeper_knock", "dummy_flick"}
)
KEY_MATCH_KINDS = frozenset(
    {"kick_off", "goal", "time_up", "half_time", "full_time", "hand_over"}
)


def is_flick_event(event: MatchEvent) -> bool:
    """Return whether an event is an attacking flick being launched.

    Args:
        event: A match event.

    Returns:
        bool: ``True`` for a controller ``flick`` event.
    """
    return event.kind == "turn" and event.turn is not None and event.turn.kind == "flick"


def is_key_event(event: MatchEvent) -> bool:
    """Return whether an event is one a viewer can jump to.

    Kick-offs, goals, time up, half and full time, hand-overs, every change
    of possession (with its reason: saves, fouls, stuck attacks and so on),
    undone block-flicks and goalkeeper play-outs.

    Args:
        event: A match event.

    Returns:
        bool: Whether it is a key event.
    """
    if event.kind in KEY_MATCH_KINDS:
        return True
    return (
        event.kind == "turn"
        and event.turn is not None
        and event.turn.kind in KEY_TURN_KINDS
    )


@dataclass(frozen=True)
class ReplayBody:
    """What stays the same about a recorded body (everything but position).

    Attributes:
        body_id: The body's identifier.
        team: Its team, if any.
        kind: Its kind (``piece``, ``goalkeeper``, ``dummy_goalkeeper``).
        radius_mm: Its radius (bounding radius for a rectangle).
        half_length_mm: Half-extent along the pitch, for a rectangle.
        half_width_mm: Half-extent across the pitch, for a rectangle.
        movable: Whether it is movable.
    """

    body_id: str
    team: str | None
    kind: str
    radius_mm: float
    half_length_mm: float | None = None
    half_width_mm: float | None = None
    movable: bool = True

    def at(self, position: Vector2) -> Body:
        """Return a drawable body at a position.

        Args:
            position: Normalized position.

        Returns:
            Body: A new body; changing it changes nothing recorded.
        """
        return Body(
            self.body_id,
            position,
            self.radius_mm,
            1.0,
            team=self.team,
            movable=self.movable,
            kind=self.kind,
            half_length_mm=self.half_length_mm,
            half_width_mm=self.half_width_mm,
        )


def _replay_body(body: Body) -> ReplayBody:
    """Return the fixed description of a body."""
    return ReplayBody(
        body.body_id,
        body.team,
        body.kind,
        body.radius_mm,
        body.half_length_mm,
        body.half_width_mm,
        body.movable,
    )


@dataclass
class _ReplayWorld:
    """The board of one frame: field pieces, keepers, dummies and the ball."""

    pieces: list[Body]
    ball: Body


@dataclass
class _ReplayController:
    """The controller state a view draws.

    The piece to play, a dummy slide, and for the score bug's touch
    indicator (Q89) the team in possession and the touches the piece to
    play has used (``touch_counts`` holds that one piece only).
    """

    active_piece_id: str | None
    dummy_slide: DummySlide | None
    attacking_team: str | None = None
    touch_counts: dict[str, int] = field(default_factory=dict)


@dataclass
class ReplayFrame:
    """One recorded moment, shaped like the parts of a ``Match`` a view reads.

    The match view's drawing functions take a match; a frame offers the same
    attributes, so they draw it unchanged.

    Attributes:
        index: The frame number.
        replay_seconds: Playback time of the frame.
        world: The board (``pieces`` and ``ball``).
        controller: ``active_piece_id``, ``dummy_slide``,
            ``attacking_team`` and ``touch_counts`` (the piece to play's).
        home_attacks_right: Which way the picture faces.
        match_clock_seconds: The match timer.
        half: 1 or 2.
        home_score: Home goals so far.
        away_score: Away goals so far.
        goals: The goals scored so far.
        finished: Whether it is the full-time frame.
        seed: The match seed.
        ratings: Each team's ratings.
        at_half_time: Always ``False``: the harness match has no break.
        goal_banner_alpha: Opacity of the view's GOAL! banner (Q93 B).
        stats: Both teams' statistics so far (Q140).
    """

    index: int
    replay_seconds: float
    world: _ReplayWorld
    controller: _ReplayController
    home_attacks_right: bool
    match_clock_seconds: float
    half: int
    home_score: int
    away_score: int
    goals: list
    finished: bool
    seed: int
    ratings: dict[str, TeamRatings]
    at_half_time: bool = False
    goal_banner_alpha: float = 0.0
    stats: MatchStats = field(default_factory=MatchStats)


@dataclass
class MatchRecording:
    """A harness match for one seed, played and recorded frame by frame.

    Attributes:
        seed: The match seed.
        settings: The harness settings (default: the full-match settings
            with 2-minute halves, as ``sim_match_harness`` runs them).
        match: The match being recorded (the recorder's own; a viewer
            reads frames, not this).
        events: ``(frame, event)`` pairs in order; ``frame`` is the frame
            recorded right after the update that produced the event.
    """

    seed: int
    settings: MatchSettings = field(default_factory=MatchSettings)
    step_seconds: float = DEFAULT_STEP_SECONDS
    match: Match = field(init=False)
    events: list[tuple[int, MatchEvent]] = field(init=False, default_factory=list)
    bodies: list[ReplayBody] = field(init=False, default_factory=list)
    _index: dict[str, int] = field(init=False, default_factory=dict)
    _meta: array = field(init=False)
    _positions: array = field(init=False)
    _slides: dict[int, DummySlide] = field(init=False, default_factory=dict)
    # Each team's counts, with the frame from which they hold.
    _counts: list[tuple[int, dict[str, TeamStats]]] = field(
        init=False, default_factory=list
    )
    _thread: threading.Thread | None = field(init=False, default=None)
    _stop: threading.Event = field(init=False, default_factory=threading.Event)
    _done: bool = field(init=False, default=False)

    def __post_init__(self) -> None:
        """Build the match and record its first frame."""
        self.match = build_match(self.seed, self.settings)
        world = self.match.world
        for body in (world.ball, *world.pieces):
            self._register(_replay_body(body))
        for team in (HOME, AWAY):
            self._register(
                ReplayBody(
                    dummy_goalkeeper_id(team),
                    team,
                    DUMMY_GOALKEEPER_KIND,
                    PIECE_RADIUS_MM,
                )
            )
        self._meta = array("d")
        self._positions = array("f")
        self._record(0.0)

    def _register(self, body: ReplayBody) -> None:
        """Add a body to the fixed list, if it is new.

        Only called while building the first frame: the ball, the field
        pieces, the keepers and both dummies. Every frame then stores the
        same bodies in the same order (absent ones as NaN).
        """
        if body.body_id not in self._index:
            self._index[body.body_id] = len(self.bodies)
            self.bodies.append(body)

    @property
    def frame_count(self) -> int:
        """Return how many frames are recorded so far."""
        return len(self._meta) // _META

    @property
    def done(self) -> bool:
        """Return whether the match has been recorded to full time."""
        return self._done

    def _record(self, replay_seconds: float) -> None:
        """Append the current state of the match as a frame."""
        match = self.match
        world = match.world
        frame = self.frame_count
        values = [nan] * (2 * len(self.bodies))
        for body in (world.ball, *world.pieces):
            number = self._index.get(body.body_id)
            if number is None:
                continue  # Not expected: every body is known from the start.
            values[2 * number] = body.position.x
            values[2 * number + 1] = body.position.y
        # Positions first: the frame counts once its meta is in.
        self._positions.extend(values)
        slide = match.controller.dummy_slide
        if slide is not None:
            self._slides[frame] = slide
        stats = match.stats
        if not self._counts or self._counts[-1][1] != stats.teams:
            self._counts.append((frame, dict(stats.teams)))
        controller = match.controller
        active = None if match.finished else controller.active_piece_id
        touches = controller.touch_counts.get(active, 0) if active else 0
        self._meta.extend(
            (
                replay_seconds,
                match.match_clock_seconds,
                float(match.half),
                float(match.home_score),
                float(match.away_score),
                1.0 if match.home_attacks_right else 0.0,
                float(self._index.get(active, -1)) if active else -1.0,
                float(len(match.goals)),
                1.0 if match.finished else 0.0,
                1.0 if controller.attacking_team == HOME else 0.0,
                float(touches),
                match.goal_banner_alpha,
                stats.shown_seconds[HOME],
                stats.shown_seconds[AWAY],
            )
        )

    def step(self) -> bool:
        """Play one update and record it.

        Returns:
            bool: ``True`` while the match goes on, ``False`` once it has
                reached full time (and is recorded).
        """
        if self._done:
            return False
        clock_before = self.match.match_clock_seconds
        before = self._meta[-_META + _REPLAY]
        new_events = self.match.update(self.step_seconds)
        advance = max(self.step_seconds, self.match.match_clock_seconds - clock_before)
        self._record(before + advance)
        frame = self.frame_count - 1
        self.events.extend((frame, event) for event in new_events)
        if self.match.finished:
            self._done = True
            self.match.close()
        return not self._done

    def record_all(self) -> None:
        """Play and record the whole match in this thread."""
        while self.step() and not self._stop.is_set():
            pass

    def start(self) -> None:
        """Record the match on a background thread (a daemon)."""
        if self._thread is None:
            self._thread = threading.Thread(target=self.record_all, daemon=True)
            self._thread.start()

    def stop(self) -> None:
        """Ask a background recording to stop, and wait for it."""
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=5.0)

    def replay_seconds(self, index: int) -> float:
        """Return the playback time of a recorded frame."""
        return self._meta[index * _META + _REPLAY]

    def frame(self, index: int) -> ReplayFrame:
        """Return a recorded frame as a drawable, match-like view.

        Args:
            index: A frame number below ``frame_count``.

        Returns:
            ReplayFrame: The frame.

        Raises:
            IndexError: If the frame is not recorded.
        """
        if not 0 <= index < self.frame_count:
            raise IndexError(f"Frame {index} is not recorded.")
        meta = self._meta[index * _META : (index + 1) * _META]
        start = index * 2 * len(self.bodies)
        ball: Body | None = None
        pieces: list[Body] = []
        for number, body in enumerate(self.bodies):
            slot = start + 2 * number
            x, y = self._positions[slot], self._positions[slot + 1]
            if isnan(x):
                continue
            drawn = body.at(Vector2(x, y))
            if body.kind == "ball":
                ball = drawn
            else:
                pieces.append(drawn)
        active_index = int(meta[_ACTIVE])
        active = self.bodies[active_index].body_id if active_index >= 0 else None
        goal_count = int(meta[_GOALS])
        changes = bisect_right([since for since, _ in self._counts], index)
        # Possession is recorded as shown, once a minute.
        stats = MatchStats(
            dict(self._counts[changes - 1][1]),
            shown_seconds={HOME: meta[_HOME_POSSESSION], AWAY: meta[_AWAY_POSSESSION]},
        )
        attacking = HOME if meta[_HOME_ATTACKING] > 0.5 else AWAY
        touch_counts = {active: int(meta[_TOUCHES])} if active is not None else {}
        return ReplayFrame(
            index=index,
            replay_seconds=meta[_REPLAY],
            world=_ReplayWorld(pieces, ball),
            controller=_ReplayController(
                active, self._slides.get(index), attacking, touch_counts
            ),
            home_attacks_right=meta[_RIGHT] > 0.5,
            match_clock_seconds=meta[_CLOCK],
            half=int(meta[_HALF]),
            home_score=int(meta[_HOME]),
            away_score=int(meta[_AWAY]),
            goals=self.match.goals[:goal_count],
            finished=meta[_FINISHED] > 0.5,
            seed=self.seed,
            ratings=self.match.ratings,
            goal_banner_alpha=meta[_BANNER],
            stats=stats,
        )

    def frame_at_time(self, replay_seconds: float) -> int:
        """Return the last recorded frame at or before a playback time.

        Args:
            replay_seconds: Playback time.

        Returns:
            int: The frame number (0 if the time is before the first frame).
        """
        low, high = 0, self.frame_count - 1
        while low < high:
            middle = (low + high + 1) // 2
            if self.replay_seconds(middle) <= replay_seconds:
                low = middle
            else:
                high = middle - 1
        return low

    def next_flick_frame(self, after: int) -> int | None:
        """Return the first frame after ``after`` in which a flick starts.

        Args:
            after: A frame number.

        Returns:
            int | None: The frame of the next ``flick`` event, or ``None`` if
                none is recorded yet.
        """
        for frame, event in self._events_after(after):
            if is_flick_event(event):
                return frame
        return None

    def next_key_frame(self, after: int) -> int | None:
        """Return the first frame after ``after`` with a key event.

        Args:
            after: A frame number.

        Returns:
            int | None: The frame of the next key event (``is_key_event``),
                or ``None`` if none is recorded yet.
        """
        for frame, event in self._events_after(after):
            if is_key_event(event):
                return frame
        return None

    def last_flick_frame_before(self, frame: int, after: int) -> int | None:
        """Return the last frame in ``(after, frame]`` in which a flick starts.

        Args:
            frame: The latest frame to consider.
            after: Frames at or before this are not considered.

        Returns:
            int | None: The frame, or ``None``.
        """
        found = None
        for event_frame, event in self._events_after(after):
            if event_frame > frame:
                break
            if is_flick_event(event):
                found = event_frame
        return found

    def _events_after(self, after: int):
        """Yield recorded ``(frame, event)`` pairs with ``frame > after``."""
        events = self.events
        start = bisect_right([frame for frame, _ in events], after)
        for position in range(start, len(events)):
            yield events[position]
