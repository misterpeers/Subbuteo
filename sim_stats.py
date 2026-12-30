"""Match statistics: what each team has done so far (Q140).

Headless. ``sim_match.Match`` keeps one ``MatchStats`` up to date from its own events, the
replay recorder (``sim_replay``) stores it frame by frame, and ``sim_stats_panel`` draws
it. Counting changes nothing in the match.

What is counted, for each team:

- **Possession:** its share of the match clock while the ball is in play. The pause after a
  goal is left out. The figure on show changes only once a minute, and at the end of each
  half, because one that moves all the time is distracting.
- **Shots:** flicks the AI planned as a shot, and any other flick that ended in a goal or a
  save, so shots are never fewer than the goals scored and the saves made against them.
- **Saves:** attacks ended by its goalkeeper.
- **Passes:** flicks made by a different piece from the one that made the team's flick before,
  in the same attack. The ball rarely stops exactly at a teammate, so a pass is judged by
  who plays the ball next.
- **Flicks:** every attacking flick, the kick-off and its dummy goalkeeper's included.
- **Missed flicks:** flicks that missed the ball.
- **Blocks:** opposing attacks ended by the ball hitting one of its field pieces.
- **Fouls:** illegal contact, teammate contact and smashing.

A team's block-flicks are not counted: a defender answers nearly every flick, so they
would only mirror the other team's flicks (Q141).
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

from sim_physics import AWAY, HOME, opposing_team

if TYPE_CHECKING:
    from collections.abc import Iterable

    from sim_match import MatchEvent
    from sim_turns import TurnEvent

FOUL_REASONS = frozenset({"illegal_contact", "teammate_contact", "smashing"})
POSSESSION_SHOWN_EVERY_S = 60.0
# Match events after which the next flick starts a new attack.
_NEW_ATTACK_KINDS = frozenset({"kick_off", "time_up", "half_time", "hand_over"})
_COUNT_LABELS = (
    ("shots", "Shots"),
    ("saves", "Saves"),
    ("passes", "Passes"),
    ("flicks", "Flicks"),
    ("missed_flicks", "Missed flicks"),
    ("blocks", "Blocks"),
    ("fouls", "Fouls"),
)


@dataclass(frozen=True)
class TeamStats:
    """One team's counts so far; see the module docstring for what each one means.

    Attributes:
        shots: Shots taken.
        saves: Saves by its goalkeeper.
        passes: Passes between its pieces.
        flicks: Attacking flicks.
        missed_flicks: Flicks that missed the ball.
        blocks: Opposing attacks its field pieces ended.
        fouls: Fouls committed.
    """

    shots: int = 0
    saves: int = 0
    passes: int = 0
    flicks: int = 0
    missed_flicks: int = 0
    blocks: int = 0
    fouls: int = 0


@dataclass(frozen=True)
class _LastFlick:
    """The attack's latest flick: who made it, and whether it is counted as a shot."""

    team: str
    piece_id: str | None
    is_shot: bool


@dataclass
class MatchStats:
    """Both teams' statistics.

    Attributes:
        teams: Each team's counts. An entry is replaced, never changed, so a copy of the
            dictionary is a lasting record of that moment.
        possession_seconds: Match clock time each team has had the ball in play.
        shown_seconds: The same as it was at the last whole minute, for the figure on
            show (``show_possession``).
    """

    teams: dict[str, TeamStats] = field(
        default_factory=lambda: {HOME: TeamStats(), AWAY: TeamStats()}
    )
    possession_seconds: dict[str, float] = field(
        default_factory=lambda: {HOME: 0.0, AWAY: 0.0}
    )
    shown_seconds: dict[str, float] = field(
        default_factory=lambda: {HOME: 0.0, AWAY: 0.0}
    )
    _shown_minute: int = field(default=0, repr=False, compare=False)
    _last_flick: _LastFlick | None = field(default=None, repr=False, compare=False)

    def add_possession(self, team: str, seconds: float) -> None:
        """Credit a team with time on the ball.

        Args:
            team: The team in possession.
            seconds: Match clock time.
        """
        self.possession_seconds[team] += seconds

    def show_possession(self, clock_seconds: float, now: bool = False) -> None:
        """Bring the possession figure on show up to date, if a new minute has begun.

        Args:
            clock_seconds: The match clock.
            now: Whether to do it whatever the clock says, as at the end of a half.
        """
        minute = int(clock_seconds // POSSESSION_SHOWN_EVERY_S)
        if now or minute > self._shown_minute:
            self._shown_minute = minute
            self.shown_seconds = dict(self.possession_seconds)

    def observe(self, events: Iterable[MatchEvent]) -> None:
        """Count what happened in one match update.

        Args:
            events: The update's match events, in order.
        """
        for event in events:
            if event.kind == "turn" and event.turn is not None:
                self._observe_turn(event.turn)
            elif event.kind == "goal":
                # An own goal is not the scoring team's shot.
                if self._last_flick is not None and self._last_flick.team == event.team:
                    self._count_as_shot()
                self._last_flick = None
            elif event.kind in _NEW_ATTACK_KINDS:
                self._last_flick = None

    def possession(self, team: str) -> int | None:
        """Return a team's share of possession, as last brought up to date.

        Args:
            team: ``HOME`` or ``AWAY``.

        Returns:
            int | None: Whole per cent; the two teams' shares add up to 100. ``None``
                before the first minute is up.
        """
        total = sum(self.shown_seconds.values())
        if total <= 0.0:
            return None
        home = round(100.0 * self.shown_seconds[HOME] / total)
        return home if team == HOME else 100 - home

    def rows(self) -> list[tuple[str, str, str]]:
        """Return the statistics to show, top to bottom.

        Returns:
            list[tuple[str, str, str]]: The label, home's figure and away's figure.
        """
        shares = [self.possession(team) for team in (HOME, AWAY)]
        home, away = self.teams[HOME], self.teams[AWAY]
        return [
            ("Possession", *("-" if share is None else f"{share}%" for share in shares)),
            *(
                (label, str(getattr(home, name)), str(getattr(away, name)))
                for name, label in _COUNT_LABELS
            ),
        ]

    def _add(self, team: str, name: str) -> None:
        """Add one to a team's count."""
        counts = self.teams[team]
        self.teams[team] = replace(counts, **{name: getattr(counts, name) + 1})

    def _count_as_shot(self) -> None:
        """Count the latest flick as a shot, unless it already is one."""
        last = self._last_flick
        if last is not None and not last.is_shot:
            self._add(last.team, "shots")
            self._last_flick = replace(last, is_shot=True)

    def _observe_turn(self, event: TurnEvent) -> None:
        """Count one turn controller event."""
        if event.kind in ("flick", "dummy_flick"):
            last = self._last_flick
            self._add(event.team, "flicks")
            if (
                last is not None
                and last.team == event.team
                and last.piece_id != event.piece_id
            ):
                self._add(event.team, "passes")
            self._last_flick = _LastFlick(event.team, event.piece_id, False)
            if event.plan is not None and event.plan.action == "shot":
                self._count_as_shot()
        elif event.kind == "possession_lost":
            opponent = opposing_team(event.team)
            if event.reason == "save":
                self._add(opponent, "saves")
                self._count_as_shot()
            elif event.reason == "opponent_contact":
                self._add(opponent, "blocks")
            elif event.reason == "missed_flick":
                self._add(event.team, "missed_flicks")
            elif event.reason in FOUL_REASONS:
                self._add(event.team, "fouls")
            self._last_flick = None
