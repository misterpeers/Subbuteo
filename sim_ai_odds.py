"""Play the odds: prefer a flick that still works when it is not perfect.

The verifier (``sim_ai_verify``) judges each flick as if it were carried out
perfectly, but every real flick has a small error. This module tries the chosen
flick several times with that error (phase 5, Q123). If the flick works often enough
(``ODDS_HAPPY``) it is played. If not, the other flicks that would keep the attack going
are tried too. A flick's value is how often it works, raised a little by the progress it
makes, so the safest flick does not win just by going nowhere. A flick works if it
scores, or keeps the ball where a piece can play it next.

Shots that score with perfect aim are left alone: the verifier plays the hardest, so
goals never trickle in (Q97). Choosing among firm shots by their odds was tried on
2026-12-23 and changed one shot in twelve matches, for no gain.

``PLAY_THE_ODDS`` switches it on. A team's judgement rating sets how often it weighs the
odds at all, and its accuracy sets the flick error it allows for (``sim_traits``).

A player with a weak judgement also rushes now and then (``plan_rushed_flick``, Q143): it
plays any flick that looks playable, without comparing it with the others.
"""

from collections.abc import Sequence
from random import Random

from sim_ai_brain import (
    BALANCED_LIMITS,
    MAX_ADVANCE_MM,
    FlickLimits,
    FlickPlan,
    Obstacle,
)
from sim_ai_chances import _candidates, _varied_run
from sim_ai_verify import (
    LEVEL_ADVANCE,
    FlickOutcome,
    VerifiedFlick,
    _planned_level,
    _rank_key,
    _run_flick,
    _sampled_level,
    _sampled_rank_key,
    _ShotChecker,
)
from sim_physics import PhysicsWorld, Vector2
from sim_traits import AVERAGE_TEAM, TeamRatings
from sim_variation import EQUAL_PLAYER_VARIATION, FlickVariation

# On (Q130). Over 120 matches between equal players, weighing the odds never, half the
# time (the average) and always gave 135, 105 and 88 missed flicks, and 299, 233 and 178
# attacks blocked by a defender.
PLAY_THE_ODDS = True
# A flick that works at least this often is played without looking further.
ODDS_HAPPY = 0.9
# How much more another flick must be worth.
ODDS_GAIN = 0.1
# The extra value, as a share, of a balanced team's full progress (``MAX_ADVANCE_MM``). A
# bold team gets credit for more ground, at the same rate.
ODDS_PROGRESS_VALUE = 0.3
ODDS_TRIES = 12
ODDS_ALTERNATIVES = 8


def flick_odds(
    world: PhysicsWorld,
    plan: FlickPlan,
    touch_counts: dict[str, int],
    rng: Random,
    tries: int = ODDS_TRIES,
    variation: FlickVariation = EQUAL_PLAYER_VARIATION,
) -> float:
    """Return how often a flick works with real error.

    Args:
        world: The board; it is not modified.
        plan: The flick, with ``flicking_piece_id`` set.
        touch_counts: Consecutive touches already used by each piece.
        rng: The decision's generator; it is advanced.
        tries: How often to try it.
        variation: The size of the flicking team's error (an average player's by
            default).

    Returns:
        float: The share of tries that score, or keep the ball with a next contact.
    """
    works = 0
    for _ in range(tries):
        outcome, _ = _varied_run(world, plan, touch_counts, rng, variation)
        works += outcome.goal or (
            outcome.keeps_possession and outcome.next_contact_available
        )
    return works / tries


def _value(
    works: float, outcome: FlickOutcome, limits: FlickLimits = BALANCED_LIMITS
) -> float:
    """Return a flick's value: how often it works, raised a little by its progress.

    Args:
        works: The share of tries that work.
        outcome: What it does with perfect aim.
        limits: How far the team likes to play the ball; no more ground than that counts.

    Returns:
        float: The value.
    """
    most = limits.advance_mm / MAX_ADVANCE_MM
    progress = min(most, max(0.0, outcome.ball_progress_mm / MAX_ADVANCE_MM))
    return works * (1.0 + ODDS_PROGRESS_VALUE * progress)


