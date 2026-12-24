"""Tests for the contact-to-contact engine and how the board uses it."""

import unittest
from math import atan2, cos, degrees, hypot, inf, pi, radians, sin, sqrt
from random import Random
from unittest.mock import patch

import sim_physics
from sim_ai_flick import flick_toward_target
from sim_motion import (
    MIN_PARTING_MM_S,
    Mover,
    distance_to_box,
    distance_to_circle,
    meeting_time,
    travel_time,
)
from sim_physics import (
    AWAY,
    BALL_FRICTION_MM_S2,
    BALL_RADIUS_MM,
    GOALPOST_RADIUS_MM,
    HOME,
    WALL_RESTITUTION,
    PIECE_FRICTION_MM_S2,
    PIECE_RADIUS_MM,
    PIECE_RESTITUTION,
    PITCH_LENGTH_MM,
    PITCH_WIDTH_MM,
    Body,
    PhysicsWorld,
    Vector2,
    bodies_overlap,
    goalkeeper_body,
    PIECE_MASS,
    BALL_MASS,
)



def mm(x: float, y: float) -> Vector2:
    """Return a normalized position from millimetres."""
    return Vector2(x / PITCH_LENGTH_MM, y / PITCH_WIDTH_MM)


def piece(body_id: str, x: float, y: float, team: str = HOME) -> Body:
    """Return a field piece at a position in mm."""
    return Body(body_id, mm(x, y), PIECE_RADIUS_MM, PIECE_MASS, team=team)


def ball_at(x: float, y: float) -> Body:
    """Return a ball at a position in mm."""
    return Body(
        "ball", mm(x, y), BALL_RADIUS_MM, BALL_MASS,
        kind="ball", friction_mm_s2=BALL_FRICTION_MM_S2,
    )


def crowded_world(seed: int, pieces_per_side: int = 5) -> PhysicsWorld:
    """Return a random crowded board near one goal, with much of it moving.

    Args:
        seed: The same seed gives the same board.
        pieces_per_side: Field pieces per team.

    Returns:
        PhysicsWorld: The board, with both goalkeepers, some of whose bodies
            start out overlapping. None starts beside or behind the keeper,
            where there is too little room for a piece to stand.
    """
    rng = Random(seed)
    bodies = []
    for index in range(2 * pieces_per_side):
        team = HOME if index < pieces_per_side else AWAY
        body = piece(
            f"{team}-{index}", rng.uniform(950, 1160), rng.uniform(250, 550), team
        )
        if rng.random() < 0.4:
            body.velocity = Vector2(rng.uniform(-900, 900), rng.uniform(-900, 900))
        bodies.append(body)
    keeper = goalkeeper_body(AWAY, rng.uniform(0.45, 0.55))
    if rng.random() < 0.5:
        keeper.velocity = Vector2(0.0, rng.choice((-300.0, 300.0)))
        keeper.slide_stop_y = 0.5 + rng.uniform(-0.06, 0.06)
    bodies.extend((goalkeeper_body(HOME), keeper))
    ball = ball_at(rng.uniform(1000, 1160), rng.uniform(320, 480))
    ball.velocity = Vector2(rng.uniform(-1500, 1500), rng.uniform(-1500, 1500))
    world = PhysicsWorld(bodies, ball)
    world.last_flick_team = HOME
    world.possession = HOME
    world._shot_start_x = 0.9
    return world


def settle(world: PhysicsWorld) -> None:
    """Run a board to rest, carrying on after a goal.

    Args:
        world: The board, changed in place.

    Raises:
        AssertionError: If it is still moving after several runs.
    """
    for _ in range(6):
        if world.run_until_settled():
            return
    raise AssertionError("The board never settles.")


def exact_state(world: PhysicsWorld) -> tuple:
    """Return the settled board and rulings, for exact comparison."""
    return (
        tuple((b.body_id, b.position, b.velocity) for b in (*world.pieces, world.ball)),
        world.home_score,
        world.away_score,
        world.possession,
        world.ball_in_net,
    )


