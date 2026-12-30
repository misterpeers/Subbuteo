"""Tests for playing the odds (phase 5, ``sim_ai_odds``)."""

import unittest
from random import Random
from unittest.mock import MagicMock, patch

import sim_ai_chances
import sim_ai_odds
import sim_traits
from sim_ai_odds import _value, flick_odds, plan_odds_flick, plan_rushed_flick
from sim_ai_verify import plan_verified_team_flick
from sim_physics import AWAY, HOME
from sim_traits import TeamRatings
from sim_turns import _decide_attack
from test_sim_ai_chances import _board

# A player that always weighs the odds.
CAREFUL = TeamRatings(judgement=100)
# A player that never weighs the odds and, below, always rushes.
HASTY = TeamRatings(judgement=0)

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

    def test_ground_counts_up_to_the_teams_own_limit(self) -> None:
        """Q148: 200 mm is worth more to a bold team, and only 60 of it to a cautious one."""
        far = MagicMock(ball_progress_mm=200.0)
        for risk, value in ((0, 1.18), (50, 1.3), (100, 1.6)):
            with self.subTest(risk=risk):
                limits = TeamRatings(risk=risk).flick_limits
                self.assertAlmostEqual(_value(1.0, far, limits), value)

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


class RushedFlickTests(unittest.TestCase):
    """A player with a weak judgement sometimes flicks without checking (Q143)."""

    def setUp(self) -> None:
        """Make a judgement of 0 rush every time, so that one board is enough."""
        always = patch.object(sim_traits, "FLICKS_RUSHED_AT_ZERO", 1.0)
        always.start()
        self.addCleanup(always.stop)

    def _case(self, case):
        """Return the arguments for a rushed flick on one of the boards above."""
        team, ball, spots, keepers, touches = case
        world = _board(ball, spots, keepers)
        chosen = plan_verified_team_flick(world, team, touches)
        return world, team, touches, None, [], chosen

    def test_plays_another_playable_flick(self) -> None:
        """It would keep the attack going with perfect aim, and the choice repeats."""
        for case in RISKY:
            with self.subTest(team=case[0]):
                arguments = self._case(case)
                rushed = plan_rushed_flick(*arguments, HASTY)
                self.assertNotEqual(rushed.plan, arguments[-1].plan)
                self.assertTrue(rushed.outcome.keeps_possession)
                self.assertTrue(rushed.outcome.next_contact_available)
                self.assertFalse(rushed.outcome.goal)
                self.assertEqual(rushed, plan_rushed_flick(*arguments, HASTY))

    def test_does_not_weigh_the_odds(self) -> None:
        """It never tries a flick with real error, or looks at the defender's reply."""
        arguments = self._case(RISKY[1])
        with (
            patch.object(sim_ai_odds, "flick_odds", side_effect=AssertionError),
            patch.object(sim_ai_odds, "_ShotChecker", side_effect=AssertionError),
        ):
            self.assertIsNotNone(plan_rushed_flick(*arguments, HASTY))

    def test_never_from_average_upwards(self) -> None:
        """An average or better judgement never rushes."""
        arguments = self._case(RISKY[1])
        for rating in (50, 75, 100):
            with self.subTest(rating=rating):
                self.assertIsNone(
                    plan_rushed_flick(*arguments, TeamRatings(judgement=rating))
                )

    def test_never_gives_up_a_goal(self) -> None:
        """A flick that scores is always played."""
        world = _board((1000.0, 400.0), {"home-1": (960.0, 400.0)}, (400.0, 350.5))
        shot = plan_verified_team_flick(world, HOME, {})
        self.assertTrue(shot.outcome.goal)
        self.assertIsNone(plan_rushed_flick(world, HOME, {}, None, [], shot, HASTY))

    def test_the_match_decision_uses_it(self) -> None:
        """The turn controller plays the rushed flick, but only for the weak player."""
        world, team, touches, _, _, chosen = self._case(RISKY[1])
        rushed = plan_rushed_flick(world, team, touches, [], [], chosen, HASTY)
        with patch.object(sim_ai_chances, "CREATE_CHANCES", False):
            for ratings, rushes in ((HASTY, True), (TeamRatings(), False)):
                with self.subTest(judgement=ratings.judgement):
                    decision = _decide_attack(
                        world, team, touches, [], [], None, True, False, True, ratings
                    )
                    self.assertEqual(decision.plan == rushed.plan, rushes)


if __name__ == "__main__":
    unittest.main()
