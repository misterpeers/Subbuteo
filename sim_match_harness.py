"""Seeded headless match harness (step 5.6 part 2, Q67).

Plays many seeded matches between the two equal AI players without a
window and reports, per match and in total, the score, goals (as played
and scaled to 30 minutes), attacks and how they ended, defender
responses, goalkeeper saves, decision times and run time. It drives
``sim_match.Match`` and ``play_match`` only; the match rules stay in
``sim_match``.

Every match uses the full-match settings by default: the coin toss, the
line defence, goalkeepers, the equal players' flick variation and the
fixed per-decision clock allowance (Q46), so a seed replays the same
match on any machine. Match ``k`` of a run starting at seed ``s`` uses
seed ``s + k``. Matches may run on several processes (``--jobs``); the
seeded results are the same either way, only the decision and run times
differ.

Example::

    python sim_match_harness.py --count 10 --seed 0 --half-minutes 2
    python sim_match_harness.py --seeds 3,7 --events
"""

from __future__ import annotations

import argparse
import math
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field

from sim_match import (
    FORMATION_2_2,
    FORMATION_LINE_DEFENCE,
    Formation,
    Match,
    MatchEvent,
    play_match,
)
from sim_physics import AWAY, HOME
from sim_traits import AVERAGE_TEAM, TeamRatings, parse_ratings
from sim_variation import EQUAL_PLAYER_VARIATION

FULL_MATCH_SECONDS = 1800.0
DEFAULT_COUNT = 10
DEFAULT_HALF_MINUTES = 2.0
FORMATIONS: dict[str, Formation] = {
    "line": FORMATION_LINE_DEFENCE,
    "2-2": FORMATION_2_2,
}
ATTACK_END_ORDER = (
    "goal",
    "own_goal",
    "save",
    "opponent_contact",
    "missed_flick",
    "illegal_contact",
    "teammate_contact",
    "smashing",
    "stuck",
    "kick_off",
    "possession_transfer",
    "no_plan",
    "flick_failed",
    "time_up",
)
ATTACK_END_LABELS = {
    "goal": "goal",
    "own_goal": "own goal",
    "save": "save",
    "opponent_contact": "blocked by a defender",
    "missed_flick": "missed flick",
    "illegal_contact": "foul: illegal contact",
    "teammate_contact": "foul: teammate contact",
    "smashing": "foul: smashing",
    "stuck": "stuck",
    "kick_off": "failed kick-off",
    "possession_transfer": "goal-line transfer",
    "no_plan": "no plan",
    "flick_failed": "flick failed",
    "time_up": "time up",
}


@dataclass(frozen=True)
class MatchSettings:
    """The settings every match of a run shares.

    Attributes:
        half_seconds: Length of each half on the match clock.
        formation: Key into ``FORMATIONS`` for both teams.
        variation: Whether real flicks get the equal players' error.
        use_coin_toss: Whether a seeded coin toss decides the first
            kick-off and ends (Q48); ``False`` gives the demo match start.
        goalkeepers: Whether each team has its goalkeeper.
        record_events: Whether to keep each match's event lines.
        home_ratings: The home team's ratings (``sim_traits``).
        away_ratings: The away team's ratings.
    """

    half_seconds: float = DEFAULT_HALF_MINUTES * 60.0
    formation: str = "line"
    variation: bool = True
    use_coin_toss: bool = True
    goalkeepers: bool = True
    record_events: bool = False
    home_ratings: TeamRatings = AVERAGE_TEAM
    away_ratings: TeamRatings = AVERAGE_TEAM

    @property
    def pairing(self) -> str | None:
        """Return the two teams' ratings in words, or ``None`` if both are average."""
        if self.home_ratings == self.away_ratings == AVERAGE_TEAM:
            return None
        return f"Home {self.home_ratings.describe()} v Away {self.away_ratings.describe()}"


