"""Focused tests for headless AI player distance and contact estimates."""

import unittest
from unittest.mock import patch
from heapq import heappop, heappush
from itertools import count
from math import hypot, sqrt
from random import Random

from sim_ai_brain import (
    REFERENCE_BALL_FRICTION_MM_S2,
    PLANNED_STRENGTH_MARGIN,
    REFERENCE_BALL_MASS,
    REFERENCE_PIECE_MASS,
    MAX_ADVANCE_MM,
    FlickLimits,
    CircleObstacle,
    Obstacle,
    _cell_position,
    _find_path,
    _grid_position,
    _segment_is_clear,
    opposing_piece_circles,
    TargetArea,
    _bank_walls,
    bank_bounce_point,
    bank_pass_candidates,
    block_flick_cap,
    choose_waypoint,
    estimate_contact_strength,
    long_pass_candidates,
    plan_piece_flick,
    plan_team_flick,
    plan_team_flick_candidates,
    progress_steps,
    _ball_contact_plan,
    launch_share,
    same_travel_strength,
    sample_flick_candidates,
    waypoint_flick_strength,
)
from sim_ai_flick import distance_between_mm, flick_toward_target
from sim_physics import (
    BALL_FRICTION_MM_S2,
    BALL_RADIUS_MM,
    GOAL_AREA_WIDTH_MM,
    HOME,
    MAX_FLICK_SPEED_MM_S,
    MAX_DRAG_MM,
    MIN_FLICK_DRAG_MM,
    PIECE_FRICTION_MM_S2,
    PIECE_RADIUS_MM,
    PITCH_LENGTH_MM,
    PITCH_WIDTH_MM,
    WALL_RESTITUTION,
    Body,
    PhysicsWorld,
    Vector2,
    PIECE_MASS,
    BALL_MASS,
)


def _world(ball_x: float) -> PhysicsWorld:
    """Create a world with a fixed player piece and a configurable ball."""
    piece = Body(
        body_id="ai-piece",
        position=Vector2(0.25, 0.5),
        radius_mm=PIECE_RADIUS_MM,
        mass=PIECE_MASS,
        team=HOME,
        friction_mm_s2=PIECE_FRICTION_MM_S2,
    )
    ball = Body(
        body_id="ball",
        position=Vector2(ball_x, 0.5),
        radius_mm=BALL_RADIUS_MM,
        mass=BALL_MASS,
        kind="ball",
    )
    return PhysicsWorld([piece], ball)


class ContactEstimateTests(unittest.TestCase):
    """Check strength estimates for contact, range, and friction limits."""

    def test_estimate_uses_edge_gap_and_existing_flick_physics(self) -> None:
        """The estimate accounts for both radii and piece friction."""
        world = _world(0.5)

        estimate = estimate_contact_strength(world, "ai-piece")

        gap_mm = 0.25 * PITCH_LENGTH_MM - PIECE_RADIUS_MM - BALL_RADIUS_MM
        expected_percent = (
            100.0
            * sqrt(2.0 * PIECE_FRICTION_MM_S2 * gap_mm)
            / MAX_FLICK_SPEED_MM_S
        )
        self.assertAlmostEqual(estimate.gap_mm, gap_mm)
        self.assertAlmostEqual(estimate.strength_percent, expected_percent)

    def test_no_power_is_needed_when_already_touching(self) -> None:
        """An overlapping/touching setup reports zero gap and zero strength."""
        ball_x = (
            0.25
            + (PIECE_RADIUS_MM + BALL_RADIUS_MM) / PITCH_LENGTH_MM
        )
        estimate = estimate_contact_strength(_world(ball_x), "ai-piece")

        self.assertAlmostEqual(estimate.gap_mm, 0.0)
        self.assertEqual(estimate.strength_percent, 0.0)

    def test_unreachable_ball_reports_no_valid_percentage(self) -> None:
        """A contact gap beyond maximum range is not reported as 100% success."""
        estimate = estimate_contact_strength(_world(0.9), "ai-piece")

        self.assertIsNone(estimate.strength_percent)

    def test_small_positive_gap_respects_minimum_flick_impulse(self) -> None:
        """A short contact estimate still produces an engine-valid flick."""
        ball_x = (
            0.25
            + (PIECE_RADIUS_MM + BALL_RADIUS_MM + 0.01) / PITCH_LENGTH_MM
        )
        estimate = estimate_contact_strength(_world(ball_x), "ai-piece")

        self.assertAlmostEqual(
            estimate.strength_percent,
            100.0 * MIN_FLICK_DRAG_MM / MAX_DRAG_MM,
        )


