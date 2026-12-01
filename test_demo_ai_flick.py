"""Tests for the ATTACK VS DEFENCE tallies in the AI flick demo.

Only the event counting is tested here; drawing is checked by running the
demo.
"""

import unittest

from demo_ai_flick import DefenceCounters
from sim_ai_defence import BlockPlan, BlockRoute
from sim_physics import AWAY, HOME, Vector2
from sim_turns import TurnEvent


class DefenceCountersTests(unittest.TestCase):
    """Check that each controller event lands in the right tally."""

    def test_attack_outcomes_are_counted_by_reason(self) -> None:
        """Goals and each possession-loss reason go to their own tally."""
        counters = DefenceCounters()
        events = [
            TurnEvent("goal", HOME),
            TurnEvent("possession_lost", HOME, reason="opponent_contact"),
            TurnEvent("possession_lost", HOME, reason="missed_flick"),
            TurnEvent("possession_lost", HOME, reason="illegal_contact"),
            TurnEvent("possession_lost", HOME, reason="teammate_contact"),
            TurnEvent("possession_lost", HOME, reason="smashing"),
            TurnEvent("possession_lost", HOME, reason="stuck"),
            TurnEvent("possession_lost", HOME, reason="possession_transfer"),
            TurnEvent("no_plan", HOME),
        ]
        for event in events:
            counters.record(event)

        self.assertEqual(
            (
                counters.goals,
                counters.blocked,
                counters.missed,
                counters.fouls,
                counters.stuck,
                counters.other,
            ),
            (1, 1, 1, 3, 1, 2),
        )

    def test_defender_responses_are_counted(self) -> None:
        """Block-flicks, illegal blocks and no-block windows are tallied."""
        counters = DefenceCounters()
        route = BlockRoute("shot", Vector2(0.5, 0.5), Vector2(1.0, 0.5))
        closing = BlockPlan("away-d1", Vector2(0.8, 0.4), 0.3, route, closing=True)
        for event in (
            TurnEvent("block_flick", AWAY, piece_id="away-d1"),
            TurnEvent("block_flick", AWAY, piece_id="away-d2"),
            TurnEvent("block_illegal", AWAY, piece_id="away-d2"),
            TurnEvent("block_flick", AWAY, piece_id="away-d1", block=closing),
            TurnEvent("block_none", AWAY),
        ):
            counters.record(event)

        self.assertEqual(counters.block_flicks, 2)
        self.assertEqual(counters.closing, 1)
        self.assertEqual(counters.illegal_blocks, 1)
        self.assertEqual(counters.no_block, 1)

    def test_other_events_change_nothing(self) -> None:
        """Flicks, passes and stuck moves leave every tally at zero."""
        counters = DefenceCounters()
        for event in (
            TurnEvent("flick", HOME, piece_id="ai-piece"),
            TurnEvent("pass_received", HOME, piece_id="ai-piece-2"),
            TurnEvent("stuck_move", HOME, piece_id="ai-piece"),
        ):
            counters.record(event)

        self.assertTrue(all(value == 0 for _, value in counters.cells()))
        self.assertEqual(len(counters.cells()), 10)


if __name__ == "__main__":
    unittest.main()
