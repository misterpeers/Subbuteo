"""Tests for ``sim_replay``: recording the harness match for a seed (Q79).

One short match (seed 7, 20-second halves, a goal for away) is recorded
once and shared by the tests.
"""

import unittest
from dataclasses import replace

from sim_match_harness import MatchSettings, format_event, run_match
from sim_physics import DUMMY_GOALKEEPER_KIND
from sim_replay import MatchRecording, is_flick_event, is_key_event

SEED = 7
SETTINGS = MatchSettings(half_seconds=20.0)


class RecordingTests(unittest.TestCase):
    """A recording is exactly the harness match, frame by frame."""

    recording: MatchRecording

    @classmethod
    def setUpClass(cls) -> None:
        """Record the shared match to full time."""
        cls.recording = MatchRecording(SEED, SETTINGS)
        cls.recording.record_all()

    def test_events_are_the_harness_match(self) -> None:
        """The recorded events match ``run_match`` line for line."""
        result = run_match(SEED, replace(SETTINGS, record_events=True))
        lines = tuple(
            format_event(event, SETTINGS.half_seconds)
            for _, event in self.recording.events
        )
        self.assertEqual(lines, result.event_lines)
        last = self.recording.frame(self.recording.frame_count - 1)
        self.assertTrue(self.recording.done)
        self.assertTrue(last.finished)
        self.assertEqual((last.home_score, last.away_score), (result.home_score, result.away_score))
        self.assertEqual(len(last.goals), result.goals)

    def test_first_frame_is_the_kick_off_board(self) -> None:
        """Frame 0 has the ball and ten bodies (eight pieces, two keepers)."""
        frame = self.recording.frame(0)
        self.assertEqual(frame.replay_seconds, 0.0)
        self.assertEqual(frame.match_clock_seconds, 0.0)
        self.assertEqual(len(frame.world.pieces), 10)
        self.assertFalse(
            any(body.kind == DUMMY_GOALKEEPER_KIND for body in frame.world.pieces)
        )
        self.assertAlmostEqual(frame.world.ball.position.x, 0.5, places=5)
        self.assertEqual(frame.seed, SEED)
        self.assertFalse(frame.at_half_time)

    def test_replay_time_never_goes_back(self) -> None:
        """Playback time grows from frame to frame, and frames are found by it."""
        recording = self.recording
        times = [recording.replay_seconds(i) for i in range(recording.frame_count)]
        self.assertTrue(all(b > a for a, b in zip(times, times[1:])))
        middle = recording.frame_count // 2
        self.assertEqual(recording.frame_at_time(times[middle]), middle)
        self.assertEqual(recording.frame_at_time(times[middle] + 1e-6), middle)
        self.assertEqual(recording.frame_at_time(-1.0), 0)
        self.assertEqual(recording.frame_at_time(1e9), recording.frame_count - 1)

    def test_changed_frame_is_not_kept(self) -> None:
        """A frame is a copy: moving its ball does not change the recording."""
        frame = self.recording.frame(5)
        frame.world.ball.position = frame.world.ball.position.__class__(0.0, 0.0)
        self.assertNotEqual(self.recording.frame(5).world.ball.position.x, 0.0)

    def test_unrecorded_frame_raises(self) -> None:
        """Asking for a frame past the end raises ``IndexError``."""
        with self.assertRaises(IndexError):
            self.recording.frame(self.recording.frame_count)

    def test_event_lookups(self) -> None:
        """Next flick, next key event and last flick before agree with the events."""
        recording = self.recording
        flicks = [f for f, e in recording.events if is_flick_event(e)]
        keys = [f for f, e in recording.events if is_key_event(e)]
        self.assertGreater(len(flicks), 3)
        self.assertEqual(recording.next_flick_frame(flicks[1]), flicks[2])
        self.assertEqual(recording.next_flick_frame(flicks[1] - 1), flicks[1])
        later = [k for k in keys if k > flicks[1]]
        self.assertEqual(recording.next_key_frame(flicks[1]), later[0])
        before = [f for f in flicks if flicks[1] < f <= later[0]]
        self.assertEqual(
            recording.last_flick_frame_before(later[0], flicks[1]),
            before[-1] if before else None,
        )
        self.assertIsNone(recording.next_flick_frame(recording.frame_count))

    def test_key_events_include_the_goal(self) -> None:
        """The goal is a key event; ordinary flicks are not."""
        kinds = [e.kind for _, e in self.recording.events if is_key_event(e)]
        self.assertIn("goal", kinds)
        self.assertIn("full_time", kinds)
        self.assertFalse(
            any(is_key_event(e) for _, e in self.recording.events if is_flick_event(e))
        )


class BackgroundRecordingTests(unittest.TestCase):
    """Recording on a thread can be stopped part way."""

    def test_stop_part_way(self) -> None:
        """A stopped recording keeps the frames it has and is not done."""
        recording = MatchRecording(SEED, SETTINGS)
        for _ in range(30):
            recording.step()
        recording.start()
        recording.stop()
        self.assertGreaterEqual(recording.frame_count, 31)
        self.assertFalse(recording.done)
        recording.frame(recording.frame_count - 1)


if __name__ == "__main__":
    unittest.main()
