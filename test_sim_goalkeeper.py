"""Tests for the goalkeeper (step 5.5) across the modules that use it.

Covers the rectangular collision footprint (Q1, Q11), where and how the
keeper slides on its rod (Q57, Q58), saves (Q4, Q5, Q59), the attacker's
planner and path checks seeing it, the match placement, the harness option
and the match view's message.
"""

import math
import unittest
from dataclasses import replace
from unittest.mock import patch

import sim_physics
import sim_traits
import sim_turns
from demo_match import event_message
from sim_ai_brain import FlickPlan, opposing_goalkeeper_obstacles
from sim_ai_defence import (
    GOALKEEPER_RANGE_MM,
    apply_goalkeeper_move,
    goalkeeper_of,
    goalkeeper_target_y,
    plan_goalkeeper_move,
)
from sim_ai_verify import (
    _segment_box_distance_mm,
    has_next_contact,
    plan_verified_team_flick,
)
from sim_match import Match, MatchEvent, build_match_world
from sim_physics import (
    AWAY,
    BALL_FRICTION_MM_S2,
    BALL_RADIUS_MM,
    GOALKEEPER_DEPTH_MM,
    GOALKEEPER_LINE_OFFSET_MM,
    GOALKEEPER_SPEED_MM_S,
    GOALKEEPER_WIDTH_MM,
    HOME,
    PIECE_RADIUS_MM,
    PITCH_LENGTH_MM,
    PITCH_WIDTH_MM,
    Body,
    PhysicsWorld,
    Vector2,
    bodies_overlap,
    goalkeeper_body,
    PIECE_MASS,
    BALL_MASS,
    MAX_DRAG_MM,
    MAX_FLICK_SPEED_MM_S,
    PIECE_FRICTION_MM_S2,
    PIECE_RESTITUTION,
)
from sim_scenarios import build_world, random_setup, run_batch
from sim_traits import TeamRatings
from sim_turns import TurnController, TurnEvent

STEP = 1.0 / 60.0


def _mm(x_mm: float, y_mm: float) -> Vector2:
    """Return a normalized position from millimetres."""
    return Vector2(x_mm / PITCH_LENGTH_MM, y_mm / PITCH_WIDTH_MM)


def _piece(body_id: str, team: str, position: Vector2) -> Body:
    """Create a movable field piece."""
    return Body(body_id, position, PIECE_RADIUS_MM, PIECE_MASS, team=team)


def _ball(position: Vector2, velocity: Vector2 = Vector2(0.0, 0.0)) -> Body:
    """Create the ball."""
    return Body(
        "ball", position, BALL_RADIUS_MM, BALL_MASS, velocity=velocity, kind="ball"
    )


