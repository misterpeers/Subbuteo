"""Tests for the match view's helpers in ``demo_match``.

Drawing itself is checked by running the view; these cover the screen
position for each end, the message line and the button layout.
"""

import unittest
from unittest.mock import patch

import pygame

import sim_ai_brain
import sim_ai_chances
import sim_ai_danger
import sim_ai_odds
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
    SKILL_LEVELS,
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
from sim_turns import TurnEvent
from demo_match import (
    EXACT_SEED,
    REPLAY_BUTTONS,
    ReplayPlayer,
    exact_settings,
    is_exact,
    new_replay,
    parse_arguments,
    replay_button_labels,
    replay_click,
    replay_key,
    replay_message,
    replay_side_text,
    use_ball_friction,
    use_skill,
    seed_text_after_key,
    touch_indicator,
    goal_banner_text,
)
from sim_match_harness import MatchSettings
from sim_pitch import draw_pitch
from sim_replay import MatchRecording, is_flick_event, is_key_event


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
        """Formation row, half-length row, then START, all on screen."""
        self.assertIn(DEFAULT_HALF_LENGTH_MINUTES, HALF_LENGTH_CHOICES_MINUTES)
        self.assertEqual(HALF_LENGTH_CHOICES_MINUTES, (1, 2, 5, 15))
        for size in ((1280, 900), (640, 480)):
            rects = setup_button_rects(size)
            screen = pygame.Rect(0, 0, *size)
            formations = [rects[f"formation-{key}"] for key, _, _ in FORMATION_CHOICES]
            halves = [rects[f"half-{m}"] for m in HALF_LENGTH_CHOICES_MINUTES]
            for row in (formations, halves):
                for left, right in zip(row, row[1:]):
                    self.assertLess(left.right, right.left)
                    self.assertEqual(left.top, right.top)
            for rect in rects.values():
                self.assertTrue(screen.contains(rect))
            self.assertGreater(halves[0].top, formations[0].bottom)
            self.assertGreater(rects["start"].top, halves[0].bottom)
            self.assertGreater(rects["seed"].top, rects["start"].bottom)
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
        field = pygame.Rect(100, 100, 1000, 667)
        rects = match_button_rects(field, REPLAY_BUTTONS)
        self.assertIsNone(replay_click(self.player, field, rects["speed"].center))
        self.assertEqual(self.player.speed, 4.0)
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
        pygame.init()
        try:
            surface = pygame.Surface((640, 480))
            draw_match(surface, frame, "", False, (0, 0))
        finally:
            pygame.quit()

    def test_draws_with_replay_buttons(self) -> None:
        """A frame draws through ``draw_match`` with the replay buttons."""
        pygame.init()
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
        """Start pygame and drop fonts cached before an earlier ``quit()``."""
        pygame.init()
        for cached in vars(sim_scorebug).values():
            if hasattr(cached, "cache_clear"):
                cached.cache_clear()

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
        self.assertIsNone(parse_arguments([]).skill)
        self.assertEqual(parse_arguments(["--skill", "expert"]).skill, "expert")
        average = SKILL_LEVELS["average"]
        self.assertEqual(sim_ai_chances.CHANCE_SPOTTING, average)
        self.assertEqual(sim_ai_odds.ODDS_JUDGING, average)
        self.assertEqual(sim_ai_danger.DANGER_READING, average)
        with (
            patch.object(sim_ai_chances, "CHANCE_SPOTTING", average),
            patch.object(sim_ai_odds, "ODDS_JUDGING", average),
            patch.object(sim_ai_danger, "DANGER_READING", average),
        ):
            use_skill("expert")
            self.assertEqual(sim_ai_chances.CHANCE_SPOTTING, 1.0)
            self.assertEqual(sim_ai_odds.ODDS_JUDGING, 1.0)
            self.assertEqual(sim_ai_danger.DANGER_READING, 1.0)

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