def moving_energy(world: PhysicsWorld) -> float:
    """Return the kinetic energy of everything that can be pushed."""
    return sum(
        body.mass * body.velocity.length**2 / 2.0
        for body in (*world.pieces, world.ball)
        if body.movable
    )


class FormulaTests(unittest.TestCase):
    """The basic distance and time formulas."""

    def test_travel_time_matches_steady_slowing(self) -> None:
        """Covering a distance takes the time the equations of motion give."""
        time = travel_time(200.0, 800.0, 900.0)
        self.assertAlmostEqual(800.0 * time - 450.0 * time * time, 200.0)
        self.assertEqual(travel_time(400.0, 800.0, 900.0), inf)
        self.assertAlmostEqual(travel_time(50.0, 100.0, 0.0), 0.5)
        self.assertEqual(travel_time(-1.0, 100.0, 900.0), 0.0)

    def test_distance_to_a_circle(self) -> None:
        """Head on, off centre, passing by and moving away."""
        self.assertAlmostEqual(distance_to_circle(0, 0, 1, 0, 100, 0, 20), 80.0)
        self.assertAlmostEqual(distance_to_circle(0, 0, 1, 0, 100, 12, 20), 84.0)
        self.assertEqual(distance_to_circle(0, 0, 1, 0, 100, 21, 20), inf)
        self.assertEqual(distance_to_circle(0, 0, -1, 0, 100, 0, 20), inf)

    def test_distance_to_a_goalkeeper(self) -> None:
        """Its flat face, its rounded corner, and a miss."""
        self.assertAlmostEqual(distance_to_box(-50, 3, 1, 0, 4, 10.5, 11), 35.0)
        corner = distance_to_box(-50, 17.1, 1, 0, 4, 10.5, 11)
        self.assertAlmostEqual(corner, 50.0 - 4.0 - (11.0**2 - 6.6**2) ** 0.5)
        self.assertEqual(distance_to_box(-50, 21.6, 1, 0, 4, 10.5, 11), inf)

    def test_a_ball_beside_the_keepers_centre_still_clips_it(self) -> None:
        """Moving away from its centre does not mean moving away from it.

        Found against the fine reference: the ball had a 0.9 mm gap to the
        front face and was past the centre, but drifting inward.
        """
        length = hypot(115.0, 485.0)
        distance = distance_to_box(
            15.885, -5.79, -115.0 / length, -485.0 / length, 4.0, 10.5, 11.0
        )
        self.assertAlmostEqual(distance, 0.885 * length / 115.0)

    def test_meeting_time_never_misses_a_graze(self) -> None:
        """Random slides against dense sampling, from head on to grazing."""
        rng = Random(3)
        hits = 0
        for case in range(1500):
            reach = rng.choice((18.5, 20.25))
            gap = 10.0 ** rng.uniform(-6.0, 2.3)
            angle = rng.uniform(0.0, 2.0 * pi)
            px, py = (reach + gap) * cos(angle), (reach + gap) * sin(angle)
            slides = []
            for _ in range(2):
                speed, way = rng.uniform(20.0, 1600.0), rng.uniform(0.0, 2.0 * pi)
                slowing = rng.choice((900.0, 1200.0))
                slides.append((speed, cos(way), sin(way), slowing))
            (s1, x1, y1, a1), (s2, x2, y2, a2) = slides
            vx, vy = s1 * x1 - s2 * x2, s1 * y1 - s2 * y2
            ax, ay = (a2 * x2 - a1 * x1) / 2.0, (a2 * y2 - a1 * y1) / 2.0
            horizon = min(s1 / a1, s2 / a2)
            found = meeting_time(px, py, vx, vy, ax, ay, reach, horizon)

            def gap_at(time: float) -> float:
                """Return the gap between the two at a time."""
                return (
                    hypot(px + time * (vx + time * ax), py + time * (vy + time * ay))
                    - reach
                )

            with self.subTest(case=case):
                if found != inf:
                    hits += 1
                    self.assertAlmostEqual(gap_at(found), 0.0, places=6)
                end = min(found, horizon)
                self.assertGreater(
                    min(gap_at(end * k / 200) for k in range(1, 201)), -1e-6
                )
        self.assertGreater(hits, 300)

    def test_a_slide_is_read_without_changing_it(self) -> None:
        """Position and velocity follow the formula and end at rest."""
        mover = Mover(100.0, 100.0, 300.0, 400.0, 11.0, 1.0, 1000.0)
        self.assertEqual(mover.velocity_at(0.5), (0.0, 0.0))
        x, y = mover.position_at(9.0)
        self.assertAlmostEqual(hypot(x - 100.0, y - 100.0), 125.0)
        self.assertEqual((mover.x, mover.y, mover.speed), (100.0, 100.0, 500.0))


