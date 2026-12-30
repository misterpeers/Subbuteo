"""Tests for the goalkeeper playing the ball out of its own goal area (Q75).

Covers the physics (the keeper's kinematic knock, the dummy goalkeeper in
its own net), the planner in ``sim_ai_play_out``, the turn controller and
the match view's dummy goalkeeper.
"""

import os
import unittest
from dataclasses import replace
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from demo_match import (  # noqa: E402
    PLAY_OUT_MESSAGE,
    dummy_rest_position,
    dummy_view_positions,
    event_message,
)
from sim_ai_defence import GOALKEEPER_RANGE_MM, goalkeeper_of  # noqa: E402
import sim_turns  # noqa: E402
from sim_ai_play_out import (  # noqa: E402
    ball_behind_keeper,
    ball_in_own_goal_area,
    dummy_plans,
    knock_plans,
    plan_dummy_play_out,
    plan_goalkeeper_play_out,
    play_out_due,
    simulate_play_out,
)
from sim_ai_flick import distance_between_mm  # noqa: E402
from sim_match import Match, MatchEvent, build_match_world  # noqa: E402
from sim_physics import (  # noqa: E402
    AWAY,
    DUMMY_GOALKEEPER_KIND,
    GOAL_DEPTH_MM,
    GOAL_WIDTH_MM,
    HOME,
    PIECE_RADIUS_MM,
    PITCH_LENGTH_MM,
    PITCH_WIDTH_MM,
    PhysicsWorld,
    Vector2,
    dummy_goalkeeper_id,
)
from sim_turns import _decide_attack, TurnController, TurnEvent  # noqa: E402
from test_sim_ai_chances import _board  # noqa: E402


def mm(x_mm: float, y_mm: float) -> Vector2:
    """Return a normalized position from pitch millimetres."""
    return Vector2(x_mm / PITCH_LENGTH_MM, y_mm / PITCH_WIDTH_MM)


def deadlock_world() -> PhysicsWorld:
    """Return the seed 15 deadlock board, rebuilt by hand.

    The ball rests across away's goal line in the goal mouth (centre 0.5 mm
    in front of it), wholly behind away's keeper and just beside it, so
    every flick away could make is an own goal and the keeper cannot reach.
    """
    world = build_match_world()
    keeper = goalkeeper_of(world, AWAY)
    assert keeper is not None
    keeper.position = Vector2(keeper.position.x, 403.3 / PITCH_WIDTH_MM)
    world.ball.position = mm(1199.5, 387.6)
    world.possession = AWAY
    return world


def level_ball_world(team: str = AWAY) -> PhysicsWorld:
    """Return a board with the ball level with a team's keeper, to one side."""
    world = build_match_world()
    x_mm = 1178.0 if team == AWAY else 22.0
    world.ball.position = mm(x_mm, 360.0)
    world.possession = team
    return world


class KnockPhysicsTests(unittest.TestCase):
    """The keeper's knock slides it kinematically along its rod."""

    def test_keeper_slides_to_its_stop_and_is_not_pushed(self) -> None:
        """It moves at its speed, without friction, and stops at stop_y."""
        world = build_match_world()
        keeper = goalkeeper_of(world, HOME)
        assert keeper is not None
        stop = (PITCH_WIDTH_MM / 2.0 + GOALKEEPER_RANGE_MM) / PITCH_WIDTH_MM
        world.start_goalkeeper_knock(keeper.body_id, 300.0, stop)
        world.step(0.05)
        self.assertAlmostEqual(
            keeper.position.y * PITCH_WIDTH_MM, PITCH_WIDTH_MM / 2.0 + 15.0, places=6
        )
        self.assertEqual(world.last_flick_team, HOME)
        self.assertEqual(world.possession, HOME)
        world.step(1.0)
        self.assertAlmostEqual(keeper.position.y, stop)
        self.assertEqual(keeper.velocity, Vector2(0.0, 0.0))
        self.assertIsNone(keeper.slide_stop_y)

    def test_ball_takes_the_keepers_speed(self) -> None:
        """A ball at rest beside the sliding keeper is knocked away."""
        world = level_ball_world()
        keeper = goalkeeper_of(world, AWAY)
        assert keeper is not None
        stop = (PITCH_WIDTH_MM / 2.0 - GOALKEEPER_RANGE_MM) / PITCH_WIDTH_MM
        world.start_goalkeeper_knock(keeper.body_id, -300.0, stop)
        fastest = 0.0
        for _ in range(30):
            world.step(1.0 / 60.0)
            fastest = min(fastest, world.ball.velocity.y)
        self.assertLess(fastest, -300.0)

    def test_knock_requires_a_goalkeeper(self) -> None:
        """Only a goalkeeper can knock."""
        world = build_match_world()
        with self.assertRaises(ValueError):
            world.start_goalkeeper_knock("home-1", 300.0, 0.6)