def _playable(
    world: PhysicsWorld,
    plan: FlickPlan,
    source: str,
    touch_counts: dict[str, int],
    visited_ball_positions: Sequence[Vector2],
    limits: FlickLimits = BALANCED_LIMITS,
) -> tuple[tuple, FlickOutcome] | None:
    """Return a flick's rank and perfect outcome if it keeps the attack going.

    With perfect aim it keeps the ball with a next contact, and is not a step back, a
    repeat or a dead end. One that would score is left out too: it is not a planned
    shot, so nothing says how firmly it is struck.

    Args:
        world: The board; it is not modified.
        plan: The flick, with ``flicking_piece_id`` set.
        source: ``"planned"`` or ``"sampled"``.
        touch_counts: Consecutive touches already used by each piece.
        visited_ball_positions: Where the ball stopped earlier in this attack.
        limits: How far the team likes to play the ball.

    Returns:
        tuple[tuple, FlickOutcome] | None: The verifier's rank for it and what it does;
            or ``None`` if it does not keep the attack going.
    """
    outcome, _ = _run_flick(
        world,
        plan.flicking_piece_id or "",
        plan.piece_target,
        plan.strength,
        touch_counts,
    )
    if (
        outcome.goal
        or not outcome.keeps_possession
        or not outcome.next_contact_available
        or outcome.needs_shot_check
    ):
        return None
    if source == "planned":
        key = _rank_key(plan, outcome, visited_ball_positions, limits)
        level = _planned_level(key[0])
    else:
        key = _sampled_rank_key(plan, outcome, visited_ball_positions, limits)
        if key is None:
            return None
        level = _sampled_level(key, outcome)
    return (key, outcome) if level <= LEVEL_ADVANCE else None


def _alternatives(
    world: PhysicsWorld,
    team: str,
    touch_counts: dict[str, int],
    obstacles: list[Obstacle] | None,
    visited_ball_positions: Sequence[Vector2],
    chosen: VerifiedFlick,
    limits: FlickLimits = BALANCED_LIMITS,
) -> list[tuple[FlickPlan, FlickOutcome, str]]:
    """List other flicks that keep the attack going, best ranked first.

    They are playable (``_playable``) and are not cut off by the defender's reply.

    Args:
        world: The board; it is not modified.
        team: The attacking team.
        touch_counts: Consecutive touches already used by each piece.
        obstacles: Areas the planner should avoid.
        visited_ball_positions: Where the ball stopped earlier in this attack.
        chosen: The verifier's flick, left out.
        limits: How far the team likes to play the ball.

    Returns:
        list[tuple[FlickPlan, FlickOutcome, str]]: At most ``ODDS_ALTERNATIVES``
            flicks with their perfect outcome and source, planned ones first.
    """
    ranked = []
    for order, (plan, source) in enumerate(
        _candidates(world, team, touch_counts, obstacles, chosen.planned)
    ):
        if plan == chosen.plan:
            continue
        playable = _playable(
            world, plan, source, touch_counts, visited_ball_positions, limits
        )
        if playable is not None:
            key, outcome = playable
            ranked.append((source != "planned", key, order, plan, outcome, source))
    ranked.sort(key=lambda entry: entry[:3])
    checker = _ShotChecker(world, team, touch_counts, obstacles)
    usable = []
    for _, _, _, plan, outcome, source in ranked:
        if len(usable) == ODDS_ALTERNATIVES:
            break
        if not (checker.defender_check_due(outcome) and checker.cut_off(plan)):
            usable.append((plan, outcome, source))
    return usable


