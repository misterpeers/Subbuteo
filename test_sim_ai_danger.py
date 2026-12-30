"""Tests for the defender reading the danger near goal (phase 5, ``sim_ai_danger``)."""

import unittest
from random import Random
from unittest.mock import patch

import sim_ai_danger
import sim_traits
from sim_ai_brain import block_flick_cap
from sim_ai_chances import plan_goal_speed
from sim_ai_danger import _danger_with_error, block_candidates, plan_danger_block
from sim_ai_defence import SHOT_LINE_CAP_BONUS, plan_defender_block
from sim_ai_flick import distance_between_mm
from sim_ai_verify import plan_verified_team_flick, simulate_plan
from sim_physics import AWAY, HOME
from sim_traits import TeamRatings
from sim_turns import _decide_block
from test_sim_ai_chances import _board

# A defender that always looks for the danger.
ALERT = TeamRatings(defence=100)

# Boards from seeds 8 and 1. The usual block leaves a shot that scores most of the time,
# and another legal block stops it.
OPEN_DOOR = (
    (
        AWAY,
        HOME,
        "home-2",
        (1107.2, 399.4),
        {
            "away-1": (278.5, 365.3),
            "away-2": (664.7, 129.3),
            "away-3": (1108.5, 376.0),
            "away-4": (315.4, 310.0),
            "home-1": (617.6, 107.2),
            "home-2": (1021.7, 355.6),
            "home-3": (245.0, 386.1),
            "home-4": (1080.2, 295.2),
        },
        (354.7, 392.5),
    ),
    (
        HOME,
        AWAY,
        "away-4",
        (130.7, 355.8),
        {
            "away-1": (180.9, 247.6),
            "away-2": (199.2, 288.6),
            "away-3": (900.0, 400.0),
            "away-4": (142.8, 391.1),
            "home-1": (300.0, 120.0),
            "home-2": (94.6, 378.8),
            "home-3": (338.1, 457.7),
            "home-4": (272.6, 363.5),
        },
        (392.9, 400.0),
    ),
)


class ReadTheDangerTests(unittest.TestCase):
    """The defender picks the block that leaves the attack the worst shot."""

    def _choices(self, case):
        """Return the board, both teams, touches, the usual block and the better one."""
        defending, attacking, last_touch, ball, spots, keepers = case
        world = _board(ball, spots, keepers)
        touches = {last_touch: 1}
        usual = plan_defender_block(world, defending, attacking, last_touch)
        with patch.object(sim_ai_danger, "READ_DANGER", True):
            better = plan_danger_block(
                world, defending, attacking, touches, None, usual, ALERT
            )
        return world, defending, attacking, touches, usual, better

    def test_stops_a_shot_the_usual_block_leaves(self) -> None:
        """Measured again with fresh errors, far fewer of the attack's shots score."""
        for case in OPEN_DOOR:
            with self.subTest(defending=case[0]):
                world, *teams, touches, usual, better = self._choices(case)
                self.assertIsNotNone(better)
                left = [
                    _danger_with_error(world, plan, *teams, touches, None, Random(5))
                    for plan in (usual, better)
                ]
                self.assertGreater(left[0], 0.5)
                self.assertLess(left[1], 0.25)

    def test_the_board_is_not_changed(self) -> None:
        """Planning works on copies, and repeats exactly."""
        world, defending, attacking, touches, usual, better = self._choices(
            OPEN_DOOR[0]
        )
        before = world.snapshot()
        with patch.object(sim_ai_danger, "READ_DANGER", True):
            again = plan_danger_block(
                world, defending, attacking, touches, None, usual, ALERT
            )
        self.assertEqual(again, better)
        self.assertEqual(world.snapshot(), before)

    def test_blocks_stay_within_the_strength_cap(self) -> None:
        """No block on offer is stronger than the rules allow (Q22, Q82)."""
        defending, attacking, last_touch, ball, spots, keepers = OPEN_DOOR[0]
        world = _board(ball, spots, keepers)
        plans = block_candidates(world, defending, attacking, {last_touch: 1})
        self.assertTrue(plans)
        self.assertEqual(plans, sorted(plans, key=lambda plan: plan.strength))
        for plan in plans:
            piece = next(b for b in world.pieces if b.body_id == plan.piece_id)
            self.assertEqual(piece.team, defending)
            cap = block_flick_cap(
                distance_between_mm(piece.position, world.ball.position)
            )
            bonus = SHOT_LINE_CAP_BONUS if plan.route.kind == "shot" else 0.0
            self.assertLessEqual(plan.strength, cap + bonus)

    def test_keeps_the_usual_block_when_off_unseen_or_harmless(self) -> None:
        """Nothing changes unless a player looks and sees a real danger."""
        world, defending, attacking, touches, usual, _ = self._choices(OPEN_DOOR[0])
        for on, ratings in ((False, ALERT), (True, TeamRatings(defence=0))):
            with (
                self.subTest(on=on),
                patch.object(sim_ai_danger, "READ_DANGER", on),
                patch.object(sim_traits, "DANGER_READ_AT_ZERO", 0.0),
            ):
                self.assertIsNone(
                    plan_danger_block(
                        world, defending, attacking, touches, None, usual, ratings
                    )
                )
        spent = {f"{attacking}-{number}": 3 for number in range(1, 5)}
        far = _board((600.0, 400.0), OPEN_DOOR[0][4], OPEN_DOOR[0][5])
        with (
            patch.object(sim_ai_danger, "READ_DANGER", True),
            patch.object(sim_ai_danger, "block_candidates", side_effect=AssertionError),
        ):
            for board, counts in ((world, spent), (far, touches)):
                self.assertIsNone(
                    plan_danger_block(
                        board, defending, attacking, counts, None, usual, ALERT
                    )
                )

    def test_the_match_decision_uses_it(self) -> None:
        """The turn controller plays the better block."""
        world, defending, attacking, touches, usual, better = self._choices(
            OPEN_DOOR[1]
        )
        last_touch = OPEN_DOOR[1][2]
        for on, expected in ((True, better), (False, usual)):
            with (
                self.subTest(on=on),
                patch.object(sim_ai_danger, "READ_DANGER", on),
            ):
                self.assertEqual(
                    _decide_block(
                        world, defending, attacking, last_touch, touches, [], ALERT
                    ),
                    expected,
                )


class GoalSpeedTests(unittest.TestCase):
    """The quick goal check agrees with the full simulation."""

    def test_same_goals_and_speeds(self) -> None:
        """Every flick on offer scores, or not, at the same speed either way."""
        goals = 0
        for case in OPEN_DOOR:
            _, attacking, last_touch, ball, spots, keepers = case
            world = _board(ball, spots, keepers)
            chosen = plan_verified_team_flick(world, attacking, {last_touch: 1})
            for plan in (chosen.plan, *chosen.planned):
                full = simulate_plan(world, plan)
                speed = plan_goal_speed(world, plan)
                self.assertEqual(speed, full.goal_speed_mm_s if full.goal else 0.0)
                goals += full.goal
        self.assertGreater(goals, 0)


if __name__ == "__main__":
    unittest.main()