class DummyPhysicsTests(unittest.TestCase):
    """The dummy goalkeeper may stand in its own net, and only there."""

    def test_dummy_stays_in_its_own_net(self) -> None:
        """Flicked into the back of its own net, it rebounds and stays in."""
        world = build_match_world()
        dummy = world.add_dummy_goalkeeper(HOME, mm(-30.0, 400.0))
        self.assertEqual(dummy.body_id, dummy_goalkeeper_id(HOME))
        self.assertEqual(dummy.kind, DUMMY_GOALKEEPER_KIND)
        dummy.velocity = Vector2(-500.0, 200.0)
        for _ in range(120):
            world.step(1.0 / 60.0)
        x_mm = dummy.position.x * PITCH_LENGTH_MM
        y_mm = dummy.position.y * PITCH_WIDTH_MM
        self.assertGreaterEqual(x_mm, -(GOAL_DEPTH_MM - PIECE_RADIUS_MM) - 1e-6)
        if x_mm < 0.0:
            self.assertLessEqual(
                abs(y_mm - PITCH_WIDTH_MM / 2.0),
                GOAL_WIDTH_MM / 2.0 - PIECE_RADIUS_MM + 1e-6,
            )

    def test_dummy_cannot_enter_the_other_net(self) -> None:
        """At the other end the goal line is a wall for it."""
        world = build_match_world()
        dummy = world.add_dummy_goalkeeper(HOME, mm(1150.0, 400.0))
        dummy.velocity = Vector2(800.0, 0.0)
        for _ in range(60):
            world.step(1.0 / 60.0)
        self.assertLessEqual(
            dummy.position.x * PITCH_LENGTH_MM, PITCH_LENGTH_MM - PIECE_RADIUS_MM + 1e-6
        )

    def test_remove_dummy(self) -> None:
        """The dummy is taken off the board again."""
        world = build_match_world()
        count = len(world.pieces)
        world.add_dummy_goalkeeper(AWAY, mm(1230.0, 400.0))
        world.remove_dummy_goalkeepers()
        self.assertEqual(len(world.pieces), count)
        world.add_dummy_goalkeeper(AWAY, mm(1230.0, 400.0))
        world.remove_body(dummy_goalkeeper_id(AWAY))
        self.assertEqual(len(world.pieces), count)


class GoalAreaTests(unittest.TestCase):
    """When the play-out applies."""

    def test_goal_area_bounds(self) -> None:
        """The 240 x 60 mm area, the goal mouth and the net count."""
        world = build_match_world()
        cases = [
            ((1199.5, 387.6), AWAY, True),
            ((1150.0, 300.0), AWAY, True),
            ((1130.0, 400.0), AWAY, False),
            ((1150.0, 270.0), AWAY, False),
            ((1220.0, 420.0), AWAY, True),
            ((10.0, 400.0), HOME, True),
            ((10.0, 400.0), AWAY, False),
        ]
        for (x_mm, y_mm), team, expected in cases:
            world.ball.position = mm(x_mm, y_mm)
            self.assertEqual(
                ball_in_own_goal_area(world, team), expected, (x_mm, y_mm, team)
            )

    def test_not_due_while_the_ball_moves_or_outside_the_area(self) -> None:
        """The ball must be at rest inside the area."""
        world = deadlock_world()
        self.assertTrue(play_out_due(world, AWAY))
        world.ball.velocity = Vector2(10.0, 0.0)
        self.assertFalse(play_out_due(world, AWAY))
        self.assertIsNone(plan_goalkeeper_play_out(world, AWAY))
        world.ball.velocity = Vector2(0.0, 0.0)
        world.ball.position = mm(1000.0, 400.0)
        self.assertIsNone(plan_goalkeeper_play_out(world, AWAY))


