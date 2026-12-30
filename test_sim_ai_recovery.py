"""Tests for the recovery moves (phase 5, ``sim_ai_recovery``)."""

import unittest
from unittest.mock import patch

import sim_ai_danger
import sim_ai_defence
import sim_ai_recovery
from sim_ai_brain import block_flick_cap
from sim_ai_defence import (
    MIN_CLOSING_GAIN_MM,
    SHOT_LINE_CAP_BONUS,
    BlockPlan,
    plan_defender_block,
    plan_stuck_attacker_move,
    play_block_flick,
)
from sim_ai_flick import distance_between_mm
from sim_ai_recovery import (
    _goal_side_mm,
    cover_spot,
    plan_approach_move,
    plan_get_back,
    plan_make_way,
)
from sim_physics import AWAY, HOME, PhysicsWorld, Vector2, opposing_team
from sim_turns import _decide_attack, _decide_block
from test_sim_ai_chances import _board

# Two full matches in which neither team could touch the ball or had a block to make, so
# play stood still until half time. In both, the ball is wedged between Away's goalkeeper
# and one of its own pieces. In the first (Q131) the way to the ball is straight; in the
# second (Q133) a crowd stands in it, and a piece has to go round.
JAMS = (
    (
        (1176.4, 426.7),
        {
            "home-1": (88.1, 553.5),
            "home-2": (320.1, 565.3),
            "home-3": (482.5, 511.2),
            "home-4": (1187.9, 542.2),
            "away-1": (437.9, 513.5),
            "away-2": (124.0, 552.1),
            "away-3": (1179.6, 449.0),
            "away-4": (47.2, 543.0),
        },
        (400.0, 404.0),
    ),
    (
        (1163.0, 409.3),
        {
            "home-1": (1044.9, 397.5),
            "home-2": (1096.4, 374.1),
            "home-3": (300.0, 400.0),
            "home-4": (1128.2, 337.6),
            "away-1": (1150.9, 330.9),
            "away-2": (1056.9, 373.4),
            "away-3": (1145.0, 397.7),
            "away-4": (1083.9, 399.1),
        },
        (400.0, 399.3),
    ),
)

# Seed 8 with a weak Away defence, 03:46: Home's goalkeeper and three of its own pieces box
# the ball in. Home may only send it off its own goalkeeper, and no gap is wide enough for
# anyone else, so it could never be played again.
BOXED_IN = (
    (37.161, 426.461),
    {
        "home-1": (100.949, 417.11),
        "home-2": (42.807, 402.836),
        "home-3": (49.344, 448.156),
        "home-4": (61.142, 418.34),
        "away-1": (79.498, 422.147),
        "away-2": (109.697, 445.252),
        "away-3": (900.0, 400.0),
        "away-4": (71.049, 541.304),
    },
    (429.877, 400.0),
)

# A loose ball in a corner, more than a full flick from everyone (Q144).
LOOSE = (
    (34.0, 723.0),
    {
        "home-1": (1010.0, 650.0),
        "home-2": (1130.0, 640.0),
        "home-3": (1150.0, 200.0),
        "home-4": (1140.0, 420.0),
        "away-1": (675.0, 700.0),
        "away-2": (1000.0, 200.0),
        "away-3": (1100.0, 500.0),
        "away-4": (1120.0, 300.0),
    },
    (400.0, 400.0),
)

# Full matches, seeds 10 (07:55) and 8 (10:19): the last replies but one before goals
# scored with nobody back. The usual reply closes in from the wrong side of the ball.
PASSED = (
    (
        AWAY,
        "home-4",
        (1001.9, 203.3),
        {
            "away-1": (913.2, 199.5),
            "away-2": (164.1, 245.8),
            "away-3": (1001.9, 174.7),
            "away-4": (235.7, 196.8),
            "home-1": (324.1, 329.2),
            "home-2": (105.9, 259.1),
            "home-3": (935.5, 177.6),
            "home-4": (1173.0, 57.4),
        },
        (400.0, 385.0),
    ),
    (
        HOME,
        "away-4",
        (184.7, 466.2),
        {
            "home-1": (300.0, 120.0),
            "home-2": (342.7, 337.4),
            "home-3": (295.6, 385.3),
            "home-4": (300.0, 680.0),
            "away-1": (900.0, 120.0),
            "away-2": (616.9, 400.0),
            "away-3": (900.0, 400.0),
            "away-4": (342.7, 302.4),
        },
        (405.0, 400.0),
    ),
)


