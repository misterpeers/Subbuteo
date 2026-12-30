"""Focused tests for headless what-if flick simulation."""

import math
import unittest
from dataclasses import replace
from unittest.mock import patch

import sim_ai_verify

from sim_ai_brain import (
    FlickPlan,
    bank_pass_candidates,
    opposing_piece_circles,
    plan_team_flick_candidates,
)
from sim_ai_verify import (
    DEAD_END_CATEGORY,
    REPEAT_CATEGORY,
    STEP_BACK_CATEGORY,
    FlickOutcome,
    _ShotChecker,
    _ball_progress_mm,
    _rank_key,
    _sampled_rank_key,
    _select,
    ball_wholly_in_opponent_half,
    has_next_contact,
    is_exposed,
    plan_last_resort_flick,
    plan_verified_team_flick,
    simulate_flick,
    simulate_plan,
)
from sim_traits import TeamRatings
from sim_physics import (
    AWAY,
    BALL_FRICTION_MM_S2,
    BALL_RADIUS_MM,
    HOME,
    PIECE_RADIUS_MM,
    Body,
    PhysicsWorld,
    Vector2,
    goalkeeper_body,
    PIECE_MASS,
    BALL_MASS,
)


def _piece(body_id: str, team: str, position: Vector2) -> Body:
    """Create a movable player piece for a test world."""
    return Body(
        body_id=body_id,
        position=position,
        radius_mm=PIECE_RADIUS_MM,
        mass=PIECE_MASS,
        team=team,
    )


def _world(pieces: list[Body], ball_position: Vector2) -> PhysicsWorld:
    """Create a world with the given pieces and a ball."""
    ball = Body(
        body_id="ball",
        position=ball_position,
        radius_mm=BALL_RADIUS_MM,
        mass=BALL_MASS,
        kind="ball",
        friction_mm_s2=BALL_FRICTION_MM_S2,
    )
    return PhysicsWorld(pieces, ball)


class SimulateFlickTests(unittest.TestCase):
    """Check that simulated outcomes match what the physics really does."""

    def test_clear_shot_is_reported_as_a_goal(self) -> None:
        """A shot from inside the shooting area scores in the simulation."""
        world = _world(
            [_piece("home-1", HOME, Vector2(0.82, 0.5))],
            Vector2(0.85, 0.5),
        )

        outcome = simulate_flick(world, "home-1", Vector2(1.02, 0.5), 0.75)

        self.assertTrue(outcome.goal)
        self.assertTrue(outcome.ball_contacted)
        self.assertTrue(outcome.keeps_possession)

    def test_piece_on_the_centre_line_is_beaten_by_an_angled_shot(self) -> None:
        """With the centre of the goal blocked, a shot aimed wider scores."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.82, 0.5)),
                _piece("away-1", AWAY, Vector2(0.97, 0.5)),
            ],
            Vector2(0.85, 0.5),
        )

        result = plan_verified_team_flick(
            world,
            HOME,
            {"home-1": 0},
            allow_sampling=False,
        )

        self.assertIsNotNone(result)
        self.assertTrue(result.outcome.goal)
        self.assertEqual(result.plan.action, "shot")
        self.assertNotAlmostEqual(result.plan.ball_target.y, 0.5)

    def test_simulation_leaves_the_original_world_untouched(self) -> None:
        """The world passed in is never modified by a what-if run."""
        world = _world(
            [_piece("home-1", HOME, Vector2(0.4, 0.5))],
            Vector2(0.45, 0.5),
        )

        simulate_flick(world, "home-1", Vector2(0.45, 0.5), 0.4)

        self.assertEqual(world.pieces[0].position, Vector2(0.4, 0.5))
        self.assertEqual(world.ball.position, Vector2(0.45, 0.5))
        self.assertIsNone(world.possession)

    def test_flick_that_misses_the_ball_does_not_keep_possession(self) -> None:
        """A flick away from the ball makes no contact."""
        world = _world(
            [_piece("home-1", HOME, Vector2(0.4, 0.5))],
            Vector2(0.7, 0.5),
        )

        outcome = simulate_flick(world, "home-1", Vector2(0.4, 0.9), 0.2)

        self.assertFalse(outcome.ball_contacted)
        self.assertFalse(outcome.keeps_possession)
        self.assertTrue(outcome.settled)

    def test_ball_hitting_an_opposing_piece_is_reported(self) -> None:
        """Opposing contact is detected and rejects the flick."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.4, 0.5)),
                _piece("away-1", AWAY, Vector2(0.55, 0.5)),
            ],
            Vector2(0.45, 0.5),
        )

        outcome = simulate_flick(world, "home-1", Vector2(0.45, 0.5), 0.6)

        self.assertTrue(outcome.opponent_contact)
        self.assertFalse(outcome.keeps_possession)

    def test_pass_reports_receiver_and_small_teammate_gap(self) -> None:
        """A pass that reaches a teammate names the receiver and its gap."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.5, 0.5)),
                _piece("home-2", HOME, Vector2(0.62, 0.5)),
            ],
            Vector2(0.54, 0.5),
        )

        outcome = simulate_flick(
            world,
            "home-1",
            Vector2(0.54, 0.5),
            0.42,
            touch_counts={"home-1": 2},
        )

        self.assertEqual(outcome.receiver_id, "home-2")
        self.assertIsNotNone(outcome.teammate_gap_mm)
        self.assertLess(outcome.teammate_gap_mm, 30.0)

    def test_pieces_without_touches_left_are_not_counted_as_reachable(self) -> None:
        """A teammate on three touches is not a next flicker."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.5, 0.5)),
                _piece("home-2", HOME, Vector2(0.62, 0.5)),
            ],
            Vector2(0.54, 0.5),
        )

        outcome = simulate_flick(
            world,
            "home-1",
            Vector2(0.54, 0.5),
            0.12,
            touch_counts={"home-1": 2, "home-2": 3},
        )

        self.assertIsNone(outcome.teammate_gap_mm)

    def test_away_team_scores_at_the_home_goal(self) -> None:
        """Attack direction is respected for the away team."""
        world = _world(
            [_piece("away-1", AWAY, Vector2(0.18, 0.5))],
            Vector2(0.15, 0.5),
        )

        outcome = simulate_flick(world, "away-1", Vector2(-0.02, 0.5), 0.75)

        self.assertTrue(outcome.goal)
        self.assertTrue(outcome.ball_in_shooting_area)

    def test_zero_strength_flick_is_not_applied(self) -> None:
        """A flick the engine refuses is reported as not applied."""
        world = _world(
            [_piece("home-1", HOME, Vector2(0.4, 0.5))],
            Vector2(0.45, 0.5),
        )

        outcome = simulate_flick(world, "home-1", Vector2(0.45, 0.5), 0.0)

        self.assertFalse(outcome.flick_applied)
        self.assertFalse(outcome.keeps_possession)

    def test_hitting_a_teammate_before_the_ball_is_a_foul(self) -> None:
        """A flicker that strikes a teammate first does not keep possession."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.40, 0.5)),
                _piece("home-2", HOME, Vector2(0.43, 0.5)),
            ],
            Vector2(0.50, 0.5),
        )

        outcome = simulate_flick(world, "home-1", Vector2(0.50, 0.5), 0.5)

        self.assertTrue(outcome.touched_piece_before_ball)
        self.assertFalse(outcome.keeps_possession)

    def test_touching_the_ball_first_then_a_piece_is_not_a_foul(self) -> None:
        """Contact after the ball is allowed by the rules."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.5, 0.5)),
                _piece("home-2", HOME, Vector2(0.62, 0.5)),
            ],
            Vector2(0.54, 0.5),
        )

        outcome = simulate_flick(world, "home-1", Vector2(0.54, 0.5), 0.5)

        self.assertFalse(outcome.touched_piece_before_ball)

    def test_smashing_is_reported_unless_the_flick_is_a_shot(self) -> None:
        """Driving through two defenders is a foul, but not for a planned shot."""
        defender_x = 0.6 + 30.0 / 1200.0
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.6 - 21.0 / 1200.0, 0.5)),
                _piece("away-1", AWAY, Vector2(defender_x, 0.5 - 10.0 / 800.0)),
                _piece("away-2", AWAY, Vector2(defender_x, 0.5 + 10.0 / 800.0)),
            ],
            Vector2(0.6, 0.5),
        )

        plain = simulate_flick(world, "home-1", Vector2(0.6, 0.5), 0.8)
        shot = simulate_flick(
            world, "home-1", Vector2(0.6, 0.5), 0.8, is_shot=True
        )

        self.assertTrue(plain.smashing)
        self.assertFalse(plain.keeps_possession)
        self.assertFalse(shot.smashing)

    def test_ball_progress_is_signed_by_attack_direction(self) -> None:
        """Moving the ball toward the attacked goal is positive progress."""
        home_world = _world(
            [_piece("home-1", HOME, Vector2(0.45, 0.5))],
            Vector2(0.5, 0.5),
        )
        away_world = _world(
            [_piece("away-1", AWAY, Vector2(0.55, 0.5))],
            Vector2(0.5, 0.5),
        )

        home = simulate_flick(home_world, "home-1", Vector2(0.5, 0.5), 0.3)
        away = simulate_flick(away_world, "away-1", Vector2(0.5, 0.5), 0.3)

        self.assertGreater(home.ball_progress_mm, 0.0)
        self.assertGreater(away.ball_progress_mm, 0.0)

    def test_unknown_piece_and_unnamed_plan_are_rejected(self) -> None:
        """Bad inputs raise instead of returning a misleading outcome."""
        world = _world(
            [_piece("home-1", HOME, Vector2(0.4, 0.5))],
            Vector2(0.45, 0.5),
        )
        plan = FlickPlan(Vector2(0.45, 0.5), Vector2(0.5, 0.5), 0.3)

        with self.assertRaises(ValueError):
            simulate_flick(world, "missing", Vector2(0.45, 0.5), 0.3)
        with self.assertRaises(ValueError):
            simulate_plan(world, plan)


