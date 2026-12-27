"""Tests for creating chances near goal (phase 5, ``sim_ai_chances``)."""

import unittest
from random import Random
from unittest.mock import patch

import sim_ai_chances
from sim_ai_brain import (
    CircleObstacle,
    FlickPlan,
    plan_team_flick_candidates,
    plan_team_shots,
)
from sim_ai_chances import (
    _candidates,
    _varied_run,
    firmest_goal,
    next_shot_chance,
    plan_chance_flick,
)
from sim_ai_verify import (
    VerifiedFlick,
    _run_flick,
    plan_verified_team_flick,
    simulate_plan,
)
from sim_physics import (
    AWAY,
    BALL_FRICTION_MM_S2,
    BALL_MASS,
    BALL_RADIUS_MM,
    HOME,
    PITCH_LENGTH_MM,
    PITCH_WIDTH_MM,
    Body,
    PhysicsWorld,
    Vector2,
    goalkeeper_body,
)
from sim_match import build_match_world
from sim_traits import TeamRatings
from sim_turns import _decide_attack

# A player that always looks for a chance.
SHARP = TeamRatings(attack=100)


def _mm(x_mm: float, y_mm: float) -> Vector2:
    """Return a normalized position from millimetres."""
    return Vector2(x_mm / PITCH_LENGTH_MM, y_mm / PITCH_WIDTH_MM)


def _board(
    ball: tuple[float, float],
    spots: dict[str, tuple[float, float]],
    keepers: tuple[float, float],
) -> PhysicsWorld:
    """Build a match board from millimetre positions.

    Args:
        ball: The ball's X and Y.
        spots: Each field piece's X and Y, by id (``home-1`` and so on).
        keepers: Home's and Away's goalkeeper Y.

    Returns:
        PhysicsWorld: The settled board.
    """
    pieces = []
    for body in build_match_world().pieces:
        if body.body_id in spots:
            body.position = _mm(*spots[body.body_id])
            pieces.append(body)
    pieces.append(goalkeeper_body(HOME, keepers[0] / PITCH_WIDTH_MM))
    pieces.append(goalkeeper_body(AWAY, keepers[1] / PITCH_WIDTH_MM))
    return PhysicsWorld(
        pieces,
        Body(
            body_id="ball",
            position=_mm(*ball),
            radius_mm=BALL_RADIUS_MM,
            mass=BALL_MASS,
            kind="ball",
            friction_mm_s2=BALL_FRICTION_MM_S2,
        ),
    )


def _home_board() -> PhysicsWorld:
    """Return a board from seed 4: Home 98 mm out, home-2 on its last touch.

    The verifier plays a safe setup pass; an exploratory flick would score.
    """
    return _board(
        (1101.5, 381.6),
        {
            "home-1": (929.0, 290.9),
            "home-2": (1135.2, 39.7),
            "home-3": (300.0, 400.0),
            "home-4": (1041.5, 137.7),
            "away-1": (979.7, 276.1),
            "away-2": (968.1, 168.4),
            "away-3": (1121.9, 366.6),
            "away-4": (900.0, 680.0),
        },
        (400.0, 393.1),
    )


def _away_board() -> PhysicsWorld:
    """Return a board from seed 40: Away 292 mm out, outside the shooting area.

    No flick can score yet, but one sets up a good shot.
    """
    return _board(
        (291.8, 465.5),
        {
            "home-1": (186.6, 430.2),
            "home-2": (402.3, 550.3),
            "home-3": (442.5, 455.3),
            "home-4": (484.6, 379.5),
            "away-1": (351.0, 457.4),
            "away-2": (645.3, 462.0),
            "away-3": (388.1, 578.2),
            "away-4": (611.4, 482.9),
        },
        (406.5, 400.0),
    )


BOARDS = (
    (_home_board, HOME, {"home-2": 2}),
    (_away_board, AWAY, {"away-1": 1}),
)


def _measured(
    world: PhysicsWorld, plan: FlickPlan, touches: dict[str, int], team: str
) -> float:
    """Return a flick's chance from 40 fresh tries, independent of the choice."""
    rng = Random(11)
    total = 0.0
    for _ in range(40):
        outcome, trial = _varied_run(world, plan, touches, rng)
        total += next_shot_chance(trial, outcome, plan, touches, team, None, rng, 2)
    return total / 40