class ContactTests(unittest.TestCase):
    """What a single contact does."""

    def test_ball_leaves_along_the_line_between_centres(self) -> None:
        """At any cut angle and strength the ball goes where it is aimed."""
        reach = PIECE_RADIUS_MM + BALL_RADIUS_MM
        for cut in (0.0, 15.0, 30.0, 45.0, 60.0, 75.0):
            for strength in (0.4, 0.7, 1.0):
                # Aim the piece at the spot where it would touch the ball so
                # as to send it straight up the pitch.
                spot = (600.0 - reach, 400.0)
                start = (
                    spot[0] - 60.0 * cos(radians(cut)),
                    spot[1] - 60.0 * sin(radians(cut)),
                )
                world = PhysicsWorld([piece("home-1", *start)], ball_at(600.0, 400.0))
                flick_toward_target(world, "home-1", mm(*spot), strength)
                for _ in range(120):
                    world.step(1.0 / 60.0)
                    if world.last_ball_contacts:
                        break
                velocity = world.ball.velocity
                with self.subTest(cut=cut, strength=strength):
                    self.assertAlmostEqual(
                        degrees(atan2(velocity.y, velocity.x)), 0.0, places=4
                    )

    def test_head_on_contact_keeps_momentum_and_restitution(self) -> None:
        """The usual two equations for a collision hold."""
        world = PhysicsWorld([piece("home-1", 500.0, 400.0)], ball_at(530.0, 400.0))
        world.flick("home-1", Vector2(-200.0, 0.0))
        arrival = (800.0**2 - 2.0 * PIECE_FRICTION_MM_S2 * (30.0 - 20.25)) ** 0.5
        for _ in range(5000):
            world.step(1e-4)
            if world.contact_log:
                break
        mover, ball = world.pieces[0].velocity.x, world.ball.velocity.x
        self.assertAlmostEqual(
            PIECE_MASS * mover + BALL_MASS * ball, PIECE_MASS * arrival, delta=5.0
        )
        self.assertAlmostEqual(ball - mover, PIECE_RESTITUTION * arrival, delta=0.1)

    def test_contact_records_where_the_ball_was(self) -> None:
        """A long step still says where the ball was when it was touched."""
        world = PhysicsWorld(
            [piece("home-1", 500.0, 400.0), piece("home-2", 700.0, 400.0)],
            ball_at(530.0, 400.0),
        )
        world.flick("home-1", Vector2(-200.0, 0.0))
        world.run_until_settled()
        first, second = world.contact_log[:2]
        self.assertEqual((first.first_id, second.first_id), ("home-1", "home-2"))
        assert first.ball_position is not None and second.ball_position is not None
        self.assertAlmostEqual(first.ball_position.x * PITCH_LENGTH_MM, 530.0)
        self.assertAlmostEqual(second.ball_position.x * PITCH_LENGTH_MM, 679.75)

    def test_a_ball_pinned_against_a_wall_comes_to_rest(self) -> None:
        """A piece driving the ball into a wall settles in a few contacts."""
        world = PhysicsWorld([piece("home-1", 600.0, 60.0)], ball_at(600.0, 12.0))
        world.flick("home-1", Vector2(0.0, 300.0))
        self.assertTrue(world.run_until_settled())
        self.assertLess(len(world.contact_log), 40)
        self.assertGreaterEqual(world.ball.position.y * PITCH_WIDTH_MM, 11.0 - 1e-6)

    def test_bodies_part_after_the_gentlest_touch(self) -> None:
        """The smallest parting speed leaves a gap too small to see."""
        self.assertLess(MIN_PARTING_MM_S**2 / (2.0 * BALL_FRICTION_MM_S2), 0.02)


