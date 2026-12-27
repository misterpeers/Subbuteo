"""Read the danger: near its own goal, choose the block that leaves the worst shot.

The usual block-flick (``sim_ai_defence``) protects fixed lines: the shot line to the
middle of the goal, then the pass lanes. It never asks what the attack can still do
afterwards. This module does (phase 5, Q130), as ``sim_ai_chances`` does for the attack:

1. It plays the usual block and the goalkeeper's move on a copy of the board, finds the
   flick the attack could then score with, and tries it several times with real flick
   error. The share that scores is the danger. With no danger, the usual block stands.
2. Otherwise it does the same for other legal blocks: across the lines from the ball to
   several points in the goal, and across the way of each attacking piece to the ball,
   the piece in play included.
3. The best few are tried again with error on the block-flick itself. An illegal block
   is undone, so it counts as leaving the board as it was.

The block with the least danger is played. The attacker's own lookahead still expects
the usual block, so a sharp defender can surprise it.

``READ_DANGER`` switches it on. A team's defence rating sets how often it looks at all,
and its accuracy sets the error it allows for on its own block-flick (``sim_traits``). It
expects an average attacker, whatever the other team's ratings.
"""

from dataclasses import replace
from random import Random

from sim_ai_brain import (
    SHOT_AIM_OFFSETS_MM,
    Obstacle,
    block_flick_cap,
    waypoint_flick_strength,
)
from sim_ai_chances import (
    _candidates,
    plan_goal_speed,
    scoring_share,
    shot_chance,
)
from sim_ai_defence import (
    MAX_SPOTS_PER_PIECE,
    SHOT_LINE_CAP_BONUS,
    BlockPlan,
    BlockRoute,
    _field_pieces,
    _path_clear,
    _protected_ids,
    _route_spots,
    apply_goalkeeper_move,
    ball_near_shooting_area,
    defended_goal_centre,
    plan_goalkeeper_move,
    play_block_flick,
)
from sim_ai_flick import distance_between_mm
from sim_ai_verify import MAX_CONSECUTIVE_TOUCHES
from sim_physics import PITCH_WIDTH_MM, PhysicsWorld, Vector2
from sim_traits import AVERAGE_TEAM, TeamRatings
from sim_variation import (
    EQUAL_PLAYER_VARIATION,
    FlickVariation,
    apply_flick_error,
    draw_flick_error,
)

# On (Q131). Over 120 matches between equal players, looking never, half the time (the
# average, Q129) and always gave 134, 96 and 69 goals, and 94, 93 and 76 saves.
READ_DANGER = True
# How much less danger another block must leave, so that chance alone does not decide.
DANGER_GAIN = 0.1
# Tries of the attack's scoring flick when every block is first compared.
DANGER_SHOT_TRIES = 8
# How many blocks are tried again with flick error, how often, and how many shots each.
DANGER_FINALISTS = 3
DANGER_BLOCK_TRIES = 6
DANGER_SHOTS_PER_BLOCK_TRY = 4
# Blocks closer together than this, by the same piece, count as the same one.
SAME_SPOT_MM = 8.0


def danger(
    world: PhysicsWorld,
    attacking_team: str,
    touch_counts: dict[str, int],
    obstacles: list[Obstacle] | None,
    rng: Random,
    tries: int,
) -> float:
    """Return how often the attack's next flick would score from a settled board.

    Args:
        world: The board after the defender's reply; it is not modified.
        attacking_team: The team in possession.
        touch_counts: Consecutive touches already used by each piece.
        obstacles: Areas the attack's planner avoids.
        rng: The decision's generator; it is advanced if a flick can score.
        tries: How often to try that flick with error.

    Returns:
        float: The share of tries that score, for the attack's shot; or, without a
            shot, for the exploratory flick that sends the ball in fastest; or 0.0.
    """
    chance = shot_chance(world, attacking_team, touch_counts, obstacles, rng, tries)
    if chance > 0.0:
        return chance
    best, fastest = None, 0.0
    for plan, _ in _candidates(world, attacking_team, touch_counts, obstacles, ()):
        speed = plan_goal_speed(world, plan)
        if speed > fastest:
            best, fastest = plan, speed
    return 0.0 if best is None else scoring_share(world, best, rng, tries)


