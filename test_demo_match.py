"""Tests for the match view's helpers in ``demo_match``.

Drawing itself is checked by running the view; these cover the screen
position for each end, the message line and the button layout.
"""

import os
import unittest
from dataclasses import replace
from contextlib import redirect_stderr
from io import StringIO
from unittest.mock import MagicMock, patch

import pygame

import demo_match
import sim_ai_brain
import sim_match
import sim_physics
import sim_scorebug
from demo_match import (
    DEFAULT_FORMATION_KEY,
    GOALPOST_COLOR,
    goalpost_circles,
    DEFAULT_HALF_LENGTH_MINUTES,
    FORMATION_CHOICES,
    HALF_LENGTH_CHOICES_MINUTES,
    MAX_MATCH_SEED,
    event_message,
    formation_for,
    full_time_rects,
    _new_match,
    draw_match,
    half_label,
    half_time_rects,
    match_button_rects,
    new_match_seed,
    seed_label,
    setup_button_rects,
    view_position,
)
from sim_match import (
    FORMATION_2_2,
    FORMATION_LINE_DEFENCE,
    Match,
    MatchEvent,
    MatchGoal,
)
from sim_physics import AWAY, HOME, Vector2
from sim_turns import MISSED_BLOCK, TurnEvent
from demo_match import (
    EXACT_SEED,
    REPLAY_BUTTONS,
    ReplayPlayer,
    exact_settings,
    is_exact,
    new_replay,
    OVERALL,
    BAR_COLUMNS,
    draw_setup,
    rating_bar_at,
    rating_from_bar,
    random_team,
    ratings_label,
    window_title,
    with_rating,
    parse_arguments,
    replay_button_labels,
    replay_click,
    replay_key,
    replay_message,
    replay_side_text,
    use_ball_friction,
    seed_text_after_key,
    skill_ratings,
    touch_indicator,
    goal_banner_text,
)
from sim_match_harness import MatchSettings
from sim_pitch import draw_pitch
from sim_replay import MatchRecording, is_flick_event, is_key_event
from sim_traits import AVERAGE_TEAM, TeamRatings


def start_pygame() -> None:
    """Start pygame, dropping score bug fonts cached before an earlier ``quit()``."""
    pygame.init()
    for cached in vars(sim_scorebug).values():
        if hasattr(cached, "cache_clear"):
            cached.cache_clear()


class ViewPositionTests(unittest.TestCase):
    """Drawing each end of the pitch."""

    def test_home_attacking_right_is_drawn_as_is(self) -> None:
        """With home attacking right, engine and screen agree."""
        position = Vector2(0.2, 0.3)
        self.assertEqual(view_position(position, True), position)

    def test_changed_ends_turn_the_picture_round(self) -> None:
        """With home attacking left, both X and Y are reversed."""
        self.assertEqual(view_position(Vector2(0.2, 0.3), False), Vector2(0.8, 0.7))
        self.assertEqual(view_position(Vector2(0.5, 0.5), False), Vector2(0.5, 0.5))


class EventMessageTests(unittest.TestCase):
    """The message line."""

    def setUp(self) -> None:
        """Create a demo match to read scores from."""
        self.match = Match(use_coin_toss=False, half_seconds=60.0)

    def test_kick_offs(self) -> None:
        """Half kick-offs name the half; restarts after a goal do not."""
        self.assertEqual(
            event_message(MatchEvent("kick_off", HOME, 1, 0.0), self.match),
            "Home kick off the first half",
        )
        self.assertEqual(
            event_message(MatchEvent("kick_off", AWAY, 2, 0.0), self.match),
            "Away kick off the second half",
        )
        self.assertEqual(
            event_message(MatchEvent("kick_off", AWAY, 1, 12.0), self.match),
            "Away kick off",
        )

    def test_goal_shows_the_score_and_own_goals(self) -> None:
        """A goal message has the scorer and score, and marks an own goal."""
        self.match.world.home_score = 1
        self.match.goals.append(MatchGoal(HOME, 1, 9.0, own_goal=False))
        self.assertEqual(
            event_message(MatchEvent("goal", HOME, 1, 9.0), self.match),
            "GOAL! Home  Home 1 - 0 Away",
        )
        self.match.world.home_score = 2
        self.match.goals.append(MatchGoal(HOME, 1, 20.0, own_goal=True))
        self.assertIn(
            "(own goal)",
            event_message(MatchEvent("goal", HOME, 1, 20.0), self.match),
        )

    def test_end_of_half_messages(self) -> None:
        """Time up, half time and full time each have a message."""
        self.assertEqual(
            event_message(MatchEvent("time_up", None, 1, 60.0), self.match),
            "Time up - play runs out",
        )
        self.assertEqual(
            event_message(MatchEvent("half_time", None, 1, 60.0), self.match),
            "Half time: Home 0 - 0 Away",
        )
        self.assertEqual(
            event_message(MatchEvent("full_time", None, 2, 60.0), self.match),
            "Full time: Home 0 - 0 Away",
        )

    def test_possession_changes_and_fouls(self) -> None:
        """Lost possessions name both teams; fouls say which kind."""
        def turn(event: TurnEvent) -> MatchEvent:
            return MatchEvent("turn", event.team, 1, 5.0, event)

        self.assertEqual(
            event_message(
                turn(TurnEvent("possession_lost", HOME, reason="opponent_contact")),
                self.match,
            ),
            "Away win the ball",
        )
        self.assertIn(
            "smashing",
            event_message(
                turn(TurnEvent("possession_lost", AWAY, reason="smashing")),
                self.match,
            ),
        )
        self.assertEqual(
            event_message(
                turn(TurnEvent("possession_lost", HOME, reason="kick_off")),
                self.match,
            ),
            "Home kick-off does not cross the halfway line - Away to play",
        )
        self.assertEqual(
            event_message(turn(TurnEvent("block_illegal", AWAY)), self.match),
            "Illegal block by Away - undone",
        )
        self.assertEqual(
            event_message(MatchEvent("hand_over", AWAY, 1, 5.0), self.match),
            "Away to play",
        )

    def test_routine_events_keep_the_current_message(self) -> None:
        """Flicks, passes and legal block-flicks give no new message."""
        for kind in ("flick", "pass_received", "block_flick", "block_none"):
            event = MatchEvent("turn", HOME, 1, 5.0, TurnEvent(kind, HOME))
            self.assertIsNone(event_message(event, self.match))

    def test_a_missed_block_is_named(self) -> None:
        """Q138: a weak defence missing its block, not one with no legal block."""
        missed = TurnEvent("block_none", AWAY, reason=MISSED_BLOCK)
        self.assertEqual(
            event_message(MatchEvent("turn", AWAY, 1, 5.0, missed), self.match),
            "Away miss their block",
        )

    def test_half_label(self) -> None:
        """The period label follows the half and full time."""
        self.assertEqual(half_label(self.match), "1ST HALF")
        self.match.phase = "half_time"
        self.assertEqual(half_label(self.match), "HALF TIME")
        self.match.phase = "play"
        self.match.half = 2
        self.assertEqual(half_label(self.match), "2ND HALF")
        self.match.phase = "full_time"
        self.assertEqual(half_label(self.match), "FULL TIME")