class BrainPlanningTests(unittest.TestCase):
    """Check headless AI navigation and ball-contact planning."""

    def test_move_avoids_obstacles(self) -> None:
        """The AI reaches the target without crossing a blocking rectangle."""
        obstacle = Obstacle(center=Vector2(0.5, 0.5), size=Vector2(0.18, 0.18))
        target = TargetArea(center=Vector2(0.8, 0.5), radius=0.06)
        position = Vector2(0.25, 0.5)

        for _ in range(100):
            waypoint = choose_waypoint(position, target, [obstacle])
            if waypoint is None:
                break
            self.assertFalse(
                _segment_crosses_obstacle(position, waypoint, obstacle)
            )
            position = waypoint

        self.assertTrue(target.contains(position))

    def test_target_area_contains_piece_inside_circle(self) -> None:
        """A target area marks a reachable circle for the AI player."""
        target = TargetArea(center=Vector2(0.8, 0.5), radius=0.06)
        self.assertTrue(target.contains(Vector2(0.8, 0.5)))
        self.assertFalse(target.contains(Vector2(0.87, 0.5)))

    def test_waypoint_stops_inside_target_area(self) -> None:
        """The AI does not keep stepping once it reaches the target area."""
        target = TargetArea(center=Vector2(0.8, 0.5), radius=0.06)
        waypoint = choose_waypoint(Vector2(0.81, 0.5), target)
        self.assertIsNone(waypoint)

    def test_waypoint_flick_strength_is_conservative(self) -> None:
        """Flick power maps a waypoint distance to a sub-maximal impulse."""
        strength = waypoint_flick_strength(
            Vector2(0.2, 0.5),
            Vector2(0.3, 0.5),
        )
        self.assertGreater(strength, 0.0)
        self.assertLess(strength, 1.0)

    def test_ball_flick_plan_routes_around_obstacle(self) -> None:
        """The ball waypoint and approach avoid a blocking obstacle."""
        piece_position = Vector2(0.45, 0.5)
        ball_position = Vector2(0.5, 0.5)
        blocker = Obstacle(
            center=Vector2(0.65, 0.5),
            size=Vector2(0.08, 0.12),
            padding=0.0,
        )
        plan = plan_piece_flick(
            piece_position,
            ball_position,
            [blocker],
        )

        self.assertIsNotNone(plan)
        self.assertFalse(
            _segment_crosses_obstacle(ball_position, plan.ball_target, blocker)
        )
        self.assertFalse(
            _segment_crosses_obstacle(piece_position, plan.piece_target, blocker)
        )
        self.assertGreater(plan.ball_target.x, ball_position.x)
        self.assertLessEqual(
            distance_between_mm(ball_position, plan.ball_target),
            180.0,
        )

    def test_ball_flick_plan_rejects_unreachable_contact(self) -> None:
        """The AI does not launch a ball-mode flick outside contact range."""
        plan = plan_piece_flick(
            Vector2(0.0, 0.5),
            Vector2(0.5, 0.5),
        )

        self.assertIsNone(plan)

    def test_ball_flick_uses_a_short_contact_flick(self) -> None:
        """A routine advance stays controlled and keeps the piece near the ball."""
        piece = Body(
            body_id="ai-piece",
            position=Vector2(0.45, 0.5),
            radius_mm=PIECE_RADIUS_MM,
            mass=PIECE_MASS,
            team=HOME,
            friction_mm_s2=PIECE_FRICTION_MM_S2,
        )
        ball = Body(
            body_id="ball",
            position=Vector2(0.5, 0.5),
            radius_mm=BALL_RADIUS_MM,
            mass=BALL_MASS,
            kind="ball",
        )
        world = PhysicsWorld([piece], ball)
        plan = plan_piece_flick(piece.position, ball.position)
        self.assertIsNotNone(plan)
        self.assertLessEqual(
            distance_between_mm(ball.position, plan.ball_target),
            30.001,
        )
        ball_position_before = ball.position
        self.assertTrue(
            flick_toward_target(
                world,
                "ai-piece",
                plan.piece_target,
                plan.strength,
            )
        )

        for _ in range(1000):
            world.step(1.0 / 120.0)
            if piece.velocity.length == 0.0 and ball.velocity.length == 0.0:
                break

        self.assertGreater(ball.position.x, ball_position_before.x)
        self.assertLess(
            distance_between_mm(piece.position, ball.position),
            60.0,
        )

    def test_second_piece_is_used_for_a_pass_after_two_flicks(self) -> None:
        """The third flick passes to a teammate instead of forcing progress."""
        piece_position = Vector2(0.55, 0.5)
        ball_position = Vector2(0.62, 0.5)
        receiver_position = Vector2(0.72, 0.5)
        plan = plan_piece_flick(
            piece_position,
            ball_position,
            piece_touches_used=2,
            teammates=[("ai-piece-2", receiver_position)],
        )

        self.assertIsNotNone(plan)
        self.assertEqual(plan.receiver_piece_id, "ai-piece-2")
        self.assertEqual(plan.action, "pass")
        self.assertGreater(plan.ball_target.x, receiver_position.x)

    def test_second_touch_cannot_be_followed_by_another_advance(self) -> None:
        """Without a teammate or eligible shot, the AI refuses a third advance."""
        plan = plan_piece_flick(
            Vector2(0.55, 0.5),
            Vector2(0.62, 0.5),
            piece_touches_used=2,
        )

        self.assertIsNone(plan)

    def test_eligible_shot_takes_priority_over_pass_after_two_flicks(self) -> None:
        """A clear eligible shot remains the top priority on the third flick."""
        plan = plan_piece_flick(
            Vector2(0.82, 0.5),
            Vector2(0.85, 0.5),
            piece_touches_used=2,
            teammates=[("ai-piece-2", Vector2(0.5, 0.5))],
        )

        self.assertIsNotNone(plan)
        self.assertIsNone(plan.receiver_piece_id)
        self.assertEqual(plan.action, "shot")
        self.assertEqual(plan.ball_target, Vector2(1.02, 0.5))

    def test_team_candidates_offer_shots_across_the_goal_mouth(self) -> None:
        """A shooting piece offers one shot per aim point, centre first."""
        candidates = plan_team_flick_candidates(
            [("ai-piece-1", Vector2(0.82, 0.5), 0)],
            Vector2(0.85, 0.5),
        )
        shots = [plan for plan in candidates if plan.action == "shot"]
        aims_mm = sorted(
            round((plan.ball_target.y - 0.5) * 800.0) for plan in shots
        )

        self.assertEqual(aims_mm, [-38, -20, 0, 20, 38])
        for plan in shots:
            self.assertAlmostEqual(plan.ball_target.x, 1.02)

    def test_blocked_centre_shot_uses_another_aim_point(self) -> None:
        """An obstacle on the centre line still leaves a shot at the side."""
        obstacle = Obstacle(
            center=Vector2(0.95, 0.5),
            size=Vector2(0.005, 0.005),
            padding=0.0,
        )

        plan = plan_piece_flick(
            Vector2(0.82, 0.5),
            Vector2(0.85, 0.5),
            [obstacle],
            piece_touches_used=2,
        )

        self.assertIsNotNone(plan)
        self.assertEqual(plan.action, "shot")
        self.assertNotAlmostEqual(plan.ball_target.y, 0.5)

    def test_fourth_consecutive_piece_flick_is_never_planned(self) -> None:
        """A piece cannot exceed the three-consecutive-touch rule."""
        plan = plan_piece_flick(
            Vector2(0.55, 0.5),
            Vector2(0.62, 0.5),
            piece_touches_used=3,
            teammates=[("ai-piece-2", Vector2(0.72, 0.5))],
        )

        self.assertIsNone(plan)

    def test_team_planner_switches_to_piece_behind_ball_diagonally(self) -> None:
        """A teammate behind the ball can take over from a diagonal approach."""
        plan = plan_team_flick(
            [
                ("ai-piece", Vector2(0.8, 0.5), 3),
                ("ai-piece-2", Vector2(0.5, 0.62), 0),
            ],
            Vector2(0.65, 0.5),
        )

        self.assertIsNotNone(plan)
        self.assertEqual(plan.flicking_piece_id, "ai-piece-2")
        self.assertEqual(plan.action, "advance")

    def test_team_planner_can_switch_before_piece_uses_touch_limit(self) -> None:
        """A nearby teammate may be chosen while the active piece has touches left."""
        plan = plan_team_flick(
            [
                ("ai-piece", Vector2(0.25, 0.18), 1),
                ("ai-piece-2", Vector2(0.59, 0.59), 0),
            ],
            Vector2(0.65, 0.5),
        )

        self.assertIsNotNone(plan)
        self.assertEqual(plan.flicking_piece_id, "ai-piece-2")

    def test_team_planner_rejects_an_approach_through_a_teammate(self) -> None:
        """A blocked candidate is skipped in favor of a clear teammate route."""
        plan = plan_team_flick(
            [
                ("ai-piece", Vector2(0.5, 0.5), 0),
                ("ai-piece-2", Vector2(0.56, 0.5), 3),
                ("ai-piece-3", Vector2(0.52, 0.7), 0),
            ],
            Vector2(0.65, 0.5),
        )

        self.assertIsNotNone(plan)
        self.assertEqual(plan.flicking_piece_id, "ai-piece-3")

    def test_team_planner_allows_a_near_miss_of_a_teammate(self) -> None:
        """A nearby teammate does not block a path that clears its base."""
        plan = plan_team_flick(
            [
                ("ai-piece", Vector2(0.5, 0.5), 0),
                ("ai-piece-2", Vector2(0.56, 0.53), 3),
            ],
            Vector2(0.65, 0.5),
        )

        self.assertIsNotNone(plan)
        self.assertEqual(plan.flicking_piece_id, "ai-piece")

    def test_team_planner_preserves_eligible_shot_priority(self) -> None:
        """An eligible shot outranks an available progress flick."""
        plan = plan_team_flick(
            [
                ("ai-piece", Vector2(0.82, 0.5), 0),
                ("ai-piece-2", Vector2(0.72, 0.62), 0),
            ],
            Vector2(0.9, 0.5),
        )

        self.assertIsNotNone(plan)
        self.assertEqual(plan.action, "shot")

    def test_team_planner_uses_third_touch_to_open_teammate_route(self) -> None:
        """A third-touch setup can clear the flicker's body for a teammate."""
        plan = plan_team_flick(
            [
                ("ai-piece", Vector2(0.55, 0.5), 2),
                ("ai-piece-2", Vector2(0.25, 0.25625), 0),
                ("ai-piece-3", Vector2(0.25, 0.74375), 0),
            ],
            Vector2(0.59, 0.5),
        )

        self.assertIsNotNone(plan)
        self.assertEqual(plan.action, "setup")
        self.assertEqual(plan.flicking_piece_id, "ai-piece")
        self.assertIn(plan.receiver_piece_id, {"ai-piece-2", "ai-piece-3"})
        self.assertNotEqual(plan.ball_target, Vector2(0.59, 0.5))
        self.assertLessEqual(
            distance_between_mm(Vector2(0.59, 0.5), plan.ball_target),
            15.001,
        )

    def test_third_touch_setup_enables_teammate_to_continue(self) -> None:
        """The setup makes contact and leaves a safe next flick for its receiver."""
        player_positions = [
            ("ai-piece", Vector2(0.55, 0.5), 2),
            ("ai-piece-2", Vector2(0.25, 0.25625), 0),
            ("ai-piece-3", Vector2(0.25, 0.74375), 0),
        ]
        pieces = [
            Body(
                body_id=piece_id,
                position=position,
                radius_mm=PIECE_RADIUS_MM,
                mass=PIECE_MASS,
                team=HOME,
                friction_mm_s2=PIECE_FRICTION_MM_S2,
            )
            for piece_id, position, _ in player_positions
        ]
        ball = Body(
            body_id="ball",
            position=Vector2(0.59, 0.5),
            radius_mm=BALL_RADIUS_MM,
            mass=BALL_MASS,
            kind="ball",
            friction_mm_s2=BALL_FRICTION_MM_S2,
        )
        world = PhysicsWorld(pieces, ball)
        plan = plan_team_flick(player_positions, ball.position)

        self.assertIsNotNone(plan)
        self.assertTrue(
            flick_toward_target(
                world,
                plan.flicking_piece_id,
                plan.piece_target,
                plan.strength,
            )
        )

        flicker_contacted_ball = False
        for _ in range(5000):
            world.step(1.0 / 120.0)
            flicker_contacted_ball |= (
                plan.flicking_piece_id in world.last_ball_contacts
            )
            if (
                all(piece.velocity.length == 0.0 for piece in world.pieces)
                and ball.velocity.length == 0.0
            ):
                break

        self.assertTrue(flicker_contacted_ball)
        ball_travel_mm = distance_between_mm(
            ball.position,
            Vector2(0.59, 0.5),
        )
        self.assertGreater(ball_travel_mm, 3.0)
        self.assertLessEqual(ball_travel_mm, 30.001)
        next_plan = plan_team_flick(
            [
                (
                    piece.body_id,
                    piece.position,
                    3 if piece.body_id == plan.flicking_piece_id else 0,
                )
                for piece in world.pieces
            ],
            ball.position,
        )

        self.assertIsNotNone(next_plan)
        self.assertEqual(next_plan.flicking_piece_id, plan.receiver_piece_id)

    def test_planned_pass_contacts_teammate(self) -> None:
        """The planned pass physically reaches the second player piece."""
        piece = Body(
            body_id="ai-piece",
            position=Vector2(0.55, 0.5),
            radius_mm=PIECE_RADIUS_MM,
            mass=PIECE_MASS,
            team=HOME,
            friction_mm_s2=PIECE_FRICTION_MM_S2,
        )
        teammate = Body(
            body_id="ai-piece-2",
            position=Vector2(0.72, 0.5),
            radius_mm=PIECE_RADIUS_MM,
            mass=PIECE_MASS,
            team=HOME,
            friction_mm_s2=PIECE_FRICTION_MM_S2,
        )
        ball = Body(
            body_id="ball",
            position=Vector2(0.62, 0.5),
            radius_mm=BALL_RADIUS_MM,
            mass=BALL_MASS,
            kind="ball",
            friction_mm_s2=BALL_FRICTION_MM_S2,
        )
        world = PhysicsWorld([piece, teammate], ball)
        plan = plan_piece_flick(
            piece.position,
            ball.position,
            piece_touches_used=2,
            teammates=[(teammate.body_id, teammate.position)],
        )
        self.assertIsNotNone(plan)
        ball_position_before = ball.position
        self.assertTrue(
            flick_toward_target(
                world,
                piece.body_id,
                plan.piece_target,
                plan.strength,
            )
        )
        teammate_contacted = False

        for _ in range(1000):
            world.step(1.0 / 120.0)
            teammate_contacted |= (
                distance_between_mm(ball.position, ball_position_before) > 3.0
                and teammate.body_id in world.last_ball_contacts
            )
            if (
                piece.velocity.length == 0.0
                and teammate.velocity.length == 0.0
                and ball.velocity.length == 0.0
            ):
                break

        self.assertTrue(teammate_contacted)
        self.assertLessEqual(
            distance_between_mm(ball.position, teammate.position),
            PIECE_RADIUS_MM + BALL_RADIUS_MM + 25.0,
        )
        return_plan = plan_piece_flick(
            teammate.position,
            ball.position,
            teammates=[(piece.body_id, piece.position)],
        )
        self.assertIsNotNone(return_plan)
        self.assertEqual(return_plan.receiver_piece_id, piece.body_id)

    def test_reaches_target_within_two_or_three_touches(self) -> None:
        """A clear route uses the final allowed touch to cover the last gap."""
        for max_touches in (2, 3):
            with self.subTest(max_touches=max_touches):
                piece = Body(
                    body_id="ai-piece",
                    position=Vector2(280 / PITCH_LENGTH_MM, 0.5),
                    radius_mm=PIECE_RADIUS_MM,
                    mass=PIECE_MASS,
                    team=HOME,
                    friction_mm_s2=PIECE_FRICTION_MM_S2,
                )
                ball = Body(
                    body_id="ball",
                    position=Vector2(-1.0, -1.0),
                    radius_mm=BALL_RADIUS_MM,
                    mass=BALL_MASS,
                    movable=False,
                    kind="ball",
                )
                world = PhysicsWorld([piece], ball)
                target = TargetArea(center=Vector2(0.85, 0.5), radius=0.06)

                for touch_index in range(max_touches):
                    if target.contains(piece.position):
                        break
                    waypoint = choose_waypoint(piece.position, target)
                    if waypoint is None:
                        self.fail("Expected a route to the target")
                    remaining_touches = max_touches - touch_index
                    strength = waypoint_flick_strength(
                        piece.position,
                        waypoint,
                        piece.friction_mm_s2,
                        touches_remaining=remaining_touches,
                    )
                    if touch_index == 0:
                        self.assertGreater(strength, 0.9)
                    if remaining_touches == 1:
                        conservative_strength = waypoint_flick_strength(
                            piece.position,
                            waypoint,
                            piece.friction_mm_s2,
                        )
                        self.assertGreater(strength, conservative_strength)
                    self.assertTrue(
                        flick_toward_target(
                            world,
                            "ai-piece",
                            waypoint,
                            strength,
                        )
                    )
                    for _ in range(5000):
                        world.step(1 / 120)
                        if piece.velocity.length == 0.0:
                            break

                self.assertTrue(target.contains(piece.position))

    def test_replans_after_each_physics_flick_stops(self) -> None:
        """The AI reaches the target through separate physical flicks."""
        world = _world(0.95)
        piece = world.pieces[0]
        obstacle = Obstacle(
            center=Vector2(0.5, 0.5),
            size=Vector2(0.14, 0.14),
        )
        target = TargetArea(center=Vector2(0.8, 0.5), radius=0.06)

        for _ in range(20):
            if target.contains(piece.position):
                break
            waypoint = choose_waypoint(piece.position, target, [obstacle])
            if waypoint is None:
                self.fail("Expected a route to the target")
            strength = waypoint_flick_strength(
                piece.position,
                waypoint,
                piece.friction_mm_s2,
            )
            self.assertTrue(
                flick_toward_target(world, "ai-piece", waypoint, strength)
            )
            for _ in range(1000):
                world.step(1 / 120)
                if piece.velocity.length == 0.0:
                    break
            self.assertEqual(piece.velocity.length, 0.0)
            self.assertFalse(obstacle.contains(piece.position, clearance=0.012))

        self.assertTrue(target.contains(piece.position))

    def test_decreasing_x_attack_mirrors_the_increasing_x_plan(self) -> None:
        """An away-direction team plans the mirror image of a home plan."""
        pieces = [
            ("p1", Vector2(0.55, 0.5), 2),
            ("p2", Vector2(0.25, 0.25625), 0),
            ("p3", Vector2(0.25, 0.74375), 0),
        ]
        ball = Vector2(0.59, 0.5)
        obstacle = Obstacle(center=Vector2(0.7, 0.3), size=Vector2(0.05, 0.05))
        home_plan = plan_team_flick(pieces, ball, [obstacle])
        away_plan = plan_team_flick(
            [
                (piece_id, Vector2(1.0 - position.x, position.y), touches)
                for piece_id, position, touches in pieces
            ],
            Vector2(1.0 - ball.x, ball.y),
            [
                Obstacle(
                    center=Vector2(1.0 - obstacle.center.x, obstacle.center.y),
                    size=obstacle.size,
                )
            ],
            attack_direction=-1,
        )

        self.assertIsNotNone(home_plan)
        self.assertIsNotNone(away_plan)
        self.assertEqual(away_plan.action, home_plan.action)
        self.assertEqual(away_plan.flicking_piece_id, home_plan.flicking_piece_id)
        self.assertEqual(away_plan.receiver_piece_id, home_plan.receiver_piece_id)
        self.assertAlmostEqual(away_plan.strength, home_plan.strength)
        self.assertAlmostEqual(
            away_plan.ball_target.x,
            1.0 - home_plan.ball_target.x,
        )
        self.assertAlmostEqual(away_plan.ball_target.y, home_plan.ball_target.y)
        self.assertAlmostEqual(
            away_plan.piece_target.x,
            1.0 - home_plan.piece_target.x,
        )

    def test_decreasing_x_attack_shoots_at_the_home_goal(self) -> None:
        """An away-direction shot aims through the goal at X = 0."""
        plan = plan_piece_flick(
            Vector2(0.18, 0.5),
            Vector2(0.15, 0.5),
            attack_direction=-1,
        )

        self.assertIsNotNone(plan)
        self.assertEqual(plan.action, "shot")
        self.assertAlmostEqual(plan.ball_target.x, -0.02)
        self.assertAlmostEqual(plan.ball_target.y, 0.5)

    def test_unsupported_attack_direction_is_rejected(self) -> None:
        """Only the two pitch directions are valid planner inputs."""
        with self.assertRaises(ValueError):
            plan_team_flick(
                [("p1", Vector2(0.5, 0.5), 0)],
                Vector2(0.55, 0.5),
                attack_direction=0,
            )

    def test_candidate_list_starts_with_the_planned_flick(self) -> None:
        """The first candidate is the flick plan_team_flick would choose."""
        pieces = [
            ("p1", Vector2(0.5, 0.5), 0),
            ("p2", Vector2(0.45, 0.62), 0),
        ]
        ball = Vector2(0.58, 0.5)

        candidates = plan_team_flick_candidates(pieces, ball)

        self.assertGreaterEqual(len(candidates), 1)
        self.assertEqual(candidates[0], plan_team_flick(pieces, ball))

    def test_sampled_candidates_aim_beside_the_ball_at_valid_strengths(self) -> None:
        """Sampled flicks stay near the ball and within the strength range."""
        ball = Vector2(0.5, 0.5)

        candidates = sample_flick_candidates("p1", Vector2(0.45, 0.5), ball)

        self.assertGreater(len(candidates), 5)
        for candidate in candidates:
            self.assertEqual(candidate.flicking_piece_id, "p1")
            self.assertGreater(candidate.strength, 0.0)
            self.assertLessEqual(candidate.strength, 1.0)
            self.assertLessEqual(
                distance_between_mm(candidate.piece_target, ball),
                14.001,
            )
        self.assertEqual(
            candidates,
            sorted(candidates, key=lambda candidate: candidate.strength),
        )

    def test_sampled_candidates_are_empty_when_the_ball_is_out_of_range(self) -> None:
        """A piece that cannot reach the ball proposes nothing."""
        self.assertEqual(
            sample_flick_candidates("p1", Vector2(0.0, 0.5), Vector2(0.9, 0.5)),
            [],
        )

    def test_sampled_candidates_are_empty_when_an_obstacle_blocks_the_path(self) -> None:
        """An obstacle between piece and ball removes every sampled flick."""
        blocker = Obstacle(
            center=Vector2(0.475, 0.5),
            size=Vector2(0.02, 0.1),
            padding=0.0,
        )

        self.assertEqual(
            sample_flick_candidates(
                "p1",
                Vector2(0.45, 0.5),
                Vector2(0.5, 0.5),
                [blocker],
            ),
            [],
        )