@dataclass(frozen=True)
class MatchResult:
    """What happened in one seeded match.

    Attributes:
        seed: The match seed.
        kick_off_team: The team that kicked off the first half.
        home_score: Home goals at full time.
        away_score: Away goals at full time.
        own_goals: Goals that were own goals.
        match_seconds: Total match-clock time (both halves).
        attack_ends: How each attack ended, keyed as in
            ``ATTACK_END_ORDER``.
        flicks: Attacking flicks played (kick-offs included).
        planned_decisions: Attacking decisions from a planner candidate.
        sampled_decisions: Attacking decisions from a sampled flick.
        last_resort_decisions: Attacking decisions that played a
            last-resort flick (Q65).
        no_move_decisions: Attacking decisions with no flick at all.
        goalkeeper_decisions: Attacking decisions in which the goalkeeper
            played the ball out of its own goal area (Q75).
        knocks: Goalkeeper play-outs by a sideways knock.
        dummy_flicks: Goalkeeper play-outs by the dummy goalkeeper's flick.
        decision_seconds: Time taken by each attacking decision.
        block_decision_seconds: Time taken by each defender response.
        blocks: Legal block-flicks that ended across a route.
        closing_moves: Legal closing moves (Q42).
        illegal_blocks: Block-flicks undone as illegal.
        no_moves: Responses with no legal move.
        saves: Goalkeeper saves by team.
        run_seconds: Wall-clock time to compute the match.
        event_lines: The match's events, one line each, when recorded.
    """

    seed: int
    kick_off_team: str
    home_score: int
    away_score: int
    own_goals: int
    match_seconds: float
    attack_ends: dict[str, int]
    flicks: int
    planned_decisions: int
    sampled_decisions: int
    last_resort_decisions: int
    no_move_decisions: int
    decision_seconds: tuple[float, ...]
    block_decision_seconds: tuple[float, ...]
    blocks: int
    closing_moves: int
    illegal_blocks: int
    no_moves: int
    saves: dict[str, int]
    run_seconds: float
    event_lines: tuple[str, ...] = ()
    goalkeeper_decisions: int = 0
    knocks: int = 0
    dummy_flicks: int = 0

    @property
    def goals(self) -> int:
        """Return the total goals scored by both teams."""
        return self.home_score + self.away_score

    @property
    def attacks(self) -> int:
        """Return the number of attacks that ended."""
        return sum(self.attack_ends.values())

    @property
    def responses(self) -> int:
        """Return the number of defender responses."""
        return self.blocks + self.closing_moves + self.illegal_blocks + self.no_moves

    @property
    def goals_per_30_minutes(self) -> float:
        """Return goals scaled to a 30-minute match (a rough guide, Q67)."""
        return self.goals * FULL_MATCH_SECONDS / self.match_seconds


@dataclass
class HarnessSummary:
    """The results of a run, in seed order.

    Attributes:
        settings: The shared match settings.
        results: One result per match.
        wall_seconds: Wall-clock time for the whole run.
    """

    settings: MatchSettings
    results: list[MatchResult] = field(default_factory=list)
    wall_seconds: float = 0.0

    @property
    def goals(self) -> int:
        """Return the total goals over every match."""
        return sum(result.goals for result in self.results)

    @property
    def match_seconds(self) -> float:
        """Return the total match-clock time over every match."""
        return sum(result.match_seconds for result in self.results)

    @property
    def goals_per_30_minutes(self) -> float:
        """Return goals per 30 minutes over the whole run."""
        if self.match_seconds <= 0.0:
            return 0.0
        return self.goals * FULL_MATCH_SECONDS / self.match_seconds

    def total(self, name: str) -> int:
        """Return the sum of an integer result attribute over every match.

        Args:
            name: The ``MatchResult`` attribute, such as ``"flicks"``.

        Returns:
            int: The total.
        """
        return sum(getattr(result, name) for result in self.results)

    def attack_ends(self) -> Counter[str]:
        """Return how every attack in the run ended."""
        counts: Counter[str] = Counter()
        for result in self.results:
            counts.update(result.attack_ends)
        return counts

    def saves(self) -> Counter[str]:
        """Return goalkeeper saves by team over the run."""
        counts: Counter[str] = Counter()
        for result in self.results:
            counts.update(result.saves)
        return counts


