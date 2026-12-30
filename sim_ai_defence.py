"""Headless block-flick planning for the defending player.

After an attack settles, the defending player may move one field piece with
a block-flick: a capped-strength flick that must not touch the ball or an
attacking piece. This module chooses that move. It is direction-aware and
works for either team, and the same planner gives a stuck attacker its last
move (rules, "Stuck attacker").

Order of decisions (rules, "Defender", and Q28, Q38, Q39):

1. Routes to protect, most useful first. When the ball is within the
   shooting depth plus ``SHOT_LINE_MARGIN_MM`` of the defended goal, the shot
   line from the ball to the goal-mouth centre comes first. Then the pass
   lanes from the ball to each uncontrolled attacking piece (every attacking
   field piece except the one that last touched the ball), nearest first.
   Away from goal the shot line is kept as the last route. With
   ``PASS_LANES_IN_REACH_ONLY`` (Q90), lanes to pieces more than
   ``PASS_LANE_REACH_MM`` from the ball are left out.
2. A route that a defending piece already blocks is skipped, and that piece
   is kept where it is; the next route is blocked with a different piece.
3. For a route, the defending piece closest to the ball that can reach a
   blocking spot within its strength cap (``block_flick_cap``) moves. Each
   candidate block-flick is simulated on a copy of the world; it is legal
   only if nothing touches the ball or an attacking piece, and it is used
   only if the piece ends across the route.
4. If no legal block exists, the defender closes in (Q42): the piece that
   can end closest to an open route, the shot line first, makes a legal
   capped block-flick toward it, so it can block on a later turn. The move
   must bring the piece at least ``MIN_CLOSING_GAIN_MM`` nearer the route.
5. Only if no closing move exists either does the defender not move.

Near goal (``SHOT_LINE_FIRST_NEAR_GOAL``, Q78 and Q81), the shot line is
put before the pass lanes in steps 3 and 4 together: block the shot line,
else close in on it, else block a pass lane, else close in on a pass lane.
Pieces already blocking a route are still kept in place, except that with
``FREE_LANE_BLOCKER_FOR_SHOT`` (Q90) a piece holding a pass lane may leave
it to block the shot line when no free piece can. Shot-line moves near goal
get ``SHOT_LINE_CAP_BONUS`` on top of the usual cap (Q82).

A stuck attacker's move (``plan_stuck_attacker_move``) uses steps 1 to 3
only, and with ``STUCK_BLOCKS_IN_REACH_ONLY`` (Q144) blocks only the ways to the
ball that an opponent is near enough to use.
"""

from dataclasses import dataclass, replace
from math import hypot
from typing import Literal

from sim_ai_brain import block_flick_cap, waypoint_flick_strength
from sim_ai_flick import distance_between_mm, flick_toward_target
from sim_physics import (
    BALL_RADIUS_MM,
    GOAL_WIDTH_MM,
    GOALKEEPER_LINE_OFFSET_MM,
    GOALKEEPER_RANGE_MM,
    MAX_FLICK_SPEED_MM_S,
    PIECE_FRICTION_MM_S2,
    PIECE_RADIUS_MM,
    PITCH_LENGTH_MM,
    PITCH_WIDTH_MM,
    SHOOTING_AREA_DEPTH_MM,
    Body,
    PhysicsWorld,
    Vector2,
    attack_direction,
    bodies_overlap,
)

