"""Focused headless tests for the Subbuteo physics engine."""

import unittest
import unittest.mock
from math import hypot
from random import Random

from sim_physics import (
    AWAY,
    HOME,
    BALL_FRICTION_MM_S2,
    BALL_RADIUS_MM,
    GOAL_AREA_WIDTH_MM,
    PENALTY_AREA_WIDTH_MM,
    PIECE_RADIUS_MM,
    PIECE_RESTITUTION,
    PITCH_LENGTH_MM,
    PITCH_WIDTH_MM,
    Body,
    ContactEvent,
    PhysicsWorld,
    Vector2,
    _circles_overlap,
    bodies_overlap,
    goalkeeper_body,
)


def _piece(body_id: str, position: Vector2, team: str = HOME) -> Body:
    """Create a standard movable player piece for collision tests.

    Args:
        body_id: Identifier of the piece.
        position: Normalized position.
        team: Team of the piece.

    Returns:
        Body: The piece.
    """
    return Body(
        body_id=body_id,
        position=position,
        radius_mm=PIECE_RADIUS_MM,
        mass=22.0,
        team=team,
    )


def _reference_collision(first: Body, second: Body) -> bool:
    """Resolve a collision with the original, unoptimised formula.

    Kept as a reference so tests can confirm the optimised
    ``PhysicsWorld._resolve_collision`` gives bit-identical results.

    Args:
        first: One body, changed in place.
        second: The other body, changed in place.

    Returns:
        bool: Whether the two bodies were overlapping.
    """
    first_position = first.position_mm
    second_position = second.position_mm
    offset = first_position - second_position
    distance = offset.length
    minimum_distance = first.radius_mm + second.radius_mm
    if distance >= minimum_distance:
        return False
    normal = offset.normalized()
    if distance == 0:
        normal = Vector2(1.0, 0.0)
    inverse_first = 1.0 / first.mass if first.movable else 0.0
    inverse_second = 1.0 / second.mass if second.movable else 0.0
    inverse_total = inverse_first + inverse_second
    if inverse_total == 0:
        return True
    overlap = minimum_distance - distance
    first_position = first_position + normal * (
        overlap * inverse_first / inverse_total
    )
    second_position = second_position - normal * (
        overlap * inverse_second / inverse_total
    )
    first.position = Vector2(
        first_position.x / PITCH_LENGTH_MM,
        first_position.y / PITCH_WIDTH_MM,
    )
    second.position = Vector2(
        second_position.x / PITCH_LENGTH_MM,
        second_position.y / PITCH_WIDTH_MM,
    )
    relative_velocity = first.velocity - second.velocity
    speed_along_normal = relative_velocity.dot(normal)
    if speed_along_normal >= 0:
        return True
    impulse = -(1.0 + PIECE_RESTITUTION) * speed_along_normal / inverse_total
    impulse_vector = normal * impulse
    if first.movable:
        first.velocity = first.velocity + impulse_vector * inverse_first
    if second.movable:
        second.velocity = second.velocity - impulse_vector * inverse_second
    return True


def _empty_world(ball_position: Vector2) -> PhysicsWorld:
    """Create a physics world without pieces for isolated boundary tests."""
    ball = Body(
        body_id="ball",
        position=ball_position,
        radius_mm=BALL_RADIUS_MM,
        mass=2.7,
        kind="ball",
        friction_mm_s2=0.0,
    )
    return PhysicsWorld([], ball)