def percentile_ms(values: list[float], percent: float) -> float:
    """Return a nearest-rank percentile of durations, in milliseconds.

    Args:
        values: Durations in seconds.
        percent: The percentile, 0 to 100 (0 gives the minimum).

    Returns:
        float: The percentile in milliseconds, or 0.0 with no values.

    Raises:
        ValueError: If the percentile is outside 0 to 100.
    """
    if not 0.0 <= percent <= 100.0:
        raise ValueError("A percentile must be between 0 and 100.")
    if not values:
        return 0.0
    ordered = sorted(values)
    rank = max(1, math.ceil(percent / 100.0 * len(ordered)))
    return ordered[rank - 1] * 1000.0


def format_clock(half: int, clock_seconds: float, half_seconds: float) -> str:
    """Return the match clock as the view shows it, counting up (Q51).

    Args:
        half: 1 or 2.
        clock_seconds: Time into the half.
        half_seconds: Length of each half.

    Returns:
        str: ``MM:SS`` through the whole match.
    """
    total = int((half - 1) * half_seconds + clock_seconds)
    return f"{total // 60:02d}:{total % 60:02d}"


def format_event(event: MatchEvent, half_seconds: float) -> str:
    """Return one line describing a match event, for ``--events``.

    Args:
        event: The event.
        half_seconds: Length of each half, for the clock.

    Returns:
        str: For example ``"03:12 home flick home-2 advance"``.
    """
    clock = format_clock(event.half, event.clock_seconds, half_seconds)
    turn = event.turn
    if turn is None:
        return f"{clock} {event.team or '-'} {event.kind}"
    parts = [clock, turn.team, turn.kind]
    if turn.piece_id is not None:
        parts.append(turn.piece_id)
    if turn.plan is not None:
        parts.append(turn.plan.action)
    if turn.reason is not None:
        parts.append(turn.reason)
    if turn.block is not None and turn.block.closing:
        parts.append("closing in")
    return " ".join(parts)


def build_match(seed: int, settings: MatchSettings) -> Match:
    """Create the headless match the harness plays for a seed.

    The replay viewer (``sim_replay``) uses the same function, so it shows
    exactly the match the harness reports.

    Args:
        seed: The match seed (coin toss and flick errors).
        settings: The shared settings.

    Returns:
        Match: A match ready to play, planning in step (not in the
            background), with the fixed per-decision clock allowance.
    """
    return Match(
        seed=seed,
        use_coin_toss=settings.use_coin_toss,
        home_formation=FORMATIONS[settings.formation],
        away_formation=FORMATIONS[settings.formation],
        half_seconds=settings.half_seconds,
        goalkeepers=settings.goalkeepers,
        flick_variation=EQUAL_PLAYER_VARIATION if settings.variation else None,
        home_ratings=settings.home_ratings,
        away_ratings=settings.away_ratings,
    )