class VerifiedPlanningTests(unittest.TestCase):
    """Check that verified planning only returns flicks that really work."""

    def test_sampling_finds_a_flick_when_the_planner_has_none(self) -> None:
        """A piece beside the ball with no teammate still finds a safe flick."""
        world = _world(
            [_piece("home-1", HOME, Vector2(0.6, 0.3))],
            Vector2(0.55, 0.4),
        )
        self.assertEqual(
            plan_team_flick_candidates(
                [("home-1", Vector2(0.6, 0.3), 0)],
                Vector2(0.55, 0.4),
            ),
            [],
            "The scenario must leave the geometric planner without a plan.",
        )

        without = plan_verified_team_flick(
            world,
            HOME,
            {},
            allow_sampling=False,
        )
        with_sampling = plan_verified_team_flick(world, HOME, {})

        self.assertIsNone(without)
        self.assertIsNotNone(with_sampling)
        self.assertEqual(with_sampling.source, "sampled")
        self.assertTrue(with_sampling.outcome.keeps_possession)

    def test_sampling_does_not_pick_a_flick_that_hits_a_teammate_first(self) -> None:
        """Sampled flicks obey the contact-order foul check."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.45, 0.5)),
                _piece("home-2", HOME, Vector2(0.475, 0.5)),
            ],
            Vector2(0.55, 0.5),
        )

        verified = plan_verified_team_flick(world, HOME, {})

        if verified is not None:
            self.assertFalse(verified.outcome.touched_piece_before_ball)

    def test_scoring_shot_is_chosen_and_reported_as_a_goal(self) -> None:
        """A clear shot is verified as scoring and selected first."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.82, 0.5)),
                _piece("home-2", HOME, Vector2(0.7, 0.62)),
            ],
            Vector2(0.85, 0.5),
        )

        verified = plan_verified_team_flick(world, HOME, {})

        self.assertIsNotNone(verified)
        self.assertEqual(verified.plan.action, "shot")
        self.assertTrue(verified.outcome.goal)

    def test_candidate_that_loses_the_ball_is_not_returned(self) -> None:
        """A flick whose simulation hits an opposing piece is rejected."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.45, 0.5)),
                _piece("away-1", AWAY, Vector2(0.52, 0.5)),
            ],
            Vector2(0.5, 0.5),
        )
        first = plan_team_flick_candidates(
            [("home-1", Vector2(0.45, 0.5), 0)],
            Vector2(0.5, 0.5),
        )[0]
        self.assertTrue(
            simulate_plan(world, first, {}).opponent_contact,
            "The scenario must tempt the planner into hitting the opponent.",
        )

        verified = plan_verified_team_flick(world, HOME, {})

        if verified is not None:
            self.assertTrue(verified.outcome.keeps_possession)
            self.assertFalse(verified.outcome.opponent_contact)

    def test_no_candidates_returns_none(self) -> None:
        """When no piece can reach the ball nothing is returned."""
        world = _world(
            [_piece("home-1", HOME, Vector2(0.05, 0.5))],
            Vector2(0.7, 0.5),
        )

        self.assertIsNone(plan_verified_team_flick(world, HOME, {}))

    def test_verified_planning_does_not_modify_the_world(self) -> None:
        """Choosing a flick leaves every body where it was."""
        world = _world(
            [_piece("home-1", HOME, Vector2(0.45, 0.5))],
            Vector2(0.5, 0.5),
        )

        plan_verified_team_flick(world, HOME, {})

        self.assertEqual(world.pieces[0].position, Vector2(0.45, 0.5))
        self.assertEqual(world.ball.position, Vector2(0.5, 0.5))
        self.assertIsNone(world.possession)

    def test_away_team_gets_a_verified_flick_toward_the_home_goal(self) -> None:
        """Verified planning is direction-aware."""
        world = _world(
            [_piece("away-1", AWAY, Vector2(0.18, 0.5))],
            Vector2(0.15, 0.5),
        )

        verified = plan_verified_team_flick(world, AWAY, {})

        self.assertIsNotNone(verified)
        self.assertTrue(verified.outcome.goal)



def _outcome(
    ball_position: Vector2,
    *,
    progress_mm: float = 0.0,
    goal: bool = False,
    forward_contact: bool = True,
    dead_end: bool = False,
    needs_shot_check: bool = False,
    teammate_gap_mm: float = 20.0,
    exposed: bool = False,
    next_routes: int = 0,
) -> FlickOutcome:
    """Create a possession-keeping outcome for ranking tests."""
    return FlickOutcome(
        flick_applied=True,
        ball_contacted=True,
        opponent_contact=False,
        possession_kept=True,
        goal=goal,
        receiver_id=None,
        ball_position=ball_position,
        ball_travel_mm=abs(progress_mm),
        ball_in_shooting_area=False,
        teammate_gap_mm=teammate_gap_mm,
        settled=True,
        ball_progress_mm=progress_mm,
        forward_contact_available=forward_contact,
        dead_end=dead_end,
        needs_shot_check=needs_shot_check,
        exposed=exposed,
        next_routes=next_routes,
    )


_ADVANCE = FlickPlan(
    piece_target=Vector2(0.5, 0.5),
    ball_target=Vector2(0.5, 0.5),
    strength=0.3,
    action="advance",
    flicking_piece_id="home-1",
)


class NextContactTests(unittest.TestCase):
    """Check the test for a clear, in-range next contact with the ball."""

    def test_clear_in_range_piece_has_a_next_contact(self) -> None:
        """A nearby piece with nothing in the way can play the ball."""
        world = _world(
            [_piece("home-1", HOME, Vector2(0.5, 0.5))],
            Vector2(0.55, 0.5),
        )

        self.assertTrue(has_next_contact(world, ["home-1"]))

    def test_piece_in_the_path_blocks_the_next_contact(self) -> None:
        """A piece between the flicker and the ball blocks the route."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.5, 0.5)),
                _piece("home-2", HOME, Vector2(0.525, 0.5)),
            ],
            Vector2(0.56, 0.5),
        )

        self.assertFalse(has_next_contact(world, ["home-1"]))
        self.assertTrue(has_next_contact(world, ["home-1", "home-2"]))

    def test_ball_out_of_flick_range_has_no_next_contact(self) -> None:
        """A piece more than a full flick away cannot reach the ball."""
        world = _world(
            [_piece("home-1", HOME, Vector2(0.1, 0.5))],
            Vector2(0.7, 0.5),
        )

        self.assertFalse(has_next_contact(world, ["home-1"]))

    def test_behind_ball_depends_on_attack_direction(self) -> None:
        """Only a piece behind the ball counts for a forward next contact."""
        world = _world(
            [_piece("home-1", HOME, Vector2(0.6, 0.5))],
            Vector2(0.55, 0.5),
        )

        self.assertFalse(
            has_next_contact(world, ["home-1"], behind_ball_for=1)
        )
        self.assertTrue(
            has_next_contact(world, ["home-1"], behind_ball_for=-1)
        )

    def test_third_touch_that_blocks_the_only_teammate_is_flagged(self) -> None:
        """A last touch leaving the flicker between teammate and ball fails."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.5, 0.5)),
                _piece("home-2", HOME, Vector2(0.4, 0.5)),
            ],
            Vector2(0.52, 0.5),
        )

        outcome = simulate_flick(
            world,
            "home-1",
            Vector2(0.52, 0.5),
            0.15,
            touch_counts={"home-1": 2},
        )

        self.assertTrue(outcome.keeps_possession)
        self.assertFalse(outcome.next_contact_available)

    def test_same_flick_with_touches_left_keeps_a_next_contact(self) -> None:
        """The flicker itself counts while it still has touches left."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.5, 0.5)),
                _piece("home-2", HOME, Vector2(0.4, 0.5)),
            ],
            Vector2(0.52, 0.5),
        )

        outcome = simulate_flick(
            world,
            "home-1",
            Vector2(0.52, 0.5),
            0.15,
            touch_counts={"home-1": 0},
        )

        self.assertTrue(outcome.next_contact_available)
        self.assertTrue(outcome.forward_contact_available)