class PhysicsWorldTests(unittest.TestCase):
    """Verify collisions, boundary responses, and goal eligibility."""

    def test_touchline_bounce_preserves_possession(self) -> None:
        """A touchline rebound uses wall restitution without changing possession."""
        world = _empty_world(Vector2(0.5, (BALL_RADIUS_MM + 0.1) / PITCH_WIDTH_MM))
        world.ball.velocity = Vector2(0.0, -100.0)
        world.possession = HOME
        world.last_flick_team = HOME

        world.step(1.0 / 60.0)

        self.assertAlmostEqual(world.ball.velocity.y, 65.0)
        self.assertEqual(world.possession, HOME)

    def test_ineligible_goal_mouth_attempt_stops_in_net_and_transfers_possession(
        self,
    ) -> None:
        """An out-of-area attempt enters the net without scoring or rebounding."""
        world = _empty_world(Vector2(1.0 - 0.5 / PITCH_LENGTH_MM, 0.5))
        world.ball.velocity = Vector2(500.0, 0.0)
        world.last_flick_team = HOME
        world._shot_start_x = 0.5

        world.step(1.0 / 60.0)

        self.assertEqual(world.away_score, 0)
        self.assertEqual(world.possession, AWAY)
        self.assertEqual(world.ball_in_net, AWAY)
        self.assertEqual(world.ball.velocity, Vector2(0.0, 0.0))
        self.assertGreater(world.ball.position.x, 1.0)

        ball_position = world.ball.position
        world.step(1.0)

        self.assertEqual(world.ball.position, ball_position)
        self.assertEqual(world.away_score, 0)

    def test_ball_on_shooting_line_is_not_goal_eligible(self) -> None:
        """A ball starting exactly on the shooting line cannot score."""
        world = _empty_world(Vector2(1.0 - 0.5 / PITCH_LENGTH_MM, 0.5))
        world.ball.velocity = Vector2(500.0, 0.0)
        world.last_flick_team = HOME
        world._shot_start_x = 1.0 - 280.0 / PITCH_LENGTH_MM

        world.step(1.0 / 60.0)

        self.assertEqual(world.away_score, 0)
        self.assertEqual(world.possession, AWAY)
        self.assertEqual(world.ball_in_net, AWAY)
        self.assertEqual(world.ball.velocity, Vector2(0.0, 0.0))

    def test_goal_line_within_both_areas_rebounds_and_transfers_possession(
        self,
    ) -> None:
        """A non-mouth contact inside both goal areas transfers possession."""
        y_offset_mm = GOAL_AREA_WIDTH_MM / 3.0
        ball_y = (PITCH_WIDTH_MM / 2.0 + y_offset_mm) / PITCH_WIDTH_MM

        for ball_x, velocity_x, expected_velocity_x in (
            (0.5 / PITCH_LENGTH_MM, -100.0, 65.0),
            (1.0 - 0.5 / PITCH_LENGTH_MM, 100.0, -65.0),
        ):
            with self.subTest(ball_x=ball_x):
                world = _empty_world(Vector2(ball_x, ball_y))
                world.ball.velocity = Vector2(velocity_x, 0.0)
                world.possession = HOME
                world.last_flick_team = HOME

                world.step(1.0 / 60.0)

                self.assertEqual(world.possession, AWAY)
                self.assertAlmostEqual(
                    world.ball.velocity.x,
                    expected_velocity_x,
                )

    def test_goal_line_within_penalty_but_outside_goal_area_retains_possession(
        self,
    ) -> None:
        """The penalty area alone is insufficient to transfer possession."""
        y_offset_mm = (
            GOAL_AREA_WIDTH_MM + PENALTY_AREA_WIDTH_MM
        ) / 4.0
        ball_y = (PITCH_WIDTH_MM / 2.0 + y_offset_mm) / PITCH_WIDTH_MM
        world = _empty_world(
            Vector2(0.5 / PITCH_LENGTH_MM, ball_y)
        )
        world.ball.velocity = Vector2(-100.0, 0.0)
        world.possession = HOME
        world.last_flick_team = HOME

        world.step(1.0 / 60.0)

        self.assertEqual(world.possession, HOME)
        self.assertAlmostEqual(world.ball.velocity.x, 65.0)

    def test_goal_line_outside_both_areas_rebounds_without_possession_transfer(
        self,
    ) -> None:
        """A goal-line contact outside both areas preserves possession."""
        world = _empty_world(Vector2(0.5 / PITCH_LENGTH_MM, 0.2))
        world.ball.velocity = Vector2(-100.0, 0.0)
        world.possession = HOME
        world.last_flick_team = HOME

        world.step(1.0 / 60.0)

        self.assertEqual(world.possession, HOME)
        self.assertAlmostEqual(world.ball.velocity.x, 65.0)

    def test_eligible_shot_scores_and_enters_damped_net(self) -> None:
        """An eligible attempt scores once and enters the goal net."""
        world = _empty_world(Vector2(1.0 - 0.5 / PITCH_LENGTH_MM, 0.5))
        world.ball.velocity = Vector2(500.0, 0.0)
        world.last_flick_team = HOME
        world._shot_start_x = 0.8

        world.step(1.0 / 60.0)

        self.assertEqual(world.home_score, 1)
        self.assertEqual(world.last_goal.scoring_team, HOME)
        self.assertEqual(world.ball_in_net, AWAY)

    def test_ball_back_into_the_net_does_not_score_twice(self) -> None:
        """A scored ball that comes out of the net and goes back in counts once.

        Seen in seed 14 with strong shots (Q97): a hard shot rebounded off
        the back of the net, out past the goal line and back in, and was
        counted as a second goal.
        """
        world = _empty_world(Vector2(1.0 - 0.5 / PITCH_LENGTH_MM, 0.5))
        world.ball.velocity = Vector2(500.0, 0.0)
        world.last_flick_team = HOME
        world._shot_start_x = 0.8
        world.step(1.0 / 60.0)
        self.assertEqual(world.home_score, 1)

        world.ball_in_net = None
        world.ball.position = Vector2(1.0 - 0.5 / PITCH_LENGTH_MM, 0.5)
        world.ball.velocity = Vector2(300.0, 0.0)
        world.step(1.0 / 60.0)

        self.assertEqual(world.home_score, 1)
        self.assertIsNone(world.last_goal)
        self.assertEqual(world.ball_in_net, AWAY)

    def test_goal_net_rebound_is_more_damped_than_pitch_wall(self) -> None:
        """A goal-net back wall uses its lower restitution coefficient."""
        world = _empty_world(
            Vector2(1.0 + 48.9 / PITCH_LENGTH_MM, 0.5)
        )
        world.ball_in_net = AWAY
        world.ball.velocity = Vector2(100.0, 0.0)

        world.step(1.0 / 60.0)

        self.assertAlmostEqual(world.ball.velocity.x, -30.0)

    def test_own_goal_scores_for_opponent(self) -> None:
        """An own goal is credited to the other team from any pitch position."""
        world = _empty_world(Vector2(0.5 / PITCH_LENGTH_MM, 0.5))
        world.ball.velocity = Vector2(-500.0, 0.0)
        world.last_flick_team = HOME
        world._shot_start_x = 0.5

        world.step(1.0 / 60.0)

        self.assertEqual(world.away_score, 1)
        self.assertEqual(world.home_score, 0)

    def test_away_shot_scores_for_away_at_home_goal(self) -> None:
        """A valid shot into the home goal is credited to the away team."""
        world = _empty_world(Vector2(0.5 / PITCH_LENGTH_MM, 0.5))
        world.ball.velocity = Vector2(-500.0, 0.0)
        world.last_flick_team = AWAY
        world._shot_start_x = 0.2

        world.step(1.0 / 60.0)

        self.assertEqual(world.away_score, 1)
        self.assertEqual(world.home_score, 0)
        self.assertEqual(world.last_goal.scoring_team, AWAY)

    def test_piece_collision_transfers_motion_to_ball(self) -> None:
        """A moving field piece transfers momentum to a stationary ball."""
        piece = Body(
            body_id="home-0",
            position=Vector2(0.5, 0.5),
            radius_mm=9.25,
            mass=22.0,
            team=HOME,
            velocity=Vector2(200.0, 0.0),
            friction_mm_s2=0.0,
        )
        ball = Body(
            body_id="ball",
            position=Vector2(0.5 + 20.0 / PITCH_LENGTH_MM, 0.5),
            radius_mm=BALL_RADIUS_MM,
            mass=2.7,
            kind="ball",
            friction_mm_s2=0.0,
        )
        world = PhysicsWorld([piece], ball)

        world.step(1.0 / 120.0)

        self.assertGreater(world.ball.velocity.x, 0.0)
        self.assertIn("home-0", world.last_ball_contacts)

    def test_maximum_strength_piece_flick_travels_about_half_pitch(self) -> None:
        """A freely moving player piece should stop after about 600 mm."""
        piece = Body(
            body_id="home-0",
            position=Vector2(0.25, 0.5),
            radius_mm=9.25,
            mass=22.0,
            team=HOME,
        )
        ball = Body(
            body_id="ball",
            position=Vector2(0.95, 0.5),
            radius_mm=BALL_RADIUS_MM,
            mass=2.7,
            kind="ball",
            friction_mm_s2=0.0,
        )
        world = PhysicsWorld([piece], ball)
        world.flick("home-0", Vector2(-300.0, 0.0))

        for _ in range(200):
            if piece.velocity.length == 0.0:
                break
            world.step(1.0 / 120.0)

        travel_mm = (piece.position.x - 0.25) * PITCH_LENGTH_MM
        self.assertAlmostEqual(travel_mm, 600.0, delta=10.0)

    def test_reset_pieces_restores_positions_without_moving_ball(self) -> None:
        """Reset restores game pieces and leaves the ball where it is."""
        world = PhysicsWorld.demo_match()
        starting_positions = [piece.position for piece in world.pieces]
        world.pieces[0].position = Vector2(0.4, 0.4)
        world.pieces[0].velocity = Vector2(100.0, -50.0)
        world.ball.position = Vector2(0.6, 0.6)

        world.reset_pieces()

        self.assertEqual(
            [piece.position for piece in world.pieces],
            starting_positions,
        )
        self.assertEqual(world.pieces[0].velocity, Vector2(0.0, 0.0))
        self.assertEqual(world.ball.position, Vector2(0.6, 0.6))

    def test_reset_pieces_and_ball_restores_center_restart(self) -> None:
        """Combined reset restores pieces and returns the ball to center."""
        world = PhysicsWorld.demo_match()
        starting_positions = [piece.position for piece in world.pieces]
        world.pieces[0].position = Vector2(0.4, 0.4)
        world.ball.position = Vector2(0.6, 0.6)
        world.ball.velocity = Vector2(120.0, -80.0)
        world.ball_in_net = AWAY
        world.last_flick_team = HOME

        world.reset_pieces_and_ball()

        self.assertEqual(
            [piece.position for piece in world.pieces],
            starting_positions,
        )
        self.assertEqual(world.ball.position, Vector2(0.5, 0.5))
        self.assertEqual(world.ball.velocity, Vector2(0.0, 0.0))
        self.assertIsNone(world.ball_in_net)
        self.assertIsNone(world.last_flick_team)

    def test_firm_flick_sends_ball_about_three_quarters_pitch_length(self) -> None:
        """A full-strength hit should stop the ball near 75% of pitch length."""
        piece = Body(
            body_id="home-0",
            position=Vector2(0.25, 0.5),
            radius_mm=9.25,
            mass=22.0,
            team=HOME,
        )
        ball = Body(
            body_id="ball",
            position=Vector2(0.5, 0.5),
            radius_mm=BALL_RADIUS_MM,
            mass=2.7,
            kind="ball",
            friction_mm_s2=BALL_FRICTION_MM_S2,
        )
        world = PhysicsWorld([piece], ball)
        world.flick("home-0", Vector2(-300.0, 0.0))

        for _ in range(120):
            world.step(1.0 / 120.0)
            if ball.velocity.length > 1.0:
                break

        estimated_stop_distance = (
            ball.velocity.length ** 2 / (2 * BALL_FRICTION_MM_S2)
        )
        self.assertGreaterEqual(estimated_stop_distance, 750.0)
        self.assertLessEqual(estimated_stop_distance, 1050.0)

    def test_piece_to_piece_contact_is_recorded_for_the_step(self) -> None:
        """Pieces that collide are listed, and the record clears next step."""
        first = Body(
            body_id="home-0",
            position=Vector2(0.40, 0.5),
            radius_mm=9.25,
            mass=22.0,
            team=HOME,
        )
        second = Body(
            body_id="away-0",
            position=Vector2(0.40 + 15.0 / PITCH_LENGTH_MM, 0.5),
            radius_mm=9.25,
            mass=22.0,
            team=AWAY,
        )
        ball = Body(
            body_id="ball",
            position=Vector2(0.8, 0.5),
            radius_mm=BALL_RADIUS_MM,
            mass=2.7,
            kind="ball",
        )
        world = PhysicsWorld([first, second], ball)

        world.step(1.0 / 60.0)
        self.assertIn(frozenset(("home-0", "away-0")), world.last_piece_contacts)

        world.step(1.0 / 60.0)
        self.assertEqual(world.last_piece_contacts, set())

    def test_clone_evolves_independently_of_the_original(self) -> None:
        """Flicking and stepping a clone leaves the original world unchanged."""
        piece = Body(
            body_id="home-0",
            position=Vector2(0.45, 0.5),
            radius_mm=9.25,
            mass=22.0,
            team=HOME,
        )
        ball = Body(
            body_id="ball",
            position=Vector2(0.5, 0.5),
            radius_mm=BALL_RADIUS_MM,
            mass=2.7,
            kind="ball",
            friction_mm_s2=BALL_FRICTION_MM_S2,
        )
        world = PhysicsWorld([piece], ball)
        clone = world.clone()

        clone.flick("home-0", Vector2(-200.0, 0.0))
        for _ in range(120):
            clone.step(1.0 / 60.0)

        self.assertEqual(world.pieces[0].position, Vector2(0.45, 0.5))
        self.assertEqual(world.ball.position, Vector2(0.5, 0.5))
        self.assertIsNone(world.possession)
        self.assertNotEqual(clone.ball.position, world.ball.position)
        self.assertEqual(clone.last_flick_team, HOME)
        self.assertIsNone(world.last_flick_team)
        self.assertIsNot(clone.pieces[0], world.pieces[0])
        self.assertIsNot(clone.last_ball_contacts, world.last_ball_contacts)

    def test_clone_preserves_scores_and_goal_state(self) -> None:
        """A clone starts with the same score, possession and net state."""
        world = _empty_world(Vector2(0.5, 0.5))
        world.home_score = 2
        world.away_score = 1
        world.possession = AWAY
        world.ball_in_net = "away"
        world.last_flick_team = HOME

        clone = world.clone()

        self.assertEqual(
            (
                clone.home_score,
                clone.away_score,
                clone.possession,
                clone.ball_in_net,
                clone.last_flick_team,
            ),
            (2, 1, AWAY, "away", HOME),
        )


