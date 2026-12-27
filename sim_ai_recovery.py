"""Recovery moves: bring a stranded piece back into play when no block helps.

``plan_approach_move`` is for a stuck attacker (rules, "Stuck attacker"; Q21, Q131).
Its usual move blocks the opponent's way to the ball. When there is no block to make,
it brings a piece round to where it can reach the ball, because a player always makes a
move. Without this, a ball that neither team can reach stays where it is until half time.

``plan_make_way`` comes after that, for a ball boxed in so tightly that no piece has
anywhere to go: a piece beside the ball moves out of the way.

``plan_get_back`` is for the defender, and is switched off (Q132). Half of all goals came
with no defending piece between the ball and the goal, though the pieces were often only 50
to 150 mm too far up the pitch. The usual closing move (``sim_ai_defence``) heads for the
nearest point of the line from the ball to the goal. For a piece the ball has passed, that
is right beside the ball, so it does not get back in front of the goal. This move heads for
a point further along that line instead. It works as intended, but the attack then scores
round the piece that got back, so it did not lower the number of goals.
"""

from math import cos, radians, sin
from random import Random

from sim_ai_brain import block_flick_cap, waypoint_flick_strength
from sim_ai_defence import (
    BLOCK_ROUTE_CLEARANCE_MM,
    MIN_CLOSING_GAIN_MM,
    SHOT_BLOCK_MIN_DEPTH_MM,
    SHOT_LINE_CAP_BONUS,
    SPOT_CLEARANCE_MM,
    BlockPlan,
    BlockRoute,
    _capped_step,
    _field_pieces,
    _from_mm,
    _path_clear,
    _protected_ids,
    _to_mm,
    ball_near_shooting_area,
    defended_goal_centre,
    play_block_flick,
    simulate_block_flick,
)
from sim_ai_flick import distance_between_mm
from sim_ai_verify import has_next_contact
from sim_physics import (
    PIECE_RADIUS_MM,
    PITCH_LENGTH_MM,
    PITCH_WIDTH_MM,
    PhysicsWorld,
    Vector2,
    bodies_overlap,
)

# How often a defender short of cover thinks to get a piece back, from 0 (never) to 1
# (always). Off (Q132): over 32 full matches, always doing it took goals with nobody back
# from 3.8 to 2.5 a match, but all goals from 7.6 to 8.2 (within chance). A named setting
# for a later defensive trait (T6).
GETTING_BACK = 0.0
# How many pieces a defender wants goal-side of the ball: near the goal, and with the
# ball further out than ``FAR_MM`` from it. Two near the goal as well did no better.
WANTED_BACK_NEAR = 1
WANTED_BACK_FAR = 2
FAR_MM = 280.0
# The cover spot: this share of the way from the ball to the middle of the goal, but
# never inside the goal area. From 250 mm out it is one attacking advance (100 mm).
COVER_SHARE = 0.4
# Ways round the ball and the attackers: turns from the straight way to the cover spot.
GET_BACK_TURNS_DEG = (0.0, 15.0, -15.0, 30.0, -30.0, 50.0, -50.0)
# Where a stuck team's piece heads for: spots all round the ball, at these gaps from it.
APPROACH_GAPS_MM = (60.0, 120.0, 200.0, 300.0)
APPROACH_TURN_DEG = 15.0
# How many of the nearest spots each piece tries.
APPROACH_SPOTS_PER_PIECE = 6
# Making way: a piece this close to the ball (centre to centre) moves off, at one of these
# turns from the way that leads straight away from it.
MAKE_WAY_WITHIN_MM = 100.0
MAKE_WAY_TURNS_DEG = (0.0, 30.0, -30.0, 60.0, -60.0, 90.0, -90.0)


def _goal_side_mm(world: PhysicsWorld, position: Vector2, team: str) -> float:
    """Return how far a point is goal-side of the ball; negative if beyond it.

    Args:
        world: The board.
        position: The point.
        team: The defending team.

    Returns:
        float: Millimetres along the pitch, toward the goal ``team`` defends.
    """
    toward_goal = 1.0 if defended_goal_centre(team).x > 0.5 else -1.0
    return (position.x - world.ball.position.x) * toward_goal * PITCH_LENGTH_MM