class LayoutTests(unittest.TestCase):
    """Button layout on both screens."""

    def test_setup_offers_each_choice_and_start(self) -> None:
        """Formations beside half lengths, the ratings, then START, all on screen."""
        self.assertIn(DEFAULT_HALF_LENGTH_MINUTES, HALF_LENGTH_CHOICES_MINUTES)
        self.assertEqual(HALF_LENGTH_CHOICES_MINUTES, (1, 2, 5, 15))
        for size in ((1280, 900), (640, 480)):
            rects = setup_button_rects(size)
            screen = pygame.Rect(0, 0, *size)
            formations = [rects[f"formation-{key}"] for key, _, _ in FORMATION_CHOICES]
            halves = [rects[f"half-{m}"] for m in HALF_LENGTH_CHOICES_MINUTES]
            teams = [
                [rects[f"rating-{team}-{column}"] for column in BAR_COLUMNS]
                + [rects[f"random-{team}"]]
                for team in (HOME, AWAY)
            ]
            for row in (formations + halves, *teams):
                for left, right in zip(row, row[1:]):
                    self.assertLess(left.right, right.left)
                    self.assertEqual(left.top, right.top)
            for rect in rects.values():
                self.assertTrue(screen.contains(rect))
            self.assertGreater(teams[0][0].top, halves[0].bottom)
            self.assertGreater(teams[1][0].top, teams[0][0].bottom)
            self.assertGreater(rects["start"].top, teams[1][0].bottom)
            self.assertGreater(rects["hide"].left, rects["start"].right)
            self.assertGreater(rects["hide"].top, teams[1][0].bottom)
            self.assertGreater(rects["seed"].top, rects["start"].bottom)
            self.assertGreater(rects["seed"].top, rects["hide"].bottom)
            self.assertEqual(rects["seed"].top, rects["replay"].top)
            self.assertLess(rects["seed"].right, rects["replay"].left)
            self.assertEqual(rects["exact"].top, rects["replay"].top)
            self.assertLess(rects["replay"].right, rects["exact"].left)

    def test_formation_choices(self) -> None:
        """Line defence is the default; 2-2 is the other choice."""
        self.assertEqual([key for key, _, _ in FORMATION_CHOICES], ["line", "2-2"])
        self.assertEqual(DEFAULT_FORMATION_KEY, "line")
        self.assertIs(formation_for("line"), FORMATION_LINE_DEFENCE)
        self.assertIs(formation_for("2-2"), FORMATION_2_2)
        with self.assertRaises(KeyError):
            formation_for("4-4-2")

    def test_match_buttons_sit_in_the_lower_frame(self) -> None:
        """MENU, PAUSE and RESTART are below the pitch and do not overlap."""
        for field in (pygame.Rect(54, 79, 1172, 781), pygame.Rect(40, 60, 560, 373)):
            rects = match_button_rects(field)
            self.assertEqual(list(rects), ["menu", "pause", "restart"])
            for rect in rects.values():
                self.assertGreater(rect.top, field.bottom)
            self.assertLess(rects["menu"].right, rects["pause"].left)
            self.assertLess(rects["pause"].right, rects["restart"].left)


class MatchSeedTests(unittest.TestCase):
    """Each match in the view has its own seed, shown on screen (Q63)."""

    def test_new_seeds_are_in_range_and_vary(self) -> None:
        """Seeds come from 1 to the maximum and are not all the same."""
        seeds = {new_match_seed() for _ in range(20)}
        self.assertTrue(all(1 <= seed <= MAX_MATCH_SEED for seed in seeds))
        self.assertGreater(len(seeds), 1)

    def test_match_uses_the_seed_and_shows_it(self) -> None:
        """A given seed is used; the label names it."""
        match = _new_match(1, DEFAULT_FORMATION_KEY, seed=48213)
        try:
            self.assertEqual(match.seed, 48213)
            self.assertIsNotNone(match.flick_variation)
            self.assertEqual(seed_label(match), "Seed 48213")
        finally:
            match.close()


