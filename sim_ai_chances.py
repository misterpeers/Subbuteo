"""Create chances: near goal, choose the flick that sets up the best next shot.

The verifier (``sim_ai_verify``) picks a safe flick, but never asks whether it
leads to a shot. Near goal, when no shot scores yet, this module looks one turn
further (phase 5, Q123, Q127):

1. It plays each flick that keeps the ball in the shooting area, then the
   defender's real reply and its goalkeeper's move.
2. It finds the shot the attacker would take next, and tries it several times with
   real flick error. The share that scores is the flick's chance.
3. It tries the best few again with error on the flick itself too, because a small
   slip can lose the ball or spoil the angle.

The flick with the best chance replaces the verifier's choice if that chance is at
least ``CHANCE_LEAST`` and better than the choice's own. A risky flick does badly
here without any extra rule, since every try that loses the ball counts as no chance.
A flick that scores by itself counts in full. The verifier can miss one, because it
tries exploratory flicks only when it has no safe planned one.

``CREATE_CHANCES`` switches it on. A team's attack rating sets how often it thinks to
look at all, because real players miss openings, and its accuracy sets the flick error it
allows for (``sim_traits``).
"""

from collections.abc import Sequence
from dataclasses import replace
from random import Random

from sim_ai_brain import (
    FlickPlan,
    Obstacle,
    opposing_goalkeeper_obstacles,
    opposing_piece_circles,
    plan_team_shots,
    sample_flick_candidates,
)
from sim_ai_defence import (
    apply_goalkeeper_move,
    plan_defender_block,
    plan_goalkeeper_move,
    play_block_flick,
)
from sim_ai_flick import distance_between_mm
from sim_ai_verify import (
    MAX_CONSECUTIVE_TOUCHES,
    MAX_VERIFIED_CANDIDATES,
    SHOT_STRENGTH_FACTORS,
    FlickOutcome,
    VerifiedFlick,
    _in_shooting_area,
    _is_repeat,
    _plan_chance_shot,
    _run_flick,
    _with_strong_shots,
    goal_speed,
    simulate_plan,
)
from sim_physics import (
    PITCH_LENGTH_MM,
    PhysicsWorld,
    Vector2,
    attack_direction,
    opposing_team,
)
from sim_traits import AVERAGE_TEAM, TeamRatings
from sim_variation import (
    EQUAL_PLAYER_VARIATION,
    FlickVariation,
    apply_flick_error,
    close_range_aim_factor,
    draw_flick_error,
)

# On (Q128). Over 120 matches between equal players, looking never, half the time (the
# average, Q129) and always gave 86, 126 and 152 goals.
CREATE_CHANCES = True
# A flick that scores without being a planned shot is played as firmly as possible, so
# that goals do not trickle in (Q97 and the user's note of 2026-12-23).
FIRM_GOALS = True
# The ball must be this close to the attacked goal line: the shooting area (280 mm)
# and a little beyond, from where one flick can bring it in.
CHANCE_REACH_MM = 480.0
# The least chance of scoring next turn worth changing the choice for.
CHANCE_LEAST = 0.25
# The least chance of scoring for which a bold team takes a shot that may be saved.
DARING_SHOT_LEAST = 0.25
# Tries of the next shot when every flick is first compared.
CHANCE_SHOT_TRIES = 8
# How many flicks are tried again with flick error, how often, and how many shots each.
CHANCE_FINALISTS = 3
CHANCE_FLICK_TRIES = 8
CHANCE_SHOTS_PER_FLICK_TRY = 3