class SameTravelStrengthTests(unittest.TestCase):
    """Fixed strengths send the ball equally far at any ball friction (Q118)."""

    BALL = Vector2(0.3, 0.5)
    ORIGINAL = (REFERENCE_PIECE_MASS, REFERENCE_BALL_MASS)

    def setUp(self) -> None:
        """Plan with the original weights, so that each test changes one thing."""
        for name, value in zip(("PIECE_MASS", "BALL_MASS"), self.ORIGINAL):
            weight = patch(f"sim_ai_brain.{name}", value)
            weight.start()
            self.addCleanup(weight.stop)

    def _launch_speed(
        self,
        piece: Vector2,
        strength: float,
        weights: tuple[float, float] = ORIGINAL,
    ) -> float:
        """Flick a piece straight at the ball and return the ball's top speed."""
        world = PhysicsWorld(
            [Body("p1", piece, PIECE_RADIUS_MM, weights[0], HOME)],
            Body("ball", self.BALL, BALL_RADIUS_MM, weights[1], None, kind="ball"),
        )
        world.ball.friction_mm_s2 = 0.0
        flick_toward_target(world, "p1", self.BALL, strength)
        for _ in range(120):
            world.step(1.0 / 120.0)
            if world.ball.velocity.length > 0.0:
                return world.ball.velocity.length
        return 0.0

    def test_unchanged_at_the_reference_friction(self) -> None:
        """At the reference figure every strength is exactly as it was."""
        with patch("sim_ai_brain.BALL_FRICTION_MM_S2", REFERENCE_BALL_FRICTION_MM_S2):
            for strength in (0.1, 0.37, 0.7, 1.0):
                self.assertEqual(
                    same_travel_strength(strength, Vector2(0.2, 0.5), self.BALL), strength
                )

    def test_ball_travel_stays_the_same_when_the_ball_slows_less(self) -> None:
        """In the real physics the ball's stopping distance does not change."""
        for gap_mm in (2.0, 20.0, 100.0, 250.0):
            piece = Vector2(0.3 - (gap_mm + 20.25) / PITCH_LENGTH_MM, 0.5)
            for friction in (600.0, 450.0, 270.0):
                with patch("sim_ai_brain.BALL_FRICTION_MM_S2", friction):
                    weaker = same_travel_strength(0.8, piece, self.BALL)
                self.assertLess(weaker, 0.8)
                before = self._launch_speed(piece, 0.8) ** 2 / (
                    2.0 * REFERENCE_BALL_FRICTION_MM_S2
                )
                after = self._launch_speed(piece, weaker) ** 2 / (2.0 * friction)
                self.assertAlmostEqual(after, before, delta=0.01 * before)

    def test_planned_moves_go_as_far_as_planned(self) -> None:
        """Apart from the margin, the ball stops where the plan says (Q133)."""
        for weights in (self.ORIGINAL, (PIECE_MASS, BALL_MASS)):
            for slide, travel in ((5.0, 30.0), (60.0, 100.0), (250.0, 300.0)):
                piece = Vector2(0.3 - (20.25 + slide) / PITCH_LENGTH_MM, 0.5)
                target = Vector2(0.3 + travel / PITCH_LENGTH_MM, 0.5)
                with (
                    self.subTest(weights=weights, slide=slide, travel=travel),
                    patch("sim_ai_brain.PIECE_MASS", weights[0]),
                    patch("sim_ai_brain.BALL_MASS", weights[1]),
                ):
                    plan = _ball_contact_plan(piece, self.BALL, target, [])
                    assert plan is not None
                    speed = self._launch_speed(
                        piece, plan.strength / PLANNED_STRENGTH_MARGIN, weights
                    )
                    went = speed**2 / (2.0 * BALL_FRICTION_MM_S2)
                    # Aiming 1 mm short of the contact costs a little.
                    self.assertLess(went, travel)
                    self.assertGreater(went, travel - 6.0)

    def test_lighter_pieces_send_the_ball_as_far(self) -> None:
        """Exploratory and planned flicks both allow for the weights (Q124)."""
        piece = Vector2(0.3 - 80.25 / PITCH_LENGTH_MM, 0.5)
        target = Vector2(0.4, 0.5)
        results = []
        for weights in (self.ORIGINAL, (2.8, 1.5), (2.1, 1.5)):
            with patch("sim_ai_brain.PIECE_MASS", weights[0]), patch(
                "sim_ai_brain.BALL_MASS", weights[1]
            ):
                share = launch_share()
                explored = same_travel_strength(0.6, piece, self.BALL)
                planned = _ball_contact_plan(piece, self.BALL, target, [])
            assert planned is not None
            results.append(
                (
                    share,
                    self._launch_speed(piece, explored, weights),
                    # The 2% margin on top counts for a little less.
                    self._launch_speed(
                        piece, planned.strength / PLANNED_STRENGTH_MARGIN, weights
                    ),
                )
            )
        self.assertEqual(results[0][0], 1.0)
        for lighter in results[1:]:
            self.assertLess(lighter[0], 1.0)
            self.assertAlmostEqual(lighter[1], results[0][1], delta=0.01 * lighter[1])
            # The planner aims 1 mm short of the contact, which costs a slower
            # piece a little more of its speed.
            self.assertAlmostEqual(lighter[2], results[0][2], delta=0.02 * lighter[2])

    def test_strength_that_cannot_reach_the_ball_is_left_alone(self) -> None:
        """Too weak to reach the ball stays too weak, not stronger."""
        with patch("sim_ai_brain.BALL_FRICTION_MM_S2", 270.0):
            self.assertEqual(
                same_travel_strength(0.3, Vector2(0.05, 0.5), self.BALL), 0.3
            )

    def test_switched_off_or_capped(self) -> None:
        """The setting off changes nothing; a faster-stopping ball caps at 1."""
        piece = Vector2(0.2, 0.5)
        with patch("sim_ai_brain.BALL_FRICTION_MM_S2", 270.0), patch(
            "sim_ai_brain.EXPLORE_BY_BALL_TRAVEL", False
        ):
            self.assertEqual(same_travel_strength(0.8, piece, self.BALL), 0.8)
        with patch("sim_ai_brain.BALL_FRICTION_MM_S2", 2000.0):
            self.assertEqual(same_travel_strength(1.0, piece, self.BALL), 1.0)


