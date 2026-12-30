"""Headless match flow: formations, kick-offs, halves, the clock and the score.

A ``Match`` owns one physics world with both teams' field pieces and drives a
single ``TurnController`` that hands the attack over whenever possession is
lost. On top of the controller it adds what a full match needs (rules,
"Kick-off and restarts" and "Match at a glance"):

- the formation and kick-off placement (outside both shooting areas, the
  defending team outside the centre circle, the ball on the centre spot);
- the coin toss, the second-half kick-off, the kick-off after a goal, and the
  change of ends at half time (Q48);
- two halves and the match clock (Q18, Q46).

**Ends.** The engine always works in one frame: the home team attacks toward
increasing X (``sim_physics.attack_direction``). The rules are the same at
both ends, so which goal a team attacks *on screen* is only a matter of
drawing. ``Match.home_attacks_right`` records it for the current half and
the match view flips X when it draws (at the rendering boundary). Changing
ends therefore changes nothing in the physics, planner or controller, and
seeded results do not depend on it.

**Clock.** In a view, pass the real elapsed time as ``wall_seconds`` (Q18:
the clock runs in real time, thinking time included). Headless, the clock
counts the simulated time stepped plus a fixed allowance per decision
(Q46: ``ATTACK_DECISION_SECONDS`` per attacking decision and
``DEFENCE_DECISION_SECONDS`` per defender response), so a seeded match
repeats exactly on any machine.

**End of a half (Q50, option C).** When the clock reaches the half length,
time is up: the clock stops at the end of the half, no new flick or
block-flick starts, and whatever is still moving plays out to a natural
finish. Nothing that happens while it plays out counts: a ball that goes in
is not a goal. Once everything has stopped, it is half time (then the
second-half kick-off) or full time.

**Half-time break.** With ``half_time_break`` set (the match view), the match
holds in the ``half_time`` phase once the first half has run out: the clock
stays at the end of the half and the board as it was, until
``start_second_half`` changes ends and kicks off. Headless matches go
straight on, as before.

**Background planning (step 5.4).** With ``background_planning`` set (the
match view), the turn controller plans on a worker thread so the picture
keeps moving while the AI thinks; call ``close`` when the match is dropped.
Headless matches plan in step and stay exact.

**Goalkeepers (step 5.5).** Each team has a goalkeeper on its rod
(``sim_physics.goalkeeper_body``), centred in front of its goal at every
kick-off. The turn controller slides the defending keeper after each
block-flick (``sim_ai_defence.plan_goalkeeper_move``). ``goalkeepers=False``
builds a match without them, for comparisons.

**Flick variation (step 5.6, Q52, Q61 to Q63).** Every real flick gets a
small random error (``sim_variation.EQUAL_PLAYER_VARIATION`` for both equal
players by default), drawn from the match's own generator,
``Random(f"flicks:{seed}")``, so the same seed replays the same match
headless. ``flick_variation=None`` plays every flick exactly as planned.
"""

from dataclasses import dataclass
from math import hypot
from random import Random
from typing import Literal

from sim_physics import (
    AWAY,
    BALL_FRICTION_MM_S2,
    BALL_MASS,
    BALL_RADIUS_MM,
    HOME,
    PIECE_FRICTION_MM_S2,
    PIECE_MASS,
    PIECE_RADIUS_MM,
    PITCH_LENGTH_MM,
    PITCH_WIDTH_MM,
    SHOOTING_AREA_DEPTH_MM,
    Body,
    PhysicsWorld,
    Vector2,
    goalkeeper_body,
    opposing_team,
)
from sim_stats import MatchStats
from sim_turns import TurnController, TurnEvent
from sim_traits import AVERAGE_TEAM, TeamRatings
from sim_variation import EQUAL_PLAYER_VARIATION, FlickVariation

HALF_SECONDS = 15.0 * 60.0
DEFAULT_STEP_SECONDS = 1.0 / 60.0
ATTACK_DECISION_SECONDS = 0.2
DEFENCE_DECISION_SECONDS = 0.05
# Q86 (2026-12-11): the pause after a goal, counted once the ball has
# stopped, before the kick-off (was 2 s, counted from the goal).
GOAL_RESTART_SECONDS = 5.0
# Q93 B (2026-12-13): the view's GOAL! banner fades in over the first
# moments after a goal and out over the end of the goal pause. Drawing
# timing only; nothing in play depends on it.
GOAL_BANNER_FADE_IN_SECONDS = 0.3
GOAL_BANNER_FADE_OUT_SECONDS = 1.0
# Q86, parked until the simulation is fully tuned: slide the pieces,
# goalkeepers and ball back to their kick-off spots over the pause (as a
# player slides them back by hand), with a longer pause (about 10 s for
# 5-a-side). Off: everything stays put and jumps to its spot at kick-off.
GOAL_RESET_SLIDE = False
# Q84 (2026-12-11): the pause after each settled flick in a match, on the
# match clock. It changes pace only: the same flicks are played, fewer of
# them fit in a half. The AI tester keeps its own delay.
MATCH_FLICK_DELAY_SECONDS = 2.0
KICK_OFF_AREA_MARGIN_MM = 20.0
KICK_OFF_TAKER_GAP_MM = 2.0
CENTRE_CIRCLE_RADIUS_MM = 120.0

