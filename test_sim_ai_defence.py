"""Focused tests for the headless block-flick planner."""

import unittest
from unittest.mock import patch

from sim_ai_brain import block_flick_cap
from sim_ai_defence import (
    MIN_CLOSING_GAIN_MM,
    NEARER_BLOCK_BEYOND_MM,
    PASS_LANE_REACH_MM,
    SHOT_BLOCK_MIN_DEPTH_MM,
    SHOT_LINE_CAP_BONUS,
    BlockRoute,
    approach_routes,
    ball_near_shooting_area,
    defender_routes,
    distance_to_route_mm,
    piece_blocks_route,
    plan_block_flick,
    plan_closing_move,
    plan_defender_block,
    plan_stuck_attacker_move,
    simulate_block_flick,
)
from sim_ai_flick import distance_between_mm
from sim_physics import (
    AWAY,
    BALL_RADIUS_MM,
    HOME,
    PIECE_RADIUS_MM,
    PITCH_LENGTH_MM,
    PITCH_WIDTH_MM,
    Body,
    PhysicsWorld,
    Vector2,
    PIECE_MASS,
    BALL_MASS,
)


def _piece(body_id: str, team: str, position: Vector2) -> Body:
    """Create a movable player piece.

    Args:
        body_id: Identifier of the piece.
        team: Team of the piece.
        position: Normalized position.

    Returns:
        Body: The piece.
    """
    return Body(body_id, position, PIECE_RADIUS_MM, PIECE_MASS, team=team)


def _world(pieces: list[Body], ball_position: Vector2) -> PhysicsWorld:
    """Create a world with the given pieces and a ball.

    Args:
        pieces: The pieces.
        ball_position: Normalized ball position.

    Returns:
        PhysicsWorld: The world.
    """
    ball = Body("ball", ball_position, BALL_RADIUS_MM, BALL_MASS, kind="ball")
    return PhysicsWorld(pieces, ball)


def _board_mm(
    pieces: list[tuple[str, str, float, float]], ball_mm: tuple[float, float]
) -> PhysicsWorld:
    """Create a world from millimetre positions.

    Args:
        pieces: ``(body_id, team, x_mm, y_mm)`` for each piece.
        ball_mm: The ball's ``(x_mm, y_mm)``.

    Returns:
        PhysicsWorld: The world.
    """
    def at(x_mm: float, y_mm: float) -> Vector2:
        return Vector2(x_mm / PITCH_LENGTH_MM, y_mm / PITCH_WIDTH_MM)

    return _world(
        [_piece(body_id, team, at(x, y)) for body_id, team, x, y in pieces],
        at(*ball_mm),
    )


def _protected(world: PhysicsWorld, team: str) -> set[str]:
    """Return the ball and a team's pieces, which a block must not touch."""
    return {"ball"} | {body.body_id for body in world.pieces if body.team == team}


def _midfield_world() -> PhysicsWorld:
    """Three home attackers around a midfield ball, two away defenders.

    The defenders stand on the 2-2 defender line, as in the drill.

    Returns:
        PhysicsWorld: The world.
    """
    return _world(
        [
            _piece("home-1", HOME, Vector2(0.50, 0.5)),
            _piece("home-2", HOME, Vector2(0.45, 0.3)),
            _piece("home-3", HOME, Vector2(0.45, 0.7)),
            _piece("away-d1", AWAY, Vector2(0.80, 0.33)),
            _piece("away-d2", AWAY, Vector2(0.80, 0.67)),
        ],
        Vector2(0.55, 0.5),
    )