SHOT_LINE_MARGIN_MM = 100.0
GOALKEEPER_PATH_STEP_MM = 1.0
GOALKEEPER_POST_HALF_MM = GOAL_WIDTH_MM / 2.0 - BALL_RADIUS_MM
GOALKEEPER_CLEARANCE_MM = 0.5
MIN_GOALKEEPER_MOVE_MM = 0.5
BLOCK_SPOT_SPACING_MM = 25.0
MAX_SPOTS_PER_PIECE = 4
BLOCK_ROUTE_CLEARANCE_MM = PIECE_RADIUS_MM + BALL_RADIUS_MM
SPOT_CLEARANCE_MM = 4.0
MAX_BLOCK_SIMULATIONS = 40
MIN_CLOSING_GAIN_MM = 10.0
CLOSING_SPOTS_PER_PIECE = 3
MAX_CLOSING_SIMULATIONS = 16
# Near goal, closing in on the shot line ranks above a full block on a pass
# lane (Q78 A, kept by Q81). Measured over 20 matches: stuck attacks 17% to
# 10%, goals unchanged. A named setting for a later defensive trait (T6).
SHOT_LINE_FIRST_NEAR_GOAL = True
# Extra block-flick cap, as a fraction of a full flick, for shot-line
# blocks and closing moves near goal only (Q82 A). Measured over 20
# matches with the near-goal order: goals 33 to 26, stuck 10% to 15%.
SHOT_LINE_CAP_BONUS = 0.10
# Near goal, when no free piece can block an open shot line, a piece held
# in place because it already blocks a pass lane may leave it to block the
# shot line (Q90 C, part A; was Q78 B). A named setting for a later
# defensive trait (T6).
FREE_LANE_BLOCKER_FOR_SHOT = True
# Only pass lanes to attacking pieces within ``PASS_LANE_REACH_MM`` of the
# ball count as routes (Q90 C, part B), so pieces near a longer lane are
# not held to guard it. This is a choice of which passes are worth guarding,
# not a physical limit: a full-strength flick carries the ball over 1,080 mm.
# Measured again with the contact-to-contact engine over 120 matches: goals
# 114 with the limit and 128 without it, saves 103 and 105.
PASS_LANES_IN_REACH_ONLY = True
PASS_LANE_REACH_MM = 700.0
# Q92 A (kept 2026-12-13): a shot-line spot, or a piece already on the
# shot line, counts only if the piece's centre is at least
# ``SHOT_BLOCK_MIN_DEPTH_MM`` (the goal-area line) from the defended goal
# line. A piece parked beside its own goalkeeper covers little of the goal
# the keeper does not, so it no longer holds the shot line, and another
# piece moves up. Measured over 120 matches: goals 87 to 80 (within
# chance), saves 72 to 122, stuck attacks 117 to 156.
SHOT_BLOCK_OUTSIDE_GOAL_AREA = True
SHOT_BLOCK_MIN_DEPTH_MM = 60.0
# Q92 refinement (measured, not kept; off): with the ball itself inside
# that depth the whole shot line is too, so A leaves it to the keeper; this
# lifts A's limit for such a ball. Over 120 matches it took saves back to
# today's level (75) with goals unchanged; kept as a named setting for a
# later defensive trait (T6).
SHOT_BLOCK_IN_GOAL_AREA_WHEN_BALL_IS = False
# Q92 B (measured, not kept; off): full shot-line blocks try the spots
# nearest the ball first (they cover more of the goal mouth), not the
# cheapest flick first. Over 60 matches goals rose (48 to 54) and illegal
# block-flicks doubled: spots by the ball are harder to reach in one capped
# flick, and a flick ending beside the ball touches it more often.
SHOT_SPOTS_NEAR_BALL_FIRST = False
# Q139 (kept 2026-12-29): near goal, a piece closing in on the shot line could come
# from the far end and still end too far off to matter, while a nearer one could
# block a pass. If the closing piece would end more than this many millimetres from
# the ball, a nearer free piece that can block a pass lane moves instead. ``None``
# switches it off. Over 32 full matches it did no harm (goals 8.4 to 8.3, saves 6.5
# to 6.9, stuck attacks 10.1 to 10.7). At 0.0, where a nearer block always goes
# first, there were more stuck attacks, missed flicks and close-in goals: a piece
# from further off that ends right by the ball is worth having.
NEARER_BLOCK_BEYOND_MM: float | None = 300.0
# Q144: a stuck team blocks an opponent's way to the ball only if a full flick could
# take that opponent there. When the ball ran loose far from everyone, both teams used to
# shuffle pieces across routes nobody could use, for up to half a minute, before one
# went to fetch it. With no such route to block, a piece goes for the ball instead
# (``sim_ai_recovery.plan_approach_move``).
STUCK_BLOCKS_IN_REACH_ONLY = True
FLICK_REACH_MM = MAX_FLICK_SPEED_MM_S**2 / (2.0 * PIECE_FRICTION_MM_S2)

RouteKind = Literal["shot", "pass"]


@dataclass
class _Budget:
    """A simulation budget shared by several searches of one decision.

    Attributes:
        limit: Most simulations allowed.
        used: Simulations made so far.
        exhausted: Whether a block search ran out of budget; later block
            searches of the same decision then find nothing, as a single
            search would.
    """

    limit: int
    used: int = 0
    exhausted: bool = False


@dataclass(frozen=True)
class BlockRoute:
    """A straight route that the defender wants to put a piece across.

    Attributes:
        kind: ``"shot"`` for the line from the ball to the goal-mouth centre,
            ``"pass"`` for the lane from the ball to an attacking piece.
        start: Normalized start of the route (the ball).
        end: Normalized end of the route (the goal-mouth centre or the
            attacking piece).
        target_piece_id: The attacking piece at the end of a pass lane.
    """

    kind: RouteKind
    start: Vector2
    end: Vector2
    target_piece_id: str | None = None


@dataclass(frozen=True)
class BlockPlan:
    """A chosen block-flick.

    Attributes:
        piece_id: The defending piece to flick.
        spot: Normalized point the piece is flicked toward and should stop at.
        strength: Flick strength, within the piece's cap.
        route: The route the block protects (for a closing move, the route
            it closes in on).
        simulations: How many candidate block-flicks were simulated.
        closing: Whether this is a closing move (Q42): the piece cannot
            reach across any route this turn, so it moves closer to one.
    """

    piece_id: str
    spot: Vector2
    strength: float
    route: BlockRoute
    simulations: int = 0
    closing: bool = False


@dataclass(frozen=True)
class BlockOutcome:
    """What a simulated or real block-flick did.

    Attributes:
        legal: Whether nothing touched the ball or an attacking piece.
        final_position: Where the flicked piece stopped.
        settled: Whether everything stopped within the step limit.
    """

    legal: bool
    final_position: Vector2
    settled: bool


def _to_mm(position: Vector2) -> tuple[float, float]:
    """Convert a normalized position to millimetres."""
    return position.x * PITCH_LENGTH_MM, position.y * PITCH_WIDTH_MM


def _from_mm(x_mm: float, y_mm: float) -> Vector2:
    """Convert millimetres to a normalized position."""
    return Vector2(x_mm / PITCH_LENGTH_MM, y_mm / PITCH_WIDTH_MM)


def distance_to_route_mm(position: Vector2, route: BlockRoute) -> float:
    """Return the distance from a point to a route segment, in millimetres.

    Args:
        position: Normalized point.
        route: The route.

    Returns:
        float: Shortest distance to the segment from start to end.
    """
    px, py = _to_mm(position)
    ax, ay = _to_mm(route.start)
    bx, by = _to_mm(route.end)
    dx, dy = bx - ax, by - ay
    length_sq = dx * dx + dy * dy
    if length_sq == 0.0:
        return hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / length_sq))
    return hypot(px - (ax + t * dx), py - (ay + t * dy))