def cover_spot(world: PhysicsWorld, team: str) -> Vector2 | None:
    """Return where a returning piece should head for.

    Args:
        world: The settled board.
        team: The defending team.

    Returns:
        Vector2 | None: The point ``COVER_SHARE`` of the way from the ball to the middle
            of the goal, or the last one outside the goal area; ``None`` with the ball
            so close that no piece fits there.
    """
    ball = world.ball.position
    goal = defended_goal_centre(team)
    depth = abs(ball.x - goal.x) * PITCH_LENGTH_MM
    if depth <= SHOT_BLOCK_MIN_DEPTH_MM:
        return None
    length = distance_between_mm(ball, goal)
    share = min(COVER_SHARE, 1.0 - SHOT_BLOCK_MIN_DEPTH_MM / depth)
    if length * share <= BLOCK_ROUTE_CLEARANCE_MM + SPOT_CLEARANCE_MM:
        return None
    return Vector2(ball.x + (goal.x - ball.x) * share, ball.y + (goal.y - ball.y) * share)


def plan_get_back(
    world: PhysicsWorld,
    defending_team: str,
    attacking_team: str,
    usual: BlockPlan | None,
) -> BlockPlan | None:
    """Choose a move back toward goal when the usual reply leaves too few there.

    Every piece the ball has passed aims for the cover spot, straight or turned to go round the ball
    and the attackers, as far as its block-flick cap allows (with the usual bonus for
    shot-line moves near goal). The legal move that ends nearest the cover spot wins.

    Args:
        world: The settled board; it is not modified.
        defending_team: The team making the block-flick.
        attacking_team: The team in possession.
        usual: The usual reply; ``None`` if it found none.

    Returns:
        BlockPlan | None: The move (``closing=True``); or ``None`` to keep the usual
            reply: the player does not think of it this time (``GETTING_BACK``),
            enough pieces are or would be goal-side of the ball, the usual reply blocks
            the shot, or no legal move brings one at least ``MIN_CLOSING_GAIN_MM``
            nearer the cover spot.
    """
    ball = world.ball.position
    pieces = _field_pieces(world, defending_team)
    stranded = [
        piece
        for piece in pieces
        if _goal_side_mm(world, piece.position, defending_team) <= 0.0
    ]
    depth = abs(ball.x - defended_goal_centre(defending_team).x) * PITCH_LENGTH_MM
    wanted = WANTED_BACK_FAR if depth > FAR_MM else WANTED_BACK_NEAR
    back = len(pieces) - len(stranded)
    if usual is not None and any(piece.body_id == usual.piece_id for piece in stranded):
        back += _goal_side_mm(world, usual.spot, defending_team) > 0.0
    if GETTING_BACK <= 0.0 or back >= wanted:
        return None
    if usual is not None and usual.route.kind == "shot" and not usual.closing:
        return None  # It blocks the shot, which is worth more than a second piece back.
    # Seeded from the board, as in ``sim_ai_danger``, so matches still repeat exactly.
    seed = f"get-back:{defending_team}:{ball.x!r}:{ball.y!r}"
    if Random(seed).random() >= GETTING_BACK:
        return None
    cover = cover_spot(world, defending_team)
    if cover is None:
        return None
    protected_ids = _protected_ids(world, attacking_team)
    bonus = SHOT_LINE_CAP_BONUS if ball_near_shooting_area(ball, defending_team) else 0.0
    route = BlockRoute("shot", ball, defended_goal_centre(defending_team))
    cover_x, cover_y = _to_mm(cover)
    best: tuple[float, BlockPlan] | None = None
    simulations = 0
    for piece in stranded:
        start_gap = distance_between_mm(piece.position, cover)
        cap = min(1.0, block_flick_cap(distance_between_mm(piece.position, ball)) + bonus)
        x, y = _to_mm(piece.position)
        for turn in GET_BACK_TURNS_DEG:
            c, s = cos(radians(turn)), sin(radians(turn))
            dx, dy = (cover_x - x) * c, (cover_y - y) * c
            end_x, end_y = x + dx * c - dy * s, y + dx * s + dy * c
            if not _on_pitch(end_x, end_y):
                continue
            target = _capped_step(piece, _from_mm(end_x, end_y), cap)
            strength = waypoint_flick_strength(
                piece.position, target, touches_remaining=1
            )
            if strength <= 0.0 or not _path_clear(world, piece, target, protected_ids):
                continue
            simulations += 1
            outcome = simulate_block_flick(
                world, piece.body_id, target, strength, protected_ids
            )
            end_gap = distance_between_mm(outcome.final_position, cover)
            if not outcome.legal or start_gap - end_gap < MIN_CLOSING_GAIN_MM:
                continue
            if best is None or end_gap < best[0]:
                best = end_gap, BlockPlan(
                    piece.body_id, target, strength, route, simulations, closing=True
                )
    return None if best is None else best[1]


