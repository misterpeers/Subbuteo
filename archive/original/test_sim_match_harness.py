"""Tests for the seeded headless match harness (step 5.6 part 2)."""

import argparse
import contextlib
import io
import unittest

from sim_match_harness import (
    ATTACK_END_ORDER,
    HarnessSummary,
    MatchSettings,
    format_clock,
    format_summary,
    main,
    parse_seeds,
    percentile_ms,
    run_match,
    run_matches,
)
from sim_physics import AWAY, HOME

SHORT = MatchSettings(half_seconds=15.0)


class HelperTests(unittest.TestCase):
    """The small formatting and parsing helpers."""

    def test_percentile_is_nearest_rank(self) -> None:
        """Median, p95 and max of a known list, in milliseconds."""
        values = [0.001 * n for n in range(1, 101)]
        self.assertAlmostEqual(percentile_ms(values, 50), 50.0)
        self.assertAlmostEqual(percentile_ms(values, 95), 95.0)
        self.assertAlmostEqual(percentile_ms(values, 100), 100.0)
        self.assertAlmostEqual(percentile_ms(values, 0), 1.0)
        self.assertEqual(percentile_ms([], 50), 0.0)
        with self.assertRaises(ValueError):
            percentile_ms(values, 101)

    def test_clock_counts_up_through_the_match(self) -> None:
        """The second half carries on from the first (Q51)."""
        self.assertEqual(format_clock(1, 75.0, 120.0), "01:15")
        self.assertEqual(format_clock(2, 30.0, 120.0), "02:30")
        self.assertEqual(format_clock(2, 900.0, 900.0), "30:00")

    def test_seed_list(self) -> None:
        """Seeds are read in the order given; a bad entry is refused."""
        self.assertEqual(parse_seeds("3,7"), [3, 7])
        self.assertEqual(parse_seeds("5"), [5])
        with self.assertRaises(argparse.ArgumentTypeError):
            parse_seeds("3,x")

    def test_run_needs_seeds_and_jobs(self) -> None:
        """No seeds, or fewer than one job, is refused."""
        with self.assertRaises(ValueError):
            run_matches([], SHORT)
        with self.assertRaises(ValueError):
            run_matches([0], SHORT, jobs=0)


class MatchResultTests(unittest.TestCase):
    """One short seeded match, counted from its events."""

    @classmethod
    def setUpClass(cls) -> None:
        """Play the same short match twice."""
        cls.first = run_match(1, SHORT)
        cls.second = run_match(1, SHORT)

    def test_same_seed_same_match(self) -> None:
        """Everything seeded repeats; only the timings may differ."""
        for name in (
            "kick_off_team",
            "home_score",
            "away_score",
            "attack_ends",
            "flicks",
            "planned_decisions",
            "sampled_decisions",
            "last_resort_decisions",
            "goalkeeper_decisions",
            "knocks",
            "dummy_flicks",
            "blocks",
            "closing_moves",
            "illegal_blocks",
            "no_moves",
            "saves",
        ):
            self.assertEqual(
                getattr(self.first, name), getattr(self.second, name), name
            )

    def test_counts_agree(self) -> None:
        """Goals, saves and responses match the match and controller records."""
        result = self.first
        ends = result.attack_ends
        self.assertEqual(ends.get("goal", 0) + ends.get("own_goal", 0), result.goals)
        self.assertEqual(ends.get("save", 0), sum(result.saves.values()))
        self.assertLessEqual(set(result.saves), {HOME, AWAY})
        self.assertLessEqual(set(ends), set(ATTACK_END_ORDER))
        self.assertEqual(result.responses, len(result.block_decision_seconds))
        self.assertEqual(
            result.planned_decisions
            + result.sampled_decisions
            + result.last_resort_decisions
            + result.goalkeeper_decisions
            + result.no_move_decisions,
            len(result.decision_seconds),
        )
        # A dummy still sliding in when time is up never flicks.
        self.assertLessEqual(
            result.knocks + result.dummy_flicks, result.goalkeeper_decisions
        )
        self.assertGreater(result.attacks, 0)
        self.assertGreater(result.flicks, 0)

    def test_goals_scaled_to_thirty_minutes(self) -> None:
        """A 30 s match counts its goals sixty times over."""
        self.assertEqual(self.first.match_seconds, 30.0)
        self.assertAlmostEqual(
            self.first.goals_per_30_minutes, self.first.goals * 60.0
        )

    def test_events_only_when_asked(self) -> None:
        """Event lines are kept only with ``record_events``."""
        self.assertEqual(self.first.event_lines, ())
        traced = run_match(1, MatchSettings(half_seconds=15.0, record_events=True))
        self.assertEqual(traced.home_score, self.first.home_score)
        self.assertTrue(traced.event_lines[0].endswith("kick_off"))
        self.assertTrue(any("full_time" in line for line in traced.event_lines))


class RunTests(unittest.TestCase):
    """Whole runs, the report and the command line."""

    def test_processes_give_the_same_results(self) -> None:
        """Running on two processes changes nothing seeded."""
        settings = MatchSettings(half_seconds=8.0)
        alone = run_matches([0, 2], settings)
        shared = run_matches([0, 2], settings, jobs=2)
        self.assertEqual(
            [(r.seed, r.home_score, r.away_score, r.attack_ends) for r in alone.results],
            [(r.seed, r.home_score, r.away_score, r.attack_ends) for r in shared.results],
        )

    def test_report_lists_each_match_and_totals(self) -> None:
        """The report has a line per match and the run totals."""
        summary = run_matches([4], MatchSettings(half_seconds=8.0))
        self.assertIsInstance(summary, HarnessSummary)
        report = format_summary(summary)
        self.assertIn("Seed    4:", report)
        for heading in ("Goals:", "Attacks:", "Saves:", "Defender responses:"):
            self.assertIn(heading, report)
        self.assertIn("per 30 minutes", report)

    def test_command_line(self) -> None:
        """``--seeds`` with ``--events`` prints the match and its events."""
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            main(["--seeds", "5", "--half-minutes", "0.1", "--events"])
        text = out.getvalue()
        self.assertIn("Seed    5:", text)
        self.assertIn("Events, seed 5:", text)
        self.assertIn("halves of 0.1 min", text)


if __name__ == "__main__":
    unittest.main()