class GoalMouthTests(unittest.TestCase):
    """The goal line, the goal mouth and the net as one connected shape."""

    def _shot(self, x: float, y: float, vx: float, vy: float) -> PhysicsWorld:
        """Return a world with only a moving ball, shot by home from close in."""
        world = PhysicsWorld([], ball_at(x, y))
        world.ball.velocity = Vector2(vx, vy)
        world.last_flick_team = world.possession = HOME
        world._shot_start_x = 0.9
        return world

    def test_ball_in_the_mouth_rebounds_off_the_inside_of_the_post(self) -> None:
        """It cannot slide out sideways through the post."""
        world = self._shot(1199.0, 440.0, 0.0, 400.0)
        world.step(0.03)
        self.assertLess(world.ball.velocity.y, 0.0)
        self.assertEqual(world.possession, HOME)
        world.run_until_settled()
        self.assertLess(world.ball.position.y * PITCH_WIDTH_MM, 449.0)

    def test_ball_wide_of_the_mouth_meets_the_line(self) -> None:
        """Outside the post it rebounds, and possession changes."""
        world = self._shot(1150.0, 462.5, 600.0, 0.0)
        world.run_until_settled()
        self.assertIsNone(world.last_goal)
        self.assertEqual(world.possession, AWAY)
        self.assertLess(world.ball.position.x * PITCH_LENGTH_MM, 1189.0)

    def test_hard_shot_rebounds_out_of_the_net_and_counts_once(self) -> None:
        """In, off the back of the net, out again: one goal."""
        world = self._shot(1150.0, 400.0, 1700.0, 0.0)
        self.assertFalse(world.run_until_settled())
        self.assertEqual(world.home_score, 1)
        self.assertEqual(world.ball_in_net, AWAY)
        self.assertTrue(world.run_until_settled())
        self.assertEqual(world.home_score, 1)
        self.assertIsNone(world.ball_in_net)