class PlannerTests(unittest.TestCase):
    """``plan_goalkeeper_play_out`` chooses a legal knock or dummy flick."""

    def test_deadlock_is_played_out_by_the_dummy(self) -> None:
        """The keeper cannot reach the ball, so the dummy flicks it out."""
        world = deadlock_world()
        self.assertEqual(knock_plans(world, AWAY), [])
        plan = plan_goalkeeper_play_out(world, AWAY)
        assert plan is not None
        self.assertEqual(plan.kind, "dummy")
        self.assertEqual(plan.piece_id, dummy_goalkeeper_id(AWAY))
        self.assertGreater(plan.start.x, 1.0)
        outcome = simulate_play_out(world, plan)
        self.assertTrue(outcome.legal)
        self.assertTrue(outcome.keeps_possession)
        self.assertTrue(outcome.ball_out_of_area)
        self.assertEqual(world.home_score + world.away_score, 0)
        self.assertNotIn(
            DUMMY_GOALKEEPER_KIND, {body.kind for body in world.pieces}
        )

    def test_dummy_spots_are_inside_the_net(self) -> None:
        """Every dummy spot has its whole base inside the net."""
        world = deadlock_world()
        plans = dummy_plans(world, AWAY)
        self.assertTrue(plans)
        for plan in plans:
            depth = PITCH_LENGTH_MM - plan.start.x * PITCH_LENGTH_MM
            self.assertLessEqual(depth, 0.0)
            self.assertGreaterEqual(depth, -(GOAL_DEPTH_MM - PIECE_RADIUS_MM))

    @patch("sim_ai_play_out.KEEPER_KNOCK_PLAY_OUT", True)
    def test_ball_level_with_the_keeper_is_knocked(self) -> None:
        """The keeper slides into it at its normal 300 mm/s, both ends."""
        for team, sign in ((AWAY, -1.0), (HOME, -1.0)):
            world = level_ball_world(team)
            plan = plan_goalkeeper_play_out(world, team)
            assert plan is not None
            self.assertEqual(plan.kind, "knock", team)
            self.assertEqual(plan.speed_mm_s, sign * 300.0)
            outcome = simulate_play_out(world, plan)
            self.assertTrue(outcome.keeps_possession)
            self.assertTrue(outcome.ball_out_of_area)

    def test_no_knock_when_the_knock_is_switched_off(self) -> None:
        """Q104: with the knock off, the dummy plays the level ball out."""
        with patch("sim_ai_play_out.KEEPER_KNOCK_PLAY_OUT", False):
            for team in (AWAY, HOME):
                world = level_ball_world(team)
                plan = plan_goalkeeper_play_out(world, team)
                assert plan is not None
                self.assertEqual(plan.kind, "dummy", team)
                self.assertEqual(plan.piece_id, dummy_goalkeeper_id(team))
                self.assertTrue(simulate_play_out(world, plan).legal)

    def test_own_goal_knock_is_refused(self) -> None:
        """A knock whose keeper corner would push the ball in is not legal."""
        world = build_match_world()
        world.ball.position = mm(1189.0, 370.0)
        world.possession = AWAY
        for plan in knock_plans(world, AWAY):
            self.assertFalse(simulate_play_out(world, plan).legal)
        plan = plan_goalkeeper_play_out(world, AWAY)
        assert plan is not None
        self.assertEqual(plan.kind, "dummy")

    @patch("sim_ai_play_out.KEEPER_KNOCK_PLAY_OUT", True)
    def test_dummy_when_every_knock_loses_the_ball(self) -> None:
        """Q76 A: legal knocks that hand the ball over give way to the dummy."""
        world = build_match_world()
        world.ball.position = mm(1185.0, 350.0)
        world.possession = AWAY
        knocks = knock_plans(world, AWAY)
        self.assertTrue(knocks)
        for plan in knocks:
            outcome = simulate_play_out(world, plan)
            self.assertTrue(outcome.legal)
            self.assertFalse(outcome.keeps_possession)
        plan = plan_goalkeeper_play_out(world, AWAY)
        assert plan is not None
        self.assertEqual(plan.kind, "dummy")
        self.assertTrue(simulate_play_out(world, plan).keeps_possession)

    def test_world_unchanged(self) -> None:
        """Planning does not change the board."""
        world = deadlock_world()
        before = world.snapshot()
        count = len(world.pieces)
        plan_goalkeeper_play_out(world, AWAY)
        self.assertEqual(world.snapshot(), before)
        self.assertEqual(len(world.pieces), count)