MatchPhase = Literal["play", "goal", "time_up", "half_time", "full_time"]
MatchEventKind = Literal[
    "kick_off",
    "goal",
    "time_up",
    "half_time",
    "full_time",
    "hand_over",
    "turn",
]


@dataclass(frozen=True)
class FormationLine:
    """One line of a formation template, in the team's own frame.

    Attributes:
        x: Distance of the line from the team's own goal line, normalized
            (``X = 0`` own goal line, ``X = 1`` opponent's goal line).
        count: Number of field pieces in the line.
        ys: Explicit Y positions, one per piece. ``None`` spaces the pieces
            evenly across the width (rules: ``Y = k / (n + 1)``).
    """

    x: float
    count: int
    ys: tuple[float, ...] | None = None


@dataclass(frozen=True)
class Formation:
    """A formation template: field-piece lines from the team's own goal.

    Attributes:
        name: Display name, for example ``"2-2"``.
        lines: The lines, from the deepest to the most advanced.
    """

    name: str
    lines: tuple[FormationLine, ...]


FORMATION_2_2 = Formation(
    "2-2",
    (FormationLine(0.20, 2), FormationLine(0.45, 2)),
)


def line_defence(count: int) -> Formation:
    """Return the line defence (flat defensive wall) for a number of pieces.

    Every field piece stands in one line across the pitch at the team's
    own shooting line (``X = 280 / L``), spread evenly from ``Y = 0.15`` to
    ``0.85``, or from ``0.10`` to ``0.90`` for ten pieces (rules,
    "Defensive line templates"). At kick-off the line is moved just out of
    the shooting area by ``kick_off_spot`` (Q49).

    Args:
        count: Number of field pieces (at least 2).

    Returns:
        Formation: A one-line formation named ``"Line defence"``.

    Raises:
        ValueError: If fewer than two pieces are asked for.
    """
    if count < 2:
        raise ValueError("A line defence needs at least two pieces.")
    low, high = (0.10, 0.90) if count >= 10 else (0.15, 0.85)
    step = (high - low) / (count - 1)
    ys = tuple(low + index * step for index in range(count))
    return Formation(
        "Line defence",
        (FormationLine(SHOOTING_AREA_DEPTH_MM / PITCH_LENGTH_MM, count, ys),),
    )


FORMATION_LINE_DEFENCE = line_defence(4)


@dataclass(frozen=True)
class CoinToss:
    """The result of the pre-match coin toss (Q48).

    Attributes:
        kick_off_team: The team that kicks off the first half.
        home_attacks_right: Whether the home team attacks the right-hand goal
            on screen in the first half.
    """

    kick_off_team: str
    home_attacks_right: bool


@dataclass(frozen=True)
class MatchGoal:
    """A goal in the match record.

    Attributes:
        team: The team credited with the goal.
        half: 1 or 2.
        clock_seconds: Time into the half when it was scored.
        own_goal: Whether the conceding team's own flick put the ball in.
    """

    team: str
    half: int
    clock_seconds: float
    own_goal: bool


@dataclass(frozen=True)
class MatchEvent:
    """Something that happened during one match update.

    Attributes:
        kind: ``kick_off``, ``goal``, ``time_up`` (the clock reached the
            end of a half; anything moving now plays out without counting),
            ``half_time``, ``full_time`` (both once everything has stopped),
            ``hand_over`` (the controller ended a sequence without a goal,
            for example ``no_plan``, and the match gave the ball to the other
            team) or ``turn`` (a controller event, in ``turn``).
        team: The team concerned: the kicking-off team, the scoring team, or
            the team receiving the ball on a hand-over. ``None`` for half
            time and full time.
        half: The half in which it happened.
        clock_seconds: Time into that half.
        turn: The controller's event, for ``turn``.
    """

    kind: MatchEventKind
    team: str | None
    half: int
    clock_seconds: float
    turn: TurnEvent | None = None


def line_y_positions(count: int) -> tuple[float, ...]:
    """Return evenly spaced Y positions for a formation line.

    Args:
        count: Number of pieces in the line.

    Returns:
        tuple[float, ...]: ``k / (count + 1)`` for ``k = 1 … count``.

    Raises:
        ValueError: If the count is not positive.
    """
    if count < 1:
        raise ValueError("A formation line needs at least one piece.")
    return tuple(k / (count + 1) for k in range(1, count + 1))


def formation_spots(formation: Formation) -> list[Vector2]:
    """Return a formation's piece positions in the team's own frame.

    Args:
        formation: The template.

    Returns:
        list[Vector2]: One position per field piece, line by line from the
            deepest line, each line in increasing Y.

    Raises:
        ValueError: If a line's explicit Y list does not match its count.
    """
    spots: list[Vector2] = []
    for line in formation.lines:
        ys = line.ys if line.ys is not None else line_y_positions(line.count)
        if len(ys) != line.count:
            raise ValueError("A formation line's Y list must match its count.")
        spots.extend(Vector2(line.x, y) for y in ys)
    return spots