class GoalkeeperBodyTests(unittest.TestCase):
    """The goalkeeper's footprint and the collisions against it."""

    def test_footprint_and_place(self) -> None:
        """21 x 8 mm, 22 mm out from its own goal line, immovable."""
        home = goalkeeper_body(HOME)
        away = goalkeeper_body(AWAY, 0.45)
        self.assertEqual((home.half_length_mm, home.half_width_mm), (4.0, 10.5))
        self.assertEqual(GOALKEEPER_WIDTH_MM, 21.0)
        self.assertEqual(GOALKEEPER_DEPTH_MM, 8.0)
        self.assertAlmostEqual(home.position.x * PITCH_LENGTH_MM, 22.0)
        self.assertAlmostEqual((1.0 - away.position.x) * PITCH_LENGTH_MM, 22.0)
        self.assertEqual(away.position.y, 0.45)
        self.assertEqual((home.body_id, home.kind), ("home-goalkeeper", "goalkeeper"))
        self.assertFalse(home.movable)
        self.assertTrue(home.is_rectangle)
        self.assertFalse(_ball(Vector2(0.5, 0.5)).is_rectangle)
        with self.assertRaises(ValueError):
            goalkeeper_body("nobody")

    def test_overlap_uses_the_rectangle_not_a_circle(self) -> None:
        """Near a corner the true shape decides, not the bounding circle."""
        keeper = goalkeeper_body(HOME)
        corner_x = GOALKEEPER_LINE_OFFSET_MM + 4.0
        corner_y = PITCH_WIDTH_MM / 2.0 + 10.5
        clear = _ball(_mm(corner_x + 8.0, corner_y + 8.0))
        touching = _ball(_mm(corner_x + 7.0, corner_y + 7.0))
        self.assertFalse(bodies_overlap(keeper, clear))
        self.assertTrue(bodies_overlap(keeper, touching))
        self.assertTrue(bodies_overlap(touching, keeper))
        self.assertFalse(bodies_overlap(keeper, goalkeeper_body(HOME)))

    def test_ball_rebounds_straight_off_the_face(self) -> None:
        """A ball hitting the front face comes straight back; the keeper stays."""
        keeper = goalkeeper_body(HOME)
        ball = _ball(_mm(80.0, 400.0), Vector2(-600.0, 0.0))
        world = PhysicsWorld([keeper], ball)
        world.step(0.3)
        self.assertGreater(world.ball.velocity.x, 0.0)
        self.assertAlmostEqual(world.ball.velocity.y, 0.0)
        self.assertEqual(world.pieces[0].position, goalkeeper_body(HOME).position)
        self.assertGreaterEqual(
            world.ball.position.x * PITCH_LENGTH_MM,
            GOALKEEPER_LINE_OFFSET_MM + 4.0 + BALL_RADIUS_MM - 1e-6,
        )

    def test_contact_is_logged_as_a_ball_contact(self) -> None:
        """The save is in the ordered contact log like any ball contact."""
        keeper = goalkeeper_body(HOME)
        world = PhysicsWorld([keeper], _ball(_mm(45.0, 400.0), Vector2(-600.0, 0.0)))
        logged = []
        for _ in range(30):
            world.step(STEP)
            logged.extend(world.contact_log)
        self.assertIn(("home-goalkeeper", "ball", "ball"),
                      {(c.first_id, c.second_id, c.kind) for c in logged})

    def test_ball_off_the_corner_rebounds_diagonally(self) -> None:
        """Aimed exactly at a corner, the ball comes back off both axes."""
        corner_x = GOALKEEPER_LINE_OFFSET_MM + 4.0
        corner_y = PITCH_WIDTH_MM / 2.0 + 10.5
        world = PhysicsWorld(
            [goalkeeper_body(HOME)],
            _ball(_mm(corner_x + 40.0, corner_y + 40.0), Vector2(-500.0, -500.0)),
        )
        world.step(0.3)
        self.assertGreater(world.ball.velocity.x, 0.0)
        self.assertGreater(world.ball.velocity.y, 0.0)

    def test_field_piece_is_stopped_by_the_keeper(self) -> None:
        """A piece sliding into the keeper's side bounces off it."""
        world = PhysicsWorld(
            [
                goalkeeper_body(HOME),
                Body(
                    "away-1", _mm(22.0, 460.0), PIECE_RADIUS_MM, PIECE_MASS,
                    team=AWAY, velocity=Vector2(0.0, -400.0),
                ),
            ],
            _ball(Vector2(0.5, 0.5)),
        )
        world.step(0.3)
        piece = world.pieces[1]
        self.assertGreater(piece.velocity.y, -1e-9)
        self.assertGreaterEqual(
            piece.position.y * PITCH_WIDTH_MM, 400.0 + 10.5 + PIECE_RADIUS_MM - 1e-6
        )