class FastCollisionTests(unittest.TestCase):
    """Verify that the faster collision checks give the original results."""

    def test_overlap_check_matches_full_distance_test(self) -> None:
        """The axis early exit agrees with a plain distance test everywhere."""
        centre = Vector2(0.5, 0.5)
        for dx_mm in (-25.0, -18.6, -18.5, -13.1, -5.0, 0.0, 9.0, 13.1, 18.5, 30.0):
            for dy_mm in (-25.0, -18.5, -13.1, 0.0, 4.0, 13.1, 18.4, 40.0):
                other = Vector2(
                    0.5 + dx_mm / PITCH_LENGTH_MM,
                    0.5 + dy_mm / PITCH_WIDTH_MM,
                )
                first = _piece("a", centre)
                second = _piece("b", other)
                expected = (
                    hypot(
                        first.position_mm.x - second.position_mm.x,
                        first.position_mm.y - second.position_mm.y,
                    )
                    < 2.0 * PIECE_RADIUS_MM
                )
                with self.subTest(dx_mm=dx_mm, dy_mm=dy_mm):
                    self.assertEqual(_circles_overlap(first, second), expected)

    def test_diagonal_near_miss_is_not_a_contact(self) -> None:
        """Pieces close on each axis but apart overall do not touch."""
        first = _piece("home-0", Vector2(0.4, 0.5))
        second = _piece(
            "away-0",
            Vector2(0.4 + 14.0 / PITCH_LENGTH_MM, 0.5 + 14.0 / PITCH_WIDTH_MM),
            AWAY,
        )
        ball = Body("ball", Vector2(0.8, 0.5), BALL_RADIUS_MM, 2.7, kind="ball")
        world = PhysicsWorld([first, second], ball)

        world.step(1.0 / 60.0)

        self.assertEqual(world.last_piece_contacts, set())
        self.assertEqual(first.position, Vector2(0.4, 0.5))

    def test_resting_overlapping_pieces_are_still_pushed_apart(self) -> None:
        """Pieces at rest that overlap are separated and reported as touching."""
        first = _piece("home-0", Vector2(0.4, 0.5))
        second = _piece("home-1", Vector2(0.4 + 10.0 / PITCH_LENGTH_MM, 0.5))
        ball = Body("ball", Vector2(0.8, 0.5), BALL_RADIUS_MM, 2.7, kind="ball")
        world = PhysicsWorld([first, second], ball)

        world.step(1.0 / 60.0)

        self.assertIn(frozenset(("home-0", "home-1")), world.last_piece_contacts)
        self.assertGreaterEqual(
            hypot(
                first.position_mm.x - second.position_mm.x,
                first.position_mm.y - second.position_mm.y,
            ),
            2.0 * PIECE_RADIUS_MM - 1e-9,
        )

    def test_resting_body_is_left_unchanged(self) -> None:
        """A step leaves the position and velocity of a resting body alone."""
        piece = _piece("home-0", Vector2(0.3, 0.3))
        ball = Body("ball", Vector2(0.8, 0.5), BALL_RADIUS_MM, 2.7, kind="ball")
        world = PhysicsWorld([piece], ball)

        world.step(1.0)

        self.assertEqual(piece.position, Vector2(0.3, 0.3))
        self.assertEqual(piece.velocity, Vector2(0.0, 0.0))
        self.assertEqual(ball.position, Vector2(0.8, 0.5))

    def test_collision_response_matches_original_formula(self) -> None:
        """Random close pairs give bit-identical results to the old formula."""
        generator = Random(7)
        for case in range(300):
            first_position = Vector2(
                generator.uniform(0.3, 0.7), generator.uniform(0.3, 0.7)
            )
            offset_mm = generator.uniform(0.0, 25.0)
            angle = generator.uniform(-3.2, 3.2)
            second_position = Vector2(
                first_position.x
                + offset_mm * generator.choice((-1.0, 1.0)) * abs(angle) / 3.2
                / PITCH_LENGTH_MM,
                first_position.y + offset_mm * angle / 3.2 / PITCH_WIDTH_MM,
            )
            velocities = [
                Vector2(generator.uniform(-800, 800), generator.uniform(-800, 800))
                for _ in range(2)
            ]
            second_movable = generator.random() > 0.2
            fast = [
                _piece("a", first_position),
                Body("b", second_position, BALL_RADIUS_MM, 2.7,
                     movable=second_movable, kind="ball"),
            ]
            slow = [
                _piece("a", first_position),
                Body("b", second_position, BALL_RADIUS_MM, 2.7,
                     movable=second_movable, kind="ball"),
            ]
            for body, velocity in zip(fast + slow, velocities * 2):
                body.velocity = velocity

            fast_result = PhysicsWorld._resolve_collision(*fast)
            slow_result = _reference_collision(*slow)

            with self.subTest(case=case):
                self.assertEqual(fast_result, slow_result)
                for fast_body, slow_body in zip(fast, slow):
                    self.assertEqual(fast_body.position, slow_body.position)
                    self.assertEqual(fast_body.velocity, slow_body.velocity)