class AdvanceDistanceTests(unittest.TestCase):
    """Check longer advances under the balanced, possession-first rule."""

    def test_team_candidates_offer_short_and_long_advances(self) -> None:
        """A piece behind the ball offers several advance distances."""
        ball = Vector2(0.4, 0.5)
        pieces = [("p1", Vector2(0.37, 0.5), 0)]

        candidates = plan_team_flick_candidates(pieces, ball)
        travels = [
            distance_between_mm(ball, plan.ball_target)
            for plan in candidates
            if plan.action == "advance"
        ]

        self.assertGreaterEqual(len(travels), 3)
        self.assertLess(min(travels), 31.0)
        self.assertGreater(max(travels), 90.0)

    def test_longest_advance_is_offered_first(self) -> None:
        """Among advances, more progress is listed before less."""
        ball = Vector2(0.4, 0.5)
        pieces = [("p1", Vector2(0.37, 0.5), 0)]

        advances = [
            plan
            for plan in plan_team_flick_candidates(pieces, ball)
            if plan.action == "advance"
        ]
        progress = [plan.ball_target.x - ball.x for plan in advances]

        self.assertEqual(progress, sorted(progress, reverse=True))

    def test_a_teams_own_limit_sets_its_longest_advance(self) -> None:
        """Q148: a cautious team is offered 60 mm at most, and a bold one up to 200."""
        ball = Vector2(0.4, 0.5)
        pieces = [("p1", Vector2(0.37, 0.5), 0), ("p2", Vector2(0.33, 0.62), 0)]
        for most_mm, offered in (
            (60.0, (30.0, 60.0)),
            (80.0, (30.0, 60.0, 80.0)),
            (200.0, (30.0, 60.0, 100.0, 150.0, 200.0)),
        ):
            limits = FlickLimits(advance_mm=most_mm)
            self.assertEqual(limits.advance_distances_mm, offered)
            longest = max(
                distance_between_mm(ball, plan.ball_target)
                for plan in plan_team_flick_candidates(pieces, ball, limits=limits)
                if plan.action == "advance"
            )
            with self.subTest(most_mm=most_mm):
                self.assertAlmostEqual(longest, most_mm, delta=0.01)

    def test_no_advance_goes_past_the_balanced_limit(self) -> None:
        """No planned advance moves the ball further than 100 mm."""
        for ball_x in (0.2, 0.4, 0.6, 0.75):
            ball = Vector2(ball_x, 0.45)
            pieces = [
                ("p1", Vector2(ball_x - 0.03, 0.45), 0),
                ("p2", Vector2(ball_x - 0.08, 0.6), 0),
            ]
            for plan in plan_team_flick_candidates(pieces, ball):
                if plan.action != "advance":
                    continue
                with self.subTest(ball_x=ball_x):
                    self.assertLessEqual(
                        distance_between_mm(ball, plan.ball_target),
                        MAX_ADVANCE_MM + 0.001,
                    )
                    self.assertGreaterEqual(plan.ball_target.x, ball.x)

    def test_single_piece_plan_still_prefers_the_weakest_advance(self) -> None:
        """plan_piece_flick keeps choosing the lowest-strength advance."""
        ball = Vector2(0.4, 0.5)

        plan = plan_piece_flick(Vector2(0.37, 0.5), ball)

        self.assertIsNotNone(plan)
        assert plan is not None
        self.assertEqual(plan.action, "advance")
        self.assertLess(distance_between_mm(ball, plan.ball_target), 31.0)

    def test_block_flick_cap_grows_with_distance(self) -> None:
        """The cap is 30% near the ball, 70% far away, linear between (Q68)."""
        self.assertAlmostEqual(block_flick_cap(50.0), 0.3)
        self.assertAlmostEqual(block_flick_cap(100.0), 0.3)
        self.assertAlmostEqual(block_flick_cap(250.0), 0.5)
        self.assertAlmostEqual(block_flick_cap(400.0), 0.7)
        self.assertAlmostEqual(block_flick_cap(900.0), 0.7)

    def test_progress_steps_are_whole_and_capped(self) -> None:
        """Progress counts in 10 mm steps and stops counting at 100 mm."""
        self.assertEqual(progress_steps(35.0), 3)
        self.assertEqual(progress_steps(100.0), 10)
        self.assertEqual(progress_steps(150.0), 10)
        self.assertEqual(progress_steps(-60.0), -6)
        self.assertEqual(progress_steps(150.0, 200.0), 15)
        self.assertEqual(progress_steps(150.0, 60.0), 6)