class GoalkeeperMoveTests(unittest.TestCase):
    """Where the keeper goes and how it slides (Q57 A, Q58)."""

    def test_middle_when_the_ball_is_far(self) -> None:
        """Beyond 380 mm from the goal line the keeper stays central."""
        self.assertEqual(goalkeeper_target_y(_mm(400.0, 200.0), HOME), 0.5)
        self.assertEqual(goalkeeper_target_y(_mm(800.0, 600.0), AWAY), 0.5)

    def test_on_the_bisector_of_the_posts(self) -> None:
        """Near goal it splits the angle between the two posts (Q60 A).

        The posts are 49 mm either side of the goal centre (the span the
        ball's centre can pass through). Seen from the ball, the keeper's
        centre makes equal angles with both posts. Away is the mirror.
        """
        ball_depth, ball_y = 220.0, 300.0
        target = goalkeeper_target_y(_mm(ball_depth, ball_y), HOME) * PITCH_WIDTH_MM
        to_keeper = math.atan2(target - ball_y, 22.0 - ball_depth)
        near = math.atan2(400.0 - 49.0 - ball_y, -ball_depth)
        far = math.atan2(400.0 + 49.0 - ball_y, -ball_depth)
        self.assertAlmostEqual(near - to_keeper, to_keeper - far)
        mirrored = goalkeeper_target_y(_mm(PITCH_LENGTH_MM - ball_depth, ball_y), AWAY)
        self.assertAlmostEqual(mirrored * PITCH_WIDTH_MM, target)

    def test_straight_on_stays_central(self) -> None:
        """With the ball in line with the goal centre the keeper stays central."""
        self.assertAlmostEqual(goalkeeper_target_y(_mm(250.0, 400.0), HOME), 0.5)

    def test_covers_the_near_post_close_in(self) -> None:
        """Close in and wide it leans further to the near post than the centre line.

        The window check case: ball 63 mm out, level with the near post.
        The old ball-to-goal-centre line gave about 21 mm off centre; the
        bisector gives about 32 mm, closing the near-post gap.
        """
        target = goalkeeper_target_y(_mm(63.0, 339.0), HOME) * PITCH_WIDTH_MM
        centre_line = 400.0 - 61.0 * 22.0 / 63.0
        self.assertLess(target, centre_line - 8.0)
        self.assertAlmostEqual(target, 400.0 - 31.8, delta=0.5)

    def test_stops_at_the_posts(self) -> None:
        """Its outer edge never goes past a post (Q66 A).

        The posts are 60 mm from the goal centre and the keeper is 21 mm
        wide, so its centre stays within 49.5 mm, however wide the ball.
        """
        self.assertEqual(GOALKEEPER_RANGE_MM, 49.5)
        wide = goalkeeper_target_y(_mm(15.0, 100.0), HOME) * PITCH_WIDTH_MM
        self.assertAlmostEqual(wide, 400.0 - 49.5)
        wide_away = goalkeeper_target_y(
            _mm(PITCH_LENGTH_MM - 15.0, 700.0), AWAY
        ) * PITCH_WIDTH_MM
        self.assertAlmostEqual(wide_away, 400.0 + 49.5)
        outside_post = goalkeeper_target_y(_mm(60.0, 300.0), HOME)
        self.assertGreaterEqual(outside_post * PITCH_WIDTH_MM, 400.0 - 49.5)
        level = goalkeeper_target_y(_mm(15.0, 370.0), HOME) * PITCH_WIDTH_MM
        self.assertAlmostEqual(level, 370.0)

    def test_slides_sideways_to_the_target(self) -> None:
        """With nothing in the way it reaches the target, X unchanged."""
        world = PhysicsWorld([goalkeeper_body(HOME)], _ball(_mm(220.0, 300.0)))
        move = plan_goalkeeper_move(world, HOME)
        self.assertIsNotNone(move)
        assert move is not None
        self.assertEqual(move.piece_id, "home-goalkeeper")
        self.assertEqual(move.end.x, move.start.x)
        self.assertAlmostEqual(
            move.end.y, goalkeeper_target_y(world.ball.position, HOME)
        )
        self.assertAlmostEqual(
            move.distance_mm, abs(move.end.y - move.start.y) * PITCH_WIDTH_MM
        )
        self.assertGreater(move.distance_mm, 10.0)
        self.assertEqual(move.position_after(0.0), move.start)
        self.assertEqual(move.position_after(99.0), move.end)
        apply_goalkeeper_move(world, move)
        self.assertEqual(goalkeeper_of(world, HOME).position, move.end)

    def test_stops_short_of_a_piece_in_the_way(self) -> None:
        """A piece beside the keeper stops the slide before they touch."""
        blocker = _piece("away-1", AWAY, _mm(22.0, 400.0 - 40.0))
        world = PhysicsWorld(
            [goalkeeper_body(HOME), blocker], _ball(_mm(150.0, 150.0))
        )
        move = plan_goalkeeper_move(world, HOME)
        assert move is not None
        gap = 400.0 - move.end.y * PITCH_WIDTH_MM
        self.assertLess(gap, 40.0 - 10.5 - PIECE_RADIUS_MM)
        self.assertGreater(gap, 40.0 - 10.5 - PIECE_RADIUS_MM - 2.0)
        apply_goalkeeper_move(world, move)
        self.assertFalse(bodies_overlap(goalkeeper_of(world, HOME), blocker))

    def test_no_move_without_a_keeper_or_when_in_place(self) -> None:
        """No keeper, or already on its spot: nothing to do."""
        far_ball = _ball(Vector2(0.5, 0.5))
        self.assertIsNone(plan_goalkeeper_move(PhysicsWorld([], far_ball), HOME))
        self.assertIsNone(
            plan_goalkeeper_move(PhysicsWorld([goalkeeper_body(HOME)], far_ball), HOME)
        )