def _on_pitch(x_mm: float, y_mm: float) -> bool:
    """Return whether a piece centred at a point stands wholly on the pitch."""
    return (
        PIECE_RADIUS_MM <= x_mm <= PITCH_LENGTH_MM - PIECE_RADIUS_MM
        and PIECE_RADIUS_MM <= y_mm <= PITCH_WIDTH_MM - PIECE_RADIUS_MM
    )


def _spots_round_the_ball(world: PhysicsWorld) -> list[Vector2]:
    """List the spots round the ball that a stuck team's piece could head for."""
    ball_x, ball_y = _to_mm(world.ball.position)
    spots = []
    for gap in APPROACH_GAPS_MM:
        reach = BLOCK_ROUTE_CLEARANCE_MM + gap
        for step in range(round(360.0 / APPROACH_TURN_DEG)):
            angle = radians(step * APPROACH_TURN_DEG)
            x, y = ball_x + reach * cos(angle), ball_y + reach * sin(angle)
            if _on_pitch(x, y):
                spots.append(_from_mm(x, y))
    return spots


def _open_spots(
    world: PhysicsWorld, piece_id: str, spots: list[Vector2]
) -> list[Vector2]:
    """Return the spots from which a piece would have a clear way to the ball.

    Args:
        world: The settled board; it is not modified.
        piece_id: The piece.
        spots: Where it might stand.

    Returns:
        list[Vector2]: The spots clear of every other piece, with a straight way to the
            ball that no other piece blocks.
    """
    trial = world.clone()
    piece = next(body for body in trial.pieces if body.body_id == piece_id)
    others = [body for body in trial.pieces if body.body_id != piece_id]
    found = []
    for spot in spots:
        piece.position = spot
        if not any(bodies_overlap(piece, other) for other in others) and (
            has_next_contact(trial, [piece_id])
        ):
            found.append(spot)
    return found


def plan_approach_move(
    world: PhysicsWorld, team: str, opponent_team: str
) -> BlockPlan | None:
    """Choose a stuck team's move toward the ball when it has no block to make.

    A piece without a clear way to the ball heads for the nearest open spot, one that has
    a clear way, so it goes round a crowd instead of driving into the back of it (a full
    match in which nobody did so stood still for nine minutes, Q133). It goes as far as
    its block-flick cap allows, under the same rules as a block-flick: it may touch
    neither the ball nor an opposing piece. The move that ends nearest an open spot
    wins. With no open spot to head for, a piece goes straight for the ball instead.

    Args:
        world: The settled board; it is not modified.
        team: The stuck team.
        opponent_team: The team about to take possession.

    Returns:
        BlockPlan | None: The move (``closing=True``), or ``None`` if no legal move
            brings a piece at least ``MIN_CLOSING_GAIN_MM`` nearer where it is heading.
    """
    ball = world.ball.position
    protected_ids = _protected_ids(world, opponent_team)
    ring = _spots_round_the_ball(world)
    pieces = _field_pieces(world, team)
    simulations = 0
    for straight in (False, True):
        best: tuple[float, BlockPlan] | None = None
        for piece in pieces:
            if straight:
                spots = [ball]
            elif has_next_contact(world, [piece.body_id]):
                continue
            else:
                spots = _open_spots(world, piece.body_id, ring)
            cap = block_flick_cap(distance_between_mm(piece.position, ball))
            spots.sort(key=lambda spot: distance_between_mm(piece.position, spot))
            tried = 0
            for spot in spots:
                target = _capped_step(piece, spot, cap)
                strength = waypoint_flick_strength(
                    piece.position, target, touches_remaining=1
                )
                if strength <= 0.0 or not _path_clear(
                    world, piece, target, protected_ids
                ):
                    continue
                if tried == APPROACH_SPOTS_PER_PIECE:
                    break
                tried += 1
                simulations += 1
                outcome = simulate_block_flick(
                    world, piece.body_id, target, strength, protected_ids
                )
                left = distance_between_mm(outcome.final_position, spot)
                gain = distance_between_mm(piece.position, spot) - left
                if not outcome.legal or gain < MIN_CLOSING_GAIN_MM:
                    continue
                if best is None or left < best[0]:
                    route = BlockRoute("pass", ball, piece.position, piece.body_id)
                    best = left, BlockPlan(
                        piece.body_id, target, strength, route, simulations, closing=True
                    )
        if best is not None:
            return best[1]
    return None