class CoinTossTests(unittest.TestCase):
    """Who kicks off a match started with START (Q146)."""

    def test_the_seed_decides_as_in_a_replay(self) -> None:
        """Either team may kick off, at either end, and a replay starts the same way."""
        tosses = set()
        for seed in range(1, 9):
            match = _new_match(1, "line", seed)
            match.close()
            recording = MatchRecording(seed, MatchSettings(half_seconds=60.0))
            self.assertEqual(match.toss, recording.match.toss)
            self.assertEqual(match.attacking_team, match.toss.kick_off_team)
            self.assertEqual(match.home_attacks_right, match.toss.home_attacks_right)
            tosses.add((match.toss.kick_off_team, match.toss.home_attacks_right))
        self.assertEqual(len(tosses), 4)


class HalfTimeAndPlanningTests(unittest.TestCase):
    """The half-time break panel and the demo match's settings."""

    def test_demo_match_breaks_at_half_time_and_plans_in_background(self) -> None:
        """The demo match holds at half time and plans in a worker thread."""
        match = _new_match(1, DEFAULT_FORMATION_KEY)
        try:
            self.assertTrue(match.half_time_break)
            self.assertTrue(match.controller.background_planning)
            self.assertEqual(match.half_seconds, 60.0)
        finally:
            match.close()

    def test_panel_and_continue_sit_on_the_pitch(self) -> None:
        """The panel is inside the pitch and CONTINUE inside the panel."""
        for field in (pygame.Rect(54, 79, 1172, 781), pygame.Rect(40, 60, 560, 373)):
            rects = half_time_rects(field)
            self.assertTrue(field.contains(rects["panel"]))
            self.assertTrue(rects["panel"].contains(rects["continue"]))

    def test_full_time_panel_buttons_side_by_side(self) -> None:
        """REMATCH and MENU sit inside the full-time panel, apart, level."""
        for field in (pygame.Rect(54, 79, 1172, 781), pygame.Rect(40, 60, 560, 373)):
            rects = full_time_rects(field)
            self.assertEqual(list(rects), ["panel", "rematch", "full_time_menu"])
            self.assertTrue(field.contains(rects["panel"]))
            for key in ("rematch", "full_time_menu"):
                self.assertTrue(rects["panel"].contains(rects[key]))
            self.assertLess(rects["rematch"].right, rects["full_time_menu"].left)
            self.assertEqual(rects["rematch"].top, rects["full_time_menu"].top)

    def test_panel_buttons_drawn_only_at_breaks(self) -> None:
        """CONTINUE only at half time; REMATCH and MENU only at full time."""
        pygame.font.init()
        surface = pygame.Surface((1280, 900))
        match = Match(use_coin_toss=False, half_seconds=60.0)
        panel_keys = {"continue", "rematch", "full_time_menu"}
        rects = draw_match(surface, match, "", False, (0, 0))
        self.assertFalse(panel_keys & set(rects))
        match.phase = "half_time"
        rects = draw_match(surface, match, "", True, (0, 0))
        self.assertEqual(panel_keys & set(rects), {"continue"})
        match.phase = "full_time"
        rects = draw_match(surface, match, "", False, (0, 0))
        self.assertEqual(panel_keys & set(rects), {"rematch", "full_time_menu"})