class BankPassTests(unittest.TestCase):
    """Check bank-pass geometry and that there are no bank shots."""

    def test_touchline_bounce_follows_the_restitution(self) -> None:
        """After the bounce the path is flatter by the wall restitution."""
        ball = Vector2(0.33, 0.25)
        target = Vector2(0.6, 0.25)
        line_mm = BALL_RADIUS_MM

        bounce = bank_bounce_point(ball, target, "y", line_mm)

        self.assertIsNotNone(bounce)
        assert bounce is not None
        self.assertAlmostEqual(bounce.y * PITCH_WIDTH_MM, line_mm)
        in_slope = (ball.y * PITCH_WIDTH_MM - line_mm) / (
            (bounce.x - ball.x) * PITCH_LENGTH_MM
        )
        out_slope = (target.y * PITCH_WIDTH_MM - line_mm) / (
            (target.x - bounce.x) * PITCH_LENGTH_MM
        )
        self.assertAlmostEqual(out_slope, WALL_RESTITUTION * in_slope)

    def test_ball_and_target_on_different_sides_give_no_bounce(self) -> None:
        """A wall between ball and target cannot be used."""
        self.assertIsNone(
            bank_bounce_point(
                Vector2(0.3, 0.4),
                Vector2(0.6, 0.6),
                "y",
                0.5 * PITCH_WIDTH_MM,
            )
        )

    def test_goal_line_bounce_avoids_the_goal_area_span(self) -> None:
        """A goal-line bounce inside the goal-area span is refused."""
        line_mm = PITCH_LENGTH_MM - BALL_RADIUS_MM
        central = bank_bounce_point(
            Vector2(0.8, 0.5),
            Vector2(0.85, 0.5),
            "x",
            line_mm,
        )
        wide = bank_bounce_point(
            Vector2(0.8, 0.1),
            Vector2(0.85, 0.15),
            "x",
            line_mm,
        )

        self.assertIsNone(central)
        self.assertIsNotNone(wide)
        assert wide is not None
        self.assertGreater(
            abs(wide.y - 0.5) * PITCH_WIDTH_MM,
            GOAL_AREA_WIDTH_MM / 2.0,
        )

    def test_own_goal_line_is_never_a_bank_wall(self) -> None:
        """Only the touchlines and the attacked goal line are used."""
        for axis, line_mm in _bank_walls():
            if axis == "x":
                self.assertGreater(line_mm, PITCH_LENGTH_MM / 2.0)

    def test_bank_candidates_are_passes_for_both_teams(self) -> None:
        """Bank candidates are passes, mirrored for the away team."""
        home = bank_pass_candidates(
            [("p1", Vector2(0.30, 0.30), 2), ("p2", Vector2(0.6, 0.25), 0)],
            Vector2(0.33, 0.25),
        )
        away = bank_pass_candidates(
            [("p1", Vector2(0.70, 0.30), 2), ("p2", Vector2(0.4, 0.25), 0)],
            Vector2(0.67, 0.25),
            attack_direction=-1,
        )

        self.assertGreater(len(home), 0)
        self.assertEqual(len(home), len(away))
        for home_plan, away_plan in zip(home, away):
            self.assertEqual(home_plan.action, "pass")
            self.assertTrue(home_plan.bank)
            self.assertEqual(home_plan.receiver_piece_id, "p2")
            self.assertAlmostEqual(home_plan.strength, away_plan.strength)
            self.assertAlmostEqual(
                away_plan.piece_target.x,
                1.0 - home_plan.piece_target.x,
            )

    def test_piece_out_of_touches_offers_no_bank_pass(self) -> None:
        """A piece that has used three touches cannot pass."""
        self.assertEqual(
            bank_pass_candidates(
                [("p1", Vector2(0.30, 0.30), 3), ("p2", Vector2(0.6, 0.25), 0)],
                Vector2(0.33, 0.25),
            ),
            [],
        )

    def test_no_planned_shot_is_banked(self) -> None:
        """Shots are always direct; there are no bank shots."""
        for ball_y in (0.1, 0.3, 0.5, 0.7, 0.9):
            candidates = plan_team_flick_candidates(
                [("p1", Vector2(0.84, ball_y), 0), ("p2", Vector2(0.7, 0.5), 0)],
                Vector2(0.87, ball_y),
            )
            for plan in candidates:
                with self.subTest(ball_y=ball_y):
                    self.assertFalse(plan.bank)