class SnapshotTests(unittest.TestCase):
    """Verify saving and putting back the board."""

    def _world(self) -> PhysicsWorld:
        """Return a world with one home piece, one away piece and a ball."""
        return PhysicsWorld(
            [
                _piece("home-0", Vector2(0.4, 0.5)),
                _piece("away-0", Vector2(0.6, 0.5), AWAY),
            ],
            Body("ball", Vector2(0.5, 0.5), BALL_RADIUS_MM, 2.7, kind="ball"),
        )

    def test_restore_puts_every_body_and_state_back(self) -> None:
        """After a flick and some steps, restore returns the saved board."""
        world = self._world()
        world.possession = HOME
        saved = world.snapshot()

        world.flick("away-0", Vector2(200.0, 0.0))
        for _ in range(30):
            world.step(1.0 / 60.0)
        world.home_score = 3
        world.restore(saved)

        self.assertEqual(world.pieces[1].position, Vector2(0.6, 0.5))
        self.assertEqual(world.ball.position, Vector2(0.5, 0.5))
        self.assertEqual(world.ball.velocity, Vector2(0.0, 0.0))
        self.assertEqual(world.possession, HOME)
        self.assertIsNone(world.last_flick_team)
        self.assertEqual(world.home_score, 0)

    def test_restore_without_bodies_keeps_the_moved_piece(self) -> None:
        """Only possession and flick state come back; the piece stays moved."""
        world = self._world()
        world.possession = HOME
        saved = world.snapshot()

        world.flick("away-0", Vector2(50.0, 0.0))
        for _ in range(60):
            world.step(1.0 / 60.0)
        moved = world.pieces[1].position
        world.restore(saved, include_bodies=False)

        self.assertEqual(world.pieces[1].position, moved)
        self.assertNotEqual(moved, Vector2(0.6, 0.5))
        self.assertEqual(world.possession, HOME)
        self.assertIsNone(world.last_flick_team)