class ReplayPlayerTests(unittest.TestCase):
    """The replay viewer's playback (Q79), on one recorded short match."""

    recording: MatchRecording

    @classmethod
    def setUpClass(cls) -> None:
        """Record seed 42 with 20-second halves (away scores) to full time."""
        cls.recording = MatchRecording(42, MatchSettings(half_seconds=20.0))
        cls.recording.record_all()

    def setUp(self) -> None:
        """Start a fresh player on the shared recording."""
        self.player = ReplayPlayer(self.recording)
        self.flicks = [f for f, e in self.recording.events if is_flick_event(e)]

    def _play(self, seconds: float) -> None:
        """Tick the player for some real time in 1/60 s steps."""
        for _ in range(round(seconds * 60)):
            self.player.tick(1.0 / 60.0)

    def test_plays_at_the_chosen_speed(self) -> None:
        """One second of real time moves one (or two) seconds of replay."""
        self._play(1.0)
        self.assertAlmostEqual(self.recording.replay_seconds(self.player.frame), 1.0, delta=0.05)
        self.player.change_speed()
        self.assertEqual(self.player.speed, 2.0)
        start = self.recording.replay_seconds(self.player.frame)
        self._play(1.0)
        self.assertAlmostEqual(
            self.recording.replay_seconds(self.player.frame) - start, 2.0, delta=0.1
        )

    def test_speed_wraps_round(self) -> None:
        """Faster from 4X goes back to 0.5X, and slower the other way."""
        self.player.change_speed(2)
        self.assertEqual(self.player.speed, 4.0)
        self.player.change_speed(1)
        self.assertEqual(self.player.speed, 0.5)
        self.player.change_speed(-1)
        self.assertEqual(self.player.speed, 4.0)

    def test_pause_holds_the_frame(self) -> None:
        """While paused the frame does not move."""
        self._play(0.5)
        self.player.toggle_pause()
        frame = self.player.frame
        self._play(1.0)
        self.assertEqual(self.player.frame, frame)
        self.assertTrue(self.player.paused)

    def test_next_flick_stops_just_before_it(self) -> None:
        """NEXT FLICK plays on and pauses one frame before the next flick."""
        self._play(0.5)
        self.player.next_flick()
        self._play(10.0)
        self.assertTrue(self.player.paused)
        target = next(f for f in self.flicks if f > 1)
        self.assertEqual(self.player.frame, target - 1)
        self.player.next_flick()
        self._play(10.0)
        self.assertEqual(self.player.frame, next(f for f in self.flicks if f > target) - 1)

    def test_next_event_jumps_before_the_play_that_leads_to_it(self) -> None:
        """NEXT EVENT moves to just before the flick that leads to the event."""
        self._play(0.5)
        start = self.player.frame
        event_frame = self.recording.next_key_frame(start)
        flick = self.recording.last_flick_frame_before(event_frame, start)
        self.player.next_event()
        self.player.tick(0.0)
        self.assertEqual(self.player.frame, event_frame if flick is None else flick - 1)
        self.assertFalse(self.player.paused)
        # A second press moves on to a later event, not the same one again.
        self.player.next_event()
        self.player.tick(0.0)
        self.assertGreater(self.player.frame, flick or event_frame)

    def test_restart_goes_back_to_the_first_frame(self) -> None:
        """FROM START plays again from frame 0."""
        self._play(2.0)
        self.player.toggle_pause()
        self.player.restart()
        self.assertEqual(self.player.frame, 0)
        self.assertFalse(self.player.paused)

    def test_back_goes_ten_seconds_back(self) -> None:
        """It keeps playing or stays paused, and stops at the first frame."""
        recording = self.recording
        self.player._go_to(recording.frame_at_time(25.0))
        for paused in (False, True):
            self.player.paused = paused
            before = recording.replay_seconds(self.player.frame)
            self.player.back()
            moved = before - recording.replay_seconds(self.player.frame)
            self.assertAlmostEqual(moved, 10.0, delta=0.3)
            self.assertEqual(self.player.paused, paused)
        self.player.back()
        self.assertEqual(self.player.frame, 0)
        self.player.paused = False
        self._play(0.5)
        self.assertGreater(self.player.frame, 0)

    def test_back_makes_the_events_passed_next_again(self) -> None:
        """A jump still waiting is dropped, and NEXT EVENT repeats the last event."""
        self.player._go_to(self.recording.frame_at_time(12.0))
        self.player.next_event()
        self.player.tick(0.0)
        jumped = self.player.frame
        self.player.next_flick()
        self.player.back(1.0)
        self._play(0.2)
        self.assertFalse(self.player.paused)
        self.player.next_event()
        self.player.tick(0.0)
        self.assertEqual(self.player.frame, jumped)

    def test_message_follows_the_frame(self) -> None:
        """The message line is the latest event message at the frame shown."""
        self._play(0.5)
        self.assertIn("kick off", self.player.message())
        goal = next(f for f, e in self.recording.events if e.kind == "goal")
        self.player._go_to(goal)
        self.assertTrue(self.player.message().startswith("GOAL! Away"))
        self.player._go_to(self.recording.frame_count - 1)
        self.assertTrue(self.player.message().startswith("Full time"))
        self.assertTrue(self.player.view().finished)

    def test_keys_and_buttons(self) -> None:
        """Keys and clicks drive the same actions; MENU is reported."""
        self.assertTrue(replay_key(self.player, pygame.K_SPACE))
        self.assertTrue(self.player.paused)
        self.assertTrue(replay_key(self.player, pygame.K_UP))
        self.assertEqual(self.player.speed, 2.0)
        self.assertFalse(replay_key(self.player, pygame.K_a))
        self.assertTrue(replay_key(self.player, pygame.K_RIGHT))
        self.assertNotIn("flick", REPLAY_BUTTONS)
        field = pygame.Rect(100, 100, 1000, 667)
        rects = match_button_rects(field, REPLAY_BUTTONS)
        self.assertIsNone(replay_click(self.player, field, rects["speed"].center))
        self.assertEqual(self.player.speed, 4.0)
        for press in (
            lambda: replay_key(self.player, pygame.K_LEFT),
            lambda: replay_click(self.player, field, rects["back"].center),
        ):
            self.player._go_to(self.recording.frame_count - 1)
            press()
            self.assertLess(self.player.frame, self.recording.frame_count - 1)
        self.assertEqual(replay_click(self.player, field, rects["menu"].center), "menu")
        labels = replay_button_labels(self.player)
        self.assertEqual(tuple(labels), REPLAY_BUTTONS)
        self.assertEqual(labels["speed"], "SPEED 4X")
        self.assertEqual(replay_side_text(self.player), "Replay seed 42")

    def test_frames_carry_the_touch_indicator(self) -> None:
        """The kick-off taker has 3 touches left, then 2 after its flick."""
        kick_off = next(e for _, e in self.recording.events if e.kind == "kick_off")
        self.assertEqual(touch_indicator(self.recording.frame(0)), (kick_off.team, 3))
        first_flick = self.flicks[0]
        self.assertEqual(
            touch_indicator(self.recording.frame(first_flick)), (kick_off.team, 2)
        )
        last = self.recording.frame(self.recording.frame_count - 1)
        self.assertIsNone(touch_indicator(last))

    def test_frames_carry_the_goal_banner(self) -> None:
        """Frames after away's goal show the GOAL! banner, and it draws."""
        self.assertIsNone(goal_banner_text(self.recording.frame(0)))
        shown = [
            index
            for index in range(self.recording.frame_count)
            if self.recording.frame(index).goal_banner_alpha >= 1.0
        ]
        self.assertTrue(shown)
        frame = self.recording.frame(shown[0])
        self.assertEqual(goal_banner_text(frame), ("GOAL!", "AWAY  0 - 1"))
        start_pygame()
        try:
            surface = pygame.Surface((640, 480))
            draw_match(surface, frame, "", False, (0, 0))
        finally:
            pygame.quit()

    def test_draws_with_replay_buttons(self) -> None:
        """A frame draws through ``draw_match`` with the replay buttons."""
        start_pygame()
        try:
            surface = pygame.Surface((1280, 900))
            self.player._go_to(self.recording.frame_count - 1)
            rects = draw_match(
                surface,
                self.player.view(),
                replay_message(self.player),
                False,
                (0, 0),
                buttons=replay_button_labels(self.player),
                side_text=replay_side_text(self.player),
            )
        finally:
            pygame.quit()
        for key in (*REPLAY_BUTTONS, "rematch", "full_time_menu"):
            self.assertIn(key, rects)