def piece_blocks_route(position: Vector2, route: BlockRoute) -> bool:
    """Return whether a piece standing at a point sits across a route.

    A piece blocks the route when its base would meet the ball travelling
    along it: its centre is within the piece and ball radii of the segment.
    The ends of the segment are excluded, so the ball itself and the target
    piece do not count.

    Args:
        position: Normalized centre of the piece.
        route: The route.

    Returns:
        bool: ``True`` if the piece blocks the route.
    """
    if distance_to_route_mm(position, route) >= BLOCK_ROUTE_CLEARANCE_MM:
        return False
    if route.kind == "shot" and not _deep_enough_for_shot_block(position, route):
        return False
    return (
        distance_between_mm(position, route.start) > BLOCK_ROUTE_CLEARANCE_MM
        and distance_between_mm(position, route.end) > 2.0 * PIECE_RADIUS_MM
    )


def _deep_enough_for_shot_block(position: Vector2, route: BlockRoute) -> bool:
    """Return whether a point is far enough from the goal to block a shot (Q92 A).

    With ``SHOT_BLOCK_OUTSIDE_GOAL_AREA`` off, every point qualifies, and
    with ``SHOT_BLOCK_IN_GOAL_AREA_WHEN_BALL_IS`` on, every point does
    when the ball (the route's start) is itself within the depth.

    Args:
        position: Normalized point (a piece centre or a spot).
        route: The shot route; its end is the defended goal centre.

    Returns:
        bool: ``True`` if the point is at least ``SHOT_BLOCK_MIN_DEPTH_MM``
            from the defended goal line, or the setting is off.
    """
    if not SHOT_BLOCK_OUTSIDE_GOAL_AREA:
        return True
    ball_depth_mm = abs(route.start.x - route.end.x) * PITCH_LENGTH_MM
    if (
        SHOT_BLOCK_IN_GOAL_AREA_WHEN_BALL_IS
        and ball_depth_mm < SHOT_BLOCK_MIN_DEPTH_MM
    ):
        return True
    depth_mm = abs(position.x - route.end.x) * PITCH_LENGTH_MM
    return depth_mm >= SHOT_BLOCK_MIN_DEPTH_MM


def _field_pieces(world: PhysicsWorld, team: str) -> list[Body]:
    """Return the flickable field pieces of a team."""
    return [
        body
        for body in world.pieces
        if body.team == team and body.movable and body.kind == "piece"
    ]


def defended_goal_centre(defending_team: str) -> Vector2:
    """Return the centre of the goal mouth that a team defends.

    Args:
        defending_team: The defending team.

    Returns:
        Vector2: ``(0, 0.5)`` for the home team, ``(1, 0.5)`` for the away
            team.
    """
    return Vector2(0.0 if attack_direction(defending_team) == 1 else 1.0, 0.5)


def ball_near_shooting_area(ball_position: Vector2, defending_team: str) -> bool:
    """Return whether the ball is in or near the defended shooting area.

    Args:
        ball_position: Normalized ball position.
        defending_team: The defending team.

    Returns:
        bool: ``True`` when the ball is within the shooting depth plus
            ``SHOT_LINE_MARGIN_MM`` of the defended goal line.
    """
    goal_x = defended_goal_centre(defending_team).x
    distance_mm = abs(ball_position.x - goal_x) * PITCH_LENGTH_MM
    return distance_mm < SHOOTING_AREA_DEPTH_MM + SHOT_LINE_MARGIN_MM


def defender_routes(
    world: PhysicsWorld,
    defending_team: str,
    attacking_team: str,
    last_touch_id: str | None,
) -> list[BlockRoute]:
    """List the routes the defender wants blocked, most useful first.

    Args:
        world: The settled world.
        defending_team: The team making the block-flick.
        attacking_team: The team in possession.
        last_touch_id: The attacking piece that last touched the ball; it is
            not an uncontrolled piece, so no lane to it is blocked.

    With ``PASS_LANES_IN_REACH_ONLY`` (Q90), lanes to pieces farther than
    ``PASS_LANE_REACH_MM`` from the ball are left out.

    Returns:
        list[BlockRoute]: The shot line and pass lanes in priority order.
    """
    ball = world.ball.position
    shot = BlockRoute("shot", ball, defended_goal_centre(defending_team))
    lanes = [
        BlockRoute("pass", ball, piece.position, piece.body_id)
        for piece in sorted(
            _field_pieces(world, attacking_team),
            key=lambda piece: distance_between_mm(piece.position, ball),
        )
        if piece.body_id != last_touch_id
        and (
            not PASS_LANES_IN_REACH_ONLY
            or distance_between_mm(piece.position, ball) <= PASS_LANE_REACH_MM
        )
    ]
    if ball_near_shooting_area(ball, defending_team):
        return [shot, *lanes]
    return [*lanes, shot]


def approach_routes(world: PhysicsWorld, opponent_team: str) -> list[BlockRoute]:
    """List the routes from the ball to each opposing piece, nearest first.

    Used for a stuck attacker's move: the opponent is about to take
    possession, and these are the lanes its pieces would use to reach the
    ball.

    Args:
        world: The settled world.
        opponent_team: The team about to take possession.

    Returns:
        list[BlockRoute]: One pass-kind route per opposing field piece.
    """
    ball = world.ball.position
    return [
        BlockRoute("pass", ball, piece.position, piece.body_id)
        for piece in sorted(
            _field_pieces(world, opponent_team),
            key=lambda piece: distance_between_mm(piece.position, ball),
        )
    ]