class CreateChancesTests(unittest.TestCase):
    """Near goal, a flick that sets up a better shot replaces the safe one."""

    def _choices(self, build, team: str, touches: dict[str, int]):
        """Return the board, the verifier's flick and the better one."""
        world = build()
        chosen = plan_verified_team_flick(world, team, touches)
        self.assertIsNotNone(chosen)
        with patch.object(sim_ai_chances, "CREATE_CHANCES", True):
            better = plan_chance_flick(world, team, touches, None, [], chosen, SHARP)
        return world, chosen, better

    def test_finds_a_flick_that_really_leads_to_a_better_shot(self) -> None:
        """Measured again with fresh errors, it beats the safe choice clearly."""
        for build, team, touches in BOARDS:
            with self.subTest(team=team):
                world, chosen, better = self._choices(build, team, touches)
                self.assertIsNotNone(better)
                self.assertGreaterEqual(better.chance, sim_ai_chances.CHANCE_LEAST)
                self.assertTrue(
                    better.outcome.goal or better.outcome.keeps_possession
                )
                self.assertGreater(
                    _measured(world, better.plan, touches, team),
                    _measured(world, chosen.plan, touches, team) + 0.2,
                )

    def test_same_board_same_choice_and_board_untouched(self) -> None:
        """The choice repeats exactly, so seeded matches do too."""
        build, team, touches = BOARDS[0]
        world, _, first = self._choices(build, team, touches)
        _, _, second = self._choices(build, team, touches)
        self.assertEqual(first, second)
        fresh = build()
        self.assertEqual(
            [body.position for body in (*world.pieces, world.ball)],
            [body.position for body in (*fresh.pieces, fresh.ball)],
        )

    def test_keeps_the_choice_when_off_or_far_out_or_scoring(self) -> None:
        """It only acts near goal, and never replaces a goal."""
        self.assertTrue(sim_ai_chances.CREATE_CHANCES)
        world = _home_board()
        touches = {"home-2": 2}
        chosen = plan_verified_team_flick(world, HOME, touches)
        with patch.object(sim_ai_chances, "CREATE_CHANCES", False):
            self.assertIsNone(
                plan_chance_flick(world, HOME, touches, None, [], chosen, SHARP)
            )
        with patch.object(sim_ai_chances, "CREATE_CHANCES", True):
            with patch.object(sim_ai_chances, "CHANCE_REACH_MM", 90.0):
                self.assertIsNone(
                    plan_chance_flick(world, HOME, touches, None, [], chosen, SHARP)
                )
            open_goal = _board((1000.0, 400.0), {"home-1": (960.0, 400.0)}, (400.0, 350.5))
            shot = plan_verified_team_flick(open_goal, HOME, {})
            self.assertTrue(shot.outcome.goal)
            self.assertIsNone(
                plan_chance_flick(open_goal, HOME, {}, None, [], shot, SHARP)
            )

    def test_how_often_a_player_looks(self) -> None:
        """Never at 0, always at 100, and between them the same flicks, less often."""
        touches = {"away-1": 1}
        found: dict[int, list] = {0: [], 50: [], 100: []}
        quick = {"CHANCE_SHOT_TRIES": 2, "CHANCE_FLICK_TRIES": 1, "CHANCE_FINALISTS": 1}
        for shift in range(10):
            world = _away_board()
            # A nudge of the ball too small to matter gives a new draw.
            world.ball.position = _mm(291.8 + shift * 0.01, 465.5)
            chosen = plan_verified_team_flick(world, AWAY, touches)
            for attack, flicks in found.items():
                with patch.multiple(sim_ai_chances, **quick):
                    flicks.append(
                        plan_chance_flick(
                            world,
                            AWAY,
                            touches,
                            None,
                            [],
                            chosen,
                            TeamRatings(attack=attack),
                        )
                    )
        self.assertEqual(found[0], [None] * 10)
        looked = [
            (half, full) for half, full in zip(found[50], found[100]) if half is not None
        ]
        self.assertTrue(all(half == full for half, full in looked))
        self.assertGreater(len(looked), 1)
        self.assertLess(len(looked), sum(full is not None for full in found[100]))

    def test_a_flick_that_loses_the_ball_has_no_chance(self) -> None:
        """A miss counts as nothing; a flick that scores counts in full."""
        world = _home_board()
        miss = FlickPlan(
            _mm(929.0, 200.0), _mm(929.0, 200.0), 0.3, flicking_piece_id="home-1"
        )
        outcome, trial = _run_flick(world, "home-1", miss.piece_target, 0.3, {})
        self.assertEqual(
            next_shot_chance(trial, outcome, miss, {}, HOME, None, Random(1), 4), 0.0
        )
        open_goal = _board((1000.0, 400.0), {"home-1": (960.0, 400.0)}, (400.0, 350.5))
        shot = plan_verified_team_flick(open_goal, HOME, {})
        outcome, trial = _run_flick(
            open_goal, "home-1", shot.plan.piece_target, shot.plan.strength, {}
        )
        self.assertEqual(
            next_shot_chance(trial, outcome, shot.plan, {}, HOME, None, Random(1), 4),
            1.0,
        )

    def test_the_match_decision_uses_it(self) -> None:
        """The turn controller's decision plays the flick that sets up a shot."""
        build, team, touches = BOARDS[1]
        world, chosen, better = self._choices(build, team, touches)
        with patch.object(sim_ai_chances, "CREATE_CHANCES", True):
            decision = _decide_attack(
                world, team, touches, [], [], None, True, False, True, SHARP
            )
        self.assertEqual(decision.plan, better.plan)
        self.assertEqual(decision.source, better.source)
        with patch.object(sim_ai_chances, "CREATE_CHANCES", False):
            decision = _decide_attack(
                world, team, touches, [], [], None, True, False, True, SHARP
            )
        self.assertEqual(decision.plan, chosen.plan)


