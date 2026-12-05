"""Tests for the match view's helpers in ``demo_match``.

Drawing itself is checked by running the view; these cover the screen
position for each end, the message line and the button layout.
"""

import unittest

import pygame

from demo_match import (
    DEFAULT_FORMATION_KEY,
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
from sim_turns import TurnEvent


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


if __name__ == "__main__":
    unittest.main()