def _route_spots(route: BlockRoute) -> list[Vector2]:
    """Return candidate blocking spots along a route.

    Spots are every ``BLOCK_SPOT_SPACING_MM`` along the route, from just
    clear of the ball to just clear of the far end. Spots off the pitch are
    left out. The caller orders them for each moving piece.

    Args:
        route: The route.

    Returns:
        list[Vector2]: Normalized spots, from the ball outward.
    """
    ax, ay = _to_mm(route.start)
    bx, by = _to_mm(route.end)
    length = hypot(bx - ax, by - ay)
    if length == 0.0:
        return []
    ux, uy = (bx - ax) / length, (by - ay) / length
    start_gap = BLOCK_ROUTE_CLEARANCE_MM + SPOT_CLEARANCE_MM
    end_gap = (
        2.0 * PIECE_RADIUS_MM + SPOT_CLEARANCE_MM
        if route.kind == "pass"
        else PIECE_RADIUS_MM
    )
    distances: list[float] = []
    distance = start_gap
    while distance <= length - end_gap:
        distances.append(distance)
        distance += BLOCK_SPOT_SPACING_MM
    spots: list[Vector2] = []
    for distance in distances:
        x_mm, y_mm = ax + ux * distance, ay + uy * distance
        if not (
            PIECE_RADIUS_MM <= x_mm <= PITCH_LENGTH_MM - PIECE_RADIUS_MM
            and PIECE_RADIUS_MM <= y_mm <= PITCH_WIDTH_MM - PIECE_RADIUS_MM
        ):
            continue
        spot = _from_mm(x_mm, y_mm)
        if route.kind == "shot" and not _deep_enough_for_shot_block(spot, route):
            continue
        spots.append(spot)
    return spots


def _path_clear(
    world: PhysicsWorld,
    piece: Body,
    spot: Vector2,
    protected_ids: set[str],
) -> bool:
    """Return whether a piece's straight path to a spot avoids protected bodies.

    A quick geometric filter before simulation: the moving piece's base must
    not sweep over the ball or any protected (attacking) piece.

    Args:
        world: The world.
        piece: The moving piece.
        spot: Normalized stopping spot.
        protected_ids: Identifiers of bodies the piece must not touch.

    Returns:
        bool: ``True`` if nothing protected lies on the path.
    """
    path = BlockRoute("pass", piece.position, spot)
    for body in (*world.pieces, world.ball):
        if body.body_id not in protected_ids:
            continue
        clearance = piece.radius_mm + body.radius_mm + SPOT_CLEARANCE_MM / 2.0
        if distance_to_route_mm(body.position, path) < clearance:
            return False
    return True


def simulate_block_flick(
    world: PhysicsWorld,
    piece_id: str,
    spot: Vector2,
    strength: float,
    protected_ids: set[str],
) -> BlockOutcome:
    """Simulate a block-flick on a copy of the world.

    Args:
        world: The current world; it is not modified.
        piece_id: The piece to flick.
        spot: Normalized point the piece is flicked toward.
        strength: Flick strength from 0.0 to 1.0.
        protected_ids: Bodies that must not be touched (the ball and the
            attacking pieces).

    Returns:
        BlockOutcome: Whether the block-flick was legal and where the piece
            stopped.
    """
    trial = world.clone()
    piece = next(body for body in trial.pieces if body.body_id == piece_id)
    legal = True
    settled = False
    if flick_toward_target(trial, piece_id, spot, strength):
        legal, settled = _resolve_block(trial, protected_ids)
    else:
        settled = True
    return BlockOutcome(legal, piece.position, settled)


def _resolve_block(
    world: PhysicsWorld,
    protected_ids: set[str],
) -> tuple[bool, bool]:
    """Run a world until everything stops and check a block's legality.

    Args:
        world: The world after the block-flick impulse was applied; it is
            run in place.
        protected_ids: Bodies that must not be touched.

    Returns:
        tuple[bool, bool]: Whether the block was legal, and whether
            everything stopped within the time limit.
    """
    settled = world.run_until_settled(stop_at_goal=False)
    legal = not any(
        contact.first_id in protected_ids or contact.second_id in protected_ids
        for contact in world.contact_log
    )
    return legal, settled


def _protected_ids(world: PhysicsWorld, protected_team: str) -> set[str]:
    """Return the ball and the pieces of a team, which a move must not touch.

    Args:
        world: The world.
        protected_team: The team whose pieces are protected.

    Returns:
        set[str]: Body identifiers.
    """
    return {world.ball.body_id} | {
        body.body_id for body in world.pieces if body.team == protected_team
    }


def _open_routes(
    movers: list[Body],
    routes: list[BlockRoute],
) -> tuple[list[BlockRoute], set[str]]:
    """Split routes into open ones and the pieces already blocking the rest.

    Args:
        movers: The moving team's field pieces.
        routes: Routes to block, most useful first.

    Returns:
        tuple[list[BlockRoute], set[str]]: The routes no piece blocks yet, in
            order, and the pieces that already block a route (kept in place,
            Q28).
    """
    keepers: set[str] = set()
    open_routes: list[BlockRoute] = []
    for route in routes:
        blockers = [
            piece.body_id
            for piece in movers
            if piece_blocks_route(piece.position, route)
        ]
        if blockers:
            keepers.update(blockers)
        else:
            open_routes.append(route)
    return open_routes, keepers