class GoalkeeperReactionTests(unittest.TestCase):
    """The goalkeeper slides along its rod during a shot (Q114, Q121)."""

    def setUp(self) -> None:
        """Switch the reaction on, 0.10 s from the moment the ball is struck.

        A fixed delay, because these tests are about how it moves.
        """
        self._set(True, False)

    def test_defaults(self) -> None:
        """Q125: it reacts 0.25 s after the ball is struck."""
        patch.stopall()
        self.assertTrue(sim_physics.GOALKEEPER_REACTS)
        self.assertFalse(sim_physics.GOALKEEPER_SEES_THE_FLICK)
        self.assertEqual(sim_physics.GOALKEEPER_REACTION_S, 0.25)

    def _set(self, reacts: bool, sees_the_flick: bool) -> None:
        """Choose the reaction for the rest of the test."""
        for name, value in (
            ("GOALKEEPER_REACTS", reacts),
            ("GOALKEEPER_SEES_THE_FLICK", sees_the_flick),
            ("GOALKEEPER_REACTION_S", 0.10),
        ):
            switch = patch.object(sim_physics, name, value)
            switch.start()
            self.addCleanup(switch.stop)

    def _shot(self, aim_mm: float, ball_speed: float, *others: Body, run_up: float = 30.0):
        """Return a board where home flicks the ball straight at a point on away's line.

        The ball lies 250 mm out in the middle, with a piece ``run_up`` mm behind
        it on the line to the point ``aim_mm`` from the middle of the goal. It is
        flicked just hard enough for the ball to leave at ``ball_speed`` mm/s.

        Returns:
            tuple[PhysicsWorld, Body]: The board just flicked, and away's keeper.
        """
        away = math.hypot(250.0, aim_mm)
        ux, uy = 250.0 / away, aim_mm / away
        behind = run_up + BALL_RADIUS_MM + PIECE_RADIUS_MM
        striker = _piece("home-1", HOME, _mm(950.0 - ux * behind, 400.0 - uy * behind))
        keeper = goalkeeper_body(AWAY)
        world = PhysicsWorld(
            [striker, goalkeeper_body(HOME), keeper, *others], _ball(_mm(950.0, 400.0))
        )
        world.ball.friction_mm_s2 = BALL_FRICTION_MM_S2
        launch = (1.0 + PIECE_RESTITUTION) * PIECE_MASS / (PIECE_MASS + BALL_MASS)
        needed = math.hypot(
            ball_speed / launch, math.sqrt(2.0 * PIECE_FRICTION_MM_S2 * run_up)
        )
        self.assertLess(needed, MAX_FLICK_SPEED_MM_S, "too hard for one flick")
        world.flick(
            "home-1", Vector2(-ux, -uy) * (MAX_DRAG_MM * needed / MAX_FLICK_SPEED_MM_S)
        )
        return world, keeper

    @staticmethod
    def _struck_at(world: PhysicsWorld) -> float:
        """Return when the ball will first be struck, from a copy of the board."""
        trial = world.clone()
        trial.run_until_settled()
        return next(c.time_s for c in trial.contact_log if c.kind == "ball")

    @staticmethod
    def _offset(body: Body) -> float:
        """Return how far a body is from the middle of the goal (mm)."""
        return body.position.y * PITCH_WIDTH_MM - PITCH_WIDTH_MM / 2.0

    def test_waits_for_the_reaction_then_slides_at_its_speed(self) -> None:
        """Nothing for 0.10 s after the strike, then 300 mm/s toward the ball."""
        world, keeper = self._shot(40.0, 765.0)
        struck = self._struck_at(world)
        world.step(struck + 0.0999)
        self.assertEqual(self._offset(keeper), 0.0)
        world.step(0.0501)
        self.assertAlmostEqual(self._offset(keeper), 0.05 * 300.0, places=6)

    def test_seeing_the_flick_gives_it_a_head_start(self) -> None:
        """Counted from the flick, but never before the ball is struck."""
        self._set(True, True)
        for run_up in (30.0, 250.0):
            with self.subTest(run_up=run_up):
                world, keeper = self._shot(40.0, 700.0, run_up=run_up)
                starts = max(0.10, self._struck_at(world))
                world.step(starts - 0.0001)
                self.assertEqual(self._offset(keeper), 0.0)
                world.step(0.0201)
                self.assertAlmostEqual(self._offset(keeper), 0.02 * 300.0, places=6)

    def test_reaches_the_ball_and_saves_a_slow_shot(self) -> None:
        """It stops in the ball's path, and the ball hits it."""
        still, _ = self._shot(40.0, 668.0)
        with patch.object(sim_physics, "GOALKEEPER_REACTS", False):
            still.run_until_settled()
        self.assertEqual(still.home_score, 1)
        world, keeper = self._shot(40.0, 668.0)
        world.run_until_settled()
        self.assertEqual(world.home_score, 0)
        self.assertIn("away-goalkeeper", [c.first_id for c in world.contact_log])
        self.assertAlmostEqual(self._offset(keeper), 40.0 * 228.0 / 250.0, delta=0.6)

    def test_never_passes_the_post(self) -> None:
        """A ball heading for the post draws it to the end of its rod at most."""
        world, keeper = self._shot(60.0, 668.0)
        furthest = 0.0
        while not world.run_until_settled():
            pass
        furthest = max(furthest, self._offset(keeper))
        self.assertLessEqual(furthest, GOALKEEPER_RANGE_MM + 1e-6)
        self.assertGreater(furthest, 40.0)

    def test_stays_put_when_the_ball_is_not_a_shot(self) -> None:
        """Wide, too weak to reach the line, or played by its own team."""
        for aim, speed in ((90.0, 950.0), (30.0, 290.0)):
            with self.subTest(aim=aim, speed=speed):
                world, keeper = self._shot(aim, speed)
                world.run_until_settled()
                self.assertIn("home-1", [c.first_id for c in world.contact_log])
                self.assertEqual(self._offset(keeper), 0.0)
        world, _ = self._shot(40.0, 765.0)
        own = next(b for b in world.pieces if b.body_id == "home-goalkeeper")
        world.run_until_settled()
        self.assertEqual(self._offset(own), 0.0)

    def test_stops_short_of_a_piece_in_its_way(self) -> None:
        """It never pushes a resting piece."""
        blocker = _piece("away-1", AWAY, _mm(1178.0, 440.0))
        world, keeper = self._shot(48.0, 668.0, blocker)
        world.step(self._struck_at(world) + 0.10 + 0.08)
        self.assertEqual([c.kind for c in world.contact_log], ["ball"])
        self.assertAlmostEqual(
            self._offset(keeper), 40.0 - PIECE_RADIUS_MM - 10.5 - 0.5, places=6
        )
        self.assertEqual(blocker.velocity.length, 0.0)

    def test_stops_when_the_ball_is_deflected_away(self) -> None:
        """It sees the new course only after the same reaction time."""
        blocker = _piece("away-1", AWAY, _mm(1000.0, 418.0))
        world, keeper = self._shot(48.0, 668.0, blocker)
        trial = world.clone()
        trial.run_until_settled()
        hits = [c for c in trial.contact_log if c.kind == "ball"]
        self.assertEqual([c.first_id for c in hits[:2]], ["home-1", "away-1"])
        world.run_until_settled()
        slide = 300.0 * (hits[1].time_s - hits[0].time_s)
        self.assertAlmostEqual(self._offset(keeper), slide, places=6)

    def test_the_ai_plans_with_the_same_goalkeeper(self) -> None:
        """A simulated flick ends exactly where the real one does, frame by frame."""
        for sees in (False, True):
            with self.subTest(sees=sees), patch.object(
                sim_physics, "GOALKEEPER_SEES_THE_FLICK", sees
            ):
                world, keeper = self._shot(35.0, 950.0)
                trial = world.clone()
                trial.run_until_settled(stop_at_goal=False)
                for _ in range(2000):
                    world.step(1.0 / 60.0)
                self.assertNotEqual(self._offset(keeper), 0.0)
                for real, planned in zip(
                    (*world.pieces, world.ball), (*trial.pieces, trial.ball)
                ):
                    self.assertEqual(real.position, planned.position)

    def test_switched_off_it_stays_still(self) -> None:
        """As in the original."""
        with patch.object(sim_physics, "GOALKEEPER_REACTS", False):
            world, keeper = self._shot(40.0, 765.0)
            world.run_until_settled()
        self.assertEqual(self._offset(keeper), 0.0)