def _segment_crosses_obstacle(
    start: Vector2,
    end: Vector2,
    obstacle: Obstacle,
) -> bool:
    """Return whether a normalized line segment enters an obstacle clearance."""
    for step in range(1, 101):
        fraction = step / 100
        point = Vector2(
            start.x + (end.x - start.x) * fraction,
            start.y + (end.y - start.y) * fraction,
        )
        if obstacle.contains(point, clearance=0.012):
            return True
    return False


class CircleObstacleTests(unittest.TestCase):
    """Check the planner's view of opposing pieces as circles (step 3.5)."""

    CLEARANCE = max(
        PIECE_RADIUS_MM / PITCH_LENGTH_MM,
        BALL_RADIUS_MM / PITCH_WIDTH_MM,
    )

    def test_contains_uses_millimetres_and_the_ball_radius(self) -> None:
        """A point is inside within the piece radius plus the ball radius."""
        circle = CircleObstacle(Vector2(0.5, 0.5))
        reach = (PIECE_RADIUS_MM + BALL_RADIUS_MM) / PITCH_LENGTH_MM

        self.assertTrue(
            circle.contains(Vector2(0.5 + reach * 0.99, 0.5), self.CLEARANCE)
        )
        self.assertFalse(
            circle.contains(Vector2(0.5 + reach * 1.01, 0.5), self.CLEARANCE)
        )

    def test_path_past_a_circle_is_blocked_only_when_close(self) -> None:
        """The exact path check blocks a near pass and allows a wide one."""
        start, end = Vector2(0.3, 0.5), Vector2(0.7, 0.5)
        near = CircleObstacle(Vector2(0.5, 0.5 + 15.0 / PITCH_WIDTH_MM))
        wide = CircleObstacle(Vector2(0.5, 0.5 + 25.0 / PITCH_WIDTH_MM))

        self.assertFalse(_segment_is_clear(start, end, [near], self.CLEARANCE))
        self.assertTrue(_segment_is_clear(start, end, [wide], self.CLEARANCE))

    def test_a_piece_beside_the_start_does_not_block_a_path_away(self) -> None:
        """A circle touching the start is ignored when the path leads away."""
        start = Vector2(0.5, 0.5)
        behind = CircleObstacle(Vector2(0.5 - 19.0 / PITCH_LENGTH_MM, 0.5))

        self.assertTrue(
            _segment_is_clear(start, Vector2(0.6, 0.5), [behind], self.CLEARANCE)
        )
        self.assertFalse(
            _segment_is_clear(start, Vector2(0.4, 0.5), [behind], self.CLEARANCE)
        )

    def test_only_opposing_field_pieces_become_circles(self) -> None:
        """Teammates, goalkeepers and dummies are left out."""
        pieces = [
            Body("home-1", Vector2(0.4, 0.5), PIECE_RADIUS_MM, PIECE_MASS, team=HOME),
            Body("away-1", Vector2(0.6, 0.5), PIECE_RADIUS_MM, PIECE_MASS, team="away"),
            Body(
                "away-gk", Vector2(0.98, 0.5), 10.5, 30.0, team="away",
                movable=False, kind="goalkeeper",
            ),
            Body("dummy-0", Vector2(0.5, 0.2), PIECE_RADIUS_MM, PIECE_MASS,
                 movable=False, kind="dummy"),
        ]

        circles = opposing_piece_circles(pieces, HOME)

        self.assertEqual([circle.body_id for circle in circles], ["away-1"])

    def test_shot_through_an_opposing_piece_is_not_proposed(self) -> None:
        """A centre shot blocked by a piece is replaced by a clear aim."""
        pieces = [("home-1", Vector2(0.82, 0.5), 0)]
        ball = Vector2(0.85, 0.5)
        blocker = CircleObstacle(Vector2(0.97, 0.5))

        plans = plan_team_flick_candidates(pieces, ball, [blocker])

        shots = [plan for plan in plans if plan.action == "shot"]
        self.assertTrue(shots)
        for shot in shots:
            self.assertTrue(
                _segment_is_clear(ball, shot.ball_target, [blocker], self.CLEARANCE)
            )

    def test_circles_are_mirrored_for_the_away_team(self) -> None:
        """An away attack sees the same circle in its mirrored frame."""
        home = plan_team_flick_candidates(
            [("home-1", Vector2(0.82, 0.5), 0)],
            Vector2(0.85, 0.5),
            [CircleObstacle(Vector2(0.92, 0.5))],
        )
        away = plan_team_flick_candidates(
            [("away-1", Vector2(0.18, 0.5), 0)],
            Vector2(0.15, 0.5),
            [CircleObstacle(Vector2(0.08, 0.5))],
            attack_direction=-1,
        )

        self.assertEqual(len(home), len(away))
        for home_plan, away_plan in zip(home, away):
            self.assertAlmostEqual(away_plan.ball_target.x, 1.0 - home_plan.ball_target.x)
            self.assertAlmostEqual(away_plan.ball_target.y, home_plan.ball_target.y)