class RoundGoalpostTests(unittest.TestCase):
    """Round posts, front level with the goal line (Q117)."""

    def setUp(self) -> None:
        """Switch the posts on, whatever the setting."""
        switch = patch.object(sim_physics, "ROUND_GOALPOSTS", True)
        switch.start()
        self.addCleanup(switch.stop)

    def _shot(self, offset: float, speed: float = 900.0) -> PhysicsWorld:
        """Return a ball shot straight at the right-hand goal line by home."""
        world = PhysicsWorld([], ball_at(1100.0, 400.0 + offset))
        world.ball.velocity = Vector2(speed, 0.0)
        world.last_flick_team = world.possession = HOME
        world._shot_start_x = 0.9
        return world

    def test_a_shot_inside_the_post_is_untouched(self) -> None:
        """A ball that clears the post goes straight in, as before."""
        world = self._shot(48.0)
        world.run_until_settled()
        self.assertEqual(world.home_score, 1)
        self.assertAlmostEqual(world.ball.position.y * PITCH_WIDTH_MM, 448.0)

    def test_in_off_the_post_is_a_goal_on_either_side(self) -> None:
        """Just wide of the opening it glances off the post and in."""
        for offset in (52.0, -52.0):
            with self.subTest(offset=offset):
                world = self._shot(offset)
                self.assertFalse(world.run_until_settled())
                self.assertEqual(world.home_score, 1)
                self.assertEqual(world.possession, HOME)

    def test_out_off_the_post_leaves_along_the_true_line(self) -> None:
        """It rebounds about the line between the centres; possession changes."""
        offset = 57.0
        world = self._shot(offset)
        reach = BALL_RADIUS_MM + GOALPOST_RADIUS_MM
        across = (60.0 + GOALPOST_RADIUS_MM - offset) / reach
        back = sqrt(1.0 - across * across)
        travel = 100.0 + GOALPOST_RADIUS_MM - reach * back
        speed = sqrt(900.0**2 - 2.0 * BALL_FRICTION_MM_S2 * travel)
        kick = (1.0 + WALL_RESTITUTION) * speed * back
        contact = (900.0 - speed) / BALL_FRICTION_MM_S2
        world.step(contact + 1e-9)
        self.assertAlmostEqual(world.ball.velocity.x, speed - kick * back, places=3)
        self.assertAlmostEqual(world.ball.velocity.y, -kick * across, places=3)
        self.assertEqual(world.possession, AWAY)
        self.assertEqual(world.home_score, 0)

    def test_flat_goal_line_beside_the_post_is_unchanged(self) -> None:
        """Past the post the ball meets the line exactly as before."""
        ends = []
        for posts in (True, False):
            with patch.object(sim_physics, "ROUND_GOALPOSTS", posts):
                world = self._shot(62.5)
                world.run_until_settled()
                ends.append(exact_state(world))
        self.assertEqual(*ends)

    def test_a_ball_placed_on_a_post_is_moved_clear(self) -> None:
        """A board handed over with an overlap is tidied before play."""
        world = PhysicsWorld([piece("home-1", 900.0, 100.0)], ball_at(1196.0, 455.0))
        world.flick("home-1", Vector2(-100.0, 0.0))
        world.run_until_settled()
        self.assertAlmostEqual(
            _post_gap_mm(world.ball), 0.0, places=6
        )

    def test_a_ball_squeezed_against_a_post_comes_to_rest(self) -> None:
        """A piece driving the ball into the post settles in a few contacts."""
        world = PhysicsWorld([piece("home-1", 1130.0, 456.0)], ball_at(1180.0, 456.0))
        world.flick("home-1", Vector2(-300.0, 0.0))
        settle(world)
        self.assertLess(len(world.contact_log), 40)
        self.assertGreater(_post_gap_mm(world.ball), -1e-6)

    def test_crowded_boards_keep_every_promise(self) -> None:
        """Never inside a post, and the same result at any frame length."""
        for seed in range(30):
            whole = crowded_world(seed)
            settle(whole)
            world = crowded_world(seed)
            for _ in range(2000):
                world.step(1.0 / 60.0)
                self.assertGreater(_post_gap_mm(world.ball), -1e-6, seed)
                if not any(b.velocity.length for b in (*world.pieces, world.ball)):
                    break
            with self.subTest(seed=seed):
                self.assertEqual(exact_state(world), exact_state(whole))


def _post_gap_mm(ball: Body) -> float:
    """Return the gap between the ball and the nearest of the four posts (mm)."""
    x, y = ball.position.x * PITCH_LENGTH_MM, ball.position.y * PITCH_WIDTH_MM
    return min(
        hypot(x - post_x, y - post_y) - BALL_RADIUS_MM - GOALPOST_RADIUS_MM
        for post_x in (-GOALPOST_RADIUS_MM, PITCH_LENGTH_MM + GOALPOST_RADIUS_MM)
        for post_y in (338.0, 462.0)
    )


class ReactingGoalkeeperBoardTests(unittest.TestCase):
    """Busy boards with a goalkeeper that slides while everything moves."""

    def test_same_result_at_any_frame_length_and_no_overlaps(self) -> None:
        """Both ways of counting the reaction, on 5-a-side sized boards."""
        for sees in (False, True):
            with patch.object(sim_physics, "GOALKEEPER_REACTS", True), patch.object(
                sim_physics, "GOALKEEPER_SEES_THE_FLICK", sees
            ):
                slid = 0
                for seed in range(30):
                    whole = crowded_world(seed)
                    start = whole.pieces[-1].position
                    settle(whole)
                    slid += whole.pieces[-1].position != start
                    world = crowded_world(seed)
                    for _ in range(2000):
                        world.step(1.0 / 60.0)
                        keeper = world.pieces[-1]
                        self.assertGreater(_gap_mm(world.ball, keeper), -1e-6, seed)
                        for body in world.pieces[:-2]:
                            self.assertGreater(_gap_mm(body, keeper), -1e-6, seed)
                        if not any(b.velocity.length for b in (*world.pieces, world.ball)):
                            break
                    with self.subTest(seed=seed, sees=sees):
                        self.assertEqual(exact_state(world), exact_state(whole))
                self.assertGreater(slid, 5)