def _gap_mm(world: PhysicsWorld, piece_id: str) -> float:
    """Return a piece's distance from the ball."""
    piece = next(body for body in world.pieces if body.body_id == piece_id)
    return distance_between_mm(piece.position, world.ball.position)


def _position(world: PhysicsWorld, piece_id: str) -> Vector2:
    """Return where a piece stands."""
    return next(b.position for b in world.pieces if b.body_id == piece_id)


class GetBackTests(unittest.TestCase):
    """A defender with nobody goal-side of the ball brings a piece back."""

    def setUp(self) -> None:
        """Make the player think of it every time."""
        always = patch.object(sim_ai_recovery, "GETTING_BACK", 1.0)
        always.start()
        self.addCleanup(always.stop)

    def test_gets_goal_side_where_the_usual_reply_does_not(self) -> None:
        """The move is legal, within its cap, and ends in front of the goal."""
        for team, last_touch, *board in PASSED:
            with self.subTest(team=team):
                world, opponent = _board(*board), opposing_team(team)
                usual = plan_defender_block(world, team, opponent, last_touch)
                ends = []
                for plan in (usual, plan_get_back(world, team, opponent, usual)):
                    after = world.clone()
                    self.assertTrue(play_block_flick(after, plan, opponent))
                    spot = _position(after, plan.piece_id)
                    ends.append(_goal_side_mm(world, spot, team))
                self.assertLessEqual(ends[0], 0.0)
                self.assertGreater(ends[1], 0.0)
                cap = block_flick_cap(_gap_mm(world, plan.piece_id))
                self.assertLessEqual(plan.strength, cap + SHOT_LINE_CAP_BONUS + 1e-9)

    def test_keeps_the_usual_reply_when_unseen_or_not_needed(self) -> None:
        """Nothing changes if the player does not think of it, or a piece is back."""
        team, _, ball, spots, keepers = PASSED[1]
        world = _board(ball, spots, keepers)
        with patch.object(sim_ai_recovery, "GETTING_BACK", 0.0):
            self.assertIsNone(plan_get_back(world, team, AWAY, None))
        covered = _board(ball, {**spots, "home-1": (100.0, 440.0)}, keepers)
        self.assertIsNone(plan_get_back(covered, team, AWAY, None))

    def test_cover_spot_stays_out_of_the_goal_area(self) -> None:
        """It lies between the ball and the goal, and close in there is none."""
        _, _, _, spots, keepers = PASSED[1]
        for depth, expected in ((500.0, 300.0), (250.0, 150.0), (90.0, 60.0)):
            spot = cover_spot(_board((depth, 400.0), spots, keepers), HOME)
            self.assertAlmostEqual(spot.x * 1200.0, expected, delta=0.1)
        self.assertIsNone(cover_spot(_board((70.0, 400.0), spots, keepers), HOME))

    def test_the_match_decision_uses_it(self) -> None:
        """The turn controller plays the move back, unless a danger block is better."""
        team, last_touch, *board = PASSED[1]
        world = _board(*board)
        usual = plan_defender_block(world, team, AWAY, last_touch)
        back = plan_get_back(world, team, AWAY, usual)
        with patch.object(sim_ai_danger, "READ_DANGER", False):
            for share, expected in ((1.0, back), (0.0, usual)):
                with patch.object(sim_ai_recovery, "GETTING_BACK", share):
                    self.assertEqual(
                        _decide_block(world, team, AWAY, last_touch, {}, []), expected
                    )