class RankingTests(unittest.TestCase):
    """Check step backs, repeats and progress measurement."""

    def test_large_backward_move_is_a_step_back(self) -> None:
        """Moving the ball well back ranks after forward moves."""
        back = _rank_key(
            _ADVANCE,
            _outcome(Vector2(0.4, 0.5), progress_mm=-80.0),
        )
        ahead = _rank_key(
            _ADVANCE,
            _outcome(Vector2(0.6, 0.5), progress_mm=30.0),
        )

        self.assertEqual(back[0], STEP_BACK_CATEGORY)
        self.assertLess(ahead, back)

    def test_returning_to_a_visited_position_is_a_repeat(self) -> None:
        """A ball stopping where it already stopped ranks last."""
        visited = [Vector2(0.5, 0.5)]
        repeat = _rank_key(_ADVANCE, _outcome(Vector2(0.5, 0.5)), visited)
        back = _rank_key(
            _ADVANCE,
            _outcome(Vector2(0.4, 0.5), progress_mm=-80.0),
            visited,
        )

        self.assertEqual(repeat[0], REPEAT_CATEGORY)
        self.assertLess(back, repeat)

    def test_a_goal_is_never_a_repeat(self) -> None:
        """Scoring ranks first even at a visited position."""
        key = _rank_key(
            _ADVANCE,
            _outcome(Vector2(0.5, 0.5), goal=True),
            [Vector2(0.5, 0.5)],
        )

        self.assertEqual(key[0], 0)

    def test_teammate_behind_the_ball_is_preferred(self) -> None:
        """Between equal moves, one leaving a forward contact ranks first."""
        ready = _rank_key(_ADVANCE, _outcome(Vector2(0.6, 0.5)))
        not_ready = _rank_key(
            _ADVANCE,
            _outcome(Vector2(0.6, 0.5), forward_contact=False),
        )

        self.assertLess(ready, not_ready)

    def test_progress_in_shooting_area_is_toward_the_goal_mouth(self) -> None:
        """Along the goal line toward the goal counts as progress."""
        toward = _ball_progress_mm(
            Vector2(0.99, 0.8),
            Vector2(0.99, 0.7),
            HOME,
        )
        away = _ball_progress_mm(
            Vector2(0.99, 0.6),
            Vector2(0.99, 0.7),
            HOME,
        )
        mirrored = _ball_progress_mm(
            Vector2(0.01, 0.8),
            Vector2(0.01, 0.7),
            AWAY,
        )

        self.assertGreater(toward, 0.0)
        self.assertLess(away, 0.0)
        self.assertAlmostEqual(toward, mirrored)

    def test_progress_outside_shooting_area_is_along_the_length(self) -> None:
        """With Q106 A off, only movement along X counts outside the area."""
        with patch("sim_ai_verify.PROGRESS_TOWARD_GOAL_EVERYWHERE", False):
            self.assertAlmostEqual(
                _ball_progress_mm(Vector2(0.5, 0.5), Vector2(0.55, 0.3), HOME),
                0.05 * 1200.0,
            )

    def test_progress_toward_the_goal_everywhere(self) -> None:
        """Q106 A: outside the area an inward flick counts more than one up the wing."""
        start = Vector2(779.0 / 1200.0, 231.0 / 800.0)
        up_the_wing = Vector2(879.0 / 1200.0, 231.0 / 800.0)
        inward = Vector2(
            (779.0 + 100.0 * 0.928) / 1200.0, (231.0 + 100.0 * 0.372) / 800.0
        )
        for team, mirror in ((HOME, False), (AWAY, True)):
            def frame(point: Vector2) -> Vector2:
                return Vector2(1.0 - point.x, point.y) if mirror else point
            wing = _ball_progress_mm(frame(start), frame(up_the_wing), team)
            middle = _ball_progress_mm(frame(start), frame(inward), team)
            self.assertGreater(middle, wing, team)
            self.assertGreater(wing, 0.0, team)

    def test_slow_siege_floor(self) -> None:
        """Q109 A: nearer than the floor to the goal mouth gains nothing."""
        def at(mm_out: float) -> Vector2:
            return Vector2((1200.0 - mm_out) / 1200.0, 0.5)

        def mirrored(point: Vector2) -> Vector2:
            return Vector2(1.0 - point.x, point.y)

        floor = sim_ai_verify.SLOW_SIEGE_FLOOR_MM
        with patch.object(sim_ai_verify, "STOP_THE_SLOW_SIEGE", True):
            for team, frame in ((HOME, lambda p: p), (AWAY, mirrored)):
                inside = _ball_progress_mm(frame(at(140.0)), frame(at(40.0)), team)
                across = _ball_progress_mm(frame(at(300.0)), frame(at(100.0)), team)
                self.assertAlmostEqual(inside, 0.0, msg=team)
                self.assertAlmostEqual(across, 300.0 - floor, msg=team)
        with patch.object(sim_ai_verify, "STOP_THE_SLOW_SIEGE", False):
            self.assertAlmostEqual(_ball_progress_mm(at(140.0), at(40.0), HOME), 100.0)

    def test_open_goal_counts_what_the_keeper_and_pieces_leave(self) -> None:
        """Q109 B: an empty goal is fully open; the keeper and a blocker cut it."""
        ball = Vector2(1.0 - 150.0 / 1200.0, 0.5)
        half_span = 60.0 - BALL_RADIUS_MM
        span = math.degrees(2.0 * math.atan(half_span / 150.0))

        empty = _world([], ball)
        keeper = _world([goalkeeper_body(AWAY)], ball)
        walled = _world(
            [goalkeeper_body(AWAY), _piece("away-1", AWAY, Vector2(1.0 - 75.0 / 1200.0, 0.5))],
            ball,
        )

        open_empty = sim_ai_verify.open_goal_deg(empty, HOME)
        open_keeper = sim_ai_verify.open_goal_deg(keeper, HOME)
        open_walled = sim_ai_verify.open_goal_deg(walled, HOME)

        self.assertAlmostEqual(open_empty, span)
        self.assertLess(open_keeper, open_empty)
        self.assertGreater(open_keeper, 0.0)
        self.assertLess(open_walled, open_keeper)
        mirrored = _world([goalkeeper_body(HOME)], Vector2(150.0 / 1200.0, 0.5))
        self.assertAlmostEqual(sim_ai_verify.open_goal_deg(mirrored, AWAY), open_keeper)

    def test_open_goal_counts_nothing_in_the_goal_area_depth(self) -> None:
        """Q109 B: on the goal line beside the post the open angle is zero."""
        beside_post = _world([goalkeeper_body(AWAY)], Vector2(1.0 - 20.0 / 1200.0, 0.6))
        far_out = _world([goalkeeper_body(AWAY)], Vector2(1.0 - 250.0 / 1200.0, 0.6))
        wide = _world([goalkeeper_body(AWAY)], Vector2(1.0 - 150.0 / 1200.0, 0.8))
        centred = _world([goalkeeper_body(AWAY)], Vector2(1.0 - 150.0 / 1200.0, 0.5))

        self.assertEqual(sim_ai_verify.open_goal_deg(beside_post, HOME), 0.0)
        self.assertGreater(sim_ai_verify.open_goal_deg(far_out, HOME), 0.0)
        self.assertLess(
            sim_ai_verify.open_goal_deg(wide, HOME),
            sim_ai_verify.open_goal_deg(centred, HOME),
        )

    def test_more_open_goal_ranks_first(self) -> None:
        """Q109 B: with the setting on, more open goal beats more progress."""
        wide_open = replace(
            _outcome(Vector2(0.9, 0.5), progress_mm=30.0), open_goal_deg=60.0
        )
        closer = replace(
            _outcome(Vector2(0.95, 0.5), progress_mm=90.0), open_goal_deg=10.0
        )
        with patch.object(sim_ai_verify, "PREFER_SHOOTING_ANGLE", True):
            self.assertLess(_rank_key(_ADVANCE, wide_open), _rank_key(_ADVANCE, closer))
        with patch.object(sim_ai_verify, "PREFER_SHOOTING_ANGLE", False):
            self.assertGreater(_rank_key(_ADVANCE, wide_open), _rank_key(_ADVANCE, closer))
        self.assertTrue(sim_ai_verify.PREFER_SHOOTING_ANGLE)

    def test_slow_siege_floor_on_for_equal_players(self) -> None:
        """Kept on 2026-12-20 (Q109 A)."""
        self.assertTrue(sim_ai_verify.STOP_THE_SLOW_SIEGE)

    def test_long_advance_ranks_below_a_controlled_one(self) -> None:
        """Q106 B: past 200 mm of travel an advance gives way to a controlled one."""
        long_run = replace(
            _outcome(Vector2(0.7, 0.5), progress_mm=116.0), ball_travel_mm=227.0
        )
        controlled = replace(
            _outcome(Vector2(0.6, 0.5), progress_mm=74.0), ball_travel_mm=151.0
        )
        strong = replace(_ADVANCE, strength=1.0)
        gentle = replace(_ADVANCE, strength=0.59)
        self.assertLess(_rank_key(gentle, controlled), _rank_key(strong, long_run))
        with patch("sim_ai_verify.PREFER_CONTROLLED_FLICKS", False):
            self.assertLess(
                _rank_key(strong, long_run), _rank_key(gentle, controlled)
            )
        long_pass = replace(_ADVANCE, action="pass")
        self.assertEqual(
            _rank_key(long_pass, long_run)[5], 0, "passes are exempt"
        )

    def test_dead_end_ranks_after_a_repeat(self) -> None:
        """A flick that stalls the attack ranks last of all."""
        visited = [Vector2(0.5, 0.5)]
        repeat = _rank_key(_ADVANCE, _outcome(Vector2(0.5, 0.5)), visited)
        dead_end = _rank_key(
            _ADVANCE,
            _outcome(Vector2(0.6, 0.5), progress_mm=30.0, dead_end=True),
            visited,
        )

        self.assertEqual(dead_end[0], DEAD_END_CATEGORY)
        self.assertLess(repeat, dead_end)


class BalancedAdvanceTests(unittest.TestCase):
    """Check the balanced, possession-first ranking and the exposed check."""

    def test_longer_safe_advance_beats_a_short_one(self) -> None:
        """Between equally safe advances, more progress wins over strength."""
        short = _rank_key(
            replace(_ADVANCE, strength=0.2),
            _outcome(Vector2(0.53, 0.5), progress_mm=30.0),
        )
        long = _rank_key(
            replace(_ADVANCE, strength=0.4),
            _outcome(Vector2(0.58, 0.5), progress_mm=90.0),
        )

        self.assertLess(long, short)

    def test_progress_beyond_the_limit_earns_nothing_more(self) -> None:
        """Past 100 mm, lower strength decides again."""
        limit = _rank_key(
            replace(_ADVANCE, strength=0.4),
            _outcome(Vector2(0.58, 0.5), progress_mm=100.0),
        )
        further = _rank_key(
            replace(_ADVANCE, strength=0.6),
            _outcome(Vector2(0.62, 0.5), progress_mm=150.0),
        )

        self.assertLess(limit, further)

    def test_a_bold_team_ranks_ground_above_support(self) -> None:
        """Q148: a long flick away from support wins for a bold team, and only for it."""
        near = replace(_ADVANCE, strength=0.2), _outcome(
            Vector2(0.53, 0.5), progress_mm=30.0
        )
        far = replace(_ADVANCE, strength=0.5), _outcome(
            Vector2(0.65, 0.5), progress_mm=180.0, teammate_gap_mm=220.0
        )
        for risk, bold in ((0, False), (50, False), (100, True)):
            limits = TeamRatings(risk=risk).flick_limits
            for rank in (_rank_key, _sampled_rank_key):
                with self.subTest(risk=risk, rank=rank.__name__):
                    self.assertEqual(
                        rank(*far, (), limits) < rank(*near, (), limits), bold
                    )

    def test_a_cautious_team_calls_a_shorter_flick_overhit(self) -> None:
        """Q148: a ball running 170 mm is controlled, unless the team is cautious."""
        ran = replace(_outcome(Vector2(0.6, 0.5)), ball_travel_mm=170.0)
        overhit = [
            _rank_key(_ADVANCE, ran, (), TeamRatings(risk=risk).flick_limits)[5]
            for risk in (0, 50, 100)
        ]
        self.assertEqual(overhit, [1, 0, 0])

    def test_possession_safety_beats_progress(self) -> None:
        """A short advance near a teammate beats a long one that is not."""
        safe = _rank_key(
            _ADVANCE,
            _outcome(Vector2(0.53, 0.5), progress_mm=30.0),
        )
        far = _rank_key(
            _ADVANCE,
            _outcome(
                Vector2(0.58, 0.5),
                progress_mm=100.0,
                teammate_gap_mm=250.0,
            ),
        )

        self.assertLess(safe, far)

    def test_exposed_advance_ranks_below_an_unexposed_one(self) -> None:
        """Exposure outranks progress, for planned and sampled flicks."""
        covered = _outcome(Vector2(0.53, 0.5), progress_mm=30.0)
        exposed = _outcome(Vector2(0.58, 0.5), progress_mm=90.0, exposed=True)

        self.assertLess(
            _rank_key(_ADVANCE, covered),
            _rank_key(_ADVANCE, exposed),
        )
        covered_key = _sampled_rank_key(_ADVANCE, covered)
        exposed_key = _sampled_rank_key(_ADVANCE, exposed)
        assert covered_key is not None and exposed_key is not None
        self.assertLess(covered_key, exposed_key)

    def test_opposing_piece_near_the_gap_exposes_it(self) -> None:
        """A defender close beside the piece-to-ball gap can block it."""
        attacker = _piece("home-1", HOME, Vector2(0.45, 0.5))
        defender = _piece("away-1", AWAY, Vector2(0.47, 0.53))
        world = _world([attacker, defender], Vector2(0.5, 0.5))

        self.assertTrue(is_exposed(world, HOME, [attacker]))

    def test_distant_opposing_piece_does_not_expose_the_gap(self) -> None:
        """A defender beyond its capped reach cannot block."""
        attacker = _piece("home-1", HOME, Vector2(0.45, 0.5))
        defender = _piece("away-1", AWAY, Vector2(0.95, 0.1))
        world = _world([attacker, defender], Vector2(0.5, 0.5))

        self.assertFalse(is_exposed(world, HOME, [attacker]))

    def test_no_opposing_pieces_is_never_exposed(self) -> None:
        """Training and the harness have no defenders, so no exposure."""
        attacker = _piece("home-1", HOME, Vector2(0.45, 0.5))
        world = _world([attacker], Vector2(0.5, 0.5))

        self.assertFalse(is_exposed(world, HOME, [attacker]))

    def test_simulated_flick_reports_exposure(self) -> None:
        """simulate_flick sets exposed when a defender sits by the gap."""
        attacker = _piece("home-1", HOME, Vector2(0.45, 0.5))
        beside = _piece("away-1", AWAY, Vector2(0.52, 0.535))
        far = _piece("away-1", AWAY, Vector2(0.53, 0.9))

        exposed = simulate_flick(
            _world([attacker, beside], Vector2(0.48, 0.5)),
            "home-1",
            Vector2(0.48, 0.5),
            0.3,
        )
        covered = simulate_flick(
            _world([attacker, far], Vector2(0.48, 0.5)),
            "home-1",
            Vector2(0.48, 0.5),
            0.3,
        )

        self.assertTrue(exposed.keeps_possession)
        self.assertTrue(exposed.exposed)
        self.assertTrue(covered.keeps_possession)
        self.assertFalse(covered.exposed)