class ControllerTests(unittest.TestCase):
    """The turn controller plays the ball out instead of the stuck move."""

    def test_decision_prefers_a_legal_flick(self) -> None:
        """Without the Q99 dummy play-out, a legal flick comes first."""
        world = level_ball_world(AWAY)
        piece = next(body for body in world.pieces if body.body_id == "away-2")
        piece.position = mm(1120.0, 360.0)
        with patch("sim_ai_play_out.DUMMY_PLAY_OUT_BEHIND_KEEPER", False):
            decision = _decide_attack(
                world, AWAY, {}, [], [world.ball.position], None, True, False, True
            )
        self.assertIsNone(decision.play_out)
        self.assertNotEqual(decision.source, "goalkeeper")

    def test_dummy_flick_in_play(self) -> None:
        """Slide in, flick, dummy taken off, team keeps the ball."""
        world = deadlock_world()
        controller = TurnController(world, AWAY, hand_over_on_loss=True)
        events: list[TurnEvent] = []
        saw_slide_in = False
        for _ in range(400):
            events.extend(controller.update(1.0 / 60.0))
            slide = controller.dummy_slide
            saw_slide_in = saw_slide_in or (slide is not None and slide.phase == "in")
            if any(event.kind == "flick" for event in events):
                break
        kinds = [event.kind for event in events]
        self.assertTrue(saw_slide_in)
        self.assertIn("dummy_flick", kinds)
        self.assertNotIn("possession_lost", kinds)
        self.assertNotIn("goal", kinds)
        self.assertEqual(controller.attacking_team, AWAY)
        self.assertEqual(controller.decision_stats.goalkeeper, 1)
        self.assertEqual(controller.touch_counts["away-goalkeeper"], 1)
        self.assertNotIn(
            DUMMY_GOALKEEPER_KIND, {body.kind for body in world.pieces}
        )

    @patch("sim_ai_play_out.KEEPER_KNOCK_PLAY_OUT", True)
    def test_knock_in_play(self) -> None:
        """A knock is ruled like a flick; nothing else can reach the ball."""
        world = level_ball_world(AWAY)
        for body in world.pieces:
            if body.team == AWAY and body.kind == "piece":
                # Out of flick range (600 mm), so the team has no flick.
                body.position = Vector2(450.0 / PITCH_LENGTH_MM, body.position.y)
        controller = TurnController(world, AWAY, hand_over_on_loss=True)
        events: list[TurnEvent] = []
        for _ in range(200):
            events.extend(controller.update(1.0 / 60.0))
            if any(event.kind == "goalkeeper_knock" for event in events):
                break
        knock = next(event for event in events if event.kind == "goalkeeper_knock")
        self.assertEqual(knock.piece_id, "away-goalkeeper")
        for _ in range(200):
            events.extend(controller.update(1.0 / 60.0))
        self.assertNotIn("goal", [event.kind for event in events])
        self.assertEqual(controller.decision_stats.goalkeeper, 1)