def _varied_aim(
    world: PhysicsWorld, plan: FlickPlan, rng: Random, variation: FlickVariation
) -> tuple[str, Vector2, float]:
    """Turn a planned flick into one with an error drawn as for a real flick.

    Args:
        world: The board.
        plan: The flick, with ``flicking_piece_id`` set.
        rng: The decision's generator; it is advanced.
        variation: The size of the flicking team's error.

    Returns:
        tuple[str, Vector2, float]: The flicking piece, its target and the strength.
    """
    piece_id = plan.flicking_piece_id or ""
    spot = next(p.position for p in world.pieces if p.body_id == piece_id)
    near = close_range_aim_factor(
        variation, distance_between_mm(spot, world.ball.position)
    )
    error = draw_flick_error(variation, rng)
    target, strength = apply_flick_error(
        spot,
        plan.piece_target,
        plan.strength,
        replace(error, aim_deg=error.aim_deg * near),
    )
    return piece_id, target, strength


def _varied_run(
    world: PhysicsWorld,
    plan: FlickPlan,
    touch_counts: dict[str, int],
    rng: Random,
    variation: FlickVariation = EQUAL_PLAYER_VARIATION,
) -> tuple[FlickOutcome, PhysicsWorld]:
    """Simulate a flick with an error drawn as for a real one.

    Args:
        world: The board; it is not modified.
        plan: The flick, with ``flicking_piece_id`` set.
        touch_counts: Consecutive touches already used by each piece.
        rng: The decision's generator; it is advanced.
        variation: The size of the flicking team's error (an average player's by
            default).

    Returns:
        tuple[FlickOutcome, PhysicsWorld]: What it did, and the settled board.
    """
    return _run_flick(
        world,
        *_varied_aim(world, plan, rng, variation),
        touch_counts,
        is_shot=plan.action == "shot",
    )


def plan_goal_speed(world: PhysicsWorld, plan: FlickPlan) -> float:
    """Return how fast a planned flick would send the ball in, or 0.0 for no goal."""
    return goal_speed(
        world, plan.flicking_piece_id or "", plan.piece_target, plan.strength
    )


def scoring_share(
    world: PhysicsWorld,
    plan: FlickPlan,
    rng: Random,
    tries: int,
    variation: FlickVariation = EQUAL_PLAYER_VARIATION,
) -> float:
    """Return how often a flick scores with real flick error.

    Args:
        world: The board; it is not modified.
        plan: The flick, with ``flicking_piece_id`` set.
        rng: The decision's generator; it is advanced.
        tries: How often to try it.
        variation: The size of the flicking team's error (an average player's by
            default).

    Returns:
        float: The share of tries that score.
    """
    goals = sum(
        goal_speed(world, *_varied_aim(world, plan, rng, variation)) > 0.0
        for _ in range(tries)
    )
    return goals / tries


def _play_reply(trial: PhysicsWorld, team: str, last_toucher_id: str) -> None:
    """Play the defender's response on a settled board, as a match would.

    An illegal block-flick is undone. Without opposing field pieces there is no
    response, so the goalkeeper does not move either.

    Args:
        trial: The board after the attacker's flick; it is changed.
        team: The attacking team.
        last_toucher_id: The attacking piece that last touched the ball.
    """
    defending_team = opposing_team(team)
    if not any(
        body.team == defending_team and body.movable and body.kind == "piece"
        for body in trial.pieces
    ):
        return
    block = plan_defender_block(trial, defending_team, team, last_toucher_id)
    if block is not None:
        before = trial.snapshot()
        legal = play_block_flick(trial, block, team)
        trial.restore(before, include_bodies=not legal)
    move = plan_goalkeeper_move(trial, defending_team)
    if move is not None:
        apply_goalkeeper_move(trial, move)