def _blocked_lane_world(blocked: bool, team: str = HOME) -> PhysicsWorld:
    """Create a final-touch pass whose direct lane may be blocked.

    The passer stands diagonally behind the ball on its final touch, the
    receiver is further up the pitch on the ball's line, and an opposing
    piece may stand between them.

    Args:
        blocked: Whether to place the opposing piece in the direct lane.
        team: The attacking team; the layout is mirrored for the away team.

    Returns:
        PhysicsWorld: The test world.
    """

    def fx(value: float) -> float:
        """Mirror an X coordinate for the away team."""
        return value if team == HOME else 1.0 - value

    opponent = AWAY if team == HOME else HOME
    pieces = [
        _piece(f"{team}-1", team, Vector2(fx(0.30), 0.30)),
        _piece(f"{team}-2", team, Vector2(fx(0.60), 0.25)),
    ]
    if blocked:
        pieces.append(
            _piece(f"{opponent}-b1", opponent, Vector2(fx(0.45), 0.25))
        )
    return _world(pieces, Vector2(fx(0.33), 0.25))


class BankPassVerifyTests(unittest.TestCase):
    """Check when bank passes are simulated and chosen."""

    def test_blocked_lane_on_final_touch_keeps_the_ball_another_way(
        self,
    ) -> None:
        """With the direct pass blocked, a setup or bank pass keeps the ball.

        Since step 3.5 the planner sees the blocker, so it can find a setup
        pass around it; before that only the bank stage rescued this
        position. Either keeps possession; a direct pass never is used.
        """
        for team in (HOME, AWAY):
            with self.subTest(team=team):
                result = plan_verified_team_flick(
                    _blocked_lane_world(True, team),
                    team,
                    {f"{team}-1": 2},
                )

                self.assertIsNotNone(result)
                assert result is not None
                self.assertTrue(
                    result.plan.action == "setup" or result.plan.bank
                )
                self.assertTrue(result.outcome.keeps_possession)

    def test_bank_passes_reach_the_receiver_round_a_blocked_lane(self) -> None:
        """Bank passes are offered past the blocker and the best one works."""
        world = _blocked_lane_world(True)
        pieces = [
            (piece.body_id, piece.position, {"home-1": 2}.get(piece.body_id, 0))
            for piece in world.pieces
            if piece.team == HOME
        ]

        banks = bank_pass_candidates(
            pieces,
            world.ball.position,
            opposing_piece_circles(world.pieces, HOME),
        )

        self.assertTrue(banks)
        outcomes = [simulate_plan(world, plan, {"home-1": 2}) for plan in banks]
        self.assertTrue(
            any(
                outcome.keeps_possession and outcome.receiver_id == "home-2"
                for outcome in outcomes
            )
        )

    def test_planner_does_not_propose_a_flick_through_an_opponent(
        self,
    ) -> None:
        """Seeing the opposing piece, the planner stops proposing flicks into it.

        Without the circles the planner proposes a flick that simulation
        rejects for touching the opposing piece; with them it does not.
        """
        world = _blocked_lane_world(True)
        counts = {"home-1": 2}
        pieces = [
            (piece.body_id, piece.position, counts.get(piece.body_id, 0))
            for piece in world.pieces
            if piece.team == HOME
        ]
        blind = plan_team_flick_candidates(pieces, world.ball.position)
        seeing = plan_team_flick_candidates(
            pieces,
            world.ball.position,
            opposing_piece_circles(world.pieces, HOME),
        )

        def hits_opponent(plan) -> bool:
            """Return whether a candidate touches the opposing piece."""
            outcome = simulate_plan(world, plan, counts)
            return outcome.opponent_contact or outcome.touched_piece_before_ball

        self.assertTrue(any(hits_opponent(plan) for plan in blind))
        self.assertTrue(seeing)
        self.assertFalse(any(hits_opponent(plan) for plan in seeing))

    def test_open_lane_uses_a_direct_pass(self) -> None:
        """When a direct flick works, no bank pass is chosen."""
        result = plan_verified_team_flick(
            _blocked_lane_world(False),
            HOME,
            {"home-1": 2},
        )

        self.assertIsNotNone(result)
        assert result is not None
        self.assertFalse(result.plan.bank)

    def test_setting_off_simulates_bank_passes_every_time(self) -> None:
        """Turning the trigger off tries bank passes beside direct ones."""
        world = _blocked_lane_world(False)
        only_when_needed = plan_verified_team_flick(world, HOME, {"home-1": 2})
        always = plan_verified_team_flick(
            world,
            HOME,
            {"home-1": 2},
            bank_only_when_no_direct=False,
        )

        assert only_when_needed is not None and always is not None
        self.assertGreater(
            always.candidates_tried,
            only_when_needed.candidates_tried,
        )


class _FixedChecker:
    """Stand-in shot checker that always gives the same answer.

    Attributes:
        one_two: The one-two lookahead is off for this stand-in.
    """

    one_two = False

    def __init__(self, answer: bool) -> None:
        """Store the answer and start counting calls.

        Args:
            answer: What ``scores_next`` returns.
        """
        self.answer = answer
        self.calls = 0

    def scores_next(self, plan: FlickPlan) -> bool:
        """Return the fixed answer and count the call.

        Args:
            plan: The flick being checked; ignored.

        Returns:
            bool: The fixed answer.
        """
        self.calls += 1
        return self.answer

    def defender_check_due(self, outcome: FlickOutcome) -> bool:
        """Return ``False``: this stand-in never checks the defender.

        Args:
            outcome: The flick's outcome; ignored.

        Returns:
            bool: Always ``False``.
        """
        return False


# Lone forward: home-1 is just behind the ball and both teammates are more
# than a full flick (600 mm) from it.
_LONE_PIECES = (
    ("home-1", Vector2(0.60, 0.5)),
    ("home-2", Vector2(0.05, 0.3)),
    ("home-3", Vector2(0.05, 0.7)),
)


def _lone_forward_world(ball_x: float) -> PhysicsWorld:
    """Return a world with a lone forward just behind the ball.

    Args:
        ball_x: Normalized X of the ball; the forward stands 24 mm behind it.

    Returns:
        PhysicsWorld: The test world.
    """
    pieces = [
        _piece(
            body_id,
            HOME,
            Vector2(ball_x - 0.02, 0.5) if body_id == "home-1" else position,
        )
        for body_id, position in _LONE_PIECES
    ]
    return _world(pieces, Vector2(ball_x, 0.5))