class GoalkeeperControllerTests(unittest.TestCase):
    """The keeper in the turn cycle: the slide, then saves."""

    def test_keeper_slides_after_the_response_and_the_flick_waits(self) -> None:
        """At 300 mm/s, after the block-flick; no attacking flick meanwhile."""
        world = PhysicsWorld(
            [
                _piece("home-1", HOME, Vector2(0.62, 0.32)),
                _piece("home-2", HOME, Vector2(0.62, 0.55)),
                _piece("away-1", AWAY, Vector2(0.80, 0.70)),
                goalkeeper_body(AWAY),
            ],
            _ball(Vector2(0.66, 0.33)),
        )
        controller = TurnController(world, HOME, flick_delay_seconds=0.0)
        events: list[TurnEvent] = []
        for _ in range(4000):
            new = controller.update(STEP)
            events.extend(new)
            if any(event.kind == "goalkeeper_move" for event in new):
                break
            self.assertFalse(controller.finished, [e.kind for e in events])
        kinds = [event.kind for event in events]
        self.assertIn("goalkeeper_move", kinds)
        self.assertTrue(
            {"block_flick", "block_none", "block_illegal"} & set(kinds[: kinds.index("goalkeeper_move")])
        )
        move = events[-1].goalkeeper
        assert move is not None
        self.assertEqual(events[-1].team, AWAY)
        self.assertGreater(move.distance_mm, 5.0)
        self.assertTrue(controller.goalkeeper_moving)
        keeper = goalkeeper_of(world, AWAY)
        start_y = keeper.position.y
        self.assertEqual(controller.update(STEP), [])
        moved = abs(keeper.position.y - start_y) * PITCH_WIDTH_MM
        self.assertAlmostEqual(moved, GOALKEEPER_SPEED_MM_S * STEP)
        flicked = False
        for _ in range(200):
            kinds = [e.kind for e in controller.update(STEP)]
            if "flick" in kinds:
                # Launched in the update in which the slide ended, not before.
                self.assertFalse(controller.goalkeeper_moving)
                flicked = True
                break
            if not controller.goalkeeper_moving:
                self.assertEqual(keeper.position, move.end)
        self.assertTrue(flicked)
        self.assertEqual(keeper.position, move.end)

    def test_ball_into_the_keeper_is_a_save(self) -> None:
        """Possession is lost with reason ``save`` and the save is counted."""
        world = PhysicsWorld(
            [_piece("home-1", HOME, Vector2(0.85, 0.5)), goalkeeper_body(AWAY)],
            _ball(Vector2(0.88, 0.5)),
        )
        controller = TurnController(
            world, HOME, flick_delay_seconds=0.0, verify_flicks=False
        )
        plan = FlickPlan(
            piece_target=Vector2(0.88, 0.5),
            ball_target=Vector2(1.0, 0.5),
            strength=0.6,
            flicking_piece_id="home-1",
            action="shot",
        )
        with patch("sim_turns.plan_team_flick", return_value=plan):
            for _ in range(600):
                controller.update(STEP)
                if controller.finished:
                    break
        self.assertEqual(controller.outcome.kind, "possession_lost")
        self.assertEqual(controller.outcome.reason, "save")
        self.assertEqual(controller.saves, {"away-goalkeeper": 1})
        self.assertEqual((world.home_score, world.away_score), (0, 0))

    def _first_flick_after_a_turnover(
        self, resets: bool, ratings: dict[str, TeamRatings] | None = None
    ) -> tuple[TurnController, list[TurnEvent], int]:
        """Lose the ball in front of Home's goal and play to Away's first flick.

        Home's goalkeeper starts at the post, 55 mm from its place, as in seed
        58 at 00:41 (Q126).

        Args:
            resets: Whether the goalkeeper resets when the ball changes hands.
            ratings: Each team's ratings; average if left out.

        Returns:
            tuple[TurnController, list[TurnEvent], int]: The controller, the
                events up to and including the flick, and the updates it took.
        """
        world = PhysicsWorld(
            [
                _piece("home-1", HOME, _mm(400.0, 600.0)),
                _piece("away-1", AWAY, _mm(215.0, 372.0)),
                goalkeeper_body(HOME, 449.5 / PITCH_WIDTH_MM),
                goalkeeper_body(AWAY),
            ],
            _ball(_mm(165.0, 372.0)),
        )
        controller = TurnController(
            world,
            HOME,
            flick_delay_seconds=2.0,
            hand_over_on_loss=True,
            ratings=ratings,
        )
        events: list[TurnEvent] = []
        with patch.object(sim_turns, "GOALKEEPER_RESETS_ON_TURNOVER", resets):
            controller._lose_possession("missed_flick", events)
        for update in range(1, 400):
            events.extend(controller.update(STEP))
            if events[-1].kind == "flick":
                return controller, events, update
        self.fail([event.kind for event in events])

    def test_keeper_resets_when_the_ball_changes_hands(self) -> None:
        """It is in place before the new attacker's first flick, in the pause."""
        self.assertTrue(sim_turns.GOALKEEPER_RESETS_ON_TURNOVER)
        controller, events, updates = self._first_flick_after_a_turnover(True)
        self.assertEqual(
            [(event.kind, event.team) for event in events],
            [("possession_lost", HOME), ("goalkeeper_move", HOME), ("flick", AWAY)],
        )
        move = events[1].goalkeeper
        assert move is not None
        self.assertGreater(move.distance_mm, 50.0)
        self.assertAlmostEqual(
            move.end.y, goalkeeper_target_y(_mm(165.0, 372.0), HOME)
        )
        self.assertEqual(goalkeeper_of(controller.world, HOME).position, move.end)

        still, events, same_updates = self._first_flick_after_a_turnover(False)
        self.assertEqual(
            [event.kind for event in events], ["possession_lost", "flick"]
        )
        self.assertAlmostEqual(
            goalkeeper_of(still.world, HOME).position.y * PITCH_WIDTH_MM, 449.5
        )
        self.assertEqual(updates, same_updates)

    def test_only_a_weak_goalkeeper_stops_short_of_its_place(self) -> None:
        """It goes part of the way, by its share at most, and repeats exactly (T11)."""
        world = PhysicsWorld([goalkeeper_body(HOME)], _ball(_mm(220.0, 300.0)))
        full = plan_goalkeeper_move(world, HOME)
        assert full is not None
        with patch.object(sim_traits, "GOALKEEPER_SHORT_AT_ZERO", 0.8):
            for rating in (50, 100):
                rated = TeamRatings(goalkeeping=rating)
                self.assertIs(
                    sim_turns._goalkeeper_falls_short(world, HOME, full, rated), full
                )
            weak = TeamRatings(goalkeeping=0)
            short = sim_turns._goalkeeper_falls_short(world, HOME, full, weak)
            again = sim_turns._goalkeeper_falls_short(world, HOME, full, weak)
        self.assertEqual(short, again)
        self.assertEqual(short.start, full.start)
        self.assertLess(short.distance_mm, full.distance_mm)
        self.assertGreaterEqual(short.distance_mm, 0.2 * full.distance_mm)
        self.assertAlmostEqual(
            abs(short.end.y - short.start.y) * PITCH_WIDTH_MM, short.distance_mm
        )

    def test_a_weak_goalkeeper_stops_short_in_play(self) -> None:
        """The turn controller slides it only as far as it gets."""
        with patch.object(sim_traits, "GOALKEEPER_SHORT_AT_ZERO", 0.8):
            controller, events, _ = self._first_flick_after_a_turnover(
                True, {HOME: TeamRatings(goalkeeping=0)}
            )
        move = events[1].goalkeeper
        assert move is not None
        place = goalkeeper_target_y(_mm(165.0, 372.0), HOME)
        self.assertGreater(abs(move.end.y - place) * PITCH_WIDTH_MM, 1.0)
        self.assertEqual(goalkeeper_of(controller.world, HOME).position, move.end)