def _capped_step(piece: Body, spot: Vector2, cap: float) -> Vector2:
    """Return the furthest point toward a spot a piece can reach within a cap.

    Args:
        piece: The moving piece.
        spot: Normalized point it heads for.
        cap: Largest flick strength allowed.

    Returns:
        Vector2: The spot itself if it is within reach, otherwise the point
            on the straight line to it where the needed strength equals the
            cap (found by bisection).
    """
    if waypoint_flick_strength(piece.position, spot, touches_remaining=1) <= cap:
        return spot
    low, high = 0.0, 1.0
    for _ in range(20):
        middle = (low + high) / 2.0
        point = Vector2(
            piece.position.x + (spot.x - piece.position.x) * middle,
            piece.position.y + (spot.y - piece.position.y) * middle,
        )
        if waypoint_flick_strength(piece.position, point, touches_remaining=1) <= cap:
            low = middle
        else:
            high = middle
    return Vector2(
        piece.position.x + (spot.x - piece.position.x) * low,
        piece.position.y + (spot.y - piece.position.y) * low,
    )


def plan_closing_move(
    world: PhysicsWorld,
    moving_team: str,
    routes: list[BlockRoute],
    protected_team: str,
    *,
    max_simulations: int = MAX_CLOSING_SIMULATIONS,
) -> BlockPlan | None:
    """Choose a block-flick that closes in on a route no piece can reach yet.

    Used when no legal block exists (Q42). The open routes are tried with the
    shot line first, then the pass lanes in their given order. For each
    route, every piece not already blocking a route aims at the
    ``CLOSING_SPOTS_PER_PIECE`` blocking spots nearest to it, going as far
    toward each as its cap allows. Each candidate is simulated; it must be
    legal (no contact with the ball or a protected piece) and must end at
    least ``MIN_CLOSING_GAIN_MM`` nearer the route than the piece started.
    The candidate ending nearest the route wins (ties: the piece closer to
    the ball). The first route with any such candidate is used.

    Args:
        world: The settled world; it is not modified.
        moving_team: The team making the move.
        routes: Routes to block, most useful first.
        protected_team: The team whose pieces, with the ball, must not be
            touched.
        max_simulations: Most candidate moves to simulate.

    Returns:
        BlockPlan | None: The closing move (``closing=True``), or ``None``
            if no legal move brings a piece closer to any open route.
    """
    movers = _field_pieces(world, moving_team)
    protected_ids = _protected_ids(world, protected_team)
    open_routes, keepers = _open_routes(movers, routes)
    candidates = [piece for piece in movers if piece.body_id not in keepers]
    return _closing_over(
        world, open_routes, candidates, protected_ids, _Budget(max_simulations)
    )


def _closing_over(
    world: PhysicsWorld,
    open_routes: list[BlockRoute],
    candidates: list[Body],
    protected_ids: set[str],
    budget: _Budget,
    cap_bonus: float = 0.0,
) -> BlockPlan | None:
    """Search closing moves over open routes, the shot line first.

    Args:
        world: The settled world; it is not modified.
        open_routes: Routes no piece blocks yet.
        candidates: Pieces that may move (not already blocking a route).
        protected_ids: Bodies that must not be touched.
        budget: Simulation budget, shared with other closing searches of
            the same decision; updated in place.
        cap_bonus: Added to each piece's block-flick cap (at most 1.0).

    Returns:
        BlockPlan | None: The closing move for the first route that has
            one, or ``None``.
    """
    ball = world.ball.position
    for route in sorted(open_routes, key=lambda route: route.kind != "shot"):
        spots = _route_spots(route)
        best: tuple[float, float, BlockPlan] | None = None
        for piece in candidates:
            start_gap = distance_to_route_mm(piece.position, route)
            ball_gap = distance_between_mm(piece.position, ball)
            cap = min(1.0, block_flick_cap(ball_gap) + cap_bonus)
            nearest = sorted(
                spots,
                key=lambda spot: distance_between_mm(piece.position, spot),
            )[:CLOSING_SPOTS_PER_PIECE]
            for spot in nearest:
                target = _capped_step(piece, spot, cap)
                strength = waypoint_flick_strength(
                    piece.position, target, touches_remaining=1
                )
                if strength <= 0.0 or not _path_clear(
                    world, piece, target, protected_ids
                ):
                    continue
                if budget.used >= budget.limit:
                    break
                budget.used += 1
                outcome = simulate_block_flick(
                    world, piece.body_id, target, strength, protected_ids
                )
                if not outcome.legal:
                    continue
                end_gap = distance_to_route_mm(outcome.final_position, route)
                if start_gap - end_gap < MIN_CLOSING_GAIN_MM:
                    continue
                key = (end_gap, ball_gap)
                if best is None or key < best[:2]:
                    best = (
                        end_gap,
                        ball_gap,
                        BlockPlan(
                            piece.body_id,
                            target,
                            strength,
                            route,
                            budget.used,
                            closing=True,
                        ),
                    )
        if best is not None:
            return best[2]
    return None


def plan_block_flick(
    world: PhysicsWorld,
    moving_team: str,
    routes: list[BlockRoute],
    protected_team: str,
    *,
    max_simulations: int = MAX_BLOCK_SIMULATIONS,
) -> BlockPlan | None:
    """Choose a legal block-flick across the most useful open route.

    Args:
        world: The settled world; it is not modified.
        moving_team: The team making the block-flick.
        routes: Routes to block, most useful first.
        protected_team: The team whose pieces, with the ball, must not be
            touched.
        max_simulations: Most candidate block-flicks to simulate.

    Returns:
        BlockPlan | None: The block-flick, or ``None`` if no legal block
            exists (the player then does not move).
    """
    ball = world.ball.position
    movers = _field_pieces(world, moving_team)
    protected_ids = _protected_ids(world, protected_team)
    open_routes, keepers = _open_routes(movers, routes)

    candidates = sorted(
        (piece for piece in movers if piece.body_id not in keepers),
        key=lambda piece: distance_between_mm(piece.position, ball),
    )
    return _blocks_over(
        world, open_routes, candidates, protected_ids, _Budget(max_simulations)
    )