class ReplayWaitingTests(unittest.TestCase):
    """Playing a recording that is still being made."""

    def test_holds_at_the_last_frame_and_jumps_once_recorded(self) -> None:
        """At the end of the frames so far it waits, then the jump is made."""
        recording = MatchRecording(9, MatchSettings(half_seconds=20.0))
        for _ in range(20):
            recording.step()
        player = ReplayPlayer(recording)
        for _ in range(120):
            player.tick(1.0 / 60.0)
        self.assertEqual(player.frame, recording.frame_count - 1)
        self.assertTrue(player.waiting)
        self.assertTrue(replay_message(player).endswith("(recording...)"))
        self.assertEqual(replay_side_text(player), "Replay seed 9 (recording)")
        player.next_event()
        while recording.next_key_frame(player.frame) is None and recording.step():
            pass
        recording.record_all()
        player.tick(0.0)
        keys = [f for f, e in recording.events if is_key_event(e) and f > 20]
        self.assertLessEqual(player.frame, keys[0])
        self.assertGreater(player.frame, 20)


class RatingBarTests(unittest.TestCase):
    """Choosing the teams' ratings on the setup screen."""

    def test_a_bar_runs_from_0_to_100_in_steps_of_5(self) -> None:
        """Each end, the middle, and beyond both ends, at both window sizes."""
        for size in ((1280, 900), (640, 480)):
            bar = setup_button_rects(size)[f"rating-{AWAY}-defence"]
            reached = {rating_from_bar(bar, x) for x in range(bar.left, bar.right)}
            self.assertEqual(reached, {float(r) for r in range(0, 101, 5)})
            self.assertEqual(rating_from_bar(bar, bar.centerx), 50.0)
            self.assertEqual(rating_from_bar(bar, bar.left - 40), 0.0)
            self.assertEqual(rating_from_bar(bar, bar.right + 40), 100.0)

    def test_finds_the_bar_under_the_cursor(self) -> None:
        """Every bar is found by its team and rating; elsewhere there is none."""
        rects = setup_button_rects((640, 480))
        for team in (HOME, AWAY):
            for column in BAR_COLUMNS:
                bar = rects[f"rating-{team}-{column}"]
                self.assertEqual(rating_bar_at(rects, bar.center), (team, column))
        self.assertIsNone(rating_bar_at(rects, rects["start"].center))

    def test_overall_sets_all_five(self) -> None:
        """Other bars set one rating, and nothing goes past 0 or 100."""
        team = with_rating(AVERAGE_TEAM, "attack", 80.0)
        self.assertEqual(team, TeamRatings(attack=80))
        self.assertEqual(with_rating(team, OVERALL, 30.0), TeamRatings.level(30))
        bold = with_rating(team, "risk", 90.0)
        self.assertEqual(bold, TeamRatings(attack=80, risk=90))
        self.assertEqual(
            with_rating(bold, OVERALL, 30.0), replace(TeamRatings.level(30), risk=90.0)
        )
        self.assertEqual(with_rating(team, "attack", 101.0).attack, 100.0)
        self.assertEqual(with_rating(team, "attack", -1.0).attack, 0.0)

    def test_the_title_names_unusual_settings(self) -> None:
        """Average teams add nothing to the window title."""
        plain = window_title(None, AVERAGE_TEAM, AVERAGE_TEAM)
        self.assertEqual(plain, "Subbuteo Simulator - Match Demo")
        self.assertEqual(
            window_title(270.0, TeamRatings.level(80), TeamRatings(defence=30)),
            plain + ", ball slows at 270 mm/s², Home 80 v Away defence 30",
        )

    def test_each_rating_is_drawn_on_its_own_bar(self) -> None:
        """Changing one rating changes only its bar and the overall one."""
        start_pygame()
        size = (640, 480)
        pictures = []
        for away in (AVERAGE_TEAM, TeamRatings(defence=0)):
            surface = pygame.Surface(size)
            rects = draw_setup(surface, 2, (0, 0), away_ratings=away)
            pictures.append(surface)
        changed = {
            rating_bar_at(rects, (x, y))
            for x in range(size[0])
            for y in range(size[1])
            if pictures[0].get_at((x, y)) != pictures[1].get_at((x, y))
        }
        self.assertEqual(changed, {(AWAY, "defence"), (AWAY, OVERALL)})

    def test_a_styles_bar_fills_from_the_middle(self) -> None:
        """A cautious team's goes left, a bold one's right, and neither moves OVERALL."""
        start_pygame()
        size = (1280, 900)
        bar = setup_button_rects(size)[f"rating-{HOME}-risk"]
        y = bar.top + 4
        for risk, left, right in ((50, False, False), (10, True, False), (90, False, True)):
            surface = pygame.Surface(size)
            draw_setup(surface, 2, (0, 0), home_ratings=TeamRatings(risk=risk))
            filled = [
                surface.get_at((bar.centerx + step, y))[:3] == demo_match.BUTTON_GREEN
                for step in (-bar.width // 4, bar.width // 4)
            ]
            with self.subTest(risk=risk):
                self.assertEqual(filled, [left, right])

    def test_a_random_team_uses_the_whole_scale(self) -> None:
        """Every rating is a step of 5 from 0 to 100, and teams differ."""
        teams = [random_team() for _ in range(400)]
        for name, _ in (*AVERAGE_TEAM.items(), *AVERAGE_TEAM.styles()):
            reached = {getattr(team, name) for team in teams}
            self.assertEqual(reached, {float(r) for r in range(0, 101, 5)})
        self.assertGreater(len(set(teams)), 390)

    def test_hidden_ratings_give_nothing_away(self) -> None:
        """The setup screen, match screen and title look the same whoever plays."""
        start_pygame()
        size = (640, 480)
        pictures, titles = [], []
        for home in (AVERAGE_TEAM, TeamRatings(100, 0, 95, 5, 30, risk=100)):
            setup, play = pygame.Surface(size), pygame.Surface(size)
            draw_setup(setup, 2, (0, 0), home_ratings=home, hidden=True)
            match = _new_match(1, "line", 7, home_ratings=home)
            try:
                draw_match(play, match, "", False, (0, 0), hide_ratings=True)
            finally:
                match.close()
            pictures.append([pygame.image.tobytes(s, "RGB") for s in (setup, play)])
            titles.append(window_title(None, home, AVERAGE_TEAM, hidden=True))
        self.assertEqual(pictures[0], pictures[1])
        self.assertEqual(titles[0], titles[1])

    def test_hidden_ratings_are_named_at_full_time(self) -> None:
        """The upper frame then shows what it would have shown all along."""
        start_pygame()
        pictures = {}
        recording = MatchRecording(
            4, MatchSettings(half_seconds=1.0, home_ratings=TeamRatings.level(80))
        )
        recording.record_all()
        for index in (0, recording.frame_count - 1):
            for hide in (False, True):
                surface = pygame.Surface((640, 480))
                draw_match(
                    surface, recording.frame(index), "", False, (0, 0), hide_ratings=hide
                )
                pictures[index > 0, hide] = pygame.image.tobytes(surface, "RGB")
        self.assertNotEqual(pictures[False, False], pictures[False, True])
        self.assertEqual(pictures[True, False], pictures[True, True])

    def test_random_and_hide_buttons(self) -> None:
        """RANDOM sets one team even when hidden; hidden bars cannot be changed."""
        rects = setup_button_rects(demo_match.WINDOW_SIZE)
        wanted = [
            rects[f"random-{AWAY}"],
            rects["hide"],
            rects[f"rating-{HOME}-attack"],
            rects[f"random-{HOME}"],
            rects["start"],
        ]
        frames = [
            [
                pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=rect.midleft, button=1),
                pygame.event.Event(pygame.MOUSEBUTTONUP, pos=rect.midleft, button=1),
            ]
            for rect in wanted
        ]
        teams = [TeamRatings(attack=5), TeamRatings(defence=95)]
        match = MagicMock(finished=False, at_half_time=False)
        match.update.return_value = []
        pygame.quit()
        with (
            patch.dict(os.environ, {"SDL_VIDEODRIVER": "dummy"}),
            patch("pygame.mouse.get_pos", return_value=(0, 0)),
            patch(
                "pygame.event.get",
                side_effect=[*frames, [], [pygame.event.Event(pygame.QUIT)]],
            ),
            patch("pygame.display.set_caption") as caption,
            patch.object(demo_match, "random_team", side_effect=teams),
            patch.object(demo_match, "draw_match") as drawn,
            patch.object(demo_match, "_new_match", return_value=match) as new_match,
        ):
            demo_match.main([])
        new_match.assert_called_once_with(
            2, "line", home_ratings=teams[1], away_ratings=teams[0]
        )
        self.assertTrue(all(call.kwargs["hide_ratings"] for call in drawn.call_args_list))
        titles = [call.args[0] for call in caption.call_args_list]
        self.assertEqual(
            [title.partition("Match Demo")[2] for title in titles],
            ["", ", Home 50 v Away attack 5", ", ratings hidden"],
        )

    def test_the_window_plays_the_teams_chosen(self) -> None:
        """Click, drag past the end, release and wheel, then START and REPLAY."""
        rects = setup_button_rects(demo_match.WINDOW_SIZE)
        overall = rects[f"rating-{HOME}-{OVERALL}"]
        best = (overall.right - 1, overall.centery)
        attack = rects[f"rating-{HOME}-attack"]
        defence = rects[f"rating-{AWAY}-defence"]

        def mouse(kind: int, position: tuple[int, int]) -> pygame.event.Event:
            """Return a press, movement or release of the left button."""
            extra = {"buttons": (1, 0, 0)} if kind == pygame.MOUSEMOTION else {"button": 1}
            return pygame.event.Event(kind, pos=position, **extra)

        press, move, release = (
            pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION, pygame.MOUSEBUTTONUP
        )
        frames = [
            ((0, 0), [mouse(press, best), mouse(release, best)]),
            ((0, 0), [mouse(press, defence.center), mouse(move, (0, 0))]),
            ((0, 0), [mouse(release, (0, 0)), mouse(move, defence.center)]),
            (attack.center, [pygame.event.Event(pygame.MOUSEWHEEL, x=0, y=-3)]),
            ((0, 0), [mouse(press, rects["start"].center)]),
            ((0, 0), [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)]),
            ((0, 0), [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_8, unicode="8")]),
            ((0, 0), [mouse(press, rects["replay"].center)]),
            ((0, 0), [pygame.event.Event(pygame.QUIT)]),
        ]
        match = MagicMock(finished=True)
        pygame.quit()
        with (
            patch.dict(os.environ, {"SDL_VIDEODRIVER": "dummy"}),
            patch("pygame.mouse.get_pos", side_effect=[at for at, _ in frames]),
            patch("pygame.event.get", side_effect=[events for _, events in frames]),
            patch.object(demo_match, "draw_match"),
            patch.object(demo_match, "replay_button_labels"),
            patch.object(demo_match, "replay_side_text"),
            patch.object(demo_match, "replay_message"),
            patch.object(demo_match, "_new_match", return_value=match) as new_match,
            patch.object(demo_match, "new_replay") as replayed,
        ):
            demo_match.main([])
        chosen = {
            "home_ratings": TeamRatings(100, 97, 100, 100, 100),
            "away_ratings": TeamRatings(defence=0),
        }
        new_match.assert_called_once_with(2, "line", **chosen)
        replayed.assert_called_once_with(8, 2, "line", **chosen)