def _with_a_clear_way(world: PhysicsWorld) -> set[str]:
    """Return the field pieces, of either team, with a clear way to the ball."""
    return {
        body.body_id
        for body in world.pieces
        if body.movable and body.kind == "piece" and has_next_contact(world, [body.body_id])
    }


def plan_make_way(
    world: PhysicsWorld, team: str, opponent_team: str
) -> BlockPlan | None:
    """Move a stuck team's piece out of the way of a boxed-in ball.

    For a stuck team with no block to make and no open spot to head for. Left alone, a
    ball shut in by a team's own pieces and goalkeeper can never be played again, because
    nobody ever has a reason to move (found on 2026-12-27, seed 8 with a weak Away
    defence). The gentlest move that gives a piece of either team a clear way to the ball
    wins; if none does, the one that ends furthest from the ball, so that the crowd
    thins out turn by turn. The usual rules and strength cap apply.

    Args:
        world: The settled board; it is not modified.
        team: The stuck team.
        opponent_team: The team about to take possession.

    Returns:
        BlockPlan | None: The move, or ``None`` if no piece near the ball can legally
            get at least ``MIN_CLOSING_GAIN_MM`` further from it.
    """
    ball = world.ball.position
    ball_x, ball_y = _to_mm(ball)
    protected_ids = _protected_ids(world, opponent_team)
    before = _with_a_clear_way(world)
    best: tuple[tuple[int, float], BlockPlan] | None = None
    simulations = 0
    for piece in _field_pieces(world, team):
        start_gap = distance_between_mm(piece.position, ball)
        if start_gap > MAKE_WAY_WITHIN_MM:
            continue
        x, y = _to_mm(piece.position)
        for turn in MAKE_WAY_TURNS_DEG:
            c, s = cos(radians(turn)), sin(radians(turn))
            dx, dy = (x - ball_x) / start_gap, (y - ball_y) / start_gap
            end = (
                x + MAKE_WAY_WITHIN_MM * (dx * c - dy * s),
                y + MAKE_WAY_WITHIN_MM * (dx * s + dy * c),
            )
            if not _on_pitch(*end):
                continue
            target = _capped_step(piece, _from_mm(*end), block_flick_cap(start_gap))
            strength = waypoint_flick_strength(
                piece.position, target, touches_remaining=1
            )
            if strength <= 0.0 or not _path_clear(world, piece, target, protected_ids):
                continue
            simulations += 1
            trial = world.clone()
            plan = BlockPlan(
                piece.body_id,
                target,
                strength,
                BlockRoute("pass", ball, piece.position, piece.body_id),
                simulations,
                closing=True,
            )
            if not play_block_flick(trial, plan, opponent_team):
                continue
            end_gap = distance_between_mm(
                next(b.position for b in trial.pieces if b.body_id == piece.body_id), ball
            )
            if end_gap - start_gap < MIN_CLOSING_GAIN_MM:
                continue
            opens = bool(_with_a_clear_way(trial) - before)
            rank = (0, strength) if opens else (1, -end_gap)
            if best is None or rank < best[0]:
                best = rank, plan
    return None if best is None else best[1]