def _blocks_over(
    world: PhysicsWorld,
    open_routes: list[BlockRoute],
    candidates: list[Body],
    protected_ids: set[str],
    budget: _Budget,
    cap_bonus: float = 0.0,
) -> BlockPlan | None:
    """Search full blocks over routes in order.

    Args:
        world: The settled world; it is not modified.
        open_routes: Routes no piece blocks yet, most useful first.
        candidates: Pieces that may move, closest to the ball first.
        protected_ids: Bodies that must not be touched.
        budget: Simulation budget, shared with other block searches of the
            same decision; updated in place. Once it runs out, this and
            later searches find nothing.
        cap_bonus: Added to each piece's block-flick cap (at most 1.0).

    Returns:
        BlockPlan | None: The first legal block that ends across its route,
            or ``None``.
    """
    ball = world.ball.position
    if budget.exhausted:
        return None
    for route in open_routes:
        spots = _route_spots(route)
        for piece in candidates:
            cap = min(
                1.0,
                block_flick_cap(distance_between_mm(piece.position, ball))
                + cap_bonus,
            )
            reachable = [
                (strength, spot)
                for spot in spots
                if 0.0
                < (
                    strength := waypoint_flick_strength(
                        piece.position, spot, touches_remaining=1
                    )
                )
                <= cap
                and _path_clear(world, piece, spot, protected_ids)
            ]
            if route.kind == "shot" and SHOT_SPOTS_NEAR_BALL_FIRST:
                reachable.sort(
                    key=lambda item: (
                        distance_between_mm(item[1], ball),
                        item[0],
                    )
                )
            else:
                reachable.sort(key=lambda item: item[0])
            for strength, spot in reachable[:MAX_SPOTS_PER_PIECE]:
                if budget.used >= budget.limit:
                    budget.exhausted = True
                    return None
                budget.used += 1
                outcome = simulate_block_flick(
                    world, piece.body_id, spot, strength, protected_ids
                )
                if outcome.legal and piece_blocks_route(
                    outcome.final_position, route
                ):
                    return BlockPlan(
                        piece.body_id, spot, strength, route, budget.used
                    )
    return None


def plan_defender_block(
    world: PhysicsWorld,
    defending_team: str,
    attacking_team: str,
    last_touch_id: str | None,
) -> BlockPlan | None:
    """Choose the defending player's block-flick after an attack settles.

    Args:
        world: The settled world; it is not modified.
        defending_team: The team making the block-flick.
        attacking_team: The team in possession.
        last_touch_id: The attacking piece that last touched the ball.

    Near goal, with ``SHOT_LINE_FIRST_NEAR_GOAL``, a closing move on the
    shot line comes before a full block on a pass lane (Q81).

    Returns:
        BlockPlan | None: The block-flick; a closing move (``closing=True``)
            when no piece can reach across a route (Q42); or ``None`` if no
            legal move does either.
    """
    routes = defender_routes(world, defending_team, attacking_team, last_touch_id)
    if SHOT_LINE_FIRST_NEAR_GOAL and ball_near_shooting_area(
        world.ball.position, defending_team
    ):
        return _shot_line_first(world, defending_team, routes, attacking_team)
    plan = plan_block_flick(world, defending_team, routes, attacking_team)
    if plan is not None:
        return plan
    return plan_closing_move(world, defending_team, routes, attacking_team)


def _shot_line_first(
    world: PhysicsWorld,
    defending_team: str,
    routes: list[BlockRoute],
    attacking_team: str,
) -> BlockPlan | None:
    """Choose a near-goal response with the shot line before the pass lanes.

    Order: block the shot line, close in on it, block a pass lane, close in
    on a pass lane. Pieces already blocking any route stay in place (Q28),
    except that with ``FREE_LANE_BLOCKER_FOR_SHOT`` (Q90), when no free
    piece can block the shot line, a piece holding a pass lane may leave it
    to block the shot line (a full block only, before any closing move).
    The block searches share one budget of ``MAX_BLOCK_SIMULATIONS`` and the
    closing searches one of ``MAX_CLOSING_SIMULATIONS``. Shot-line moves get
    ``SHOT_LINE_CAP_BONUS`` on top of the usual cap (Q82); pass-lane moves
    keep the usual cap. With ``NEARER_BLOCK_BEYOND_MM`` (Q139), a closing move
    on the shot line may give way to a nearer piece's block on a pass lane.

    Args:
        world: The settled world; it is not modified.
        defending_team: The team making the block-flick.
        routes: Routes to protect, shot line first.
        attacking_team: The team in possession.

    Returns:
        BlockPlan | None: The chosen move, or ``None`` if none is legal.
    """
    ball = world.ball.position
    movers = _field_pieces(world, defending_team)
    protected_ids = _protected_ids(world, attacking_team)
    open_routes, keepers = _open_routes(movers, routes)
    free = [piece for piece in movers if piece.body_id not in keepers]
    nearest_first = sorted(
        free, key=lambda piece: distance_between_mm(piece.position, ball)
    )
    shot = [route for route in open_routes if route.kind == "shot"]
    lanes = [route for route in open_routes if route.kind != "shot"]
    blocks = _Budget(MAX_BLOCK_SIMULATIONS)
    closing = _Budget(MAX_CLOSING_SIMULATIONS)
    held = sorted(
        (piece for piece in movers if piece.body_id in keepers),
        key=lambda piece: distance_between_mm(piece.position, ball),
    )
    order = (
        ("block", shot),
        ("block_held", shot),
        ("close", shot),
        ("block", lanes),
        ("close", lanes),
    )
    for kind, chosen in order:
        if not chosen:
            continue
        bonus = SHOT_LINE_CAP_BONUS if chosen is shot else 0.0
        if kind == "block_held":
            if not FREE_LANE_BLOCKER_FOR_SHOT or not held:
                continue
            plan = _blocks_over(world, chosen, held, protected_ids, blocks, bonus)
        elif kind == "block":
            plan = _blocks_over(
                world, chosen, nearest_first, protected_ids, blocks, bonus
            )
        else:
            plan = _closing_over(
                world, chosen, free, protected_ids, closing, bonus
            )
            if plan is not None and chosen is shot:
                nearer = _nearer_than(world, plan, nearest_first)
                plan = (
                    _blocks_over(world, lanes, nearer, protected_ids, blocks) or plan
                )
        if plan is not None:
            return plan
    return None