def kick_off_spot(spot: Vector2) -> Vector2:
    """Move a formation spot out of the team's own shooting area if needed.

    The rules put every field piece outside both shooting areas at kick-off,
    but some templates (the 2-2 defenders at ``X = 0.20``, 240 mm) sit inside
    the 280 mm area. Such a spot is moved straight up the pitch until the
    piece's centre is ``KICK_OFF_AREA_MARGIN_MM`` beyond the shooting line,
    keeping its Y, so the whole base is clear of the line (Q49, option
    A).

    Args:
        spot: A position in the team's own frame.

    Returns:
        Vector2: The kick-off position in the team's own frame.
    """
    minimum_x = (SHOOTING_AREA_DEPTH_MM + KICK_OFF_AREA_MARGIN_MM) / PITCH_LENGTH_MM
    return Vector2(max(spot.x, minimum_x), spot.y)


def to_engine_frame(team: str, position: Vector2) -> Vector2:
    """Convert a position from a team's own frame to the engine frame.

    The engine frame has the home team attacking toward increasing X, so
    home positions are unchanged and away positions are mirrored along X
    (as the planner mirrors them).

    Args:
        team: ``HOME`` or ``AWAY``.
        position: A position in the team's own frame.

    Returns:
        Vector2: The same position in the engine frame.

    Raises:
        ValueError: If the team is unknown.
    """
    if team == HOME:
        return position
    if team == AWAY:
        return Vector2(1.0 - position.x, position.y)
    raise ValueError(f"Unknown team: {team}")


def piece_id(team: str, number: int) -> str:
    """Return the body id of a team's field piece.

    Args:
        team: ``HOME`` or ``AWAY``.
        number: The piece's number, from 1, in formation order.

    Returns:
        str: For example ``"home-1"``.
    """
    return f"{team}-{number}"


def kick_off_taker_number(formation: Formation) -> int:
    """Return which formation piece takes the kick-off (Q55).

    It is the piece whose kick-off spot (after ``kick_off_spot``) is nearest
    the centre spot; on a tie, the lower number (for the line defence and
    the 2-2, the first of the two middle pieces).

    Args:
        formation: The kicking team's formation.

    Returns:
        int: The piece's number, from 1, in formation order.
    """
    def distance_mm(spot: Vector2) -> float:
        """Return a spot's distance from the centre spot in millimetres."""
        dx = (spot.x - 0.5) * PITCH_LENGTH_MM
        dy = (spot.y - 0.5) * PITCH_WIDTH_MM
        return round(hypot(dx, dy), 6)

    spots = [kick_off_spot(spot) for spot in formation_spots(formation)]
    index = min(range(len(spots)), key=lambda i: (distance_mm(spots[i]), i))
    return index + 1


def kick_off_taker_spot() -> Vector2:
    """Return where the kick-off taker stands, in the team's own frame.

    Directly behind the ball on the centre spot, along the pitch length,
    with ``KICK_OFF_TAKER_GAP_MM`` (2 mm) between its base and the ball.

    Returns:
        Vector2: The taker's position in its own frame.
    """
    offset_mm = BALL_RADIUS_MM + PIECE_RADIUS_MM + KICK_OFF_TAKER_GAP_MM
    return Vector2(0.5 - offset_mm / PITCH_LENGTH_MM, 0.5)


def _respread(line: FormationLine, count: int) -> tuple[float, ...]:
    """Spread a line again over one piece fewer, so no large gap is left.

    Evenly spaced lines stay evenly spaced (``Y = k / (n + 1)``); a line
    with explicit Y values keeps its outer edges and spreads the remaining
    pieces evenly between them, or puts a single piece midway.

    Args:
        line: The taker's formation line.
        count: How many pieces remain in it.

    Returns:
        tuple[float, ...]: Their Y positions, in increasing order.
    """
    if line.ys is None:
        return line_y_positions(count)
    low, high = min(line.ys), max(line.ys)
    if count == 1:
        return ((low + high) / 2.0,)
    step = (high - low) / (count - 1)
    return tuple(low + index * step for index in range(count))


def kicking_spots(formation: Formation) -> list[Vector2]:
    """Return the kicking team's kick-off spots in its own frame (Q55).

    The taker (``kick_off_taker_number``) stands behind the ball
    (``kick_off_taker_spot``); the rest of its line is spread again with one
    piece fewer (``_respread``): the four-piece line defence becomes a line
    of three at ``Y = 0.15, 0.50, 0.85``, and in the 2-2 the other forward
    moves to ``Y = 0.50``. Other lines are unchanged. Every spot then goes
    through ``kick_off_spot``, and any piece other than the taker that
    would stand inside the centre circle is moved straight back toward its
    own goal until it is just outside (``_outside_centre_circle``; the 2-2
    forward at ``Y = 0.50``, Q56).

    Args:
        formation: The kicking team's formation.

    Returns:
        list[Vector2]: One spot per piece, in formation order.
    """
    taker = kick_off_taker_number(formation)
    spots: list[Vector2] = []
    number = 0
    for line in formation.lines:
        ys = line.ys if line.ys is not None else line_y_positions(line.count)
        numbers = range(number + 1, number + line.count + 1)
        if taker in numbers:
            others = iter(_respread(line, line.count - 1)) if line.count > 1 else iter(())
            for piece_number in numbers:
                if piece_number == taker:
                    spots.append(kick_off_taker_spot())
                else:
                    spots.append(Vector2(line.x, next(others)))
        else:
            spots.extend(Vector2(line.x, y) for y in ys)
        number += line.count
    return [
        kick_off_spot(spot)
        if index + 1 == taker
        else _outside_centre_circle(kick_off_spot(spot))
        for index, spot in enumerate(spots)
    ]