class FirmGoalTests(unittest.TestCase):
    """A flick that scores without being a planned shot is struck firmly."""

    def test_plays_the_fastest_ball_over_the_line(self) -> None:
        """The gentlest scoring flick gives way to the one that scores hardest."""
        world, touches = _home_board(), {"home-2": 2}
        scoring = [
            VerifiedFlick(plan, outcome, 1, source=source)
            for plan, source in _candidates(world, HOME, touches, None, ())
            if (outcome := simulate_plan(world, plan, touches)).goal
        ]
        self.assertGreater(len(scoring), 1)
        scoring.sort(key=lambda flick: flick.outcome.goal_speed_mm_s)
        slowest, fastest = scoring[0], scoring[-1]
        self.assertGreater(slowest.outcome.goal_speed_mm_s, 0.0)
        firm = firmest_goal(world, HOME, touches, None, slowest)
        self.assertEqual(firm.outcome.goal_speed_mm_s, fastest.outcome.goal_speed_mm_s)
        self.assertIsNone(firmest_goal(world, HOME, touches, None, fastest))
        with patch.object(sim_ai_chances, "FIRM_GOALS", False):
            self.assertIsNone(firmest_goal(world, HOME, touches, None, slowest))

    def test_leaves_planned_shots_and_safe_flicks_alone(self) -> None:
        """Shots are already the hardest that score; other flicks do not score."""
        open_goal = _board((1000.0, 400.0), {"home-1": (960.0, 400.0)}, (400.0, 350.5))
        shot = plan_verified_team_flick(open_goal, HOME, {})
        self.assertEqual(shot.plan.action, "shot")
        self.assertGreater(shot.outcome.goal_speed_mm_s, 500.0)
        self.assertIsNone(firmest_goal(open_goal, HOME, {}, None, shot))
        world, touches = _home_board(), {"home-2": 2}
        safe = plan_verified_team_flick(world, HOME, touches)
        self.assertIsNone(firmest_goal(world, HOME, touches, None, safe))


class TeamShotsTests(unittest.TestCase):
    """The shots-only planner offers the same shots as the full planner."""

    def test_same_shots_as_the_full_planner(self) -> None:
        """Random boards, both directions, used-up and crowded pieces included."""
        rng = Random(3)
        found = 0
        for case in range(60):
            direction = rng.choice((1, -1))
            x = rng.uniform(0.7, 0.98)
            ball = Vector2(x if direction > 0 else 1.0 - x, rng.uniform(0.3, 0.7))
            pieces = [
                (
                    f"home-{number}",
                    Vector2(
                        min(0.99, max(0.01, ball.x - direction * rng.uniform(-0.02, 0.2))),
                        min(0.98, max(0.02, ball.y + rng.uniform(-0.2, 0.2))),
                    ),
                    rng.randint(0, 3),
                )
                for number in range(1, 5)
            ]
            obstacles = [
                CircleObstacle(Vector2(rng.uniform(0.0, 1.0), rng.uniform(0.2, 0.8)))
                for _ in range(4)
            ]
            expected = [
                plan
                for plan in plan_team_flick_candidates(
                    pieces, ball, obstacles, attack_direction=direction
                )
                if plan.action == "shot"
            ]
            with self.subTest(case=case):
                self.assertEqual(
                    plan_team_shots(pieces, ball, obstacles, attack_direction=direction),
                    expected,
                )
            found += len(expected)
        self.assertGreater(found, 20)


if __name__ == "__main__":
    unittest.main()