def _nearer_than(
    world: PhysicsWorld, plan: BlockPlan, free: list[Body]
) -> list[Body]:
    """List the pieces that may block a pass instead of a closing move (Q139).

    Args:
        world: The settled world; it is not modified.
        plan: The closing move on the shot line.
        free: Pieces not already blocking a route, nearest the ball first.

    Returns:
        list[Body]: The free pieces nearer the ball than the closing one, nearest
            first; empty if ``NEARER_BLOCK_BEYOND_MM`` is off, or the closing
            piece would end within that distance of the ball.
    """
    ball = world.ball.position
    if (
        NEARER_BLOCK_BEYOND_MM is None
        or distance_between_mm(plan.spot, ball) <= NEARER_BLOCK_BEYOND_MM
    ):
        return []
    ids = [piece.body_id for piece in free]
    return free[: ids.index(plan.piece_id)]


def plan_stuck_attacker_move(
    world: PhysicsWorld,
    attacking_team: str,
    opponent_team: str,
) -> BlockPlan | None:
    """Choose a stuck attacker's block-flick style move.

    The attacker cannot legally touch the ball, so it moves one piece across
    the route of the opponent's nearest piece to the ball, under the same
    cap and legality rules as a block-flick. Possession then changes. Opponents
    too far from the ball to play it are ignored (``STUCK_BLOCKS_IN_REACH_ONLY``).

    Args:
        world: The settled world; it is not modified.
        attacking_team: The stuck team.
        opponent_team: The team about to take possession.

    Returns:
        BlockPlan | None: The move, or ``None`` if there is no route worth blocking
            or no legal block.
    """
    routes = approach_routes(world, opponent_team)
    if STUCK_BLOCKS_IN_REACH_ONLY:
        reach = FLICK_REACH_MM + PIECE_RADIUS_MM + BALL_RADIUS_MM
        routes = [
            route
            for route in routes
            if distance_between_mm(route.start, route.end) <= reach
        ]
    return plan_block_flick(world, attacking_team, routes, opponent_team)


def play_block_flick(
    world: PhysicsWorld,
    plan: BlockPlan,
    protected_team: str,
) -> bool:
    """Apply a block-flick to a world and step it until everything stops.

    Used for looking ahead on a copy of the board (Q44). The world is
    changed in place.

    Args:
        world: The world to play in, usually a clone.
        plan: The block-flick.
        protected_team: The team whose pieces, with the ball, must not be
            touched.

    Returns:
        bool: Whether the block-flick was legal. An illegal one would be
            undone in a real match, so callers usually ignore its result.
    """
    if not apply_block_flick(world, plan):
        return True
    legal, _ = _resolve_block(world, _protected_ids(world, protected_team))
    return legal


def apply_block_flick(world: PhysicsWorld, plan: BlockPlan) -> bool:
    """Apply a planned block-flick to the real world (impulse only).

    The caller steps the world until it settles and then judges legality
    from the contact log, as for any flick.

    Args:
        world: The world to flick in.
        plan: The block-flick.

    Returns:
        bool: Whether the physics engine applied the flick.
    """
    return flick_toward_target(world, plan.piece_id, plan.spot, plan.strength)


@dataclass(frozen=True)
class GoalkeeperMove:
    """A goalkeeper's slide along its rod (Q57, Q58).

    Attributes:
        piece_id: The goalkeeper.
        start: Where it starts (normalized).
        end: Where it stops (normalized): its target, or short of it if
            something is in the way.
        distance_mm: Length of the slide.
    """

    piece_id: str
    start: Vector2
    end: Vector2
    distance_mm: float

    def position_after(self, travelled_mm: float) -> Vector2:
        """Return the keeper's position after sliding some distance.

        Args:
            travelled_mm: Distance slid so far.

        Returns:
            Vector2: A point on the slide, ``end`` once it is complete.
        """
        if travelled_mm >= self.distance_mm or self.distance_mm <= 0.0:
            return self.end
        fraction = travelled_mm / self.distance_mm
        return Vector2(
            self.start.x + (self.end.x - self.start.x) * fraction,
            self.start.y + (self.end.y - self.start.y) * fraction,
        )


def goalkeeper_of(world: PhysicsWorld, team: str) -> Body | None:
    """Return a team's goalkeeper, or ``None`` if it has none.

    Args:
        world: The world.
        team: ``HOME`` or ``AWAY``.

    Returns:
        Body | None: The goalkeeper body.
    """
    return next(
        (
            body
            for body in world.pieces
            if body.kind == "goalkeeper" and body.team == team
        ),
        None,
    )