def _outside_centre_circle(spot: Vector2) -> Vector2:
    """Move a spot straight back out of the centre circle if it is inside.

    The piece's centre ends ``KICK_OFF_TAKER_GAP_MM`` beyond the circle
    edge plus its radius, keeping its Y, on its own side of the halfway
    line. Spots already outside are returned unchanged.

    Args:
        spot: A position in the team's own frame.

    Returns:
        Vector2: The position, outside the circle.
    """
    clearance = CENTRE_CIRCLE_RADIUS_MM + PIECE_RADIUS_MM + KICK_OFF_TAKER_GAP_MM
    dx = (spot.x - 0.5) * PITCH_LENGTH_MM
    dy = (spot.y - 0.5) * PITCH_WIDTH_MM
    if hypot(dx, dy) >= clearance or abs(dy) >= clearance:
        return spot
    back_mm = (clearance * clearance - dy * dy) ** 0.5
    return Vector2(min(spot.x, 0.5 - back_mm / PITCH_LENGTH_MM), spot.y)


def kick_off_positions(
    formation: Formation,
    team: str,
    *,
    kicking: bool = False,
) -> dict[str, Vector2]:
    """Return a team's kick-off positions in the engine frame, by piece id.

    Args:
        formation: The team's formation.
        team: ``HOME`` or ``AWAY``.
        kicking: Whether this team kicks off; its taker then stands behind
            the ball and its line closes the gap (``kicking_spots``).

    Returns:
        dict[str, Vector2]: Position of each field piece.
    """
    spots = (
        kicking_spots(formation)
        if kicking
        else [kick_off_spot(spot) for spot in formation_spots(formation)]
    )
    return {
        piece_id(team, number): to_engine_frame(team, spot)
        for number, spot in enumerate(spots, start=1)
    }


def kick_off_taker_id(formation: Formation, team: str) -> str:
    """Return the body id of a team's kick-off taker.

    Args:
        formation: The team's formation.
        team: ``HOME`` or ``AWAY``.

    Returns:
        str: For example ``"home-2"``.
    """
    return piece_id(team, kick_off_taker_number(formation))


def build_match_world(
    home_formation: Formation = FORMATION_LINE_DEFENCE,
    away_formation: Formation = FORMATION_LINE_DEFENCE,
    *,
    goalkeepers: bool = True,
) -> PhysicsWorld:
    """Create a world with both teams in kick-off positions and the ball.

    Args:
        home_formation: The home team's formation.
        away_formation: The away team's formation.
        goalkeepers: Whether each team has its goalkeeper (step 5.5).

    Returns:
        PhysicsWorld: Field pieces for both teams, then the two goalkeepers
            (if any), and a stationary ball on the centre spot.
    """
    pieces = [
        Body(
            body_id=body_id,
            position=position,
            radius_mm=PIECE_RADIUS_MM,
            mass=PIECE_MASS,
            team=team,
            friction_mm_s2=PIECE_FRICTION_MM_S2,
        )
        for team, formation in ((HOME, home_formation), (AWAY, away_formation))
        for body_id, position in kick_off_positions(formation, team).items()
    ]
    if goalkeepers:
        pieces.extend((goalkeeper_body(HOME), goalkeeper_body(AWAY)))
    ball = Body(
        body_id="ball",
        position=Vector2(0.5, 0.5),
        radius_mm=BALL_RADIUS_MM,
        mass=BALL_MASS,
        kind="ball",
        friction_mm_s2=BALL_FRICTION_MM_S2,
    )
    return PhysicsWorld(pieces, ball)


def kick_off_violations(world: PhysicsWorld, kicking_team: str) -> list[str]:
    """List every way the board breaks the kick-off placement rules.

    Checked (rules, "Kick-off and restarts"): the ball on the centre spot;
    every field piece wholly in its own half and wholly outside both
    shooting areas; every piece of the team not kicking off wholly outside
    the centre circle; and at most one kicking piece (the taker) inside
    it.

    Args:
        world: The board to check.
        kicking_team: The team about to kick off.

    Returns:
        list[str]: One description per problem; empty when legal.
    """
    problems: list[str] = []
    if world.ball.position != Vector2(0.5, 0.5):
        problems.append("ball is not on the centre spot")
    shooting_line_mm = SHOOTING_AREA_DEPTH_MM
    half_mm = PITCH_LENGTH_MM / 2.0
    kickers_in_circle: list[tuple[float, str]] = []
    for piece in world.pieces:
        if not piece.movable or piece.kind != "piece" or piece.team is None:
            continue
        own_x_mm = (
            piece.position.x if piece.team == HOME else 1.0 - piece.position.x
        ) * PITCH_LENGTH_MM
        radius = piece.radius_mm
        if own_x_mm - radius <= shooting_line_mm:
            problems.append(f"{piece.body_id} is in its own shooting area")
        if own_x_mm + radius >= PITCH_LENGTH_MM - shooting_line_mm:
            problems.append(f"{piece.body_id} is in the opponent's shooting area")
        if own_x_mm + radius > half_mm:
            problems.append(f"{piece.body_id} is not in its own half")
        dx = (piece.position.x - 0.5) * PITCH_LENGTH_MM
        dy = (piece.position.y - 0.5) * PITCH_WIDTH_MM
        centre_distance = hypot(dx, dy)
        if centre_distance < CENTRE_CIRCLE_RADIUS_MM + radius:
            if piece.team != kicking_team:
                problems.append(f"{piece.body_id} is inside the centre circle")
            else:
                kickers_in_circle.append((centre_distance, piece.body_id))
    for _, body_id in sorted(kickers_in_circle)[1:]:
        problems.append(
            f"{body_id} is inside the centre circle (only the taker may be)"
        )
    return problems