def _after_reply(
    world: PhysicsWorld,
    plan: BlockPlan | None,
    defending_team: str,
    attacking_team: str,
) -> tuple[PhysicsWorld, bool]:
    """Return the board after a block-flick and the goalkeeper's move.

    Args:
        world: The board; it is not modified.
        plan: The block-flick, or ``None`` for no block.
        defending_team: The team making it.
        attacking_team: The team in possession.

    Returns:
        tuple[PhysicsWorld, bool]: The settled copy, and whether the block was legal.
            An illegal block is undone.
    """
    trial = world.clone()
    legal = plan is None or play_block_flick(trial, plan, attacking_team)
    trial.restore(world.snapshot(), include_bodies=not legal)
    move = plan_goalkeeper_move(trial, defending_team)
    if move is not None:
        apply_goalkeeper_move(trial, move)
    return trial, legal


def block_candidates(
    world: PhysicsWorld,
    defending_team: str,
    attacking_team: str,
    touch_counts: dict[str, int],
) -> list[BlockPlan]:
    """List block-flicks worth comparing, gentlest first.

    Args:
        world: The settled board; it is not modified.
        defending_team: The team making the block-flick.
        attacking_team: The team in possession.
        touch_counts: Consecutive touches already used by each attacking piece.

    Returns:
        list[BlockPlan]: Blocks within each piece's strength cap and with a clear
            path. They have not been simulated, so some may turn out illegal.
    """
    ball = world.ball.position
    goal = defended_goal_centre(defending_team)
    protected_ids = _protected_ids(world, attacking_team)
    routes = [
        BlockRoute("shot", ball, Vector2(goal.x, goal.y + offset / PITCH_WIDTH_MM))
        for offset in SHOT_AIM_OFFSETS_MM
    ]
    routes += [
        BlockRoute("pass", ball, piece.position, piece.body_id)
        for piece in _field_pieces(world, attacking_team)
        if touch_counts.get(piece.body_id, 0) < MAX_CONSECUTIVE_TOUCHES
    ]
    plans: list[BlockPlan] = []
    for piece in _field_pieces(world, defending_team):
        usual_cap = block_flick_cap(distance_between_mm(piece.position, ball))
        taken: list[Vector2] = []
        for route in routes:
            cap = usual_cap + (SHOT_LINE_CAP_BONUS if route.kind == "shot" else 0.0)
            reachable = []
            for spot in _route_spots(route):
                strength = waypoint_flick_strength(
                    piece.position, spot, touches_remaining=1
                )
                if 0.0 < strength <= min(1.0, cap) and _path_clear(
                    world, piece, spot, protected_ids
                ):
                    reachable.append((strength, spot))
            reachable.sort(key=lambda entry: entry[0])
            for strength, spot in reachable[:MAX_SPOTS_PER_PIECE]:
                if all(distance_between_mm(spot, t) > SAME_SPOT_MM for t in taken):
                    taken.append(spot)
                    plans.append(BlockPlan(piece.body_id, spot, strength, route))
    plans.sort(key=lambda plan: plan.strength)
    return plans