def run_match(seed: int, settings: MatchSettings) -> MatchResult:
    """Play one seeded match headless and summarise it.

    An attack is one team's spell in possession: it starts at a kick-off
    or when the ball changes hands, and ends with a goal, a loss of
    possession (by its reason), a hand-over (``no_plan`` or
    ``flick_failed``) or the clock reaching the end of the half.

    Args:
        seed: The match seed (coin toss and flick errors).
        settings: The shared settings.

    Returns:
        MatchResult: The match summary.
    """
    started = time.perf_counter()
    match = build_match(seed, settings)
    kick_off_team = match.toss.kick_off_team
    events = play_match(match)
    run_seconds = time.perf_counter() - started

    ends: Counter[str] = Counter()
    attack_open = False
    flicks = blocks = closing_moves = illegal_blocks = no_moves = 0
    knocks = dummy_flicks = 0
    goal_index = 0
    pending_closing: bool | None = None
    for event in events:
        if event.kind == "kick_off":
            attack_open = True
        elif event.kind == "goal":
            own_goal = match.goals[goal_index].own_goal
            goal_index += 1
            ends["own_goal" if own_goal else "goal"] += 1
            attack_open = False
        elif event.kind == "time_up":
            if attack_open:
                ends["time_up"] += 1
            attack_open = False
        elif event.kind == "hand_over":
            attack_open = True
        elif event.kind == "turn" and event.turn is not None:
            turn = event.turn
            if turn.kind == "flick":
                flicks += 1
            elif turn.kind == "goalkeeper_knock":
                knocks += 1
            elif turn.kind == "dummy_flick":
                dummy_flicks += 1
            elif turn.kind == "possession_lost" and turn.reason is not None:
                ends[turn.reason] += 1
                attack_open = True
            elif turn.kind in ("no_plan", "flick_failed"):
                ends[turn.kind] += 1
            elif turn.kind == "block_flick":
                pending_closing = turn.block is not None and turn.block.closing
                if pending_closing:
                    closing_moves += 1
                else:
                    blocks += 1
            elif turn.kind == "stuck_move":
                pending_closing = None
            elif turn.kind == "block_illegal":
                illegal_blocks += 1
                if pending_closing is True:
                    closing_moves -= 1
                elif pending_closing is False:
                    blocks -= 1
                pending_closing = None
            elif turn.kind == "block_none":
                no_moves += 1

    teams = {body.body_id: body.team for body in match.world.pieces}
    saves: Counter[str] = Counter()
    for keeper_id, count in match.controller.saves.items():
        saves[teams.get(keeper_id) or keeper_id] += count
    stats = match.controller.decision_stats
    block_stats = match.controller.block_stats
    match.close()
    return MatchResult(
        seed=seed,
        kick_off_team=kick_off_team,
        home_score=match.home_score,
        away_score=match.away_score,
        own_goals=sum(goal.own_goal for goal in match.goals),
        match_seconds=2.0 * settings.half_seconds,
        attack_ends=dict(ends),
        flicks=flicks,
        planned_decisions=stats.planned,
        sampled_decisions=stats.sampled,
        last_resort_decisions=stats.last_resort,
        no_move_decisions=stats.none,
        goalkeeper_decisions=stats.goalkeeper,
        knocks=knocks,
        dummy_flicks=dummy_flicks,
        decision_seconds=tuple(stats.durations_seconds),
        block_decision_seconds=tuple(block_stats.durations_seconds),
        blocks=blocks,
        closing_moves=closing_moves,
        illegal_blocks=illegal_blocks,
        no_moves=no_moves,
        saves=dict(saves),
        run_seconds=run_seconds,
        event_lines=(
            tuple(format_event(e, settings.half_seconds) for e in events)
            if settings.record_events
            else ()
        ),
    )


def _run_match_job(job: tuple[int, MatchSettings]) -> MatchResult:
    """Run one match for a worker process.

    Args:
        job: The seed and the settings.

    Returns:
        MatchResult: The match summary.
    """
    seed, settings = job
    return run_match(seed, settings)


def run_matches(
    seeds: list[int],
    settings: MatchSettings,
    jobs: int = 1,
) -> HarnessSummary:
    """Play every seeded match and collect the results in seed order.

    Args:
        seeds: The match seeds.
        settings: The shared settings.
        jobs: Processes to use; 1 runs every match in this process.

    Returns:
        HarnessSummary: The results.

    Raises:
        ValueError: If ``jobs`` is less than 1 or no seed is given.
    """
    if jobs < 1:
        raise ValueError("At least one job is needed.")
    if not seeds:
        raise ValueError("At least one seed is needed.")
    started = time.perf_counter()
    work = [(seed, settings) for seed in seeds]
    if jobs == 1 or len(seeds) == 1:
        results = [_run_match_job(job) for job in work]
    else:
        with ProcessPoolExecutor(max_workers=min(jobs, len(seeds))) as pool:
            results = list(pool.map(_run_match_job, work))
    return HarnessSummary(settings, results, time.perf_counter() - started)