class ContactLogTests(unittest.TestCase):
    """Verify the ordered contact log and its same-moment tie-break."""

    def test_contacts_are_logged_in_the_order_they_happen(self) -> None:
        """A piece that hits a teammate and then the ball logs both in order."""
        flicker = _piece("home-0", Vector2(0.40, 0.5))
        teammate = _piece("home-1", Vector2(0.40 + 30.0 / PITCH_LENGTH_MM, 0.5))
        ball = Body(
            "ball",
            Vector2(0.40 + 60.0 / PITCH_LENGTH_MM, 0.5),
            BALL_RADIUS_MM,
            2.7,
            kind="ball",
        )
        world = PhysicsWorld([flicker, teammate], ball)
        world.flick("home-0", Vector2(-150.0, 0.0))

        log = []
        for _ in range(60):
            world.step(1.0 / 60.0)
            log.extend(world.contact_log)

        first_piece_contact = next(
            contact for contact in log if contact.involves("home-0")
        )
        self.assertEqual(first_piece_contact.other("home-0"), "home-1")
        self.assertEqual(first_piece_contact.kind, "piece")
        ball_contacts = [contact for contact in log if contact.kind == "ball"]
        self.assertTrue(ball_contacts)
        self.assertLess(first_piece_contact.time_s, ball_contacts[0].time_s)
        self.assertEqual(
            [contact.time_s for contact in log],
            sorted(contact.time_s for contact in log),
        )

    def test_defending_touch_is_listed_first_in_the_same_sub_step(self) -> None:
        """When two contacts happen at once, the defending piece's comes first."""
        attacker = _piece("home-0", Vector2(0.5 - 15.0 / PITCH_LENGTH_MM, 0.5))
        defender = _piece(
            "away-0", Vector2(0.5 + 15.0 / PITCH_LENGTH_MM, 0.5), AWAY
        )
        ball = Body("ball", Vector2(0.5, 0.5), BALL_RADIUS_MM, 2.7, kind="ball")
        world = PhysicsWorld([attacker, defender], ball)
        world.last_flick_team = HOME

        world.step(1.0 / 120.0)

        ball_contacts = [c for c in world.contact_log if c.kind == "ball"]
        self.assertEqual(
            [contact.first_id for contact in ball_contacts],
            ["away-0", "home-0"],
        )
        self.assertEqual(ball_contacts[0].time_s, ball_contacts[1].time_s)

    def test_log_clears_each_step_and_clock_advances(self) -> None:
        """Each step starts a new log, and world time keeps counting."""
        first = _piece("home-0", Vector2(0.4, 0.5))
        second = _piece("away-0", Vector2(0.4 + 15.0 / PITCH_LENGTH_MM, 0.5), AWAY)
        ball = Body("ball", Vector2(0.8, 0.5), BALL_RADIUS_MM, 2.7, kind="ball")
        world = PhysicsWorld([first, second], ball)

        world.step(1.0 / 60.0)
        self.assertEqual(len(world.contact_log), 1)
        self.assertEqual(world.contact_log[0].kind, "piece")

        world.step(1.0 / 60.0)
        self.assertEqual(world.contact_log, [])
        self.assertAlmostEqual(world.time_s, 2.0 / 60.0)

    def test_clone_copies_log_and_clock_independently(self) -> None:
        """A clone starts with the same log and time, and steps on its own."""
        first = _piece("home-0", Vector2(0.4, 0.5))
        second = _piece("away-0", Vector2(0.4 + 15.0 / PITCH_LENGTH_MM, 0.5), AWAY)
        ball = Body("ball", Vector2(0.8, 0.5), BALL_RADIUS_MM, 2.7, kind="ball")
        world = PhysicsWorld([first, second], ball)
        world.step(1.0 / 60.0)

        clone = world.clone()
        self.assertEqual(clone.contact_log, world.contact_log)
        self.assertEqual(clone.time_s, world.time_s)
        clone.step(1.0 / 60.0)
        self.assertEqual(len(world.contact_log), 1)
        self.assertGreater(clone.time_s, world.time_s)

    def test_contact_other_rejects_an_unrelated_body(self) -> None:
        """Asking for the partner of a body not in the contact is an error."""
        first = _piece("home-0", Vector2(0.4, 0.5))
        second = _piece("away-0", Vector2(0.4 + 15.0 / PITCH_LENGTH_MM, 0.5), AWAY)
        ball = Body("ball", Vector2(0.8, 0.5), BALL_RADIUS_MM, 2.7, kind="ball")
        world = PhysicsWorld([first, second], ball)
        world.step(1.0 / 60.0)

        with self.assertRaises(ValueError):
            world.contact_log[0].other("ball")


