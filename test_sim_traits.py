"""Tests for the team ratings, and that each team plays by its own."""

import argparse
import unittest
from random import Random
from unittest.mock import patch

import sim_ai_chances
import sim_ai_danger
import sim_ai_odds
import sim_physics
import sim_traits
import sim_turns
from sim_ai_brain import BALANCED_LIMITS, FlickLimits
from sim_match import Match, build_match_world, play_match
from sim_match_harness import MatchSettings, build_match, format_summary, run_matches
from sim_physics import AWAY, HOME, MAX_DRAG_MM, Vector2, goalkeeper_body
from sim_traits import AVERAGE_TEAM, TeamRatings, parse_ratings
from sim_turns import MISSED_BLOCK, TurnController
from sim_variation import EQUAL_PLAYER_VARIATION, FlickVariation
from test_sim_ai_chances import _board, _home_board
from test_sim_ai_danger import OPEN_DOOR
from test_sim_ai_odds import RISKY


class TeamRatingsTests(unittest.TestCase):
    """What each rating stands for."""

    def test_average_is_todays_player_exactly(self) -> None:
        """At 50 every figure is the one equal players have always had."""
        self.assertEqual(AVERAGE_TEAM, TeamRatings.level(50))
        self.assertIs(AVERAGE_TEAM.flick_variation(), EQUAL_PLAYER_VARIATION)
        self.assertEqual(AVERAGE_TEAM.chance_spotting, 0.5)
        self.assertEqual(AVERAGE_TEAM.odds_judging, 0.5)
        self.assertEqual(AVERAGE_TEAM.danger_reading, 0.5)
        self.assertIs(AVERAGE_TEAM.flick_limits, BALANCED_LIMITS)
        self.assertEqual(AVERAGE_TEAM.shot_daring, 0.0)
        self.assertEqual(
            AVERAGE_TEAM.goalkeeper_reaction_s, sim_physics.GOALKEEPER_REACTION_S
        )

    def test_the_ends_of_the_scale(self) -> None:
        """0 and 100 give the figures the ratings were balanced at (Q147)."""
        worst, best = TeamRatings.level(0), TeamRatings.level(100)
        for team, share, danger, reaction, error in (
            (worst, 0.0, 0.3, 0.35, 1.15),
            (best, 1.0, 0.85, 0.20, 0.85),
        ):
            with self.subTest(rating=team.accuracy):
                self.assertEqual((team.chance_spotting, team.odds_judging), (share, share))
                self.assertAlmostEqual(team.danger_reading, danger)
                self.assertAlmostEqual(team.goalkeeper_reaction_s, reaction)
                varied = team.flick_variation()
                self.assertAlmostEqual(
                    varied.aim_limit_deg, error * EQUAL_PLAYER_VARIATION.aim_limit_deg
                )
                self.assertAlmostEqual(
                    varied.strength_limit, error * EQUAL_PLAYER_VARIATION.strength_limit
                )
                self.assertEqual(
                    varied.close_range_mm, EQUAL_PLAYER_VARIATION.close_range_mm
                )

    def test_only_a_weak_defence_misses_its_block(self) -> None:
        """Q138: one in twenty at 0, falling evenly to none at 50 and above."""
        for rating, share in ((0, 0.05), (10, 0.04), (25, 0.025), (50, 0.0), (100, 0.0)):
            with self.subTest(rating=rating):
                self.assertAlmostEqual(TeamRatings(defence=rating).block_missing, share)

    def test_only_a_weak_judgement_rushes(self) -> None:
        """Q143: 5% of its flicks at 0, falling evenly to none at 50 and above."""
        for rating, share in ((0, 0.05), (25, 0.025), (50, 0.0), (100, 0.0)):
            with self.subTest(rating=rating):
                self.assertAlmostEqual(TeamRatings(judgement=rating).rushing, share)

    def test_only_a_weak_goalkeeper_may_stop_short(self) -> None:
        """T11: by up to half its slide at 0, falling evenly to none at 50 and above."""
        for rating, share in ((0, 0.5), (25, 0.25), (50, 0.0), (100, 0.0)):
            with self.subTest(rating=rating):
                self.assertAlmostEqual(TeamRatings(goalkeeping=rating).goalkeeper_short, share)

    def test_higher_is_always_better(self) -> None:
        """Every ten points make each figure better."""
        teams = [TeamRatings.level(rating) for rating in range(0, 101, 10)]
        for worse, better in zip(teams, teams[1:]):
            self.assertGreater(better.chance_spotting, worse.chance_spotting)
            self.assertGreater(better.odds_judging, worse.odds_judging)
            self.assertGreater(better.danger_reading, worse.danger_reading)
            self.assertLessEqual(better.block_missing, worse.block_missing)
            self.assertLessEqual(better.rushing, worse.rushing)
            self.assertLessEqual(better.goalkeeper_short, worse.goalkeeper_short)
            self.assertLess(better.goalkeeper_reaction_s, worse.goalkeeper_reaction_s)
            self.assertLess(
                better.flick_variation().aim_limit_deg,
                worse.flick_variation().aim_limit_deg,
            )

    def test_risk_runs_from_cautious_to_bold(self) -> None:
        """Q148: each limit moves evenly, and only a bold team risks a save."""
        for risk, limits, daring in (
            (0, FlickLimits(60.0, 60.0, 120.0), 0.0),
            (25, FlickLimits(80.0, 80.0, 160.0), 0.0),
            (75, FlickLimits(150.0, 175.0, 250.0), 0.5),
            (100, FlickLimits(200.0, 250.0, 300.0), 1.0),
        ):
            with self.subTest(risk=risk):
                team = TeamRatings(risk=risk)
                self.assertEqual(team.flick_limits, limits)
                self.assertEqual(team.shot_daring, daring)
                self.assertAlmostEqual(team.reply_forgetting, 0.3 * daring)

    def test_only_a_cautious_team_thinks_twice(self) -> None:
        """Q148: it weighs up half the flicks it would have let pass, on top of its judgement."""
        for judgement, risk, weighs in (
            (50, 0, 0.75), (50, 25, 0.625), (50, 50, 0.5), (50, 100, 0.5),
            (0, 0, 0.5), (100, 0, 1.0),
        ):
            with self.subTest(judgement=judgement, risk=risk):
                team = TeamRatings(judgement=judgement, risk=risk)
                self.assertAlmostEqual(team.odds_judging, weighs)

    def test_risk_is_a_style_not_a_rating(self) -> None:
        """It leaves the overall rating alone, and has its own place in words."""
        bold = TeamRatings(attack=80, risk=100)
        self.assertEqual(bold.overall, TeamRatings(attack=80).overall)
        self.assertNotIn("risk", dict(bold.items()))
        self.assertEqual(bold.styles(), [("risk", 100)])
        self.assertEqual(TeamRatings.level(80).risk, 50.0)
        self.assertEqual(bold.describe(), "attack 80, risk 100")
        self.assertEqual(TeamRatings(risk=0).describe(), "50, risk 0")
        self.assertEqual(parse_ratings("risk=100"), TeamRatings(risk=100))
        self.assertEqual(parse_ratings("80,risk=20").describe(), "80, risk 20")
        with self.assertRaises(ValueError):
            TeamRatings(risk=101)

    def test_overall_and_words(self) -> None:
        """The overall rating is the average, and only unusual ratings are named."""
        self.assertEqual(TeamRatings.level(80).overall, 80.0)
        mixed = TeamRatings(attack=80, defence=30)
        self.assertEqual(mixed.overall, 52.0)
        self.assertEqual(mixed.describe(), "attack 80, defence 30")
        self.assertEqual(TeamRatings.level(80).describe(), "80")

    def test_reading_the_command_line(self) -> None:
        """One number, named ratings, or a number with exceptions."""
        self.assertEqual(parse_ratings("80"), TeamRatings.level(80))
        self.assertEqual(
            parse_ratings("attack=80, defence=30"), TeamRatings(attack=80, defence=30)
        )
        self.assertEqual(
            parse_ratings("60,goalkeeping=90"),
            TeamRatings(60, 60, 60, 60, goalkeeping=90),
        )
        for text in ("", "high", "101", "-1", "nan", "pace=80", "attack=x", "attack=80,60"):
            with self.subTest(text=text), self.assertRaises(argparse.ArgumentTypeError):
                parse_ratings(text)

    def test_ratings_must_be_on_the_scale(self) -> None:
        """A rating outside 0 to 100 is refused."""
        for rating in (-0.1, 100.1, float("nan")):
            with self.subTest(rating=rating), self.assertRaises(ValueError):
                TeamRatings(attack=rating)