def shot_chance(
    world: PhysicsWorld,
    team: str,
    touch_counts: dict[str, int],
    obstacles: list[Obstacle] | None,
    rng: Random,
    tries: int,
    variation: FlickVariation = EQUAL_PLAYER_VARIATION,
) -> float:
    """Return how often the shot a team would play from a settled board scores.

    Args:
        world: The settled board; it is not modified.
        team: The attacking team.
        touch_counts: Consecutive touches already used by each piece.
        obstacles: Areas the planner should avoid.
        rng: The decision's generator; it is advanced if a shot exists.
        tries: How often to try the shot with flick error.
        variation: The size of the attacking team's error (an average player's by
            default).

    Returns:
        float: The share of tries that score, for the strongest shot that scores
            with perfect aim; 0.0 if there is none.
    """
    shots = plan_team_shots(
        [
            (body.body_id, body.position, touch_counts.get(body.body_id, 0))
            for body in world.pieces
            if body.team == team and body.movable and body.kind == "piece"
        ],
        world.ball.position,
        [
            *(obstacles or []),
            *opposing_piece_circles(world.pieces, team),
            *opposing_goalkeeper_obstacles(world.pieces, team),
        ],
        attack_direction=attack_direction(team),
    )[:MAX_VERIFIED_CANDIDATES]
    for shot in _with_strong_shots(shots):
        if plan_goal_speed(world, shot) > 0.0:
            return scoring_share(world, shot, rng, tries, variation)
    return 0.0


def next_shot_chance(
    trial: PhysicsWorld,
    outcome: FlickOutcome,
    plan: FlickPlan,
    touch_counts: dict[str, int],
    team: str,
    obstacles: list[Obstacle] | None,
    rng: Random,
    tries: int,
    variation: FlickVariation = EQUAL_PLAYER_VARIATION,
) -> float:
    """Return how often the attacker's next shot would score.

    The defender replies first. The shot is the one the attacker would play: the
    strongest that scores with perfect aim.

    Args:
        trial: The settled board after the flick; it is changed.
        outcome: What the flick did.
        plan: The flick.
        touch_counts: Touches used by each piece before the flick.
        team: The attacking team.
        obstacles: Areas the planner should avoid.
        rng: The decision's generator; it is advanced.
        tries: How often to try the shot with flick error.
        variation: The size of the attacking team's error (an average player's by
            default).

    Returns:
        float: The share of tries that score; 1.0 if the flick itself scored, and
            0.0 if it lost the ball, left it outside the shooting area or leads
            to no shot.
    """
    if outcome.goal:
        return 1.0
    if not (
        outcome.keeps_possession
        and outcome.next_contact_available
        and outcome.ball_in_shooting_area
    ):
        return 0.0
    piece_id = plan.flicking_piece_id or ""
    counts = dict(touch_counts)
    if outcome.receiver_id is None:
        counts[piece_id] = counts.get(piece_id, 0) + 1
    else:
        counts[piece_id] = counts[outcome.receiver_id] = 0
    _play_reply(trial, team, outcome.receiver_id or piece_id)
    return shot_chance(trial, team, counts, obstacles, rng, tries, variation)


def _candidates(
    world: PhysicsWorld,
    team: str,
    touch_counts: dict[str, int],
    obstacles: list[Obstacle] | None,
    planned: Sequence[FlickPlan],
) -> list[tuple[FlickPlan, str]]:
    """List the planner's flicks, then exploratory flicks round the ball.

    Args:
        world: The board.
        team: The attacking team.
        touch_counts: Consecutive touches already used by each piece.
        obstacles: Areas the planner should avoid.
        planned: The planner's flicks for this decision.

    Returns:
        list[tuple[FlickPlan, str]]: Each flick with its source, ``"planned"`` or
            ``"sampled"``; shots are left out.
    """
    attackers = [
        (body.body_id, body.position, touch_counts.get(body.body_id, 0))
        for body in world.pieces
        if body.team == team and body.movable and body.kind == "piece"
    ]
    areas = [
        *(obstacles or []),
        *opposing_piece_circles(world.pieces, team),
        *opposing_goalkeeper_obstacles(world.pieces, team),
    ]
    plans = [(plan, "planned") for plan in planned if plan.action != "shot"]
    for piece_id, position, touches in attackers:
        if touches < MAX_CONSECUTIVE_TOUCHES:
            plans.extend(
                (plan, "sampled")
                for plan in sample_flick_candidates(
                    piece_id, position, world.ball.position, areas
                )
            )
    return plans