class GoalkeeperPlannerTests(unittest.TestCase):
    """The attacker sees the opposing goalkeeper."""

    def test_opposing_keeper_is_a_rectangle_obstacle(self) -> None:
        """Only the opposing keeper, with its own footprint and no padding."""
        pieces = [goalkeeper_body(HOME), goalkeeper_body(AWAY)]
        obstacles = opposing_goalkeeper_obstacles(pieces, HOME)
        self.assertEqual(len(obstacles), 1)
        rectangle = obstacles[0]
        self.assertEqual(rectangle.center, goalkeeper_body(AWAY).position)
        self.assertAlmostEqual(rectangle.size.x * PITCH_LENGTH_MM, 8.0)
        self.assertAlmostEqual(rectangle.size.y * PITCH_WIDTH_MM, 21.0)
        self.assertEqual(rectangle.padding, 0.0)

    def test_segment_box_distance(self) -> None:
        """Through the box, beside it, and past a corner."""
        box = ((0.0, 0.0), (4.0, 10.0))
        self.assertEqual(_segment_box_distance_mm((-20.0, 0.0), (20.0, 0.0), *box), 0.0)
        self.assertAlmostEqual(
            _segment_box_distance_mm((-20.0, 15.0), (20.0, 15.0), *box), 5.0
        )
        self.assertAlmostEqual(
            _segment_box_distance_mm((10.0, 0.0), (10.0, 30.0), *box), 6.0
        )
        self.assertAlmostEqual(
            _segment_box_distance_mm((7.0, 13.0), (30.0, 13.0), *box), 18.0 ** 0.5
        )
        self.assertEqual(_segment_box_distance_mm((1.0, 1.0), (1.0, 1.0), *box), 0.0)

    def test_keeper_in_the_path_blocks_the_next_contact(self) -> None:
        """A piece behind the keeper cannot reach the ball; beside it, it can."""
        piece = _piece("home-1", HOME, Vector2(0.40, 0.5))
        keeper = replace(goalkeeper_body(AWAY), position=Vector2(0.5, 0.5))
        world = PhysicsWorld([piece, keeper], _ball(Vector2(0.6, 0.5)))
        self.assertFalse(has_next_contact(world, ["home-1"]))
        world.pieces[1].position = _mm(600.0, 400.0 + 40.0)
        self.assertTrue(has_next_contact(world, ["home-1"]))

    def test_attack_scores_round_the_keeper(self) -> None:
        """The first choice is a shot that misses the keeper; the attack scores.

        With the keeper on the centre line the planner aims wide of it. An
        angled shot may stop short of the line and be followed by another,
        so the whole attack is played out.
        """
        world = PhysicsWorld(
            [
                _piece("home-1", HOME, Vector2(0.80, 0.5)),
                _piece("home-2", HOME, Vector2(0.75, 0.6)),
                goalkeeper_body(AWAY),
            ],
            _ball(Vector2(0.83, 0.5)),
        )
        verified = plan_verified_team_flick(world, HOME, {"home-1": 0})
        assert verified is not None
        self.assertEqual(verified.plan.action, "shot")
        self.assertFalse(verified.outcome.opponent_contact)
        self.assertNotAlmostEqual(verified.plan.ball_target.y, 0.5)
        controller = TurnController(world, HOME, flick_delay_seconds=0.0)
        for _ in range(6000):
            controller.update(STEP)
            if controller.finished:
                break
        self.assertEqual(controller.outcome.kind, "goal")
        self.assertEqual(controller.saves, {})