class DeadEndTests(unittest.TestCase):
    """Check the lone forward's dead end and the lookahead around it."""

    def test_second_touch_short_of_the_area_is_a_dead_end(self) -> None:
        """A lone piece left on its final touch outside the area stalls."""
        world = _lone_forward_world(0.62)

        outcome = simulate_flick(
            world,
            "home-1",
            Vector2(0.62, 0.5),
            0.15,
            touch_counts={"home-1": 1},
        )

        self.assertTrue(outcome.keeps_possession)
        self.assertFalse(outcome.ball_in_shooting_area)
        self.assertTrue(outcome.dead_end)
        self.assertFalse(outcome.needs_shot_check)

    def test_first_touch_is_not_a_dead_end(self) -> None:
        """With two touches still to come the piece is not yet stuck."""
        world = _lone_forward_world(0.62)

        outcome = simulate_flick(
            world,
            "home-1",
            Vector2(0.62, 0.5),
            0.15,
            touch_counts={"home-1": 0},
        )

        self.assertFalse(outcome.dead_end)

    def test_teammate_in_range_prevents_a_dead_end(self) -> None:
        """A final touch can still pass to a teammate within flick range."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.60, 0.5)),
                _piece("home-2", HOME, Vector2(0.40, 0.5)),
            ],
            Vector2(0.62, 0.5),
        )

        outcome = simulate_flick(
            world,
            "home-1",
            Vector2(0.62, 0.5),
            0.15,
            touch_counts={"home-1": 1},
        )

        self.assertFalse(outcome.dead_end)

    def test_second_touch_inside_the_area_needs_a_shot_check(self) -> None:
        """Inside the area the final touch may still score, so it is checked."""
        world = _lone_forward_world(0.82)

        outcome = simulate_flick(
            world,
            "home-1",
            Vector2(0.82, 0.5),
            0.15,
            touch_counts={"home-1": 1},
        )

        self.assertTrue(outcome.ball_in_shooting_area)
        self.assertFalse(outcome.dead_end)
        self.assertTrue(outcome.needs_shot_check)

    def test_failed_shot_check_demotes_the_flick(self) -> None:
        """A flick whose final touch cannot score loses to any other move."""
        checked = _rank_key(
            _ADVANCE,
            _outcome(Vector2(0.8, 0.5), progress_mm=30.0, needs_shot_check=True),
        )
        back = _rank_key(
            _ADVANCE,
            _outcome(Vector2(0.4, 0.5), progress_mm=-80.0),
        )
        entries = [
            (checked, _ADVANCE, _outcome(Vector2(0.8, 0.5), needs_shot_check=True)),
            (back, _ADVANCE, _outcome(Vector2(0.4, 0.5), progress_mm=-80.0)),
        ]

        chosen = _select(entries, _FixedChecker(False), DEAD_END_CATEGORY)

        self.assertIsNotNone(chosen)
        self.assertEqual(chosen[0], back)

    def test_passed_shot_check_keeps_the_flick(self) -> None:
        """A flick whose final touch can score keeps its normal rank."""
        checked = _rank_key(
            _ADVANCE,
            _outcome(Vector2(0.8, 0.5), progress_mm=30.0, needs_shot_check=True),
        )
        checker = _FixedChecker(True)

        chosen = _select(
            [
                (
                    checked,
                    _ADVANCE,
                    _outcome(Vector2(0.8, 0.5), needs_shot_check=True),
                ),
            ],
            checker,
            DEAD_END_CATEGORY,
        )

        self.assertEqual(chosen[0], checked)
        self.assertEqual(checker.calls, 1)

    def test_only_failed_checks_left_is_reported_as_a_dead_end(self) -> None:
        """With nothing else available the failed flick is kept, ranked last."""
        checked = _rank_key(
            _ADVANCE,
            _outcome(Vector2(0.8, 0.5), needs_shot_check=True),
        )

        chosen = _select(
            [
                (
                    checked,
                    _ADVANCE,
                    _outcome(Vector2(0.8, 0.5), needs_shot_check=True),
                ),
            ],
            _FixedChecker(False),
            DEAD_END_CATEGORY,
        )

        self.assertEqual(chosen[0][0], DEAD_END_CATEGORY)

    def test_lone_forward_second_touch_reaches_the_shooting_area(self) -> None:
        """Far from the area, touch 2 carries the ball in instead of stalling.

        The ball starts 176 mm short of the shooting line, beyond the reach of
        a short planned advance or the usual sampled strengths, as in harness
        seed 69.
        """
        world = _lone_forward_world(0.62)

        result = plan_verified_team_flick(world, HOME, {"home-1": 1})

        self.assertIsNotNone(result)
        self.assertFalse(result.outcome.dead_end)
        self.assertTrue(result.outcome.ball_in_shooting_area)


# Q44: home-1 is on its last touch beside the ball; home-2 is the only
# teammate, and away-1 can block-flick across the lane from the ball to it.
_CUT_OFF_COUNTS = {"home-1": 2, "home-2": 0}


def _cut_off_world() -> PhysicsWorld:
    """Return a world where a final touch can be cut off by the defender.

    Returns:
        PhysicsWorld: The world.
    """
    return _world(
        [
            _piece("home-1", HOME, Vector2(0.48, 0.5)),
            _piece("home-2", HOME, Vector2(0.30, 0.25)),
            _piece("away-1", AWAY, Vector2(0.40, 0.30)),
        ],
        Vector2(0.5, 0.5),
    )


def _cut_off_plan(world: PhysicsWorld) -> FlickPlan:
    """Return home-1's first final-touch candidate that the defender cuts off.

    Args:
        world: The world from ``_cut_off_world``.

    Returns:
        FlickPlan: The candidate.

    Raises:
        AssertionError: If no such candidate exists.
    """
    candidates = plan_team_flick_candidates(
        [
            (body.body_id, body.position, _CUT_OFF_COUNTS[body.body_id])
            for body in world.pieces
            if body.team == HOME
        ],
        world.ball.position,
        opposing_piece_circles(world.pieces, HOME),
    )
    for plan in candidates:
        if plan.flicking_piece_id != "home-1":
            continue
        outcome = simulate_plan(world, plan, _CUT_OFF_COUNTS)
        if (
            outcome.keeps_possession
            and outcome.final_touch
            and _ShotChecker(world, HOME, _CUT_OFF_COUNTS, None).cut_off(plan)
        ):
            return plan
    raise AssertionError("No cut-off candidate in the test position.")


class DefenderLookaheadTests(unittest.TestCase):
    """Check the final-touch look at the defender's reply (Q44)."""

    def test_final_touch_is_flagged_only_when_touches_run_out(self) -> None:
        """A flick on touch 3 that keeps the ball is a final touch; touch 1 is not."""
        world = _world([_piece("home-1", HOME, Vector2(0.48, 0.5))], Vector2(0.5, 0.5))

        last = simulate_flick(world, "home-1", Vector2(0.49, 0.5), 0.15, {"home-1": 2})
        first = simulate_flick(world, "home-1", Vector2(0.49, 0.5), 0.15, {"home-1": 0})

        self.assertTrue(last.keeps_possession)
        self.assertTrue(last.final_touch)
        self.assertFalse(first.final_touch)

    def test_defender_reply_can_cut_off_a_final_touch(self) -> None:
        """The defender's block-flick across the only lane cuts the flick off."""
        world = _cut_off_world()
        plan = _cut_off_plan(world)
        before = [(body.body_id, body.position) for body in world.pieces]

        self.assertTrue(_ShotChecker(world, HOME, _CUT_OFF_COUNTS, None).cut_off(plan))
        self.assertEqual(
            [(body.body_id, body.position) for body in world.pieces], before
        )

    def test_check_is_skipped_when_switched_off_or_without_defenders(self) -> None:
        """With both settings off, or no defending pieces, nothing is cut off."""
        world = _cut_off_world()
        plan = _cut_off_plan(world)
        off = _ShotChecker(
            world,
            HOME,
            _CUT_OFF_COUNTS,
            None,
            anticipate_defender=False,
            anticipate_single_route=False,
        )
        no_defence = _world(
            [body for body in world.clone().pieces if body.team == HOME],
            world.ball.position,
        )

        self.assertFalse(off.cut_off(plan))
        self.assertFalse(
            _ShotChecker(no_defence, HOME, _CUT_OFF_COUNTS, None).cut_off(plan)
        )

    def test_reused_candidate_board_gives_the_same_answer(self) -> None:
        """A remembered simulation (candidate 5) answers as a fresh one does.

        The candidate loop hands its settled board to the checker; the
        defender check takes it (it changes the board), so a second check
        simulates the flick again and still agrees.
        """
        world = _cut_off_world()
        plan = _cut_off_plan(world)
        fresh = _ShotChecker(world, HOME, _CUT_OFF_COUNTS, None)
        reusing = _ShotChecker(world, HOME, _CUT_OFF_COUNTS, None)

        outcome = sim_ai_verify._simulate_candidate(
            world, plan, _CUT_OFF_COUNTS, reusing
        )
        remembered = reusing._settled(plan, keep=True)
        _, again = sim_ai_verify._run_flick(
            world,
            plan.flicking_piece_id,
            plan.piece_target,
            plan.strength,
            _CUT_OFF_COUNTS,
        )

        self.assertEqual(outcome, simulate_plan(world, plan, _CUT_OFF_COUNTS))
        self.assertEqual(
            [(b.body_id, b.position, b.velocity) for b in remembered.pieces],
            [(b.body_id, b.position, b.velocity) for b in again.pieces],
        )
        self.assertEqual(remembered.ball.position, again.ball.position)
        self.assertEqual(reusing.cut_off(plan), fresh.cut_off(plan))
        self.assertEqual(reusing.cut_off(plan), fresh.cut_off(plan))
        self.assertEqual(reusing.simulated, fresh.simulated)

    def test_cut_off_flick_ranks_as_a_dead_end(self) -> None:
        """A cut-off flick is kept only as a dead end, never discarded."""
        world = _cut_off_world()
        plan = _cut_off_plan(world)
        outcome = simulate_plan(world, plan, _CUT_OFF_COUNTS)
        entry = (_rank_key(plan, outcome), plan, outcome)

        chosen = _select(
            [entry],
            _ShotChecker(world, HOME, _CUT_OFF_COUNTS, None),
            DEAD_END_CATEGORY,
        )

        self.assertIsNotNone(chosen)
        self.assertEqual(chosen[0][0], DEAD_END_CATEGORY)
        self.assertIs(chosen[1], plan)

    def test_defender_check_budget_is_limited(self) -> None:
        """Once the budget is spent, final touches are no longer checked."""
        world = _cut_off_world()
        plan = _cut_off_plan(world)
        checker = _ShotChecker(
            world, HOME, _CUT_OFF_COUNTS, None, defender_budget=1
        )

        self.assertTrue(checker.cut_off(plan))
        self.assertFalse(checker.cut_off(plan))


class _CountingChecker(_ShotChecker):
    """Real checker that records which flicks it is asked to cut off."""

    def __init__(self, *args, **kwargs) -> None:
        """Create the checker with an empty call list.

        Args:
            *args: Passed to ``_ShotChecker``.
            **kwargs: Passed to ``_ShotChecker``.
        """
        super().__init__(*args, **kwargs)
        self.checked: list[FlickPlan] = []

    def cut_off(self, plan: FlickPlan) -> bool:
        """Record the plan, then answer as the real checker does.

        Args:
            plan: The flick being checked.

        Returns:
            bool: The real checker's answer.
        """
        self.checked.append(plan)
        return super().cut_off(plan)