def firmest_goal(
    world: PhysicsWorld,
    team: str,
    touch_counts: dict[str, int],
    obstacles: list[Obstacle] | None,
    chosen: VerifiedFlick,
) -> VerifiedFlick | None:
    """Return the flick that scores with the fastest ball, if not the chosen one.

    A planned shot is already the hardest that scores. Exploratory flicks are tried
    gentlest first, though, so one of those that scores may only just reach the net.

    Args:
        world: The settled board; it is not modified.
        team: The attacking team.
        touch_counts: Consecutive touches already used by each piece.
        obstacles: Areas the planner should avoid.
        chosen: The flick about to be played.

    Returns:
        VerifiedFlick | None: The firmer flick; or ``None`` to keep the chosen one:
            it does not score, it is a planned shot, or nothing is faster.
    """
    if not FIRM_GOALS or not chosen.outcome.goal or chosen.plan.action == "shot":
        return None
    best = chosen
    # The same flick struck harder comes first: a last-resort flick may use a contact
    # point that the usual candidates do not.
    harder = {min(1.0, chosen.plan.strength * f) for f in SHOT_STRENGTH_FACTORS}
    options = [
        (replace(chosen.plan, strength=strength), chosen.source)
        for strength in sorted(harder)
    ]
    options += _candidates(world, team, touch_counts, obstacles, chosen.planned)
    for plan, source in options:
        outcome = simulate_plan(world, plan, touch_counts)
        if outcome.goal and outcome.goal_speed_mm_s > best.outcome.goal_speed_mm_s:
            best = replace(chosen, plan=plan, outcome=outcome, source=source, chance=None)
    return None if best is chosen else best


def plan_daring_shot(
    world: PhysicsWorld,
    team: str,
    touch_counts: dict[str, int],
    obstacles: list[Obstacle] | None,
    visited_ball_positions: Sequence[Vector2],
    chosen: VerifiedFlick,
    ratings: TeamRatings = AVERAGE_TEAM,
) -> VerifiedFlick | None:
    """Return a shot that may be saved, from a team bold enough to try it (Q148).

    A balanced team shoots only when it expects to score. A bold one also takes a shot
    that scores often enough with real flick error, against an average goalkeeper.

    Args:
        world: The settled board; it is not modified.
        team: The attacking team.
        touch_counts: Consecutive touches already used by each piece.
        obstacles: Areas the planner should avoid.
        visited_ball_positions: Not used; the planners all take the same arguments.
        chosen: The verifier's flick.
        ratings: The attacking team's ratings and style.

    Returns:
        VerifiedFlick | None: The shot, with how often it scores as its ``chance``; or
            ``None`` if the chosen flick scores, the ball is outside the shooting area,
            the team does not dare this time (its Risk style), or no shot scores at
            least ``DARING_SHOT_LEAST`` of the time.
    """
    if (
        chosen.outcome.goal
        or ratings.shot_daring <= 0.0
        or not _in_shooting_area(world.ball.position, team)
    ):
        return None
    ball = world.ball.position
    # Seeded from the board, as below, so matches still repeat exactly.
    if Random(f"dare-shot:{team}:{ball.x!r}:{ball.y!r}").random() >= ratings.shot_daring:
        return None
    shots = [plan for plan in chosen.planned if plan.action == "shot"]
    shot, tried = _plan_chance_shot(
        world,
        team,
        touch_counts,
        obstacles,
        _with_strong_shots(shots),
        ratings.flick_variation(),
    )
    if shot is None or shot.chance < DARING_SHOT_LEAST:
        return None
    return VerifiedFlick(
        shot.plan,
        shot.outcome,
        chosen.candidates_tried + tried,
        chance=shot.chance,
        planned=chosen.planned,
    )