class BehindKeeperTests(unittest.TestCase):
    """The dummy plays out a ball behind the rod keeper (Q99, Q101 A)."""

    def test_behind_the_keeper_zone(self) -> None:
        """Nearer the line than the keeper's front face, within the area."""
        world = level_ball_world(AWAY)
        self.assertTrue(ball_behind_keeper(world, AWAY))
        self.assertFalse(ball_behind_keeper(world, HOME))
        world.ball.position = mm(1160.0, 360.0)
        self.assertFalse(ball_behind_keeper(world, AWAY))
        world.ball.position = mm(1185.0, 400.0 - 125.0)
        self.assertFalse(ball_behind_keeper(world, AWAY))
        world.ball.position = mm(1185.0, 400.0 - 115.0)
        self.assertTrue(ball_behind_keeper(world, AWAY))
        world.ball.position = mm(1210.0, 400.0)
        self.assertTrue(ball_behind_keeper(world, AWAY))

    def test_fallback_flick_gives_way_to_the_dummy(self) -> None:
        """A non-planned field flick loses to a dummy flick that keeps it."""
        world = level_ball_world(AWAY)
        piece = next(body for body in world.pieces if body.body_id == "away-2")
        piece.position = mm(1120.0, 360.0)
        decision = _decide_attack(
            world, AWAY, {}, [], [world.ball.position], None, True, False, True
        )
        self.assertEqual(decision.source, "goalkeeper")
        self.assertIsNotNone(decision.play_out)
        self.assertEqual(decision.play_out.kind, "dummy")
        outcome = simulate_play_out(world, decision.play_out)
        self.assertTrue(outcome.keeps_possession and outcome.next_contact)

    def test_planned_flick_still_comes_first(self) -> None:
        """A planned field flick is played, not the dummy (Q101 A)."""
        world = level_ball_world(AWAY)
        piece = next(body for body in world.pieces if body.body_id == "away-2")
        piece.position = mm(1120.0, 360.0)
        original = sim_turns.plan_verified_team_flick

        def as_planned(*args, **kwargs):
            verified = original(*args, **kwargs)
            return None if verified is None else replace(verified, source="planned")

        with patch("sim_turns.plan_verified_team_flick", as_planned):
            decision = _decide_attack(
                world, AWAY, {}, [], [world.ball.position], None, True, False, True
            )
        self.assertIsNone(decision.play_out)
        self.assertEqual(decision.source, "planned")

    def test_dummy_stands_in_the_frame_beside_the_net(self) -> None:
        """A ball beside the mouth is reached from behind the goal line."""
        world = level_ball_world(AWAY)
        world.ball.position = mm(1189.0, 300.0)
        plans = dummy_plans(world, AWAY)
        self.assertTrue(plans)
        for plan in plans:
            x_mm = plan.start.x * PITCH_LENGTH_MM
            y_mm = plan.start.y * PITCH_WIDTH_MM
            self.assertGreater(x_mm, PITCH_LENGTH_MM)
            self.assertGreater(abs(y_mm - PITCH_WIDTH_MM / 2.0), GOAL_WIDTH_MM / 2.0)
        self.assertIsNotNone(plan_dummy_play_out(world, AWAY))
        with patch("sim_ai_play_out.DUMMY_FRAME_SPOTS", False):
            self.assertEqual(dummy_plans(world, AWAY), [])

    def test_dummy_is_held_behind_the_line_within_the_area(self) -> None:
        """In the frame it stays put, and it cannot slide past the area."""
        world = build_match_world()
        spot = mm(1210.0, 300.0)
        dummy = world.add_dummy_goalkeeper(AWAY, spot)
        world.step(1.0 / 60.0)
        self.assertEqual(dummy.position, spot)
        dummy.velocity = Vector2(0.0, -800.0)
        for _ in range(60):
            world.step(1.0 / 60.0)
        y_mm = dummy.position.y * PITCH_WIDTH_MM
        self.assertGreaterEqual(y_mm, 400.0 - 120.0 + PIECE_RADIUS_MM - 1e-6)
        self.assertGreater(dummy.position.x * PITCH_LENGTH_MM, PITCH_LENGTH_MM)