class CrowdedBoardTests(unittest.TestCase):
    """Busy boards: the engine's promises hold whatever happens."""

    def test_frame_length_does_not_change_the_result(self) -> None:
        """Run in one go, at 60 frames a second or unevenly: the same, exactly."""
        for seed in range(40):
            whole = crowded_world(seed)
            settle(whole)
            for frames in ("even", "uneven"):
                world = crowded_world(seed)
                rng = Random(seed)
                for _ in range(2000):
                    world.step(1 / 60 if frames == "even" else rng.uniform(1e-4, 0.07))
                    if not any(b.velocity.length for b in (*world.pieces, world.ball)):
                        break
                with self.subTest(seed=seed, frames=frames):
                    self.assertEqual(exact_state(world), exact_state(whole))

    def test_nothing_overlaps_escapes_or_gains_energy(self) -> None:
        """Checked every 1/120 s on 5-a-side and 11-a-side sized boards."""
        for seed in range(30):
            world = crowded_world(seed, 5 if seed % 2 else 10)
            world.step(1e-9)
            driven = any(b.velocity.length for b in world.pieces if not b.movable)
            energy = inf
            for frame in range(240):
                world.step(1.0 / 120.0)
                bodies = (*world.pieces, world.ball)
                for index, first in enumerate(bodies):
                    if first.movable and first is not world.ball:
                        x, y = first.position_mm.x, first.position_mm.y
                        self.assertGreaterEqual(min(x, y), PIECE_RADIUS_MM - 1e-6)
                        self.assertLessEqual(x, PITCH_LENGTH_MM - PIECE_RADIUS_MM + 1e-6)
                        self.assertLessEqual(y, PITCH_WIDTH_MM - PIECE_RADIUS_MM + 1e-6)
                    for second in bodies[index + 1:]:
                        if bodies_overlap(first, second):
                            self.assertGreater(
                                _gap_mm(first, second), -1e-6,
                                (seed, frame, first.body_id, second.body_id),
                            )
                ball = world.ball.position_mm
                self.assertLessEqual(ball.x, PITCH_LENGTH_MM + 49.0 + 1e-6)
                if not driven:
                    now = moving_energy(world)
                    self.assertLessEqual(now, energy + 1.0, (seed, frame))
                    energy = now

    def test_a_clone_plays_out_identically(self) -> None:
        """What a copy of the board shows is what then happens on the board."""
        for seed in range(20):
            world = crowded_world(seed)
            settle(world)
            trial = world.clone()
            for board in (trial, world):
                flick_toward_target(board, "home-1", mm(700.0, 390.0), 0.9)
            settle(trial)
            for _ in range(400):
                world.step(1.0 / 60.0)
            with self.subTest(seed=seed):
                self.assertEqual(exact_state(world), exact_state(trial))


def _gap_mm(first: Body, second: Body) -> float:
    """Return the gap between two bodies in mm, whatever their shapes."""
    if first.is_rectangle:
        first, second = second, first
    dx = first.position_mm.x - second.position_mm.x
    dy = first.position_mm.y - second.position_mm.y
    if second.half_length_mm is None or second.half_width_mm is None:
        return hypot(dx, dy) - first.radius_mm - second.radius_mm
    out_x = max(abs(dx) - second.half_length_mm, 0.0)
    out_y = max(abs(dy) - second.half_width_mm, 0.0)
    return hypot(out_x, out_y) - first.radius_mm


if __name__ == "__main__":
    unittest.main()