def coin_toss(seed: int) -> CoinToss:
    """Toss the coin for a match (Q48), reproducibly from a seed.

    Args:
        seed: The match seed.

    Returns:
        CoinToss: Who kicks off the first half and which end home attacks.
    """
    generator = Random(f"toss:{seed}")
    kick_off_team = HOME if generator.random() < 0.5 else AWAY
    home_attacks_right = generator.random() < 0.5
    return CoinToss(kick_off_team, home_attacks_right)


class Match:
    """A headless match between two equal AI players.

    Call ``update`` repeatedly; it steps the world, drives the turn
    controller, runs the clock and handles kick-offs, goals, half time and
    full time. Read the board from ``world`` and the state from the
    properties.
    """

    def __init__(
        self,
        *,
        seed: int = 0,
        use_coin_toss: bool = True,
        home_formation: Formation = FORMATION_LINE_DEFENCE,
        away_formation: Formation = FORMATION_LINE_DEFENCE,
        half_seconds: float = HALF_SECONDS,
        flick_delay_seconds: float = MATCH_FLICK_DELAY_SECONDS,
        goal_restart_seconds: float = GOAL_RESTART_SECONDS,
        goal_reset_slide: bool = GOAL_RESET_SLIDE,
        attack_decision_seconds: float = ATTACK_DECISION_SECONDS,
        defence_decision_seconds: float = DEFENCE_DECISION_SECONDS,
        half_time_break: bool = False,
        background_planning: bool = False,
        goalkeepers: bool = True,
        flick_variation: FlickVariation | None = EQUAL_PLAYER_VARIATION,
        home_ratings: TeamRatings = AVERAGE_TEAM,
        away_ratings: TeamRatings = AVERAGE_TEAM,
    ) -> None:
        """Set up both teams and kick off the first half.

        Args:
            seed: Seeds the coin toss and the flick variation.
            use_coin_toss: ``True`` for a full match (Q48: a toss decides the
                first kick-off and ends); ``False`` for the demo match, where
                home kicks off attacking the right-hand goal.
            home_formation: The home team's formation.
            away_formation: The away team's formation.
            half_seconds: Length of each half on the match clock.
            flick_delay_seconds: Pause between a settled flick and the next.
            goal_restart_seconds: Pause after a goal before the kick-off,
                counted once the ball has stopped; the board slides back
                to its kick-off spots over it if ``goal_reset_slide``.
            goal_reset_slide: Whether the board slides back to its
                kick-off spots during the pause after a goal (Q86,
                parked: off by default).
            attack_decision_seconds: Headless clock allowance per attacking
                decision (Q46).
            defence_decision_seconds: Headless clock allowance per defender
                response (Q46).
            half_time_break: When ``True``, hold at half time until
                ``start_second_half`` is called (the match view). When
                ``False`` (headless), the second half starts at once.
            background_planning: When ``True``, the AI plans in a worker
                thread (step 5.4; for a view, with ``wall_seconds``). Call
                ``close`` when the match is no longer needed.
            goalkeepers: Whether each team has its goalkeeper (step 5.5).
            flick_variation: An average player's random error on every real
                flick (step 5.6), scaled by each team's accuracy rating;
                ``None`` plays every flick exactly as planned.
            home_ratings: The home team's ratings (``sim_traits``).
            away_ratings: The away team's ratings.

        Raises:
            ValueError: If a duration is not positive (half length) or is
                negative (the others), or a formation breaks the kick-off
                rules.
        """
        if half_seconds <= 0.0:
            raise ValueError("A half must last some time.")
        if min(
            goal_restart_seconds,
            attack_decision_seconds,
            defence_decision_seconds,
        ) < 0.0:
            raise ValueError("Durations must not be negative.")
        self.seed = seed
        self.half_seconds = half_seconds
        self.goal_restart_seconds = goal_restart_seconds
        self.goal_reset_slide = goal_reset_slide
        self.attack_decision_seconds = attack_decision_seconds
        self.defence_decision_seconds = defence_decision_seconds
        self.half_time_break = half_time_break
        self.toss = (
            coin_toss(seed) if use_coin_toss else CoinToss(HOME, True)
        )
        self.formations = {HOME: home_formation, AWAY: away_formation}
        self.world = build_match_world(
            home_formation, away_formation, goalkeepers=goalkeepers
        )
        self.ratings = {HOME: home_ratings, AWAY: away_ratings}
        self.controller = TurnController(
            self.world,
            self.toss.kick_off_team,
            flick_delay_seconds=flick_delay_seconds,
            hand_over_on_loss=True,
            background_planning=background_planning,
            flick_variation=flick_variation,
            flick_rng=Random(f"flicks:{seed}"),
            ratings=self.ratings,
        )
        self.flick_variation = flick_variation
        self.half = 1
        self.clock_seconds = 0.0
        self.home_attacks_right = self.toss.home_attacks_right
        self.phase: MatchPhase = "play"
        self.goals: list[MatchGoal] = []
        self.stats = MatchStats()
        self.hand_overs = 0
        self._restart_team: str | None = None
        self._restart_remaining = 0.0
        self._reset_slide: dict[str, tuple[Vector2, Vector2]] | None = None
        self._scores_at_time_up: tuple[int, int] | None = None
        self._pending_events: list[MatchEvent] = []
        self._kick_off(self.toss.kick_off_team)
        problems = kick_off_violations(self.world, self.toss.kick_off_team)
        if problems:
            raise ValueError("Illegal kick-off: " + "; ".join(problems))

    @property
    def finished(self) -> bool:
        """Return whether full time has been reached."""
        return self.phase == "full_time"

    @property
    def at_half_time(self) -> bool:
        """Return whether the match is holding for the half-time break."""
        return self.phase == "half_time"

    def close(self) -> None:
        """Stop background planning and release its worker thread.

        Safe to call more than once, and harmless for a headless match.

        Side effects:
            Shuts down the turn controller's worker, if it has one.
        """
        self.controller.close()

    def start_second_half(self) -> list[MatchEvent]:
        """End the half-time break: change ends and kick off the second half.

        Returns:
            list[MatchEvent]: The second half's ``kick_off`` event.

        Raises:
            RuntimeError: If the match is not at half time.
        """
        if self.phase != "half_time":
            raise RuntimeError("The match is not at half time.")
        events: list[MatchEvent] = []
        self._begin_second_half(events)
        return events

    @property
    def home_score(self) -> int:
        """Return the home team's goals."""
        return self.world.home_score

    @property
    def away_score(self) -> int:
        """Return the away team's goals."""
        return self.world.away_score

    @property
    def remaining_seconds(self) -> float:
        """Return the time left in the current half (0 at full time)."""
        return max(0.0, self.half_seconds - self.clock_seconds)

    @property
    def match_clock_seconds(self) -> float:
        """Return the time to show on a match timer (Q51).

        The timer counts up through the whole match: the first half runs
        from 0 to ``half_seconds`` and the second from ``half_seconds`` to
        twice that. It holds at the end of a half while play runs out.

        Returns:
            float: Seconds since the start of the match on the match clock.
        """
        return (self.half - 1) * self.half_seconds + self.clock_seconds

    @property
    def attacking_team(self) -> str:
        """Return the team in possession."""
        return self.controller.attacking_team

    def attacks_right(self, team: str) -> bool:
        """Return whether a team attacks the right-hand goal on screen now.

        Args:
            team: ``HOME`` or ``AWAY``.

        Returns:
            bool: ``True`` if its target goal is on the right this half.

        Raises:
            ValueError: If the team is unknown.
        """
        if team == HOME:
            return self.home_attacks_right
        if team == AWAY:
            return not self.home_attacks_right
        raise ValueError(f"Unknown team: {team}")

    def update(
        self,
        elapsed_seconds: float,
        wall_seconds: float | None = None,
    ) -> list[MatchEvent]:
        """Advance the match.

        Args:
            elapsed_seconds: Simulated time to step the world.
            wall_seconds: Real time that has passed, for a match view. When
                given, the clock advances by it (Q18). When ``None``
                (headless), the clock advances by the simulated time stepped
                plus the decision allowances (Q46), and the step is cut
                short so it never runs past the end of the half. Once time
                is up the clock stays at the end of the half while play
                runs out (Q50).

        Returns:
            list[MatchEvent]: What happened, in order.

        Side effects:
            Brings ``stats`` up to date.
        """
        team, playing = self.attacking_team, self.phase == "play"
        clock_before = self.match_clock_seconds
        events = self._advance(elapsed_seconds, wall_seconds)
        if playing:
            self.stats.add_possession(team, self.match_clock_seconds - clock_before)
        self.stats.observe(events)
        half_over = any(e.kind in ("time_up", "half_time", "full_time") for e in events)
        self.stats.show_possession(self.match_clock_seconds, now=half_over)
        return events

    def _advance(
        self, elapsed_seconds: float, wall_seconds: float | None
    ) -> list[MatchEvent]:
        """Do the work of ``update``, apart from the statistics.

        Args:
            elapsed_seconds: Simulated time to step the world.
            wall_seconds: Real time that has passed, or ``None`` when headless.

        Returns:
            list[MatchEvent]: What happened, in order.
        """
        events = self._pending_events
        self._pending_events = []
        if self.finished or self.phase == "half_time":
            return events
        if self.phase == "time_up":
            self._play_out(elapsed_seconds, events)
            return events
        step = elapsed_seconds
        if wall_seconds is None:
            step = min(step, self.remaining_seconds)

        allowance = 0.0
        if self.phase == "play":
            attack_before = self.controller.decision_stats.decisions
            defence_before = self.controller.block_stats.decisions
            for turn_event in self.controller.update(step):
                events.append(self._event("turn", turn_event.team, turn_event))
                if turn_event.kind == "goal":
                    self._record_goal(turn_event.team, events)
            if self.controller.finished and self.phase == "play":
                self._hand_over(events)
            allowance = (
                (self.controller.decision_stats.decisions - attack_before)
                * self.attack_decision_seconds
                + (self.controller.block_stats.decisions - defence_before)
                * self.defence_decision_seconds
            )
        elif self.phase == "goal":
            self._advance_goal_restart(step, events)

        if wall_seconds is None:
            self.clock_seconds += step + allowance
        else:
            self.clock_seconds += wall_seconds
        if self.clock_seconds >= self.half_seconds:
            self._call_time(events)
        return events

    def _event(
        self,
        kind: MatchEventKind,
        team: str | None,
        turn: TurnEvent | None = None,
    ) -> MatchEvent:
        """Build a match event stamped with the current half and clock."""
        return MatchEvent(kind, team, self.half, self.clock_seconds, turn)

    def _record_goal(self, scoring_team: str, events: list[MatchEvent]) -> None:
        """Record a goal and wait for the ball to stop before the restart.

        Args:
            scoring_team: The team credited with the goal.
            events: The update's event list, extended in place.
        """
        conceding_team = opposing_team(scoring_team)
        self.goals.append(
            MatchGoal(
                scoring_team,
                self.half,
                self.clock_seconds,
                own_goal=self.world.last_flick_team == conceding_team,
            )
        )
        events.append(self._event("goal", scoring_team))
        self.phase = "goal"
        self._restart_team = conceding_team
        self._restart_remaining = self.goal_restart_seconds
        self._reset_slide = None

    @property
    def goal_banner_alpha(self) -> float:
        """How strongly the view shows its GOAL! banner, 0.0 to 1.0 (Q93 B).

        Non-zero only after a counted goal, until the kick-off: it fades in
        over ``GOAL_BANNER_FADE_IN_SECONDS`` from the goal and out over the
        last ``GOAL_BANNER_FADE_OUT_SECONDS`` of the goal pause. A ball that
        goes in after time is up does not count, so it shows nothing.

        Returns:
            float: The banner's opacity, 0.0 when it is not shown.
        """
        if self.phase != "goal" or not self.goals:
            return 0.0
        alpha = 1.0
        since = self.clock_seconds - self.goals[-1].clock_seconds
        if GOAL_BANNER_FADE_IN_SECONDS > 0.0:
            alpha = min(alpha, since / GOAL_BANNER_FADE_IN_SECONDS)
        if self._reset_slide is not None and GOAL_BANNER_FADE_OUT_SECONDS > 0.0:
            alpha = min(
                alpha, self._restart_remaining / GOAL_BANNER_FADE_OUT_SECONDS
            )
        return max(0.0, min(1.0, alpha))

    @property
    def resetting(self) -> bool:
        """Whether the pause after a goal has started (the ball has stopped).

        With ``goal_reset_slide`` the board slides back to its kick-off
        spots during it (Q86).
        """
        return self._reset_slide is not None

    def _advance_goal_restart(
        self, step: float, events: list[MatchEvent]
    ) -> None:
        """Run the pause after a goal, then take the kick-off (Q86).

        Until the ball and every piece have stopped the world is stepped as
        usual. Then the pause of ``goal_restart_seconds`` starts. With
        ``goal_reset_slide`` every field piece, goalkeeper and the ball
        slide during it in a straight line from where they stopped to their
        kick-off spots, as a player slides the pieces back by hand; they are
        placed, not simulated, so nothing collides on the way. Otherwise
        they stay put. At the end the kick-off places them exactly.

        Args:
            step: Simulated time to advance.
            events: The update's event list, extended in place.
        """
        team = self._restart_team
        assert team is not None
        if self._reset_slide is None:
            self.world.step(step)
            if not self._world_is_settled():
                return
            self._reset_slide = {
                body.body_id: (body.position, target)
                for body, target in self._kick_off_targets(team)
            }
            self._restart_remaining = self.goal_restart_seconds
            step = 0.0
        self._restart_remaining = max(0.0, self._restart_remaining - step)
        done = (
            1.0
            if self.goal_restart_seconds <= 0.0
            else 1.0 - self._restart_remaining / self.goal_restart_seconds
        )
        bodies = {body.body_id: body for body in self.world.pieces}
        bodies[self.world.ball.body_id] = self.world.ball
        slides = self._reset_slide.items() if self.goal_reset_slide else ()
        for body_id, (start, end) in slides:
            body = bodies[body_id]
            body.position = Vector2(
                start.x + (end.x - start.x) * done,
                start.y + (end.y - start.y) * done,
            )
            body.velocity = Vector2(0.0, 0.0)
        if self._restart_remaining > 0.0:
            return
        self._reset_slide = None
        self._restart_team = None
        self.phase = "play"
        self._kick_off(team)
        events.extend(self._pending_events)
        self._pending_events = []

    def _kick_off_targets(self, team: str) -> list[tuple[Body, Vector2]]:
        """Return each body and its spot for a kick-off by a team.

        Field pieces go to their kick-off spots (the kicking team's taker
        behind the ball and its line closing the gap), each goalkeeper to
        the centre of its goal, and the ball to the centre spot. Any other
        body (a dummy goalkeeper) is left out.

        Args:
            team: The team kicking off.

        Returns:
            list[tuple[Body, Vector2]]: The bodies and their kick-off spots.
        """
        other = opposing_team(team)
        positions = {
            **kick_off_positions(self.formations[team], team, kicking=True),
            **kick_off_positions(self.formations[other], other),
        }
        targets: list[tuple[Body, Vector2]] = []
        for piece in self.world.pieces:
            position = positions.get(piece.body_id)
            if position is not None:
                targets.append((piece, position))
            elif piece.kind == "goalkeeper" and piece.team is not None:
                targets.append((piece, goalkeeper_body(piece.team).position))
        targets.append((self.world.ball, Vector2(0.5, 0.5)))
        return targets

    def _hand_over(self, events: list[MatchEvent]) -> None:
        """Give the ball to the other team after a sequence ended without one.

        The controller hands over by itself on a lost possession; it only
        stops for ``no_plan`` or ``flick_failed``, which in a match leave the
        ball where it is with the other team.

        Args:
            events: The update's event list, extended in place.
        """
        team = opposing_team(self.controller.attacking_team)
        self.controller.reset(team)
        self.hand_overs += 1
        events.append(self._event("hand_over", team))

    def _kick_off(self, team: str) -> None:
        """Place both teams and the ball for a kick-off by a team.

        Every piece goes to its kick-off spot and stops (each goalkeeper to
        the centre of its goal): the kicking team's
        taker behind the ball and its line closing the gap
        (``kicking_spots``), the other team in its formation. The ball goes
        to the centre spot, and the controller gives the team possession
        with fresh touch counts and the taker as the kick-off piece, so the
        first flick must carry the whole ball into the opponent's half (Q55).
        The ``kick_off`` event is queued for the update.

        Args:
            team: The team kicking off.
        """
        for body, position in self._kick_off_targets(team):
            body.position = position
        for piece in self.world.pieces:
            piece.velocity = Vector2(0.0, 0.0)
        self.world.reset_ball()
        self.controller.reset(
            team,
            kick_off_piece_id=kick_off_taker_id(self.formations[team], team),
        )
        self._pending_events.append(self._event("kick_off", team))

    def _call_time(self, events: list[MatchEvent]) -> None:
        """Stop the clock at the end of the half and let play run out (Q50).

        No new flick or block-flick starts. The scores are held as they are
        now, so a ball that goes in while play runs out does not count. A
        goal restart still waiting is dropped, and so is a dummy goalkeeper
        flick whose dummy is still sliding in (it slides back to rest). If
        nothing is moving, the half ends at once.

        Args:
            events: The update's event list, extended in place.
        """
        self.clock_seconds = self.half_seconds
        self._restart_team = None
        self._reset_slide = None
        self._scores_at_time_up = (self.world.home_score, self.world.away_score)
        self.phase = "time_up"
        events.append(self._event("time_up", None))
        self.controller.abandon_play_out()
        if self._run_out_finished():
            self._end_half(events)

    def _play_out(self, elapsed_seconds: float, events: list[MatchEvent]) -> None:
        """Step the world after time is up, until everything has stopped.

        The clock does not move. Any goal the physics records is taken off
        again, because it happened after time was up. A dummy goalkeeper
        sliding back to rest finishes its slide before the half ends.

        Args:
            elapsed_seconds: Simulated time to step.
            events: The update's event list, extended in place.
        """
        self.world.step(elapsed_seconds)
        self.controller.advance_dummy_slide(elapsed_seconds)
        assert self._scores_at_time_up is not None
        self.world.home_score, self.world.away_score = self._scores_at_time_up
        if self._run_out_finished():
            self._end_half(events)

    def _run_out_finished(self) -> bool:
        """Return whether play has run out after time up.

        Everything on the board has stopped and no dummy goalkeeper is
        still sliding in or out beside its goal.
        """
        return self._world_is_settled() and self.controller.dummy_slide is None

    def _end_half(self, events: list[MatchEvent]) -> None:
        """End a half once play has run out: half time, or full time.

        At half time the teams change ends (on screen only; see the module
        notes) and the team that did not kick off the first half kicks off
        the second, at once or, with ``half_time_break``, when
        ``start_second_half`` is called.

        Args:
            events: The update's event list, extended in place.
        """
        self._scores_at_time_up = None
        self.world.remove_dummy_goalkeepers()
        if self.half == 1:
            events.append(self._event("half_time", None))
            if self.half_time_break:
                self.phase = "half_time"
                return
            self._begin_second_half(events)
            return
        self.phase = "full_time"
        events.append(self._event("full_time", None))

    def _begin_second_half(self, events: list[MatchEvent]) -> None:
        """Change ends and kick off the second half.

        Args:
            events: The event list to extend with the ``kick_off`` event.
        """
        self.half = 2
        self.clock_seconds = 0.0
        self.home_attacks_right = not self.home_attacks_right
        self.phase = "play"
        self._kick_off(opposing_team(self.toss.kick_off_team))
        events.extend(self._pending_events)
        self._pending_events = []

    def _world_is_settled(self) -> bool:
        """Return whether the ball and every piece have stopped.

        A goalkeeper knocking the ball out (Q75) counts as moving.
        """
        return self.world.ball.velocity.length == 0.0 and all(
            piece.velocity.length == 0.0 for piece in self.world.pieces
        )


def play_match(
    match: Match,
    step_seconds: float = DEFAULT_STEP_SECONDS,
) -> list[MatchEvent]:
    """Run a match headless to full time.

    Args:
        match: The match to play.
        step_seconds: Simulated time per update.

    Returns:
        list[MatchEvent]: Every event, in order.

    Raises:
        ValueError: If the step is not positive.
    """
    if step_seconds <= 0.0:
        raise ValueError("The step must be positive.")
    events: list[MatchEvent] = []
    while not match.finished:
        events.extend(match.update(step_seconds))
    return events