class SingleRouteTests(unittest.TestCase):
    """The defender check widened to flicks that leave one route (Q69)."""

    def _flick(self, teammate: Vector2) -> FlickOutcome:
        """Return a short first-touch advance by home-1 with a teammate placed.

        Args:
            teammate: Where home-2 stands.

        Returns:
            FlickOutcome: The simulated outcome.
        """
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.48, 0.5)),
                _piece("home-2", HOME, teammate),
            ],
            Vector2(0.5, 0.5),
        )
        return simulate_flick(
            world, "home-1", Vector2(0.49, 0.5), 0.15, {"home-1": 0, "home-2": 0}
        )

    def test_single_route_flagged_when_only_one_piece_can_reach(self) -> None:
        """With the teammate out of range, only the flicker can play next."""
        alone = self._flick(Vector2(0.02, 0.1))
        supported = self._flick(Vector2(0.45, 0.4))

        self.assertTrue(alone.keeps_possession)
        self.assertFalse(alone.final_touch)
        self.assertTrue(alone.single_route)
        self.assertFalse(supported.single_route)

    def test_single_route_flick_is_checked_against_the_defender(self) -> None:
        """The chooser asks the checker about a single-route flick, if on."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.48, 0.5)),
                _piece("home-2", HOME, Vector2(0.02, 0.1)),
                _piece("away-1", AWAY, Vector2(0.75, 0.5)),
            ],
            Vector2(0.5, 0.5),
        )
        counts = {"home-1": 0, "home-2": 0}
        plan = FlickPlan(
            piece_target=Vector2(0.49, 0.5),
            ball_target=Vector2(0.53, 0.5),
            strength=0.15,
            flicking_piece_id="home-1",
        )
        outcome = simulate_plan(world, plan, counts)
        self.assertTrue(outcome.single_route)
        entry = (_rank_key(plan, outcome), plan, outcome)

        on = _CountingChecker(world, HOME, counts, None)
        off = _CountingChecker(
            world, HOME, counts, None, anticipate_single_route=False
        )
        _select([entry], on, DEAD_END_CATEGORY)
        _select([entry], off, DEAD_END_CATEGORY)

        self.assertEqual(on.checked, [plan])
        self.assertEqual(off.checked, [])

    def test_flicker_with_touches_left_counts_as_a_route(self) -> None:
        """The Q44 cut-off position is not cut off if the flicker can play on."""
        world = _cut_off_world()
        plan = _cut_off_plan(world)
        counts = {"home-1": 1, "home-2": 0}

        self.assertFalse(_ShotChecker(world, HOME, counts, None).cut_off(plan))


class KickOffVerifyTests(unittest.TestCase):
    """The kick-off restrictions in verified planning (Q55)."""

    def test_whole_ball_must_be_past_the_halfway_line(self) -> None:
        """The ball's centre must be one radius past the line, per direction."""
        margin = BALL_RADIUS_MM / 1200.0
        self.assertTrue(ball_wholly_in_opponent_half(Vector2(0.5 + margin, 0.5), HOME))
        self.assertFalse(ball_wholly_in_opponent_half(Vector2(0.5 + margin / 2, 0.5), HOME))
        self.assertFalse(ball_wholly_in_opponent_half(Vector2(0.45, 0.5), HOME))
        self.assertTrue(ball_wholly_in_opponent_half(Vector2(0.5 - margin, 0.5), AWAY))
        self.assertFalse(ball_wholly_in_opponent_half(Vector2(0.55, 0.5), AWAY))

    def test_only_the_taker_flicks_and_the_ball_crosses(self) -> None:
        """A closer teammate is ignored; the chosen flick ends in the opponent's half."""
        gap = (BALL_RADIUS_MM + PIECE_RADIUS_MM + 2.0) / 1200.0
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.5 - gap, 0.5)),
                _piece("home-2", HOME, Vector2(0.5, 0.5 - 0.03)),
                _piece("home-3", HOME, Vector2(0.25, 0.85)),
            ],
            Vector2(0.5, 0.5),
        )

        verified = plan_verified_team_flick(
            world, HOME, {}, kick_off_piece_id="home-2"
        )

        self.assertIsNotNone(verified)
        self.assertEqual(verified.plan.flicking_piece_id, "home-2")
        self.assertTrue(
            ball_wholly_in_opponent_half(verified.outcome.ball_position, HOME)
        )

    def test_away_kick_off_goes_toward_decreasing_x(self) -> None:
        """The away taker's kick-off ends wholly in the home half."""
        gap = (BALL_RADIUS_MM + PIECE_RADIUS_MM + 2.0) / 1200.0
        world = _world(
            [
                _piece("away-2", AWAY, Vector2(0.5 + gap, 0.5)),
                _piece("away-1", AWAY, Vector2(0.75, 0.15)),
            ],
            Vector2(0.5, 0.5),
        )

        verified = plan_verified_team_flick(
            world, AWAY, {}, kick_off_piece_id="away-2"
        )

        self.assertIsNotNone(verified)
        self.assertEqual(verified.plan.flicking_piece_id, "away-2")
        self.assertTrue(
            ball_wholly_in_opponent_half(verified.outcome.ball_position, AWAY)
        )


def _mm(x_mm: float, y_mm: float) -> Vector2:
    """Return a normalized point from millimetres on the 1,200 x 800 pitch."""
    return Vector2(x_mm / 1200.0, y_mm / 800.0)


class LastResortTests(unittest.TestCase):
    """Q65: a flick that touches the ball legally when none keeps it."""

    def _deadlock_world(self) -> PhysicsWorld:
        """Return the boxed-in ball seen in a seed 10 match (2026-12-05)."""
        return _world(
            [
                _piece("home-1", HOME, _mm(300, 120)),
                _piece("home-2", HOME, _mm(332, 345)),
                _piece("home-3", HOME, _mm(309, 376)),
                _piece("home-4", HOME, _mm(300, 680)),
                _piece("away-1", AWAY, _mm(354, 366)),
                _piece("away-2", AWAY, _mm(465, 401)),
                _piece("away-3", AWAY, _mm(900, 400)),
                _piece("away-4", AWAY, _mm(339, 389)),
                goalkeeper_body(HOME),
                goalkeeper_body(AWAY),
            ],
            _mm(332, 368),
        )

    def test_deadlock_has_no_safe_flick_but_a_last_resort_for_both(self) -> None:
        """Neither team can keep the ball, but each can still play it."""
        world = self._deadlock_world()
        for team in (HOME, AWAY):
            with self.subTest(team=team):
                world.possession = team
                self.assertIsNone(plan_verified_team_flick(world, team, {}))
                choice = plan_last_resort_flick(world, team, {})
                self.assertIsNotNone(choice)
                self.assertEqual(choice.source, "last_resort")
                self.assertTrue(choice.outcome.is_legal_touch)
                self.assertEqual(
                    team,
                    next(
                        piece.team
                        for piece in world.pieces
                        if piece.body_id == choice.plan.flicking_piece_id
                    ),
                )

    def test_ball_pinned_behind_the_keeper_can_still_be_played(self) -> None:
        """A ball on the goal line beside the keeper still has a last resort.

        From a seed 5 match (2026-12-05): with the keeper and opposing
        pieces as planner obstacles, no exploratory contact point was left,
        so both sides kept making stuck moves.
        """
        world = _world(
            [
                _piece("home-1", HOME, _mm(268, 216)),
                _piece("home-2", HOME, _mm(904, 300)),
                _piece("home-3", HOME, _mm(307, 402)),
                _piece("home-4", HOME, _mm(1174, 270)),
                _piece("away-1", AWAY, _mm(881, 295)),
                _piece("away-2", AWAY, _mm(330, 212)),
                _piece("away-3", AWAY, _mm(913, 323)),
                _piece("away-4", AWAY, _mm(330, 391)),
                goalkeeper_body(HOME, y=396 / 800),
                goalkeeper_body(AWAY, y=300 / 800),
            ],
            _mm(1192, 285),
        )
        world.possession = HOME
        choice = plan_last_resort_flick(world, HOME, {})
        self.assertIsNotNone(choice)
        self.assertEqual(choice.plan.flicking_piece_id, "home-4")
        self.assertTrue(choice.outcome.is_legal_touch)

    def test_ball_wedged_behind_the_keeper_needs_a_grazing_contact(self) -> None:
        """A ball between the keeper's back face and the goal line is playable.

        From the same seed 5 match after the fix above: the ball rested
        behind the keeper, and every contact point up to 14 mm off centre
        clipped the keeper's corner first. Only the near-grazing offsets of
        ``LAST_RESORT_CONTACT_OFFSETS_MM`` reach it.
        """
        world = _world(
            [
                _piece("home-1", HOME, _mm(267.7, 216.4)),
                _piece("home-2", HOME, _mm(904.0, 299.8)),
                _piece("home-3", HOME, _mm(306.7, 402.0)),
                _piece("home-4", HOME, _mm(1020.5, 289.5)),
                _piece("away-1", AWAY, _mm(880.9, 295.0)),
                _piece("away-2", AWAY, _mm(330.0, 212.0)),
                _piece("away-3", AWAY, _mm(913.4, 322.8)),
                _piece("away-4", AWAY, _mm(330.4, 391.2)),
                goalkeeper_body(HOME, y=395.8 / 800),
                goalkeeper_body(AWAY, y=299.8 / 800),
            ],
            _mm(1193.0, 293.3),
        )
        world.possession = HOME
        self.assertIsNone(plan_verified_team_flick(world, HOME, {}))
        choice = plan_last_resort_flick(world, HOME, {})
        self.assertIsNotNone(choice)
        self.assertTrue(choice.outcome.is_legal_touch)

    def test_spent_pieces_and_the_kick_off_taker_limit_the_choice(self) -> None:
        """Only pieces with touches left (or the kick-off taker) may flick."""
        world = self._deadlock_world()
        world.possession = HOME
        spent = {f"home-{n}": 3 for n in range(1, 5)}
        self.assertIsNone(plan_last_resort_flick(world, HOME, spent))
        choice = plan_last_resort_flick(
            world, HOME, {}, kick_off_piece_id="home-2"
        )
        if choice is not None:
            self.assertEqual(choice.plan.flicking_piece_id, "home-2")

    def test_own_goal_is_not_a_legal_touch(self) -> None:
        """A flick into the team's own goal is flagged and never chosen."""
        world = _world(
            [_piece("home-1", HOME, Vector2(0.10, 0.5))],
            Vector2(0.10 - (PIECE_RADIUS_MM + BALL_RADIUS_MM + 2.0) / 1200.0, 0.5),
        )
        world.possession = HOME
        outcome = simulate_flick(world, "home-1", Vector2(0.0, 0.5), 0.6)
        self.assertTrue(outcome.own_goal)
        self.assertFalse(outcome.is_legal_touch)
        self.assertFalse(outcome.keeps_possession)

    def test_a_shot_ranks_first(self) -> None:
        """A shot on goal is preferred, even past a keeper that may save it."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.85, 0.43)),
                _piece("away-1", AWAY, Vector2(0.92, 0.48)),
                goalkeeper_body(AWAY, y=0.472),
            ],
            Vector2(0.88, 0.43),
        )
        world.possession = HOME
        choice = plan_last_resort_flick(world, HOME, {})
        self.assertIsNotNone(choice)
        self.assertEqual(choice.plan.action, "shot")


class OwnGoalVerifyTests(unittest.TestCase):
    """A flick the AI simulates into its own goal never keeps the ball."""

    def test_ball_on_own_goal_line_is_not_played_into_own_net(self) -> None:
        """The seed 15 match board (2026-12-08): ball 6.6 mm from home's line.

        Home has just taken over after a save. Before the fix the sampled
        fallback chose home-3's flick, which its own simulation showed going
        into home's net, because possession stays with home in the trial.
        """
        world = _world(
            [
                _piece("home-1", HOME, _mm(79.94, 406.82)),
                _piece("home-2", HOME, _mm(369.87, 357.5)),
                _piece("home-3", HOME, _mm(66.99, 378.49)),
                _piece("home-4", HOME, _mm(47.85, 543.59)),
                _piece("away-1", AWAY, _mm(9.25, 336.75)),
                _piece("away-2", AWAY, _mm(91.69, 375.7)),
                _piece("away-3", AWAY, _mm(900.0, 400.0)),
                _piece("away-4", AWAY, _mm(62.54, 681.83)),
                goalkeeper_body(HOME, y=350.5 / 800.0),
                goalkeeper_body(AWAY),
            ],
            _mm(6.57, 404.33),
        )
        world.possession = HOME
        choice = plan_verified_team_flick(world, HOME, {})
        if choice is not None:
            self.assertFalse(choice.outcome.own_goal)
            self.assertTrue(choice.outcome.keeps_possession)


class OwnKeeperTests(unittest.TestCase):
    """Q96: a flick is never played off the team's own goalkeeper."""

    @staticmethod
    def _board():
        """Return the seed 6 (2-2) board at 01:50 on 2026-12-15, rounded.

        Home has just won the ball 108 mm from its own goal line, in front
        of the goal mouth, with home-2 on the far side of it.

        Returns:
            PhysicsWorld: The board with home in possession.
        """
        world = _world(
            [
                _piece("home-1", HOME, _mm(182, 383)),
                _piece("home-2", HOME, _mm(183, 325)),
                _piece("home-3", HOME, _mm(567, 341)),
                _piece("home-4", HOME, _mm(399, 366)),
                _piece("away-1", AWAY, _mm(407, 428)),
                _piece("away-2", AWAY, _mm(14, 323)),
                _piece("away-3", AWAY, _mm(391, 405)),
                _piece("away-4", AWAY, _mm(103, 251)),
                goalkeeper_body(HOME, y=388 / 800),
                goalkeeper_body(AWAY),
            ],
            _mm(108, 362),
        )
        world.possession = HOME
        return world

    def test_rebound_off_own_keeper_does_not_keep_the_ball(self) -> None:
        """home-2's flick at its own goal rebounds off its keeper: refused."""
        outcome = simulate_flick(
            self._board(), "home-2", _mm(108, 362), 0.7157, {}
        )

        self.assertTrue(outcome.own_keeper_contact)
        self.assertFalse(outcome.own_goal)
        self.assertFalse(outcome.keeps_possession)
        self.assertFalse(outcome.is_legal_touch)
        with patch.object(sim_ai_verify, "NEVER_PLAY_OFF_OWN_KEEPER", False):
            self.assertTrue(outcome.keeps_possession)
            self.assertTrue(outcome.is_legal_touch)

    def test_chosen_flick_avoids_the_own_keeper(self) -> None:
        """The chooser plays a short nudge instead of the keeper rebound."""
        choice = plan_verified_team_flick(self._board(), HOME, {})

        self.assertIsNotNone(choice)
        self.assertFalse(choice.outcome.own_keeper_contact)
        self.assertTrue(choice.outcome.keeps_possession)
        self.assertLess(choice.outcome.ball_travel_mm, 50.0)

    def test_switched_off_the_rebound_is_chosen(self) -> None:
        """With the setting off, the old choice (the rebound) comes back."""
        with patch.object(sim_ai_verify, "NEVER_PLAY_OFF_OWN_KEEPER", False):
            choice = plan_verified_team_flick(self._board(), HOME, {})

        self.assertIsNotNone(choice)
        self.assertTrue(choice.outcome.own_keeper_contact)