class ApproachMoveTests(unittest.TestCase):
    """A stuck team with no block to make brings a piece round to reach the ball."""

    def _decide(self, world: PhysicsWorld, team: str):
        """Return a team's decision on a settled board, with fresh touches."""
        world.possession = team
        return _decide_attack(
            world, team, {}, [], [world.ball.position], None, True, True, True
        )

    def test_moves_a_piece_legally_within_its_cap(self) -> None:
        """Neither team has a block, so each moves a piece, touching nothing it may not."""
        for number, jam in enumerate(JAMS):
            for team in (AWAY, HOME):
                with self.subTest(jam=number, team=team):
                    world = _board(*jam)
                    opponent = opposing_team(team)
                    self.assertIsNone(plan_stuck_attacker_move(world, team, opponent))

                    move = plan_approach_move(world, team, opponent)

                    self.assertIsInstance(move, BlockPlan)
                    self.assertTrue(move.piece_id.startswith(team))
                    cap = block_flick_cap(_gap_mm(world, move.piece_id))
                    self.assertLessEqual(move.strength, cap + 1e-9)
                    before = _position(world, move.piece_id)
                    self.assertTrue(play_block_flick(world, move, opponent))
                    moved = distance_between_mm(before, _position(world, move.piece_id))
                    self.assertGreaterEqual(moved, MIN_CLOSING_GAIN_MM)

    def test_jams_end_within_a_few_turns(self) -> None:
        """Taking turns as in a match, one of the teams can soon play the ball."""
        for number, jam in enumerate((*JAMS, BOXED_IN)):
            with self.subTest(jam=number):
                self.assertLessEqual(self._turns_until_played(_board(*jam)), 6)

    def test_a_boxed_in_ball_is_let_out(self) -> None:
        """With no block to make and nowhere to go, a piece moves away from the ball."""
        world = _board(*BOXED_IN)
        self.assertIsNone(self._decide(world, HOME).plan)
        self.assertIsNone(plan_stuck_attacker_move(world, HOME, AWAY))
        self.assertIsNone(plan_approach_move(world, HOME, AWAY))

        move = plan_make_way(world, HOME, AWAY)

        self.assertEqual(self._decide(world, HOME).stuck_move, move)
        self.assertTrue(move.piece_id.startswith(HOME))
        gap = _gap_mm(world, move.piece_id)
        self.assertLessEqual(move.strength, block_flick_cap(gap) + 1e-9)
        ball = world.ball.position
        self.assertTrue(play_block_flick(world, move, AWAY))
        self.assertEqual(world.ball.position, ball)
        self.assertGreaterEqual(_gap_mm(world, move.piece_id), gap + MIN_CLOSING_GAIN_MM)
        # Away, which had no way in, can now play it.
        self.assertIsNotNone(self._decide(world, AWAY).plan)

    def test_each_team_sends_its_nearest_piece_to_a_loose_ball(self) -> None:
        """Nobody blocks a way to the ball that no opponent is near enough to use."""
        for team, nearest in ((AWAY, "away-1"), (HOME, "home-1")):
            with self.subTest(team=team):
                world, opponent = _board(*LOOSE), opposing_team(team)
                with patch.object(sim_ai_defence, "STUCK_BLOCKS_IN_REACH_ONLY", False):
                    self.assertIsNotNone(plan_stuck_attacker_move(world, team, opponent))
                move = self._decide(world, team).stuck_move
                self.assertEqual(move.piece_id, nearest)
                gap = _gap_mm(world, nearest)
                self.assertTrue(play_block_flick(world, move, opponent))
                self.assertLess(_gap_mm(world, nearest), gap - 200.0)
        self.assertLessEqual(self._turns_until_played(_board(*LOOSE)), 2)

    def test_only_pieces_beside_the_ball_make_way(self) -> None:
        """A team with nobody near the ball has no such move."""
        ball, spots, keepers = BOXED_IN
        far = {
            name: ((1000.0, 100.0 * int(name[-1])) if name.startswith(HOME) else spot)
            for name, spot in spots.items()
        }
        self.assertIsNone(plan_make_way(_board(ball, far, keepers), HOME, AWAY))

    def _turns_until_played(self, world: PhysicsWorld) -> int:
        """Return how many stuck moves are made before a team can play the ball."""
        team = AWAY
        for turn in range(20):
            decision = self._decide(world, team)
            if decision.plan is not None or decision.play_out is not None:
                return turn
            self.assertIsNotNone(decision.stuck_move)
            play_block_flick(world, decision.stuck_move, opposing_team(team))
            team = opposing_team(team)
        return 20


if __name__ == "__main__":
    unittest.main()