def plan_chance_flick(
    world: PhysicsWorld,
    team: str,
    touch_counts: dict[str, int],
    obstacles: list[Obstacle] | None,
    visited_ball_positions: Sequence[Vector2],
    chosen: VerifiedFlick,
    ratings: TeamRatings = AVERAGE_TEAM,
) -> VerifiedFlick | None:
    """Return a flick that sets up a better next shot than the chosen one.

    Args:
        world: The settled board; it is not modified.
        team: The attacking team.
        touch_counts: Consecutive touches already used by each piece.
        obstacles: Areas the planner should avoid.
        visited_ball_positions: Where the ball stopped earlier in this attack; a
            flick that returns it there is left out (the loop guard).
        chosen: The verifier's flick.
        ratings: The attacking team's ratings.

    Returns:
        VerifiedFlick | None: The better flick, with its ``chance``; or ``None``
            to keep the chosen one: the feature is off, the chosen flick
            scores, the ball is too far out, the player does not think to look
            this time (its attack rating), or nothing leads to a good enough
            shot. ``source`` is ``"sampled"`` for an exploratory flick.
    """
    if not CREATE_CHANCES or chosen.outcome.goal:
        return None
    ball = world.ball.position
    out_mm = (1.0 - ball.x if attack_direction(team) > 0 else ball.x) * PITCH_LENGTH_MM
    if out_mm > CHANCE_REACH_MM:
        return None
    # Seeded from the board, so the same board always gives the same choice and the
    # match's own flick errors are untouched. Whether the player looks has its own
    # draw, so a sharper player finds the same flicks, only more often.
    board = f"{team}:{ball.x!r}:{ball.y!r}"
    if Random(f"spot-chance:{board}").random() >= ratings.chance_spotting:
        return None
    variation = ratings.flick_variation()
    rng = Random(f"create-chances:{board}")

    hopeful: list[tuple[float, int, FlickPlan, FlickOutcome]] = []
    plans = [(chosen.plan, chosen.source)]
    plans.extend(
        entry
        for entry in _candidates(
            world, team, touch_counts, obstacles, chosen.planned
        )
        if entry[0] != chosen.plan
    )
    for index, (plan, _) in enumerate(plans):
        outcome, trial = _run_flick(
            world,
            plan.flicking_piece_id or "",
            plan.piece_target,
            plan.strength,
            touch_counts,
        )
        if index and _is_repeat(outcome, visited_ball_positions):
            continue
        chance = next_shot_chance(
            trial,
            outcome,
            plan,
            touch_counts,
            team,
            obstacles,
            rng,
            CHANCE_SHOT_TRIES,
            variation,
        )
        if chance >= CHANCE_LEAST:
            hopeful.append((-chance, index, plan, outcome))
    hopeful.sort(key=lambda entry: entry[:2])
    finalists = hopeful[:CHANCE_FINALISTS]
    if not any(index for _, index, _, _ in finalists):
        return None
    finalists.extend(entry for entry in hopeful[CHANCE_FINALISTS:] if entry[1] == 0)

    best: tuple[float, int, FlickPlan, FlickOutcome] | None = None
    for _, index, plan, outcome in finalists:
        total = 0.0
        for _ in range(CHANCE_FLICK_TRIES):
            varied, trial = _varied_run(world, plan, touch_counts, rng, variation)
            total += next_shot_chance(
                trial,
                varied,
                plan,
                touch_counts,
                team,
                obstacles,
                rng,
                CHANCE_SHOTS_PER_FLICK_TRY,
                variation,
            )
        chance = total / CHANCE_FLICK_TRIES
        # A tie keeps the verifier's choice, then the earlier candidate.
        if best is None or (chance, -index) > (best[0], -best[1]):
            best = (chance, index, plan, outcome)
    if best is None or best[1] == 0 or best[0] < CHANCE_LEAST:
        return None
    chance, index, plan, outcome = best
    return VerifiedFlick(
        plan,
        outcome,
        chosen.candidates_tried + len(plans),
        source=plans[index][1],
        chance=chance,
    )