def _team_label(team: str) -> str:
    """Return a short label for a team."""
    return {HOME: "Home", AWAY: "Away"}.get(team, team)


def format_match_line(result: MatchResult) -> str:
    """Return one summary line for a match.

    Args:
        result: The match.

    Returns:
        str: Seed, score, goals per 30 minutes, attacks, saves, flicks and
        run time.
    """
    saves = sum(result.saves.values())
    return (
        f"Seed {result.seed:>4}: Home {result.home_score} - "
        f"{result.away_score} Away  "
        f"({_team_label(result.kick_off_team)} kicked off; "
        f"{result.goals_per_30_minutes:.1f} goals per 30 min; "
        f"{result.attacks} attacks, {saves} saves, {result.flicks} flicks, "
        f"{result.attack_ends.get('stuck', 0)} stuck; "
        f"{result.run_seconds:.0f} s)"
    )


def format_summary(summary: HarnessSummary) -> str:
    """Return the run report: one line per match, then the totals.

    Args:
        summary: The results.

    Returns:
        str: The report.
    """
    settings = summary.settings
    count = len(summary.results)
    lines = [
        f"Matches: {count}, halves of {settings.half_seconds / 60.0:g} min, "
        f"formation {settings.formation}, "
        f"variation {'on' if settings.variation else 'off'}, "
        f"coin toss {'on' if settings.use_coin_toss else 'off'}, "
        f"goalkeepers {'on' if settings.goalkeepers else 'off'}",
        *([f"Ratings: {settings.pairing}"] if settings.pairing else []),
        "",
    ]
    lines.extend(format_match_line(result) for result in summary.results)
    goals = summary.goals
    home = summary.total("home_score")
    away = summary.total("away_score")
    attacks = sum(result.attacks for result in summary.results)
    per_match = [result.goals for result in summary.results]
    lines += [
        "",
        f"Goals: {goals} (home {home}, away {away}, own goals "
        f"{summary.total('own_goals')}); {goals / count:.1f} per match "
        f"(from {min(per_match)} to {max(per_match)}); "
        f"{summary.goals_per_30_minutes:.1f} per 30 minutes",
        f"Attacks: {attacks} ({attacks / count:.1f} per match); "
        f"flicks {summary.total('flicks')}",
        "Attack ends:",
    ]
    ends = summary.attack_ends()
    for key in ATTACK_END_ORDER:
        if ends.get(key):
            share = 100.0 * ends[key] / attacks if attacks else 0.0
            lines.append(f"  {ATTACK_END_LABELS[key]}: {ends[key]} ({share:.0f}%)")
    saves = summary.saves()
    decisions = [s for r in summary.results for s in r.decision_seconds]
    block_times = [s for r in summary.results for s in r.block_decision_seconds]
    responses = sum(result.responses for result in summary.results)
    lines += [
        f"Saves: {sum(saves.values())} (home keeper {saves.get(HOME, 0)}, "
        f"away keeper {saves.get(AWAY, 0)})",
        f"Decisions: {len(decisions)} (planned "
        f"{summary.total('planned_decisions')}, sampled fallback "
        f"{summary.total('sampled_decisions')}, last resort "
        f"{summary.total('last_resort_decisions')}, goalkeeper play-out "
        f"{summary.total('goalkeeper_decisions')}, no move "
        f"{summary.total('no_move_decisions')})",
        f"Goalkeeper play-outs: {summary.total('knocks')} knocks, "
        f"{summary.total('dummy_flicks')} dummy goalkeeper flicks",
        f"Defender responses: {responses} (blocks {summary.total('blocks')}, "
        f"closing in {summary.total('closing_moves')}, illegal "
        f"{summary.total('illegal_blocks')}, no move "
        f"{summary.total('no_moves')})",
        "Attacker decision ms: "
        f"mean {1000.0 * sum(decisions) / max(1, len(decisions)):.0f}, "
        f"median {percentile_ms(decisions, 50):.0f}, "
        f"p95 {percentile_ms(decisions, 95):.0f}, "
        f"max {percentile_ms(decisions, 100):.0f}",
        "Defender decision ms: "
        f"median {percentile_ms(block_times, 50):.0f}, "
        f"p95 {percentile_ms(block_times, 95):.0f}, "
        f"max {percentile_ms(block_times, 100):.0f}",
        f"Run time: {summary.wall_seconds:.0f} s "
        f"(matches {sum(r.run_seconds for r in summary.results):.0f} s)",
    ]
    if settings.record_events:
        for result in summary.results:
            lines += ["", f"Events, seed {result.seed}:"]
            lines.extend(f"  {line}" for line in result.event_lines)
    return "\n".join(lines)