class SupportTests(unittest.TestCase):
    """Q71: prefer flicks that leave two or more pieces able to play next."""

    def _flick(self, teammate: Vector2) -> FlickOutcome:
        """Return a short first-touch advance by home-1 with a teammate placed.

        Args:
            teammate: Where home-2 stands.

        Returns:
            FlickOutcome: The simulated outcome.
        """
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.48, 0.5)),
                _piece("home-2", HOME, teammate),
            ],
            Vector2(0.5, 0.5),
        )
        return simulate_flick(
            world, "home-1", Vector2(0.49, 0.5), 0.15, {"home-1": 0, "home-2": 0}
        )

    def test_routes_are_counted_after_the_flick(self) -> None:
        """The flicker and an in-range teammate make two routes."""
        alone = self._flick(Vector2(0.02, 0.1))
        grouped = self._flick(Vector2(0.45, 0.4))

        self.assertEqual(alone.next_routes, 1)
        self.assertFalse(alone.supported)
        self.assertEqual(grouped.next_routes, 2)
        self.assertTrue(grouped.supported)

    def test_supported_advance_beats_a_longer_lone_one(self) -> None:
        """With the setting on, support outranks progress (planned, sampled)."""
        grouped = _outcome(Vector2(0.53, 0.5), progress_mm=30.0, next_routes=2)
        alone = _outcome(Vector2(0.58, 0.5), progress_mm=90.0, next_routes=1)

        with patch.object(sim_ai_verify, "PREFER_SUPPORT", True):
            self.assertLess(
                _rank_key(_ADVANCE, grouped), _rank_key(_ADVANCE, alone)
            )
            grouped_key = _sampled_rank_key(_ADVANCE, grouped)
            alone_key = _sampled_rank_key(_ADVANCE, alone)
        assert grouped_key is not None and alone_key is not None
        self.assertLess(grouped_key, alone_key)

    def test_switched_off_progress_decides_again(self) -> None:
        """With the setting off (the default, Q72), the longer advance wins."""
        grouped = _outcome(Vector2(0.53, 0.5), progress_mm=30.0, next_routes=2)
        alone = _outcome(Vector2(0.58, 0.5), progress_mm=90.0, next_routes=1)

        with patch.object(sim_ai_verify, "PREFER_SUPPORT", False):
            self.assertLess(
                _rank_key(_ADVANCE, alone), _rank_key(_ADVANCE, grouped)
            )

    def test_a_goal_counts_as_supported(self) -> None:
        """A goal is never marked down for leaving no route."""
        self.assertTrue(
            _outcome(Vector2(1.0, 0.5), goal=True, next_routes=0).supported
        )


class _OneTwoChecker(_FixedChecker):
    """Stand-in checker with the one-two lookahead on.

    Attributes:
        one_two: The lookahead is on.
        good: Strengths of the plans whose follow-up is good.
        checked: Strengths of the plans checked, in order.
    """

    one_two = True

    def __init__(self, good: set[float]) -> None:
        """Store which plans have a good follow-up.

        Args:
            good: Strengths of the plans whose follow-up is good.
        """
        super().__init__(True)
        self.good = good
        self.checked: list[float] = []

    def good_follow_up(self, plan: FlickPlan) -> bool:
        """Return whether the plan is marked good, and record the check.

        Args:
            plan: The flick being checked.

        Returns:
            bool: Whether its strength is in ``good``.
        """
        self.checked.append(plan.strength)
        return plan.strength in self.good


def _ranked(strength: float, outcome: FlickOutcome) -> tuple:
    """Return a ranked advance entry whose plan has the given strength."""
    plan = replace(_ADVANCE, strength=strength)
    return _rank_key(plan, outcome), plan, outcome


class OneTwoTests(unittest.TestCase):
    """Q94 C, Q98: the one-two lookahead among equally safe flicks."""

    def test_good_follow_up_beats_more_progress(self) -> None:
        """A shorter advance with a good follow-up beats a longer one."""
        far = _ranked(0.3, _outcome(Vector2(0.58, 0.5), progress_mm=90.0))
        near = _ranked(0.2, _outcome(Vector2(0.53, 0.5), progress_mm=30.0))

        on = _OneTwoChecker({0.2})
        chosen_on = _select([far, near], on, DEAD_END_CATEGORY)
        chosen_off = _select([far, near], _FixedChecker(True), DEAD_END_CATEGORY)

        self.assertEqual(chosen_on[1].strength, 0.2)
        self.assertEqual(on.checked, [0.3, 0.2])
        self.assertEqual(chosen_off[1].strength, 0.3)

    def test_without_a_good_follow_up_the_best_is_kept(self) -> None:
        """If no checked flick has a good follow-up, the usual best wins."""
        far = _ranked(0.3, _outcome(Vector2(0.58, 0.5), progress_mm=90.0))
        near = _ranked(0.2, _outcome(Vector2(0.53, 0.5), progress_mm=30.0))

        chosen = _select([near, far], _OneTwoChecker(set()), DEAD_END_CATEGORY)

        self.assertEqual(chosen[1].strength, 0.3)

    def test_a_less_safe_flick_is_never_preferred(self) -> None:
        """The follow-up ranks after the safety keys: no forward contact loses."""
        safe = _ranked(0.3, _outcome(Vector2(0.53, 0.5), progress_mm=30.0))
        unsafe = _ranked(
            0.2,
            _outcome(Vector2(0.58, 0.5), progress_mm=90.0, forward_contact=False),
        )

        checker = _OneTwoChecker({0.2})
        chosen = _select([unsafe, safe], checker, DEAD_END_CATEGORY)

        self.assertEqual(chosen[1].strength, 0.3)
        self.assertEqual(checker.checked, [0.3])

    def test_a_goal_is_used_without_a_check(self) -> None:
        """A scoring flick is chosen at once."""
        goal = _ranked(0.6, _outcome(Vector2(1.0, 0.5), goal=True))

        checker = _OneTwoChecker(set())
        chosen = _select([goal], checker, DEAD_END_CATEGORY)

        self.assertTrue(chosen[2].goal)
        self.assertEqual(checker.checked, [])

    def test_checks_are_capped(self) -> None:
        """At most MAX_ONE_TWO_CHECKS flicks are checked per selection."""
        entries = [
            _ranked(0.1 * k, _outcome(Vector2(0.55, 0.5), progress_mm=50.0))
            for k in range(1, 7)
        ]

        checker = _OneTwoChecker(set())
        _select(entries, checker, DEAD_END_CATEGORY)

        self.assertEqual(
            len(checker.checked), sim_ai_verify.MAX_ONE_TWO_CHECKS
        )

    @staticmethod
    def _board(with_partner: bool) -> PhysicsWorld:
        """Return home-1 just behind the ball, with or without home-2 nearby.

        Args:
            with_partner: Whether home-2 stands 80 mm to the side of the ball.

        Returns:
            PhysicsWorld: The board, home in possession, one away piece.
        """
        pieces = [_piece("home-1", HOME, Vector2(0.48, 0.5))]
        if with_partner:
            pieces.append(_piece("home-2", HOME, Vector2(0.50, 0.40)))
        pieces.append(_piece("away-1", AWAY, Vector2(0.75, 0.6)))
        world = _world(pieces, Vector2(0.50, 0.5))
        world.possession = HOME
        return world

    def test_follow_up_needs_a_different_piece(self) -> None:
        """home-1's advance has a good follow-up only when home-2 is there."""
        results = []
        for with_partner in (True, False):
            world = self._board(with_partner)
            plan = plan_team_flick_candidates(
                [("home-1", Vector2(0.48, 0.5), 0)], world.ball.position, []
            )[0]
            checker = _ShotChecker(world, HOME, {}, None, one_two=True)
            results.append(checker.good_follow_up(plan))
            self.assertGreater(checker.simulated, 0)

        self.assertEqual(results, [True, False])

    def test_planning_with_the_lookahead_simulates_more(self) -> None:
        """Switched on, a decision simulates the follow-ups as well."""
        world = self._board(True)

        off = plan_verified_team_flick(world, HOME, {}, one_two_lookahead=False)
        on = plan_verified_team_flick(world, HOME, {}, one_two_lookahead=True)

        assert off is not None and on is not None
        self.assertGreater(on.candidates_tried, off.candidates_tried)

    def test_off_by_default(self) -> None:
        """Equal players do not use it until it is measured and kept."""
        self.assertFalse(sim_ai_verify.ONE_TWO_LOOKAHEAD)