HOME_TEAM = TeamRatings(90, 81, judgement=72, defence=63, goalkeeping=54, risk=95)
AWAY_TEAM = TeamRatings(10, 21, judgement=32, defence=43, goalkeeping=4, risk=5)


class EachTeamsOwnRatingsTests(unittest.TestCase):
    """In a match, each team's decisions, flicks and goalkeeper use its own ratings."""

    def test_a_bold_team_forgets_the_defenders_reply(self) -> None:
        """Q148: at 100 nearly a third of the time, at 75 half as often, otherwise never."""
        world = build_match_world()
        for risk, share in ((0, 1.0), (50, 1.0), (75, 0.85), (100, 0.7)):
            foreseen = []
            for step in range(200):
                world.ball.position = Vector2(0.3 + step / 1000, 0.5)
                foreseen.append(
                    sim_turns._foresees_reply(world, HOME, TeamRatings(risk=risk))
                )
            with self.subTest(risk=risk):
                self.assertAlmostEqual(sum(foreseen) / 200, share, delta=0.12)
        with (
            patch.object(sim_turns, "plan_verified_team_flick", return_value=None) as plan,
            patch.object(sim_traits, "REPLY_FORGOTTEN_AT_BOLD", 1.0),
        ):
            for risk, asked in ((50, True), (100, False)):
                sim_turns._decide_attack(
                    world, HOME, {}, [], [], None, True, False, False, TeamRatings(risk=risk)
                )
                self.assertEqual(plan.call_args.kwargs["anticipate_defender"], asked)
                self.assertEqual(plan.call_args.kwargs["anticipate_single_route"], asked)
                self.assertEqual(
                    plan.call_args.kwargs["limits"], TeamRatings(risk=risk).flick_limits
                )

    def test_both_planners_get_the_right_teams_ratings(self) -> None:
        """The attack is planned with the attacker's, the block with the defender's."""
        attack, block = sim_turns._decide_attack, sim_turns._decide_block
        seen = set()

        def spy_attack(world, team, *arguments):
            seen.add(("attack", team, arguments[-1]))
            return attack(world, team, *arguments)

        def spy_block(world, defending, attacking, *arguments):
            seen.add(("block", defending, arguments[-1]))
            return block(world, defending, attacking, *arguments)

        match = Match(
            seed=5,
            use_coin_toss=False,
            half_seconds=20.0,
            home_ratings=HOME_TEAM,
            away_ratings=AWAY_TEAM,
        )
        with (
            patch.object(sim_turns, "_decide_attack", spy_attack),
            patch.object(sim_turns, "_decide_block", spy_block),
        ):
            while not match.finished:
                match.update(1 / 60)
        self.assertEqual(
            seen,
            {
                (kind, team, ratings)
                for kind in ("attack", "block")
                for team, ratings in ((HOME, HOME_TEAM), (AWAY, AWAY_TEAM))
            },
        )

    def test_a_weak_defence_misses_about_its_share_of_blocks(self) -> None:
        """Only the weak team misses, near its share, and its goalkeeper still moves.

        The share is raised to half, so that two short matches are enough to see it.
        """
        switch = patch.object(sim_traits, "BLOCKS_MISSED_AT_ZERO", 0.5)
        switch.start()
        self.addCleanup(switch.stop)
        settings = MatchSettings(half_seconds=60.0, home_ratings=TeamRatings(defence=0))
        replies = {HOME: [], AWAY: []}
        keeper_moves = 0
        for seed in range(2):
            previous = None
            for event in play_match(build_match(seed, settings)):
                turn = event.turn
                if turn is None:
                    continue
                if turn.kind in ("block_flick", "block_none"):
                    replies[turn.team].append(turn.reason == MISSED_BLOCK)
                if turn.kind == "goalkeeper_move" and previous == (HOME, MISSED_BLOCK):
                    keeper_moves += 1
                previous = (turn.team, turn.reason)
        self.assertFalse(any(replies[AWAY]))
        share = sum(replies[HOME]) / len(replies[HOME])
        self.assertGreater(share, 0.25)
        self.assertLess(share, 0.75)
        self.assertGreater(keeper_moves, 0)

    def test_real_flicks_have_the_flicking_teams_error(self) -> None:
        """The same luck gives a careful team a smaller error, by the ratings' own share."""
        careful, careless = TeamRatings(accuracy=100), TeamRatings(accuracy=0)
        errors = {}
        for team in (HOME, AWAY):
            controller = TurnController(
                build_match_world(),
                flick_variation=FlickVariation(),
                flick_rng=Random(3),
                ratings={HOME: careful, AWAY: careless},
            )
            *_, errors[team] = controller._vary(
                team, Vector2(0.2, 0.5), Vector2(0.6, 0.5), 0.5
            )
        self.assertNotEqual(errors[HOME].aim_deg, 0.0)
        share = (
            careless.flick_variation().aim_limit_deg
            / careful.flick_variation().aim_limit_deg
        )
        self.assertGreater(share, 1.2)
        self.assertAlmostEqual(share * errors[HOME].aim_deg, errors[AWAY].aim_deg)
        self.assertAlmostEqual(
            share * (errors[HOME].strength_factor - 1.0), errors[AWAY].strength_factor - 1.0
        )

    def test_exact_flicks_stay_exact(self) -> None:
        """With flick error off, accuracy makes no difference."""
        controller = TurnController(
            build_match_world(), ratings={HOME: TeamRatings(accuracy=0)}
        )
        target = Vector2(0.6, 0.5)
        self.assertEqual(
            controller._vary(HOME, Vector2(0.2, 0.5), target, 0.5), (target, 0.5, None)
        )

    def test_each_goalkeeper_has_its_own_reaction(self) -> None:
        """One hard shot beats a slow goalkeeper, and a quick one gets across to it."""
        reached, goals = {}, {}
        for rating in (0, 50, 100):
            world = build_match_world()
            TurnController(world, ratings={AWAY: TeamRatings(goalkeeping=rating)})
            self.assertEqual(
                world.goalkeeper_reactions[HOME], sim_physics.GOALKEEPER_REACTION_S
            )
            striker = next(p for p in world.pieces if p.body_id == "home-1")
            world.pieces = [striker, goalkeeper_body(HOME), goalkeeper_body(AWAY)]
            striker.position = Vector2(910.0 / 1200.0, 0.5)
            world.ball.position = Vector2(940.0 / 1200.0, 0.5)
            world.flick("home-1", Vector2(-1.0, -0.24) * (0.9 * MAX_DRAG_MM))
            for board in (world.clone(), world):
                board.run_until_settled()
                keeper = next(p for p in board.pieces if p.body_id == "away-goalkeeper")
                reached.setdefault(rating, []).append(abs(keeper.position.y - 0.5))
            goals[rating] = world.home_score
        for played, simulated in reached.values():
            self.assertEqual(played, simulated)
        self.assertLess(reached[0][0], reached[50][0])
        self.assertLess(reached[50][0], reached[100][0])
        self.assertEqual(goals, {0: 1, 50: 1, 100: 0})

    def test_the_attack_expects_an_average_goalkeeper(self) -> None:
        """It takes the same shot at any goalkeeper, and finds out how quick it is."""
        flicks, goals = [], []
        for rating in (0, 50, 100):
            world = build_match_world()
            TurnController(world, ratings={AWAY: TeamRatings(goalkeeping=rating)})
            striker = next(p for p in world.pieces if p.body_id == "home-1")
            world.pieces = [striker, goalkeeper_body(HOME), goalkeeper_body(AWAY)]
            striker.position = Vector2(910.0 / 1200.0, 0.5)
            world.ball.position = Vector2(940.0 / 1200.0, 0.5)
            known = dict(world.goalkeeper_reactions)
            decision = sim_turns._decide_attack(
                world, HOME, {}, [], [], None, True, False, True, AVERAGE_TEAM
            )
            self.assertEqual(world.goalkeeper_reactions, known)
            flicks.append(decision.plan)
            sim_turns.flick_toward_target(
                world, "home-1", decision.plan.piece_target, decision.plan.strength
            )
            world.run_until_settled()
            goals.append(world.home_score)
        self.assertEqual(flicks[0].action, "shot")
        self.assertEqual(flicks, [flicks[0]] * 3)
        self.assertEqual(goals, [1, 1, 0])

    def test_a_player_allows_for_its_own_accuracy(self) -> None:
        """Weighing a flick, a team tries its own error; the defence expects average."""
        ratings = TeamRatings.level(100)
        own = ratings.flick_variation()
        used = {}
        for module in (sim_ai_chances, sim_ai_danger):
            draw = module.draw_flick_error

            def spy(variation, rng, name=module.__name__, draw=draw):
                used.setdefault((stage, name), set()).add(variation)
                return draw(variation, rng)

            switch = patch.object(module, "draw_flick_error", spy)
            switch.start()
            self.addCleanup(switch.stop)
        # Boards from the tests of each skill, where it finds something better.
        world, touches = _home_board(), {"home-2": 2}
        chosen = sim_turns.plan_verified_team_flick(world, HOME, touches)
        stage = "chance"
        sim_ai_chances.plan_chance_flick(world, HOME, touches, None, [], chosen, ratings)

        team, ball, spots, keepers, touches = RISKY[0]
        world = _board(ball, spots, keepers)
        chosen = sim_turns.plan_verified_team_flick(world, team, touches)
        stage = "odds"
        sim_ai_odds.plan_odds_flick(world, team, touches, None, [], chosen, ratings)

        defending, attacking, last_touch, ball, spots, keepers = OPEN_DOOR[0]
        world = _board(ball, spots, keepers)
        usual = sim_turns.plan_defender_block(world, defending, attacking, last_touch)
        stage = "danger"
        sim_ai_danger.plan_danger_block(
            world, defending, attacking, {last_touch: 1}, None, usual, ratings
        )
        self.assertEqual(
            used,
            {
                ("chance", "sim_ai_chances"): {own},
                ("odds", "sim_ai_chances"): {own},
                ("danger", "sim_ai_danger"): {own},
                ("danger", "sim_ai_chances"): {EQUAL_PLAYER_VARIATION},
            },
        )


class PairingTests(unittest.TestCase):
    """Two teams of the user's choice, from the harness settings."""

    def test_harness_passes_the_ratings_on(self) -> None:
        """The match is built with each team's own ratings, average by default."""
        self.assertEqual(
            build_match(0, MatchSettings()).ratings, {HOME: AVERAGE_TEAM, AWAY: AVERAGE_TEAM}
        )
        settings = MatchSettings(home_ratings=HOME_TEAM, away_ratings=AWAY_TEAM)
        match = build_match(0, settings)
        self.assertEqual(match.ratings, {HOME: HOME_TEAM, AWAY: AWAY_TEAM})
        self.assertEqual(match.controller.ratings, match.ratings)

    def test_the_report_names_an_unusual_pairing(self) -> None:
        """The ratings line appears only when a team is not average."""
        for settings, named in (
            (MatchSettings(half_seconds=3.0), False),
            (
                MatchSettings(half_seconds=3.0, home_ratings=TeamRatings.level(80)),
                True,
            ),
        ):
            with self.subTest(named=named):
                report = format_summary(run_matches([0], settings))
                self.assertEqual("Ratings: Home 80 v Away 50" in report, named)
                self.assertEqual("Ratings" in report, named)


if __name__ == "__main__":
    unittest.main()
