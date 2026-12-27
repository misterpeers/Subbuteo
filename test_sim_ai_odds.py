"""Tests for playing the odds (phase 5, ``sim_ai_odds``)."""

import unittest
from random import Random
from unittest.mock import patch

import sim_ai_chances
import sim_ai_odds
from sim_ai_odds import flick_odds, plan_odds_flick
from sim_ai_verify import plan_verified_team_flick
from sim_physics import AWAY, HOME
from sim_traits import TeamRatings
from sim_turns import _decide_attack
from test_sim_ai_chances import _board

# A player that always weighs the odds.
CAREFUL = TeamRatings(judgement=100)

# Boards from seeds 10 and 2, where the verifier's flick works less than a quarter of
# the time with real error.
RISKY = (
    (
        HOME,
        (1102.0, 449.3),
        {
            "home-1": (973.5, 186.6),
            "home-2": (957.4, 366.6),
            "home-3": (45.7, 334.9),
            "home-4": (198.8, 539.9),
            "away-1": (71.2, 314.9),
            "away-2": (788.7, 180.6),
            "away-3": (1098.3, 421.5),
            "away-4": (900.0, 680.0),
        },
        (350.5, 417.6),
        {"home-2": 1},
    ),
    (
        AWAY,
        (130.2, 248.9),
        {
            "home-1": (390.5, 223.6),
            "home-2": (594.6, 151.6),
            "home-3": (125.1, 282.2),
            "home-4": (783.3, 377.1),
            "away-1": (258.8, 218.1),
            "away-2": (37.4, 20.4),
            "away-3": (942.5, 783.5),
            "away-4": (669.6, 167.4),
        },
        (367.1, 410.5),
        {"away-1": 1},
    ),
)


class PlayTheOddsTests(unittest.TestCase):
    """A flick that seldom works gives way to one that usually does."""

    def _choices(self, case):
        """Return the board, team, touches, the verifier's flick and the better one."""
        team, ball, spots, keepers, touches = case
        world = _board(ball, spots, keepers)
        chosen = plan_verified_team_flick(world, team, touches)
        with patch.object(sim_ai_odds, "PLAY_THE_ODDS", True):
            better = plan_odds_flick(world, team, touches, None, [], chosen, CAREFUL)
        return world, team, touches, chosen, better

    def test_replaces_a_flick_that_seldom_works(self) -> None:
        """Measured again with fresh errors, the new flick works far more often."""
        for case in RISKY:
            with self.subTest(team=case[0]):
                world, _, touches, chosen, better = self._choices(case)
                self.assertIsNotNone(better)
                self.assertTrue(better.outcome.keeps_possession)
                self.assertFalse(better.outcome.goal)
                rng = Random(5)
                self.assertLess(flick_odds(world, chosen.plan, touches, rng, 60), 0.5)
                self.assertGreater(flick_odds(world, better.plan, touches, rng, 60), 0.8)

    def test_same_board_same_choice(self) -> None:
        """The choice repeats exactly, so seeded matches do too."""
        self.assertEqual(self._choices(RISKY[0])[4], self._choices(RISKY[0])[4])

    def test_keeps_the_choice_when_off_or_good_enough_or_a_shot(self) -> None:
        """Only risky flicks change, and a scoring shot is always left alone."""
        team, ball, spots, keepers, touches = RISKY[0]
        world = _board(ball, spots, keepers)
        chosen = plan_verified_team_flick(world, team, touches)
        arguments = (world, team, touches, None, [], chosen)
        for ratings, settings in (
            (CAREFUL, {"PLAY_THE_ODDS": False}),
            (TeamRatings(judgement=0), {"PLAY_THE_ODDS": True}),
            (CAREFUL, {"PLAY_THE_ODDS": True, "ODDS_HAPPY": 0.0}),
        ):
            with (
                self.subTest(judgement=ratings.judgement, **settings),
                patch.multiple(sim_ai_odds, **settings),
            ):
                self.assertIsNone(plan_odds_flick(*arguments, ratings))
        open_goal = _board((1000.0, 400.0), {"home-1": (960.0, 400.0)}, (400.0, 350.5))
        shot = plan_verified_team_flick(open_goal, HOME, {})
        self.assertTrue(shot.outcome.goal)
        with (
            patch.object(sim_ai_odds, "PLAY_THE_ODDS", True),
            patch.object(sim_ai_odds, "flick_odds", side_effect=AssertionError),
        ):
            self.assertIsNone(
                plan_odds_flick(open_goal, HOME, {}, None, [], shot, CAREFUL)
            )

    def test_the_match_decision_uses_it(self) -> None:
        """The turn controller plays the better flick when no chance is on."""
        world, team, touches, chosen, better = self._choices(RISKY[0])
        for on, expected in ((True, better.plan), (False, chosen.plan)):
            with (
                self.subTest(on=on),
                patch.object(sim_ai_chances, "CREATE_CHANCES", False),
                patch.object(sim_ai_odds, "PLAY_THE_ODDS", on),
            ):
                decision = _decide_attack(
                    world, team, touches, [], [], None, True, False, True, CAREFUL
                )
                self.assertEqual(decision.plan, expected)


if __name__ == "__main__":
    unittest.main()