class _ReferenceStepWorld(PhysicsWorld):
    """A world whose sub-step uses the pair loop from before candidate 5.

    Every pair is passed to the full collision checks, with no quick
    "too far apart" test first, so tests can confirm the faster loop gives
    bit-identical results.
    """

    def _step_once(self, elapsed_seconds: float) -> None:
        """Advance one sub-step exactly as before candidate 5.

        Args:
            elapsed_seconds: Length of the sub-step in seconds.
        """
        self.time_s += elapsed_seconds
        time_s = self.time_s
        step_contacts = []
        ball = self.ball
        for body in (*self.pieces, ball):
            velocity = body.velocity
            if velocity.x != 0.0 or velocity.y != 0.0:
                if not body.movable:
                    self._slide_kinematic(body, elapsed_seconds)
                    continue
                body.position = Vector2(
                    body.position.x
                    + body.velocity.x * elapsed_seconds / PITCH_LENGTH_MM,
                    body.position.y
                    + body.velocity.y * elapsed_seconds / PITCH_WIDTH_MM,
                )
                body.velocity = self._apply_friction(
                    body.velocity,
                    body.friction_mm_s2 * elapsed_seconds,
                )
        pieces = self.pieces
        for index, first in enumerate(pieces):
            for second in pieces[index + 1 :]:
                if self._resolve_collision(first, second):
                    self.last_piece_contacts.add(
                        frozenset((first.body_id, second.body_id))
                    )
                    step_contacts.append(
                        ContactEvent(time_s, first.body_id, second.body_id, "piece")
                    )
            if bodies_overlap(first, ball):
                self.last_ball_contacts.add(first.body_id)
                step_contacts.append(
                    ContactEvent(time_s, first.body_id, ball.body_id, "ball")
                )
            self._resolve_collision(first, ball)
        if step_contacts:
            if len(step_contacts) > 1:
                step_contacts.sort(key=self._defending_contact_rank)
            self.contact_log.extend(step_contacts)
        for piece in self.pieces:
            self._resolve_field_boundaries(piece)
        self._resolve_ball_boundaries()