def parse_seeds(text: str) -> list[int]:
    """Parse a comma-separated seed list such as ``"3,7"``.

    Args:
        text: The list.

    Returns:
        list[int]: The seeds, in the order given.

    Raises:
        argparse.ArgumentTypeError: If an entry is not a whole number.
    """
    try:
        return [int(part) for part in text.split(",") if part.strip()]
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"Bad seed list: {text}") from error


def main(argv: list[str] | None = None) -> None:
    """Run seeded matches from the command line and print the report.

    Args:
        argv: Optional argument list; defaults to ``sys.argv``.
    """
    parser = argparse.ArgumentParser(
        description="Play seeded headless matches and report the results.",
    )
    parser.add_argument("--count", type=int, default=DEFAULT_COUNT)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument(
        "--seeds",
        type=parse_seeds,
        help="Run only these match seeds, for example 3,7.",
    )
    parser.add_argument(
        "--half-minutes", type=float, default=DEFAULT_HALF_MINUTES
    )
    parser.add_argument(
        "--formation", choices=tuple(FORMATIONS), default="line"
    )
    parser.add_argument(
        "--no-variation",
        action="store_true",
        help="Play every flick exactly as planned.",
    )
    parser.add_argument(
        "--no-coin-toss",
        action="store_true",
        help="Home kicks off attacking right, as in the demo match.",
    )
    parser.add_argument(
        "--no-goalkeepers", action="store_true", help="Play without keepers."
    )
    parser.add_argument(
        "--events",
        action="store_true",
        help="Print every event of each match (use with --seeds).",
    )
    parser.add_argument(
        "--jobs",
        type=int,
        default=1,
        help="Processes to run matches on; results are the same.",
    )
    for team in ("home", "away"):
        parser.add_argument(
            f"--{team}",
            type=parse_ratings,
            default=AVERAGE_TEAM,
            metavar="RATINGS",
            help=f"The {team} team's ratings and style, 0 to 100: 80, or attack=80,risk=100.",
        )
    arguments = parser.parse_args(argv)
    if arguments.half_minutes <= 0.0:
        parser.error("--half-minutes must be positive")
    if arguments.count < 1:
        parser.error("--count must be at least 1")
    seeds = arguments.seeds or list(
        range(arguments.seed, arguments.seed + arguments.count)
    )
    settings = MatchSettings(
        half_seconds=arguments.half_minutes * 60.0,
        formation=arguments.formation,
        variation=not arguments.no_variation,
        use_coin_toss=not arguments.no_coin_toss,
        goalkeepers=not arguments.no_goalkeepers,
        record_events=arguments.events,
        home_ratings=arguments.home,
        away_ratings=arguments.away,
    )
    try:
        summary = run_matches(seeds, settings, jobs=arguments.jobs)
    except ValueError as error:
        parser.error(str(error))
    print(format_summary(summary))


if __name__ == "__main__":
    main()