def goalkeeper_target_y(ball_position: Vector2, defending_team: str) -> float:
    """Return where across the pitch the goalkeeper should stand (Q57 A, Q58).

    When the ball is within the shooting depth plus the margin of the
    defended goal line (380 mm, as for the shot-line block), the keeper
    goes onto the line that splits the angle between the ball-to-near-post
    and ball-to-far-post lines (Q60 A), at its own depth (22 mm from the
    goal line). The posts are taken ``GOALKEEPER_POST_HALF_MM`` (49 mm)
    from the goal centre, the span the ball's centre can pass through.
    Close in and wide this covers the near post; straight on it is the
    middle. A ball no deeper than the keeper is matched across. Otherwise
    the keeper returns to the middle. Its centre stays within
    ``GOALKEEPER_RANGE_MM`` (49.5 mm) of the goal centre, so its outer
    edge stops at the post, as on a rod (Q66 A).

    Args:
        ball_position: The ball's normalized position.
        defending_team: The team whose goalkeeper it is.

    Returns:
        float: The normalized Y to slide to.
    """
    if not ball_near_shooting_area(ball_position, defending_team):
        return 0.5
    ball_x_mm, ball_y_mm = _to_mm(ball_position)
    depth_mm = (
        ball_x_mm
        if attack_direction(defending_team) > 0
        else PITCH_LENGTH_MM - ball_x_mm
    )
    centre_y_mm = PITCH_WIDTH_MM / 2.0
    if depth_mm <= GOALKEEPER_LINE_OFFSET_MM:
        target_mm = ball_y_mm
    else:
        offset_mm = ball_y_mm - centre_y_mm
        direction_x = 0.0
        direction_y = 0.0
        for post_mm in (GOALKEEPER_POST_HALF_MM, -GOALKEEPER_POST_HALF_MM):
            to_post_y = post_mm - offset_mm
            length = hypot(depth_mm, to_post_y)
            direction_x -= depth_mm / length
            direction_y += to_post_y / length
        travel = (depth_mm - GOALKEEPER_LINE_OFFSET_MM) / -direction_x
        target_mm = centre_y_mm + offset_mm + direction_y * travel
    target_mm = max(
        centre_y_mm - GOALKEEPER_RANGE_MM,
        min(centre_y_mm + GOALKEEPER_RANGE_MM, target_mm),
    )
    return target_mm / PITCH_WIDTH_MM


def _goalkeeper_clear(world: PhysicsWorld, keeper: Body, y: float) -> bool:
    """Return whether the keeper at a Y would keep clear of every body.

    Args:
        world: The world.
        keeper: The goalkeeper.
        y: The normalized Y to test.

    Returns:
        bool: ``True`` if, grown by ``GOALKEEPER_CLEARANCE_MM`` on every
        side, it touches neither the ball nor any other piece.
    """
    assert keeper.half_length_mm is not None and keeper.half_width_mm is not None
    trial = replace(
        keeper,
        position=Vector2(keeper.position.x, y),
        half_length_mm=keeper.half_length_mm + GOALKEEPER_CLEARANCE_MM,
        half_width_mm=keeper.half_width_mm + GOALKEEPER_CLEARANCE_MM,
    )
    return not any(
        bodies_overlap(trial, body)
        for body in (*world.pieces, world.ball)
        if body.body_id != keeper.body_id
    )


def plan_goalkeeper_move(
    world: PhysicsWorld,
    defending_team: str,
) -> GoalkeeperMove | None:
    """Plan the defending goalkeeper's slide for the response window.

    The keeper slides sideways only (Q58) toward ``goalkeeper_target_y``.
    Its path is checked every ``GOALKEEPER_PATH_STEP_MM`` (1 mm), and it
    stops at the last clear point if the ball or a piece is in the way, so
    it never touches anything.

    Args:
        world: The settled world; it is not modified.
        defending_team: The team whose goalkeeper moves.

    Returns:
        GoalkeeperMove | None: The slide, or ``None`` if the team has no
        goalkeeper or it would move less than ``MIN_GOALKEEPER_MOVE_MM``.
    """
    keeper = goalkeeper_of(world, defending_team)
    if keeper is None or not keeper.is_rectangle:
        return None
    start_mm = keeper.position.y * PITCH_WIDTH_MM
    target_mm = goalkeeper_target_y(world.ball.position, defending_team) * PITCH_WIDTH_MM
    span = target_mm - start_mm
    if abs(span) < MIN_GOALKEEPER_MOVE_MM:
        return None
    direction = 1.0 if span > 0.0 else -1.0
    reached_mm = start_mm
    travelled = 0.0
    while travelled < abs(span):
        travelled = min(abs(span), travelled + GOALKEEPER_PATH_STEP_MM)
        candidate_mm = start_mm + direction * travelled
        if not _goalkeeper_clear(world, keeper, candidate_mm / PITCH_WIDTH_MM):
            break
        reached_mm = candidate_mm
    distance = abs(reached_mm - start_mm)
    if distance < MIN_GOALKEEPER_MOVE_MM:
        return None
    return GoalkeeperMove(
        keeper.body_id,
        keeper.position,
        Vector2(keeper.position.x, reached_mm / PITCH_WIDTH_MM),
        distance,
    )


def apply_goalkeeper_move(world: PhysicsWorld, move: GoalkeeperMove) -> None:
    """Put the goalkeeper at the end of its slide at once.

    Used by the attacker's lookahead (Q44), which needs only the result; the
    turn controller slides it at ``GOALKEEPER_SPEED_MM_S`` instead.

    Args:
        world: The world to change.
        move: The planned slide.
    """
    for body in world.pieces:
        if body.body_id == move.piece_id:
            body.position = move.end
            return