def _danger_with_error(
    world: PhysicsWorld,
    plan: BlockPlan | None,
    defending_team: str,
    attacking_team: str,
    touch_counts: dict[str, int],
    obstacles: list[Obstacle] | None,
    rng: Random,
    variation: FlickVariation = EQUAL_PLAYER_VARIATION,
) -> float:
    """Return the average danger a block leaves when its flick is not perfect.

    Args:
        world: The board; it is not modified.
        plan: The block-flick, or ``None`` for no block.
        defending_team: The team making it.
        attacking_team: The team in possession.
        touch_counts: Consecutive touches already used by each attacking piece.
        obstacles: Areas the attack's planner avoids.
        rng: The decision's generator; it is advanced.
        variation: The size of the defending team's own error (an average player's
            by default).

    Returns:
        float: The average over ``DANGER_BLOCK_TRIES`` tries.
    """
    total = 0.0
    for _ in range(DANGER_BLOCK_TRIES):
        varied = plan
        if plan is not None:
            piece = next(b for b in world.pieces if b.body_id == plan.piece_id)
            cap = block_flick_cap(
                distance_between_mm(piece.position, world.ball.position)
            )
            spot, strength = apply_flick_error(
                piece.position,
                plan.spot,
                plan.strength,
                draw_flick_error(variation, rng),
                max(cap, plan.strength),
            )
            varied = replace(plan, spot=spot, strength=strength)
        trial, legal = _after_reply(world, varied, defending_team, attacking_team)
        total += danger(
            trial,
            attacking_team,
            touch_counts if legal else {},
            obstacles,
            rng,
            DANGER_SHOTS_PER_BLOCK_TRY,
        )
    return total / DANGER_BLOCK_TRIES


def plan_danger_block(
    world: PhysicsWorld,
    defending_team: str,
    attacking_team: str,
    touch_counts: dict[str, int],
    obstacles: list[Obstacle] | None,
    usual: BlockPlan | None,
    ratings: TeamRatings = AVERAGE_TEAM,
) -> BlockPlan | None:
    """Return a block-flick that leaves less danger than the usual one.

    Args:
        world: The settled board; it is not modified.
        defending_team: The team making the block-flick.
        attacking_team: The team in possession.
        touch_counts: Consecutive touches already used by each attacking piece.
        obstacles: Areas the attack's planner avoids.
        usual: The usual choice (``plan_defender_block``); ``None`` if it found none.
        ratings: The defending team's ratings.

    Returns:
        BlockPlan | None: The better block; or ``None`` to keep the usual choice: the
            feature is off, the ball is not near the goal, the player does not look
            this time (its defence rating), the usual choice leaves no danger, or
            nothing leaves less.
    """
    ball = world.ball.position
    if not READ_DANGER or not ball_near_shooting_area(ball, defending_team):
        return None
    # Seeded from the board, as in ``sim_ai_chances``, so matches still repeat exactly.
    board = f"{defending_team}:{ball.x!r}:{ball.y!r}"
    if Random(f"spot-danger:{board}").random() >= ratings.danger_reading:
        return None
    variation = ratings.flick_variation()
    rng = Random(f"read-danger:{board}")
    trial, legal = _after_reply(world, usual, defending_team, attacking_team)
    left = danger(
        trial, attacking_team, touch_counts, obstacles, rng, DANGER_SHOT_TRIES
    )
    if left == 0.0:
        return None
    rated = []
    for index, plan in enumerate(
        block_candidates(world, defending_team, attacking_team, touch_counts)
    ):
        trial, legal = _after_reply(world, plan, defending_team, attacking_team)
        if legal:
            chance = danger(
                trial, attacking_team, touch_counts, obstacles, rng, DANGER_SHOT_TRIES
            )
            if chance <= left - DANGER_GAIN:
                rated.append((chance, index, plan))
                # Enough blocks leave no danger: a later one could not rank above them.
                if sum(entry[0] == 0.0 for entry in rated) == DANGER_FINALISTS:
                    break
    rated.sort(key=lambda entry: entry[:2])
    finalists = [usual, *(plan for _, _, plan in rated[:DANGER_FINALISTS])]
    if len(finalists) == 1:
        return None
    best, least = None, 1.0
    for plan in finalists:
        score = _danger_with_error(
            world,
            plan,
            defending_team,
            attacking_team,
            touch_counts,
            obstacles,
            rng,
            variation,
        )
        # A tie keeps the usual choice, then the earlier finalist.
        if plan is usual:
            best, least = plan, score - DANGER_GAIN
        elif score <= least and (best is usual or score < least):
            best, least = plan, score
        if least <= 0.0:
            break
    return None if best is usual else best