def _crowded_world(rng: Random, world_class: type) -> PhysicsWorld:
    """Build a random crowded board with both goalkeepers.

    Args:
        rng: Seeded generator; the same draws give the same board.
        world_class: ``PhysicsWorld`` or the reference world.

    Returns:
        PhysicsWorld: Ten pieces packed near one goal, both keepers and the
            ball, with several pieces and the ball already moving.
    """
    pieces = []
    for index in range(10):
        team = HOME if index < 5 else AWAY
        position = Vector2(rng.uniform(0.80, 0.99), rng.uniform(0.35, 0.65))
        piece = _piece(f"{team}-{index}", position, team)
        if rng.random() < 0.4:
            piece.velocity = Vector2(rng.uniform(-900, 900), rng.uniform(-900, 900))
        pieces.append(piece)
    keeper_home = goalkeeper_body(HOME)
    keeper_away = goalkeeper_body(AWAY, rng.uniform(0.45, 0.55))
    if rng.random() < 0.5:
        keeper_away.velocity = Vector2(0.0, rng.choice((-300.0, 300.0)))
        keeper_away.slide_stop_y = 0.5 + rng.uniform(-0.06, 0.06)
    pieces.extend((keeper_home, keeper_away))
    ball = Body(
        "ball",
        Vector2(rng.uniform(0.85, 0.99), rng.uniform(0.4, 0.6)),
        BALL_RADIUS_MM,
        2.7,
        kind="ball",
        friction_mm_s2=BALL_FRICTION_MM_S2,
    )
    ball.velocity = Vector2(rng.uniform(-1500, 1500), rng.uniform(-1500, 1500))
    world = world_class(pieces, ball)
    world.last_flick_team = HOME
    return world