class StrongShotTests(unittest.TestCase):
    """Q97 A: prefer the strongest shot that scores."""

    @staticmethod
    def _board() -> PhysicsWorld:
        """Return home-1 50 mm behind the ball inside the shooting area."""
        world = _world(
            [_piece("home-1", HOME, Vector2(0.80, 0.5)), goalkeeper_body(AWAY)],
            Vector2(0.85, 0.5),
        )
        world.possession = HOME
        return world

    def test_stronger_versions_are_tried_first(self) -> None:
        """Each shot gains stronger versions, capped at full strength."""
        shot = replace(_ADVANCE, action="shot", strength=0.4)
        advance = replace(_ADVANCE, strength=0.2)

        plans = sim_ai_verify._with_strong_shots([shot, advance])

        expected = [1.0, 0.8, 0.6, 0.4, 0.2]
        self.assertEqual(len(plans), len(expected))
        for plan, strength in zip(plans, expected):
            self.assertAlmostEqual(plan.strength, strength)
        self.assertEqual(plans[-1].action, "advance")

    def test_no_shots_leaves_the_list_alone(self) -> None:
        """Without shots the candidates are unchanged."""
        self.assertEqual(sim_ai_verify._with_strong_shots([_ADVANCE]), [_ADVANCE])

    def test_switched_on_the_scoring_shot_is_stronger(self) -> None:
        """On this board the chosen shot is harder with the setting on."""
        world = self._board()

        with patch.object(sim_ai_verify, "PREFER_STRONG_SHOTS", False):
            off = plan_verified_team_flick(world, HOME, {})
        with patch.object(sim_ai_verify, "PREFER_STRONG_SHOTS", True):
            on = plan_verified_team_flick(world, HOME, {})

        assert off is not None and on is not None
        self.assertTrue(off.outcome.goal)
        self.assertTrue(on.outcome.goal)
        self.assertGreater(on.plan.strength, off.plan.strength)

    def test_on_for_equal_players(self) -> None:
        """Kept on 2026-12-16 (Q97 A)."""
        self.assertTrue(sim_ai_verify.PREFER_STRONG_SHOTS)


class ChanceShotTests(unittest.TestCase):
    """Q107 A, Q108 B: shots judged by their chance of scoring."""

    @staticmethod
    def _likely_save_board() -> PhysicsWorld:
        """Return a board whose best shot scores about three times in eight."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.821, 0.558)),
                _piece("away-1", AWAY, Vector2(0.893, 0.497)),
                goalkeeper_body(AWAY, y=0.518),
            ],
            Vector2(0.869, 0.535),
        )
        world.possession = HOME
        return world

    @staticmethod
    def _good_chance_board() -> PhysicsWorld:
        """Return a board whose best shot scores at least half the time."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.762, 0.428)),
                _piece("away-1", AWAY, Vector2(0.920, 0.465)),
                goalkeeper_body(AWAY, y=0.495),
            ],
            Vector2(0.809, 0.419),
        )
        world.possession = HOME
        return world

    def test_off_until_measured(self) -> None:
        """Built off; switched on only if the measurement is kept."""
        self.assertFalse(sim_ai_verify.CHANCE_BASED_SHOOTING)

    def test_estimate_repeats_and_leaves_the_board_alone(self) -> None:
        """The same board gives the same chance, and nothing moves."""
        world = self._likely_save_board()
        ball = world.ball.position

        first, simulated = sim_ai_verify._plan_chance_shot(world, HOME, {}, None, [])
        second, _ = sim_ai_verify._plan_chance_shot(world, HOME, {}, None, [])

        assert first is not None and second is not None
        self.assertFalse(first.outcome.goal)
        self.assertEqual(first.chance, second.chance)
        self.assertEqual(first.plan, second.plan)
        self.assertGreaterEqual(first.chance, sim_ai_verify.CHANCE_SHOT_MIN_CHANCE)
        self.assertLess(first.chance, sim_ai_verify.CHANCE_SHOT_SURE_CHANCE)
        self.assertLessEqual(
            simulated,
            sim_ai_verify.CHANCE_SHOT_AIMS
            * (len(sim_ai_verify.SHOT_STRENGTH_FACTORS) + 1
               + sim_ai_verify.CHANCE_SHOT_SAMPLES),
        )
        self.assertEqual(world.ball.position, ball)

    def test_good_chance_ranks_like_a_goal(self) -> None:
        """A chance of a half or more is shot, where today it is not."""
        world = self._good_chance_board()

        off = plan_verified_team_flick(world, HOME, {}, chance_shots=False)
        on = plan_verified_team_flick(world, HOME, {}, chance_shots=True)

        assert off is not None and on is not None
        self.assertNotEqual(off.plan.action, "shot")
        self.assertEqual(on.plan.action, "shot")
        assert on.chance is not None
        self.assertGreaterEqual(on.chance, sim_ai_verify.CHANCE_SHOT_SURE_CHANCE)

    def test_safe_move_on_an_early_touch_beats_a_likely_save(self) -> None:
        """On touch 1 the safe advance is kept over a 25-50% shot."""
        world = self._likely_save_board()

        off = plan_verified_team_flick(world, HOME, {}, chance_shots=False)
        on = plan_verified_team_flick(world, HOME, {}, chance_shots=True)

        assert off is not None and on is not None
        self.assertEqual(on.plan, off.plan)
        self.assertIsNone(on.chance)

    def test_last_touch_takes_the_likely_save(self) -> None:
        """On the piece's last touch the 25-50% shot is taken."""
        world = self._likely_save_board()

        on = plan_verified_team_flick(world, HOME, {"home-1": 2}, chance_shots=True)

        assert on is not None
        self.assertEqual(on.plan.action, "shot")
        assert on.chance is not None
        self.assertGreaterEqual(on.chance, sim_ai_verify.CHANCE_SHOT_MIN_CHANCE)
        self.assertLess(on.chance, sim_ai_verify.CHANCE_SHOT_SURE_CHANCE)

    def test_no_estimate_outside_the_shooting_area(self) -> None:
        """With the ball outside the shooting area no shot is estimated."""
        world = _world(
            [_piece("home-1", HOME, Vector2(0.55, 0.5)), goalkeeper_body(AWAY)],
            Vector2(0.6, 0.5),
        )
        world.possession = HOME

        with patch.object(sim_ai_verify, "_plan_chance_shot") as estimate:
            plan_verified_team_flick(world, HOME, {}, chance_shots=True)

        estimate.assert_not_called()



class LongPassVerifyTests(unittest.TestCase):
    """Check when an aimed long pass replaces a hoof on a last touch (Q95 D)."""

    def _board(
        self, receiver: Vector2, passer: Vector2 = Vector2(0.4578, 0.5403)
    ) -> PhysicsWorld:
        """Return a board with home-1 behind the ball and home-2 far away."""
        world = _world(
            [
                _piece("home-1", HOME, passer),
                _piece("home-2", HOME, receiver),
            ],
            Vector2(0.5, 0.5),
        )
        world.possession = HOME
        return world

    @staticmethod
    def _hoof():
        """Return a fake exploratory flick that sends the ball 360 mm."""
        return (
            replace(_ADVANCE, strength=1.0),
            replace(
                _outcome(Vector2(0.8, 0.5), progress_mm=360.0),
                ball_travel_mm=360.0,
            ),
            1,
            sim_ai_verify.LEVEL_ADVANCE,
        )

    @staticmethod
    def _controlled():
        """Return a fake exploratory flick that sends the ball 60 mm."""
        return (
            _ADVANCE,
            _outcome(Vector2(0.55, 0.5), progress_mm=60.0),
            1,
            sim_ai_verify.LEVEL_ADVANCE,
        )

    def _plan(self, world, sampled, setting=True, **kwargs):
        """Plan with no planned flicks and the given exploratory flick."""
        with patch.object(
            sim_ai_verify, "LONG_PASSES_ON_LAST_TOUCH", setting
        ), patch.object(
            sim_ai_verify, "plan_team_flick_candidates", return_value=[]
        ), patch.object(
            sim_ai_verify, "_best_sampled_flick", return_value=sampled
        ):
            return plan_verified_team_flick(world, HOME, {"home-1": 2}, **kwargs)

    def test_forward_long_pass_replaces_a_hoof(self) -> None:
        """An aimed pass toward the teammate is played instead of the hoof."""
        result = self._plan(self._board(Vector2(0.75, 0.3)), self._hoof())

        assert result is not None
        self.assertEqual(result.source, "planned")
        self.assertEqual(result.plan.action, "pass")
        self.assertEqual(result.plan.receiver_piece_id, "home-2")
        self.assertTrue(result.outcome.keeps_possession)
        if result.outcome.receiver_id is None:
            assert result.outcome.teammate_gap_mm is not None
            self.assertLess(result.outcome.teammate_gap_mm, 200.0)
        else:
            self.assertEqual(result.outcome.receiver_id, "home-2")

    def test_backward_long_pass_replaces_a_hoof(self) -> None:
        """A step-back pass to a teammate behind also replaces the hoof."""
        world = self._board(Vector2(0.25, 0.5), passer=Vector2(0.55, 0.5))
        result = self._plan(world, self._hoof())

        assert result is not None
        self.assertEqual(result.plan.receiver_piece_id, "home-2")
        self.assertLess(
            result.outcome.ball_progress_mm, -sim_ai_verify.STEP_BACK_MM
        )

    def test_a_controlled_exploratory_flick_is_kept(self) -> None:
        """A short exploratory flick is never replaced, and no pass is tried."""
        with patch.object(sim_ai_verify, "long_pass_candidates") as candidates:
            result = self._plan(
                self._board(Vector2(0.75, 0.3)), self._controlled()
            )

        assert result is not None
        self.assertEqual(result.source, "sampled")
        candidates.assert_not_called()

    def test_switched_off_keeps_the_hoof(self) -> None:
        """With the setting off the hoof is played."""
        result = self._plan(
            self._board(Vector2(0.75, 0.3)), self._hoof(), setting=False
        )

        assert result is not None
        self.assertEqual(result.source, "sampled")

    def test_never_at_a_kick_off(self) -> None:
        """The kick-off taker plays no long pass."""
        with patch.object(sim_ai_verify, "long_pass_candidates") as candidates:
            self._plan(
                self._board(Vector2(0.75, 0.3)),
                self._hoof(),
                kick_off_piece_id="home-1",
            )

        candidates.assert_not_called()

    def test_on_for_equal_players(self) -> None:
        """The setting is on for equal players (kept 2026-12-21)."""
        self.assertTrue(sim_ai_verify.LONG_PASSES_ON_LAST_TOUCH)


if __name__ == "__main__":
    unittest.main()