class SeedBoxTests(unittest.TestCase):
    """Typing a seed on the setup screen."""

    def test_digits_backspace_and_delete(self) -> None:
        """Digits add, BACKSPACE removes one, DELETE clears, others ignored."""
        self.assertEqual(seed_text_after_key("", pygame.K_4, "4"), "4")
        self.assertEqual(seed_text_after_key("4", pygame.K_2, "2"), "42")
        self.assertEqual(seed_text_after_key("42", pygame.K_BACKSPACE, ""), "4")
        self.assertEqual(seed_text_after_key("42", pygame.K_DELETE, ""), "")
        self.assertEqual(seed_text_after_key("42", pygame.K_a, "a"), "42")
        self.assertEqual(seed_text_after_key("", pygame.K_0, "0"), "0")
        self.assertEqual(seed_text_after_key("0", pygame.K_7, "7"), "7")
        self.assertEqual(seed_text_after_key("123456", pygame.K_1, "1"), "123456")


class GoalpostDrawingTests(unittest.TestCase):
    """The round goalposts in the match view (Q120)."""

    @classmethod
    def setUpClass(cls) -> None:
        """Start pygame with fresh fonts."""
        start_pygame()

    def test_posts_stand_where_the_physics_has_them(self) -> None:
        """Front on the goal line, inner side on the edge of the opening."""
        for field in (pygame.Rect(40, 60, 1200, 800), pygame.Rect(50, 80, 540, 360)):
            with self.subTest(width=field.width):
                centres, radius = goalpost_circles(field)
                scale = field.width / 1200.0
                self.assertEqual(len(set(centres)), 4)
                self.assertGreaterEqual(radius, 2)
                for x, y in centres:
                    front = x + radius if x < field.centerx else x - radius
                    self.assertIn(front, (field.left, field.right))
                    inner = abs(y - field.centery) - radius
                    self.assertAlmostEqual(inner, 60.0 * scale, delta=0.51)

    def test_posts_are_drawn_only_when_the_physics_uses_them(self) -> None:
        """Switched off, the view shows no posts."""
        match = Match(use_coin_toss=False)
        for posts in (True, False):
            surface = pygame.Surface((1280, 900))
            with patch.object(sim_physics, "ROUND_GOALPOSTS", posts):
                draw_match(surface, match, "", False, (0, 0))
            centres, _ = goalpost_circles(draw_pitch(pygame.Surface((1280, 900))))
            shown = [surface.get_at(centre)[:3] == GOALPOST_COLOR for centre in centres]
            self.assertEqual(shown, [posts] * 4)