class RouteTests(unittest.TestCase):
    """Check which routes the defender protects, and in what order."""

    def test_far_from_goal_pass_lanes_come_first_and_shot_line_last(self) -> None:
        """Away from goal, lanes to uncontrolled attackers lead, nearest first."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.50, 0.5)),
                _piece("home-2", HOME, Vector2(0.40, 0.5)),
                _piece("home-3", HOME, Vector2(0.52, 0.5)),
                _piece("away-1", AWAY, Vector2(0.8, 0.5)),
            ],
            Vector2(0.55, 0.5),
        )

        routes = defender_routes(world, AWAY, HOME, "home-1")

        self.assertEqual(
            [(route.kind, route.target_piece_id) for route in routes],
            [("pass", "home-3"), ("pass", "home-2"), ("shot", None)],
        )

    def test_near_goal_the_shot_line_comes_first(self) -> None:
        """Within the shooting depth plus the margin, the shot line leads."""
        inside = 1.0 - (280.0 + 99.0) / PITCH_LENGTH_MM
        world = _world(
            [
                _piece("home-1", HOME, Vector2(inside - 0.02, 0.5)),
                _piece("home-2", HOME, Vector2(0.5, 0.3)),
            ],
            Vector2(inside, 0.5),
        )

        routes = defender_routes(world, AWAY, HOME, "home-1")

        self.assertEqual(routes[0].kind, "shot")
        self.assertEqual(routes[0].end, Vector2(1.0, 0.5))
        self.assertFalse(
            ball_near_shooting_area(
                Vector2(1.0 - 381.0 / PITCH_LENGTH_MM, 0.5), AWAY
            )
        )

    def test_pass_lanes_out_of_reach_are_left_out(self) -> None:
        """Q90 C: no lane to a piece more than PASS_LANE_REACH_MM away."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.50, 0.5)),
                _piece("home-2", HOME, Vector2(0.40, 0.5)),
                _piece("home-3", HOME, Vector2(0.05, 0.5)),
                _piece("away-1", AWAY, Vector2(0.8, 0.5)),
            ],
            Vector2(0.65, 0.5),
        )
        self.assertGreater(
            distance_between_mm(world.pieces[2].position, world.ball.position),
            PASS_LANE_REACH_MM,
        )

        routes = defender_routes(world, AWAY, HOME, "home-1")
        with patch("sim_ai_defence.PASS_LANES_IN_REACH_ONLY", False):
            every = defender_routes(world, AWAY, HOME, "home-1")

        self.assertEqual(
            [(route.kind, route.target_piece_id) for route in routes],
            [("pass", "home-2"), ("shot", None)],
        )
        self.assertIn(("pass", "home-3"), [(r.kind, r.target_piece_id) for r in every])

    def test_home_defender_protects_the_goal_at_x_zero(self) -> None:
        """Directions mirror: the home team defends the goal at X = 0."""
        world = _world(
            [_piece("away-1", AWAY, Vector2(0.22, 0.5))],
            Vector2(0.2, 0.5),
        )

        routes = defender_routes(world, HOME, AWAY, "away-1")

        self.assertEqual(routes[0].kind, "shot")
        self.assertEqual(routes[0].end, Vector2(0.0, 0.5))

    def test_piece_across_the_route_blocks_it(self) -> None:
        """A piece on the line blocks it; one well to the side does not."""
        route = BlockRoute("shot", Vector2(0.5, 0.5), Vector2(1.0, 0.5))

        self.assertTrue(piece_blocks_route(Vector2(0.7, 0.5), route))
        self.assertTrue(
            piece_blocks_route(Vector2(0.7, 0.5 + 15.0 / 800.0), route)
        )
        self.assertFalse(
            piece_blocks_route(Vector2(0.7, 0.5 + 25.0 / 800.0), route)
        )

    def test_approach_routes_lead_to_each_opposing_piece(self) -> None:
        """A stuck attacker considers lanes to the opponents, nearest first."""
        world = _midfield_world()

        routes = approach_routes(world, AWAY)

        self.assertEqual(
            [route.target_piece_id for route in routes], ["away-d1", "away-d2"]
        )