def plan_odds_flick(
    world: PhysicsWorld,
    team: str,
    touch_counts: dict[str, int],
    obstacles: list[Obstacle] | None,
    visited_ball_positions: Sequence[Vector2],
    chosen: VerifiedFlick,
    ratings: TeamRatings = AVERAGE_TEAM,
) -> VerifiedFlick | None:
    """Return a flick with clearly better odds than the chosen one.

    Args:
        world: The settled board; it is not modified.
        team: The attacking team.
        touch_counts: Consecutive touches already used by each piece.
        obstacles: Areas the planner should avoid.
        visited_ball_positions: Where the ball stopped earlier in this attack.
        chosen: The verifier's flick.
        ratings: The attacking team's ratings.

    Returns:
        VerifiedFlick | None: The better flick, with how often it works as its
            ``chance``; or ``None`` to keep the chosen one: the feature is off, the
            player does not weigh the odds this time (its judgement rating), the
            flick scores or is good enough, or nothing is clearly better.
    """
    if not PLAY_THE_ODDS or chosen.outcome.goal:
        return None
    ball = world.ball.position
    # Seeded from the board, as in ``sim_ai_chances``, so matches still repeat exactly.
    board = f"{team}:{ball.x!r}:{ball.y!r}"
    if Random(f"judge-odds:{board}").random() >= ratings.odds_judging:
        return None
    variation, limits = ratings.flick_variation(), ratings.flick_limits
    rng = Random(f"play-odds:{board}")
    works = flick_odds(world, chosen.plan, touch_counts, rng, variation=variation)
    if works >= ODDS_HAPPY:
        return None
    best = _value(works, chosen.outcome, limits) + ODDS_GAIN
    better: VerifiedFlick | None = None
    for plan, outcome, source in _alternatives(
        world, team, touch_counts, obstacles, visited_ball_positions, chosen, limits
    ):
        works = flick_odds(world, plan, touch_counts, rng, variation=variation)
        value = _value(works, outcome, limits)
        if value > best:
            best = value
            better = VerifiedFlick(
                plan,
                outcome,
                chosen.candidates_tried,
                source=source,
                chance=works,
                planned=chosen.planned,
            )
    return better


def plan_rushed_flick(
    world: PhysicsWorld,
    team: str,
    touch_counts: dict[str, int],
    obstacles: list[Obstacle] | None,
    visited_ball_positions: Sequence[Vector2],
    chosen: VerifiedFlick,
    ratings: TeamRatings = AVERAGE_TEAM,
) -> VerifiedFlick | None:
    """Return the flick a player with a weak judgement plays when it rushes (Q143).

    It is drawn from the flicks that keep the attack going with perfect aim, planned and
    exploratory alike. Nothing compares them: not how often each works with real error,
    how much ground it gains, or what the defender could do next. A flick that scores
    is never given up. Such flicks usually keep the ball, but take the attack nowhere in
    particular.

    Args:
        world: The settled board; it is not modified.
        team: The attacking team.
        touch_counts: Consecutive touches already used by each piece.
        obstacles: Areas the planner should avoid.
        visited_ball_positions: Where the ball stopped earlier in this attack.
        chosen: The verifier's flick.
        ratings: The attacking team's ratings; from average upwards it never rushes.

    Returns:
        VerifiedFlick | None: The rushed flick; or ``None`` to keep the chosen one: the
            player takes its time, the flick scores, or nothing else is playable.
    """
    if chosen.outcome.goal or ratings.rushing <= 0.0:
        return None
    ball = world.ball.position
    # Seeded from the board, as above, so matches still repeat exactly.
    rng = Random(f"rush:{team}:{ball.x!r}:{ball.y!r}")
    if rng.random() >= ratings.rushing:
        return None
    options = _candidates(world, team, touch_counts, obstacles, chosen.planned)
    rng.shuffle(options)
    for plan, source in options:
        if plan == chosen.plan:
            continue
        playable = _playable(world, plan, source, touch_counts, visited_ball_positions)
        if playable is not None:
            return VerifiedFlick(
                plan,
                playable[1],
                chosen.candidates_tried,
                source=source,
                planned=chosen.planned,
            )
    return None