class ReplayArgumentTests(unittest.TestCase):
    """The ``--replay`` command line."""

    def test_defaults_and_replay(self) -> None:
        """No arguments: no replay; ``--replay`` takes a seed and options."""
        plain = parse_arguments([])
        self.assertIsNone(plain.replay)
        self.assertEqual((plain.half_minutes, plain.formation), (2.0, "line"))
        replay = parse_arguments(["--replay", "4", "--half-minutes", "1", "--formation", "2-2"])
        self.assertEqual((replay.replay, replay.half_minutes, replay.formation), (4, 1.0, "2-2"))
        self.assertFalse(plain.exact)
        self.assertFalse(replay.exact)
        exact = parse_arguments(["--exact", "--formation", "2-2"])
        self.assertTrue(exact.exact)
        self.assertIsNone(exact.replay)
        self.assertEqual(exact.formation, "2-2")
        unseeded = parse_arguments(["--unseeded"])
        self.assertTrue(unseeded.exact)
        self.assertIsNone(unseeded.replay)

    def test_trial_skill_level(self) -> None:
        """``--skill`` is off by default, and average is how matches normally play."""
        plain = parse_arguments([])
        self.assertIsNone(plain.skill)
        self.assertEqual((plain.home, plain.away), (AVERAGE_TEAM, AVERAGE_TEAM))
        self.assertEqual(skill_ratings("average"), AVERAGE_TEAM)
        for level, rating in (("weak", 20.0), ("average", 50.0), ("expert", 100.0)):
            with self.subTest(level=level):
                arguments = parse_arguments(["--skill", level])
                self.assertEqual(arguments.skill, level)
                self.assertEqual(arguments.home, arguments.away)
                team = arguments.home
                self.assertEqual(
                    team,
                    TeamRatings(attack=rating, judgement=rating, defence=rating),
                )

    def test_a_pairing(self) -> None:
        """``--home`` and ``--away`` rate the teams, in a match and in a replay."""
        arguments = parse_arguments(["--home", "80", "--away", "attack=30"])
        self.assertEqual(arguments.home, TeamRatings.level(80))
        self.assertEqual(arguments.away, TeamRatings(attack=30))
        self.assertEqual(parse_arguments(["--home", "80"]).away, AVERAGE_TEAM)
        with self.assertRaises(SystemExit), redirect_stderr(StringIO()):
            parse_arguments(["--skill", "weak", "--home", "80"])

        ratings = {"home_ratings": arguments.home, "away_ratings": arguments.away}
        match = _new_match(1, "line", 7, **ratings)
        try:
            self.assertEqual(match.ratings, {HOME: arguments.home, AWAY: arguments.away})
        finally:
            match.close()
        for exact in (False, True):
            player = new_replay(7, 1, "line", exact=exact, **ratings)
            try:
                self.assertEqual(player.view().ratings, match.ratings)
            finally:
                player.recording.stop()

    def test_the_view_shows_an_unusual_pairing(self) -> None:
        """The upper frame names the overall ratings only if a team is not average."""
        self.assertEqual(ratings_label(AVERAGE_TEAM, AVERAGE_TEAM), "")
        self.assertEqual(
            ratings_label(TeamRatings.level(80), TeamRatings(attack=30)), "RATED 80 v 46"
        )
        styled = TeamRatings(risk=55), TeamRatings(attack=30, risk=0)
        self.assertEqual(ratings_label(*styled), "RATED 50 BOLD v 46 CAUTIOUS")
        self.assertEqual(ratings_label(*styled, styles=False), "RATED 50 v 46")
        start_pygame()
        pictures = {}
        for rating in (50, 80):
            match = _new_match(1, "line", 7, home_ratings=TeamRatings.level(rating))
            try:
                surface = pygame.Surface((640, 480))
                draw_match(surface, match, "", False, (0, 0))
            finally:
                match.close()
            pictures[rating] = surface
        field = draw_pitch(pygame.Surface((640, 480)))
        changed = [
            (x, y)
            for x in range(0, 640, 2)
            for y in range(0, 480, 2)
            if pictures[50].get_at((x, y)) != pictures[80].get_at((x, y))
        ]
        self.assertTrue(changed)
        self.assertTrue(all(y < field.top and x > field.centerx for x, y in changed))

    def test_trial_ball_friction(self) -> None:
        """``--ball`` is off by default, and its figure reaches every module."""
        self.assertIsNone(parse_arguments([]).ball)
        self.assertEqual(parse_arguments(["--ball", "450"]).ball, 450.0)
        modules = (sim_physics, sim_ai_brain, sim_match)
        before = [module.BALL_FRICTION_MM_S2 for module in modules]
        try:
            use_ball_friction(450.0)
            self.assertEqual([m.BALL_FRICTION_MM_S2 for m in modules], [450.0] * 3)
            self.assertEqual(sim_match.build_match_world().ball.friction_mm_s2, 450.0)
        finally:
            for module, value in zip(modules, before):
                module.BALL_FRICTION_MM_S2 = value