class PinnedBallTests(unittest.TestCase):
    """A ball pinned between a post and the goalkeeper (seed 29, 2026-12-30)."""

    def setUp(self) -> None:
        """Set up the board where Away's dummy played the same flick for ever."""
        self.world = _board(
            (1191.3, 454.617),
            {
                "home-1": (1138.151, 459.989),
                "home-2": (519.646, 414.971),
                "home-3": (1106.669, 750.197),
                "home-4": (295.714, 472.119),
                "away-1": (249.347, 521.933),
                "away-2": (316.104, 458.37),
                "away-3": (555.352, 231.54),
                "away-4": (1109.951, 454.736),
            },
            (400.0, 438.242),
        )
        self.world.possession = AWAY

    def test_a_flick_that_goes_nowhere_is_not_a_play_out(self) -> None:
        """Every flick that "keeps" the ball leaves it there, so one that loses it is played."""
        ball = self.world.ball.position
        with patch("sim_ai_play_out.PINNED_MM", 0.0):
            plan = plan_goalkeeper_play_out(self.world, AWAY)
        outcome = simulate_play_out(self.world, plan)
        self.assertTrue(outcome.keeps_possession)
        self.assertLess(distance_between_mm(ball, outcome.ball_position), 0.1)

    def test_the_ball_changes_hands(self) -> None:
        """So the match goes on: whatever Away play, they do not keep a ball that stays."""
        stops = [self.world.ball.position]
        decision = _decide_attack(
            self.world, AWAY, {}, [], stops, None, True, True, True
        )
        self.assertIsNone(decision.plan)
        if decision.play_out is not None:
            outcome = simulate_play_out(self.world, decision.play_out)
            self.assertTrue(outcome.legal)
            self.assertFalse(outcome.keeps_possession)


class MatchViewTests(unittest.TestCase):
    """The dummy goalkeeper in the match view."""

    def test_rest_position_is_in_the_frame_beside_the_goal(self) -> None:
        """Outside the goal line, clear of the dashed goal outline."""
        for team in (HOME, AWAY):
            rest = dummy_rest_position(team)
            x_mm = rest.x * PITCH_LENGTH_MM
            y_mm = rest.y * PITCH_WIDTH_MM
            self.assertTrue(x_mm < 0.0 or x_mm > PITCH_LENGTH_MM)
            self.assertGreater(
                abs(y_mm - PITCH_WIDTH_MM / 2.0) - 10.5, GOAL_WIDTH_MM / 2.0
            )
        home, away = dummy_rest_position(HOME), dummy_rest_position(AWAY)
        self.assertAlmostEqual(home.x, 1.0 - away.x)
        self.assertAlmostEqual(home.y, 1.0 - away.y)

    def test_view_positions_and_message(self) -> None:
        """Both dummies rest; a sliding one is drawn on its way."""
        match = Match(use_coin_toss=False, half_seconds=30.0)
        try:
            positions = dummy_view_positions(match)
            self.assertEqual(positions[HOME], dummy_rest_position(HOME))
            self.assertEqual(positions[AWAY], dummy_rest_position(AWAY))
            spot = mm(1221.0, 390.0)
            match.controller._dummy_slide = (AWAY, spot, "in", 0.25)
            halfway = dummy_view_positions(match)[AWAY]
            rest = dummy_rest_position(AWAY)
            self.assertAlmostEqual(halfway.x, (rest.x + spot.x) / 2.0)
            match.world.add_dummy_goalkeeper(AWAY, spot)
            self.assertNotIn(AWAY, dummy_view_positions(match))
            turn = TurnEvent("dummy_flick", AWAY, piece_id=dummy_goalkeeper_id(AWAY))
            event = MatchEvent("turn", AWAY, 1, 10.0, turn=turn)
            self.assertEqual(
                event_message(event, match), PLAY_OUT_MESSAGE.format(team="Away")
            )
        finally:
            match.close()


if __name__ == "__main__":
    unittest.main()