def _state(world: PhysicsWorld) -> tuple:
    """Return every body's exact position and velocity, and the contacts."""
    return (
        tuple(
            (body.body_id, body.position, body.velocity)
            for body in (*world.pieces, world.ball)
        ),
        tuple(world.contact_log),
        frozenset(world.last_piece_contacts),
        frozenset(world.last_ball_contacts),
        world.home_score if hasattr(world, "home_score") else None,
    )


class FastPairLoopTests(unittest.TestCase):
    """The sub-step's quick pair test (candidate 5) changes no result."""

    def test_crowded_boards_match_the_reference_loop(self) -> None:
        """Positions, velocities and contacts agree bit for bit every frame."""
        for seed in range(25):
            fast = _crowded_world(Random(seed), PhysicsWorld)
            reference = _crowded_world(Random(seed), _ReferenceStepWorld)
            with self.subTest(seed=seed):
                for frame in range(240):
                    fast.step(1.0 / 60.0)
                    reference.step(1.0 / 60.0)
                    self.assertEqual(_state(fast), _state(reference), frame)


class GoalLineHoldTests(unittest.TestCase):
    """Q103: the goal line holds a ball past its limit, outside the mouth."""

    def _ball_past_line(self, x_mm: float, y_mm: float) -> PhysicsWorld:
        """Return a world with the ball at rest at a point in mm."""
        world = _empty_world(
            Vector2(x_mm / PITCH_LENGTH_MM, y_mm / PITCH_WIDTH_MM)
        )
        world.possession = HOME
        return world

    def test_ball_at_rest_past_the_line_is_put_back(self) -> None:
        """Both goal lines, inside the goal-area span: back on the limit."""
        for x_mm, limit_mm in ((8.0, BALL_RADIUS_MM),
                               (1192.0, PITCH_LENGTH_MM - BALL_RADIUS_MM)):
            world = self._ball_past_line(x_mm, 470.0)
            with unittest.mock.patch("sim_physics.GOAL_LINE_HOLDS_BALL", True):
                world.step(1.0 / 60.0)
            self.assertAlmostEqual(
                world.ball.position.x * PITCH_LENGTH_MM, limit_mm, places=6
            )
            self.assertEqual(world.ball.velocity.x, 0.0)
            self.assertEqual(world.possession, HOME)

    def test_ball_rolling_along_the_line_is_held_without_a_bounce(self) -> None:
        """A ball moving along the line keeps its speed along the line."""
        world = self._ball_past_line(9.0, 600.0)
        world.ball.velocity = Vector2(0.0, 200.0)
        with unittest.mock.patch("sim_physics.GOAL_LINE_HOLDS_BALL", True):
            world.step(1.0 / 60.0)
        self.assertAlmostEqual(
            world.ball.position.x * PITCH_LENGTH_MM, BALL_RADIUS_MM, places=6
        )
        self.assertEqual(world.ball.velocity.x, 0.0)
        self.assertGreater(world.ball.velocity.y, 0.0)

    def test_goal_mouth_and_switched_off_are_unchanged(self) -> None:
        """In the goal mouth, or with the setting off, the ball stays put."""
        world = self._ball_past_line(8.0, 400.0)
        with unittest.mock.patch("sim_physics.GOAL_LINE_HOLDS_BALL", True):
            world.step(1.0 / 60.0)
        self.assertAlmostEqual(world.ball.position.x * PITCH_LENGTH_MM, 8.0)
        world = self._ball_past_line(8.0, 470.0)
        with unittest.mock.patch("sim_physics.GOAL_LINE_HOLDS_BALL", False):
            world.step(1.0 / 60.0)
        self.assertAlmostEqual(world.ball.position.x * PITCH_LENGTH_MM, 8.0)


if __name__ == "__main__":
    unittest.main()