class GoalkeeperMatchTests(unittest.TestCase):
    """The keeper in the match, the harness and the view."""

    def test_match_has_keepers_reset_at_each_kick_off(self) -> None:
        """Both keepers are in the world and return to the centre."""
        match = Match(use_coin_toss=False, half_seconds=60.0)
        keeper = goalkeeper_of(match.world, AWAY)
        self.assertIsNotNone(goalkeeper_of(match.world, HOME))
        keeper.position = Vector2(keeper.position.x, 0.45)
        match._kick_off(AWAY)
        self.assertEqual(keeper.position, goalkeeper_body(AWAY).position)
        no_keepers = Match(use_coin_toss=False, goalkeepers=False)
        self.assertIsNone(goalkeeper_of(no_keepers.world, HOME))
        self.assertEqual(len(build_match_world(goalkeepers=False).pieces), 8)

    def test_harness_option_adds_the_defending_keeper(self) -> None:
        """``goalkeeper=True`` gives the opponent its keeper; off by default."""
        setup = random_setup(0)
        self.assertIsNone(goalkeeper_of(build_world(setup), AWAY))
        world = build_world(replace(setup, goalkeeper=True))
        self.assertIsNotNone(goalkeeper_of(world, AWAY))
        summary = run_batch(1, goalkeeper=True)
        self.assertEqual(summary.total, 1)

    def test_save_message(self) -> None:
        """The match view names the goalkeeper's team."""
        match = Match(use_coin_toss=False)
        event = MatchEvent(
            "turn", HOME, 1, 5.0, TurnEvent("possession_lost", HOME, reason="save")
        )
        self.assertEqual(
            event_message(event, match),
            "Save by the Away goalkeeper - Away to play",
        )


if __name__ == "__main__":
    unittest.main()