class ExactMatchTests(unittest.TestCase):
    """The exact match: no flick error and no coin toss."""

    def test_settings(self) -> None:
        """Variation and coin toss off; formation and half length kept."""
        settings = exact_settings(1, "2-2")
        self.assertFalse(settings.variation)
        self.assertFalse(settings.use_coin_toss)
        self.assertEqual((settings.half_seconds, settings.formation), (60.0, "2-2"))
        self.assertTrue(is_exact(settings))
        self.assertFalse(is_exact(MatchSettings()))
        self.assertFalse(is_exact(MatchSettings(variation=False)))

    def test_every_seed_plays_the_same_match(self) -> None:
        """With no randomness the seed changes nothing; home kicks off."""
        settings = exact_settings(10.0 / 60.0, "line")
        first = MatchRecording(0, settings)
        second = MatchRecording(5, settings)
        first.record_all()
        second.record_all()
        self.assertEqual(first.frame_count, second.frame_count)
        # Bytes, because absent dummies are stored as NaN (never equal).
        self.assertEqual(first._positions.tobytes(), second._positions.tobytes())
        self.assertEqual(
            [e.kind for _, e in first.events], [e.kind for _, e in second.events]
        )
        kick_off = next(e for _, e in first.events if e.kind == "kick_off")
        self.assertEqual(kick_off.team, HOME)

    def test_new_replay_and_side_text(self) -> None:
        """``exact`` ignores the seed and labels the replay as exact."""
        player = new_replay(42, 1, "line", exact=True)
        try:
            self.assertEqual(player.recording.seed, EXACT_SEED)
            self.assertTrue(is_exact(player.recording.settings))
            self.assertTrue(replay_side_text(player).startswith("Unseeded match"))
        finally:
            player.recording.stop()


if __name__ == "__main__":
    unittest.main()