def _reference_find_path(start, target, obstacles, clearance):
    """The route search as it was before candidate 5, for comparison.

    Args:
        start: Normalized start.
        target: The area to reach.
        obstacles: Rectangles and circles to keep clear of.
        clearance: Extra normalized clearance.

    Returns:
        list[Vector2]: The path, or an empty list.
    """
    columns = 49
    rows = 33
    start_cell = _grid_position(start, columns, rows)
    queue = []
    tie_breaker = count()
    heappush(queue, (0.0, next(tie_breaker), start_cell))
    came_from = {start_cell: None}
    cost_so_far = {start_cell: 0.0}
    goal_cell = None
    neighbor_steps = (
        (-1, 0), (1, 0), (0, -1), (0, 1),
        (-1, -1), (-1, 1), (1, -1), (1, 1),
    )
    while queue:
        _, _, current = heappop(queue)
        current_position = _cell_position(current, columns, rows)
        if target.contains(current_position):
            goal_cell = current
            break
        for delta_x, delta_y in neighbor_steps:
            neighbor = current[0] + delta_x, current[1] + delta_y
            if not (0 <= neighbor[0] < columns and 0 <= neighbor[1] < rows):
                continue
            neighbor_position = _cell_position(neighbor, columns, rows)
            if any(o.contains(neighbor_position, clearance) for o in obstacles):
                continue
            if delta_x and delta_y:
                side_cells = (
                    (current[0] + delta_x, current[1]),
                    (current[0], current[1] + delta_y),
                )
                if any(
                    any(
                        o.contains(_cell_position(side, columns, rows), clearance)
                        for o in obstacles
                    )
                    for side in side_cells
                ):
                    continue
            next_cost = cost_so_far[current] + hypot(
                delta_x / (columns - 1), delta_y / (rows - 1)
            )
            if next_cost >= cost_so_far.get(neighbor, float("inf")):
                continue
            cost_so_far[neighbor] = next_cost
            came_from[neighbor] = current
            heuristic = hypot(
                target.center.x - neighbor_position.x,
                target.center.y - neighbor_position.y,
            )
            heappush(queue, (next_cost + heuristic, next(tie_breaker), neighbor))
    if goal_cell is None:
        return []
    path = []
    cell = goal_cell
    while cell is not None:
        path.append(_cell_position(cell, columns, rows))
        cell = came_from[cell]
    path.reverse()
    return path