class BlockPlanTests(unittest.TestCase):
    """Check the chosen block-flick."""

    def test_block_is_legal_within_cap_and_ends_across_the_route(self) -> None:
        """The chosen block touches nothing protected and blocks its route."""
        world = _midfield_world()

        plan = plan_defender_block(world, AWAY, HOME, "home-1")

        self.assertIsNotNone(plan)
        mover = next(p for p in world.pieces if p.body_id == plan.piece_id)
        cap = block_flick_cap(distance_between_mm(mover.position, world.ball.position))
        self.assertLessEqual(plan.strength, cap)
        outcome = simulate_block_flick(
            world, plan.piece_id, plan.spot, plan.strength, _protected(world, HOME)
        )
        self.assertTrue(outcome.legal)
        self.assertTrue(piece_blocks_route(outcome.final_position, plan.route))

    def test_planning_leaves_the_world_unchanged(self) -> None:
        """Planning simulates on copies only."""
        world = _midfield_world()
        before = [(p.body_id, p.position) for p in world.pieces]

        plan_defender_block(world, AWAY, HOME, "home-1")

        self.assertEqual([(p.body_id, p.position) for p in world.pieces], before)

    def test_closest_piece_that_can_reach_moves(self) -> None:
        """Of two pieces able to block, the one nearer the ball is chosen."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.48, 0.5)),
                _piece("away-near", AWAY, Vector2(0.75, 0.56)),
                _piece("away-far", AWAY, Vector2(0.88, 0.44)),
            ],
            Vector2(0.5, 0.5),
        )

        plan = plan_defender_block(world, AWAY, HOME, "home-1")

        self.assertIsNotNone(plan)
        self.assertEqual(plan.piece_id, "away-near")
        self.assertEqual(plan.route.kind, "shot")

    def test_a_piece_already_blocking_stays_and_another_covers_next_route(
        self,
    ) -> None:
        """With the shot line covered, a different piece blocks a pass lane."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.73, 0.5)),
                _piece("home-2", HOME, Vector2(0.60, 0.25)),
                _piece("away-1", AWAY, Vector2(0.85, 0.5)),
                _piece("away-2", AWAY, Vector2(0.66, 0.30)),
            ],
            Vector2(0.75, 0.5),
        )

        plan = plan_defender_block(world, AWAY, HOME, "home-1")

        self.assertIsNotNone(plan)
        self.assertNotEqual(plan.piece_id, "away-1")
        self.assertEqual(plan.route.kind, "pass")
        self.assertEqual(plan.route.target_piece_id, "home-2")

    def test_no_block_when_no_piece_can_reach_within_its_cap(self) -> None:
        """A piece near the ball may only shuffle; a distant line is out of reach."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.48, 0.5)),
                _piece("away-1", AWAY, Vector2(0.53, 0.25)),
            ],
            Vector2(0.5, 0.5),
        )
        routes = defender_routes(world, AWAY, HOME, "home-1")

        self.assertIsNone(plan_block_flick(world, AWAY, routes, HOME))

    def test_closing_move_when_no_route_can_be_reached(self) -> None:
        """Out of reach of every route, the defender closes in on the shot line."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.48, 0.5)),
                _piece("away-1", AWAY, Vector2(0.53, 0.25)),
            ],
            Vector2(0.5, 0.5),
        )
        start = world.pieces[1].position

        plan = plan_defender_block(world, AWAY, HOME, "home-1")

        self.assertIsNotNone(plan)
        self.assertTrue(plan.closing)
        self.assertEqual(plan.piece_id, "away-1")
        self.assertEqual(plan.route.kind, "shot")
        cap = block_flick_cap(distance_between_mm(start, world.ball.position))
        self.assertLessEqual(plan.strength, cap + 1e-9)
        outcome = simulate_block_flick(
            world, plan.piece_id, plan.spot, plan.strength, _protected(world, HOME)
        )
        self.assertTrue(outcome.legal)
        self.assertLessEqual(
            distance_to_route_mm(outcome.final_position, plan.route),
            distance_to_route_mm(start, plan.route) - MIN_CLOSING_GAIN_MM,
        )
        self.assertEqual(world.pieces[1].position, start)

    def test_closing_move_targets_the_shot_line_away_from_goal(self) -> None:
        """Far from goal, pass lanes come first, but closing aims at the shot line."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.30, 0.5)),
                _piece("home-2", HOME, Vector2(0.25, 0.2)),
                _piece("away-1", AWAY, Vector2(0.75, 0.2)),
            ],
            Vector2(0.32, 0.5),
        )
        routes = defender_routes(world, AWAY, HOME, "home-1")
        self.assertEqual(routes[0].kind, "pass")

        plan = plan_closing_move(world, AWAY, routes, HOME)

        self.assertIsNotNone(plan)
        self.assertEqual(plan.route.kind, "shot")

    def test_near_goal_closing_on_the_shot_line_beats_a_pass_lane_block(
        self,
    ) -> None:
        """Near goal, closing in on the shot line comes before a lane block.

        The defender is near the ball, so its cap is small: it cannot get
        across the shot line, but it can reach the pass lane beside it.
        """
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.82, 0.5)),
                _piece("home-2", HOME, Vector2(0.84, 0.30)),
                _piece("away-1", AWAY, Vector2(0.87, 0.37)),
            ],
            Vector2(0.84, 0.5),
        )
        routes = defender_routes(world, AWAY, HOME, "home-1")
        self.assertEqual(routes[0].kind, "shot")
        lane_block = plan_block_flick(world, AWAY, routes, HOME)
        self.assertIsNotNone(lane_block)
        self.assertEqual(lane_block.route.kind, "pass")

        with patch("sim_ai_defence.SHOT_LINE_FIRST_NEAR_GOAL", False):
            old_order = plan_defender_block(world, AWAY, HOME, "home-1")
        plan = plan_defender_block(world, AWAY, HOME, "home-1")

        self.assertEqual(old_order.route.kind, "pass")
        self.assertFalse(old_order.closing)
        self.assertIsNotNone(plan)
        self.assertTrue(plan.closing)
        self.assertEqual(plan.route.kind, "shot")

    def test_shot_line_cap_bonus_turns_closing_in_into_a_block(self) -> None:
        """Near goal, the shot-line bonus lets a piece reach across the line.

        Without the bonus the piece, about 100 mm from the ball, can only
        close in at its 30% cap; with it, it blocks the shot line outright
        with a flick above the normal cap and within the cap plus bonus.
        """
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.82, 0.5)),
                _piece("away-1", AWAY, Vector2(0.87, 0.40)),
            ],
            Vector2(0.84, 0.5),
        )
        piece = world.pieces[1]
        cap = block_flick_cap(distance_between_mm(piece.position, world.ball.position))

        with patch("sim_ai_defence.SHOT_LINE_CAP_BONUS", 0.0):
            without = plan_defender_block(world, AWAY, HOME, "home-1")
        plan = plan_defender_block(world, AWAY, HOME, "home-1")

        self.assertTrue(without.closing)
        self.assertLessEqual(without.strength, cap + 1e-9)
        self.assertIsNotNone(plan)
        self.assertFalse(plan.closing)
        self.assertEqual(plan.route.kind, "shot")
        self.assertGreater(plan.strength, cap)
        self.assertLessEqual(plan.strength, cap + SHOT_LINE_CAP_BONUS + 1e-9)

    def test_near_goal_a_reachable_shot_line_is_still_blocked(self) -> None:
        """With the setting on, a full shot-line block still comes first."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.73, 0.5)),
                _piece("home-2", HOME, Vector2(0.60, 0.25)),
                _piece("away-1", AWAY, Vector2(0.85, 0.56)),
            ],
            Vector2(0.75, 0.5),
        )

        plan = plan_defender_block(world, AWAY, HOME, "home-1")

        self.assertIsNotNone(plan)
        self.assertFalse(plan.closing)
        self.assertEqual(plan.route.kind, "shot")

    def test_a_lane_blocker_leaves_its_lane_to_block_the_shot(self) -> None:
        """Q90 C: the exact match's 00:59 board (home defending X = 0).

        Every home piece already blocks a pass lane, so before Q90 none may
        move and the open shot line gets nothing. With the far lanes left
        out (B) home-4 is free and closes in; with A as well, home-3, the
        last defender beside the ball, leaves its lane to block the shot.
        """
        world = _board_mm(
            [
                ("home-1", HOME, 823, 309),
                ("home-2", HOME, 859, 184),
                ("home-3", HOME, 206, 448),
                ("home-4", HOME, 472, 363),
                ("away-1", AWAY, 250, 465),
                ("away-2", AWAY, 900, 307),
                ("away-3", AWAY, 912, 169),
                ("away-4", AWAY, 266, 409),
            ],
            (158, 496),
        )

        with patch("sim_ai_defence.FREE_LANE_BLOCKER_FOR_SHOT", False), patch(
            "sim_ai_defence.PASS_LANES_IN_REACH_ONLY", False
        ):
            before = plan_defender_block(world, HOME, AWAY, "away-1")
        with patch("sim_ai_defence.FREE_LANE_BLOCKER_FOR_SHOT", False):
            lanes_only = plan_defender_block(world, HOME, AWAY, "away-1")
        plan = plan_defender_block(world, HOME, AWAY, "away-1")

        self.assertIsNone(before)
        self.assertEqual(
            (lanes_only.piece_id, lanes_only.route.kind, lanes_only.closing),
            ("home-4", "shot", True),
        )
        self.assertEqual(
            (plan.piece_id, plan.route.kind, plan.closing), ("home-3", "shot", False)
        )
        outcome = simulate_block_flick(
            world, plan.piece_id, plan.spot, plan.strength, _protected(world, AWAY)
        )
        self.assertTrue(outcome.legal)
        self.assertTrue(piece_blocks_route(outcome.final_position, plan.route))

    def test_no_shot_block_credit_beside_the_goalkeeper(self) -> None:
        """Q92 A: seed 15's 01:10 board (home defending X = 0).

        home-4 stands on the ball-to-goal-centre line 40 mm from its goal
        line, beside its keeper. Before Q92 it counted as blocking the shot,
        so home-3 went to a pass lane; now it does not, no shot-line spot
        lies within the goal area, and home-4 steps up across the shot
        line outside it.
        """
        world = _board_mm(
            [
                ("home-1", HOME, 1136, 789),
                ("home-2", HOME, 560, 542),
                ("home-3", HOME, 544, 567),
                ("home-4", HOME, 40, 378),
                ("away-1", AWAY, 75, 724),
                ("away-2", AWAY, 1065, 768),
                ("away-3", AWAY, 252, 282),
                ("away-4", AWAY, 126, 748),
            ],
            (190, 298),
        )
        shot = next(
            route
            for route in defender_routes(world, HOME, AWAY, "away-3")
            if route.kind == "shot"
        )
        home_4 = next(body for body in world.pieces if body.body_id == "home-4")

        with patch("sim_ai_defence.SHOT_BLOCK_OUTSIDE_GOAL_AREA", False):
            self.assertTrue(piece_blocks_route(home_4.position, shot))
            before = plan_defender_block(world, HOME, AWAY, "away-3")
        plan = plan_defender_block(world, HOME, AWAY, "away-3")

        self.assertFalse(piece_blocks_route(home_4.position, shot))
        self.assertEqual((before.piece_id, before.route.kind), ("home-3", "pass"))
        self.assertEqual(
            (plan.piece_id, plan.route.kind, plan.closing), ("home-4", "shot", False)
        )
        self.assertGreaterEqual(plan.spot.x * PITCH_LENGTH_MM, SHOT_BLOCK_MIN_DEPTH_MM)

    def test_a_nearer_block_can_replace_a_far_closing_move(self) -> None:
        """Q139: seed 1's 01:43 board (Away, rated 0 in defence, defending X = 1).

        away-4 is beside the ball and can block the pass to home-1. The usual
        move fetches away-2 from the far end, and it still ends 455 mm away.
        Both versions use away-4 instead.
        """
        world = _board_mm(
            [
                ("home-1", HOME, 662, 488),
                ("home-2", HOME, 77, 270),
                ("home-3", HOME, 1090, 524),
                ("home-4", HOME, 836, 392),
                ("away-1", AWAY, 701, 479),
                ("away-2", AWAY, 244, 357),
                ("away-3", AWAY, 975, 520),
                ("away-4", AWAY, 1047, 492),
            ],
            (1074, 470),
        )
        chosen = {}
        for beyond in (None, 300.0, 0.0):
            with patch("sim_ai_defence.NEARER_BLOCK_BEYOND_MM", beyond):
                plan = plan_defender_block(world, AWAY, HOME, "home-3")
            chosen[beyond] = (plan.piece_id, plan.route.kind, plan.closing)

        self.assertEqual(NEARER_BLOCK_BEYOND_MM, 300.0)
        self.assertEqual(chosen[None], ("away-2", "shot", True))
        self.assertEqual(chosen[300.0], ("away-4", "pass", False))
        self.assertEqual(chosen[0.0], ("away-4", "pass", False))

    def test_only_the_wide_version_gives_up_a_useful_closing_move(self) -> None:
        """Q139: average seed 0's 12:42 board (away defending X = 1).

        away-1 can close in to 37 mm from the ball. away-3 is nearer and can
        block a pass, so only the version with no distance limit prefers it.
        """
        world = _board_mm(
            [
                ("home-1", HOME, 854, 343),
                ("home-2", HOME, 779, 450),
                ("home-3", HOME, 646, 493),
                ("home-4", HOME, 472, 524),
                ("away-1", AWAY, 581, 385),
                ("away-2", AWAY, 215, 322),
                ("away-3", AWAY, 803, 432),
                ("away-4", AWAY, 518, 518),
            ],
            (912, 453),
        )
        chosen = {}
        for beyond in (None, 300.0, 0.0):
            with patch("sim_ai_defence.NEARER_BLOCK_BEYOND_MM", beyond):
                plan = plan_defender_block(world, AWAY, HOME, "home-2")
            chosen[beyond] = (plan.piece_id, plan.route.kind)

        self.assertEqual(chosen[None], ("away-1", "shot"))
        self.assertEqual(chosen[300.0], ("away-1", "shot"))
        self.assertEqual(chosen[0.0], ("away-3", "pass"))

    def test_shot_block_in_goal_area_when_the_ball_is_there(self) -> None:
        """The refinement (off) lifts Q92 A for a ball inside the goal area."""
        route = BlockRoute(
            "shot",
            Vector2(50 / PITCH_LENGTH_MM, 0.45),
            Vector2(0.0, 0.5),
        )
        point = Vector2(25 / PITCH_LENGTH_MM, 0.475)

        self.assertFalse(piece_blocks_route(point, route))
        with patch("sim_ai_defence.SHOT_BLOCK_IN_GOAL_AREA_WHEN_BALL_IS", True):
            self.assertTrue(piece_blocks_route(point, route))

    def test_no_closing_move_when_every_route_is_already_blocked(self) -> None:
        """A piece already across the only route stays; nothing else can move."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.48, 0.5)),
                _piece("away-1", AWAY, Vector2(0.70, 0.5)),
            ],
            Vector2(0.5, 0.5),
        )

        self.assertIsNone(plan_defender_block(world, AWAY, HOME, "home-1"))

    def test_stuck_attacker_move_never_closes_in(self) -> None:
        """The stuck attacker's move is a full block or nothing (no Q42 move)."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.53, 0.25)),
                _piece("away-1", AWAY, Vector2(0.48, 0.5)),
            ],
            Vector2(0.5, 0.5),
        )

        plan = plan_stuck_attacker_move(world, HOME, AWAY)

        self.assertTrue(plan is None or not plan.closing)

    def test_a_route_through_an_attacker_is_not_used(self) -> None:
        """A block whose path would touch an attacking piece is never chosen."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.48, 0.5)),
                _piece("home-wall", HOME, Vector2(0.70, 0.40)),
                _piece("away-1", AWAY, Vector2(0.70, 0.30)),
            ],
            Vector2(0.5, 0.5),
        )
        shot = BlockRoute("shot", world.ball.position, Vector2(1.0, 0.5))

        plan = plan_block_flick(world, AWAY, [shot], HOME)

        if plan is not None:
            outcome = simulate_block_flick(
                world, plan.piece_id, plan.spot, plan.strength,
                _protected(world, HOME),
            )
            self.assertTrue(outcome.legal)

    def test_simulated_block_that_touches_the_ball_is_illegal(self) -> None:
        """Flicking a piece into the ball is reported as illegal."""
        world = _world(
            [_piece("away-1", AWAY, Vector2(0.45, 0.5))],
            Vector2(0.5, 0.5),
        )

        outcome = simulate_block_flick(
            world, "away-1", Vector2(0.5, 0.5), 0.5, {"ball"}
        )

        self.assertFalse(outcome.legal)

    def test_stuck_attacker_move_blocks_an_opponent_lane(self) -> None:
        """A stuck attacker moves a piece across an opponent's lane legally."""
        world = _midfield_world()
        world.pieces[1].position = Vector2(0.66, 0.36)

        plan = plan_stuck_attacker_move(world, HOME, AWAY)

        self.assertIsNotNone(plan)
        self.assertTrue(plan.piece_id.startswith("home"))
        outcome = simulate_block_flick(
            world, plan.piece_id, plan.spot, plan.strength, _protected(world, AWAY)
        )
        self.assertTrue(outcome.legal)
        self.assertTrue(piece_blocks_route(outcome.final_position, plan.route))


if __name__ == "__main__":
    unittest.main()