class FindPathSpeedTests(unittest.TestCase):
    """The faster route search (candidate 5) finds exactly the same paths."""

    def test_same_paths_as_the_reference_search(self) -> None:
        """Random boards, reachable and walled-in targets, give equal paths."""
        rng = Random(5)
        unreachable = 0
        for case in range(24):
            obstacles = [
                CircleObstacle(Vector2(rng.uniform(0.05, 0.95), rng.uniform(0.05, 0.95)))
                for _ in range(rng.randint(0, 9))
            ]
            if rng.random() < 0.3:
                obstacles.append(
                    Obstacle(
                        Vector2(rng.uniform(0.2, 0.8), rng.uniform(0.2, 0.8)),
                        Vector2(rng.uniform(0.02, 0.2), rng.uniform(0.02, 0.2)),
                    )
                )
            target = TargetArea(
                Vector2(rng.uniform(0.0, 1.0), rng.uniform(0.0, 1.0)),
                rng.choice((0.01, 0.03, 0.06)),
            )
            if case % 4 == 0:
                # Wall the target in, so the search must visit every point.
                obstacles.append(Obstacle(target.center, Vector2(0.3, 0.3)))
            start = Vector2(rng.uniform(0.0, 1.0), rng.uniform(0.0, 1.0))
            expected = _reference_find_path(start, target, obstacles, 0.012)
            unreachable += not expected
            with self.subTest(case=case):
                self.assertEqual(_find_path(start, target, obstacles, 0.012), expected)
        self.assertGreater(unreachable, 3)



class LongPassTests(unittest.TestCase):
    """Check aimed long passes into space on a last touch (Q95 D)."""

    def _pieces(self, passer_touches: int = 2) -> list[tuple[str, Vector2, int]]:
        """Return a passer beside the ball and a teammate far up the pitch."""
        return [
            ("p1", Vector2(0.4578, 0.5403), passer_touches),
            ("p2", Vector2(0.75, 0.3), 0),
        ]

    def test_passes_stop_short_of_the_teammate(self) -> None:
        """Every long pass is aimed to stop on the ball side of the teammate."""
        ball = Vector2(0.5, 0.5)
        plans = long_pass_candidates(self._pieces(), ball)

        self.assertTrue(plans)
        receiver = Vector2(0.75, 0.3)
        gap_mm = hypot(
            (receiver.x - ball.x) * PITCH_LENGTH_MM,
            (receiver.y - ball.y) * PITCH_WIDTH_MM,
        )
        for plan in plans:
            self.assertEqual(plan.action, "pass")
            self.assertEqual(plan.flicking_piece_id, "p1")
            self.assertEqual(plan.receiver_piece_id, "p2")
            short_mm = hypot(
                (plan.ball_target.x - receiver.x) * PITCH_LENGTH_MM,
                (plan.ball_target.y - receiver.y) * PITCH_WIDTH_MM,
            )
            travel_mm = hypot(
                (plan.ball_target.x - ball.x) * PITCH_LENGTH_MM,
                (plan.ball_target.y - ball.y) * PITCH_WIDTH_MM,
            )
            self.assertGreaterEqual(short_mm, 59.0)
            self.assertLessEqual(short_mm, 160.0)
            self.assertLess(travel_mm, gap_mm)

    def test_strength_grows_with_the_distance_and_is_sorted(self) -> None:
        """Passes are listed weakest first; a longer pass needs more strength."""
        plans = long_pass_candidates(self._pieces(), Vector2(0.5, 0.5))
        strengths = [plan.strength for plan in plans]

        self.assertEqual(strengths, sorted(strengths))
        self.assertLess(strengths[-1], 1.0)

    def test_only_a_piece_on_its_last_touch_passes(self) -> None:
        """A piece with two touches left offers no long pass."""
        self.assertEqual(
            long_pass_candidates(self._pieces(passer_touches=0), Vector2(0.5, 0.5)),
            [],
        )

    def test_same_for_both_ends(self) -> None:
        """Mirrored boards give mirrored passes of the same strength."""
        home = long_pass_candidates(self._pieces(), Vector2(0.5, 0.5))
        away = long_pass_candidates(
            [
                ("p1", Vector2(0.5422, 0.5403), 2),
                ("p2", Vector2(0.25, 0.3), 0),
            ],
            Vector2(0.5, 0.5),
        )

        self.assertEqual(len(home), len(away))
        for home_plan, away_plan in zip(home, away):
            self.assertAlmostEqual(home_plan.strength, away_plan.strength)
            self.assertAlmostEqual(
                away_plan.ball_target.x, 1.0 - home_plan.ball_target.x
            )


if __name__ == "__main__":
    unittest.main()
