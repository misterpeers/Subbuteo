"""Tests for the score bug's touch indicator (Q89) in ``sim_scorebug``.

The score bug's look is checked by eye in ``demo_scorebug.py``; these cover
which pips are lit, where the indicator sits, and that leaving it out draws
the score bug exactly as before.
"""

import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

import sim_scorebug
from sim_scorebug import (
    MAX_TOUCHES,
    PIP_EMPTY,
    TOUCH_YELLOW,
    draw_scorebug,
    draw_touch_indicator,
    touch_indicator_pips,
)


def _draw(surface: pygame.Surface, **extra) -> pygame.Rect:
    """Draw a sample score bug, centred, with optional indicator arguments."""
    return draw_scorebug(
        surface,
        home_name="Home",
        home_score=1,
        home_piece_color=(57, 126, 224),
        away_score=0,
        away_piece_color=(218, 74, 62),
        away_name="Away",
        center_x=surface.get_width() // 2,
        top=10,
        height=38,
        **extra,
    )


class TouchPipTests(unittest.TestCase):
    """Which pips are lit: touches left, nearest the triangle first."""

    def test_counts_down_from_full(self) -> None:
        """Three lit before the first touch, one fewer per touch."""
        self.assertEqual(MAX_TOUCHES, 3)
        self.assertEqual(touch_indicator_pips("home", 3), [True, True, True])
        self.assertEqual(touch_indicator_pips("home", 2), [True, True, False])
        self.assertEqual(touch_indicator_pips("away", 1), [True, False, False])
        self.assertEqual(touch_indicator_pips("away", 0), [False, False, False])

    def test_clamped_and_checked(self) -> None:
        """Out-of-range counts are clamped; an unknown side is refused."""
        self.assertEqual(touch_indicator_pips("home", 5), [True] * 3)
        self.assertEqual(touch_indicator_pips("home", -1), [False] * 3)
        with self.assertRaises(ValueError):
            touch_indicator_pips("left", 2)


class TouchIndicatorDrawingTests(unittest.TestCase):
    """The tab under the score pill."""

    @classmethod
    def setUpClass(cls) -> None:
        """Start pygame and drop any fonts cached before it last stopped.

        ``sim_scorebug`` caches its fonts; an earlier test that called
        ``pygame.quit`` leaves dead fonts in that cache. Pygame is left
        running afterwards so this class does the same to no later test.
        """
        pygame.init()
        sim_scorebug._score_font.cache_clear()
        sim_scorebug._team_font.cache_clear()

    def test_no_indicator_draws_as_before(self) -> None:
        """Without ``possession`` the score bug is unchanged."""
        plain = pygame.Surface((800, 120))
        default = pygame.Surface((800, 120))
        _draw(plain)
        _draw(default, possession=None, touches_left=1)
        self.assertEqual(
            pygame.image.tobytes(plain, "RGB"), pygame.image.tobytes(default, "RGB")
        )

    def test_tab_sits_under_the_pill_and_widens_the_bounds(self) -> None:
        """The indicator hangs under the score row, centred."""
        surface = pygame.Surface((800, 120))
        plain = _draw(pygame.Surface((800, 120)))
        bounds = _draw(surface, possession="home", touches_left=2)
        self.assertGreater(bounds.bottom, plain.bottom)
        self.assertEqual(bounds.top, plain.top)

    def test_triangle_end_and_lit_pips(self) -> None:
        """Home: triangle at the left, lit pips next to it; away mirrored."""
        for side in ("home", "away"):
            surface = pygame.Surface((300, 60))
            tab = draw_touch_indicator(
                surface,
                possession=side,
                touches_left=1,
                center_x=150,
                top=10,
                row_height=38,
            )
            y = tab.centery
            # Inside the tab's rounded ends.
            row = [
                tuple(surface.get_at((x, y)))[:3]
                for x in range(tab.left + 2, tab.right - 2)
            ]
            yellow = [i for i, c in enumerate(row) if c == TOUCH_YELLOW]
            empty = [i for i, c in enumerate(row) if c == PIP_EMPTY]
            self.assertTrue(yellow and empty)
            middle = len(row) / 2
            if side == "home":
                self.assertLess(min(yellow), middle)
                self.assertLess(max(yellow), min(empty))
            else:
                self.assertGreater(max(yellow), middle)
                self.assertGreater(min(yellow), max(empty))

    def test_nothing_moves_on_a_change_of_possession(self) -> None:
        """Same tab for both teams; the middle pip sits on ``center_x``."""
        tabs = {}
        for side in ("home", "away"):
            surface = pygame.Surface((300, 60))
            tabs[side] = draw_touch_indicator(
                surface,
                possession=side,
                touches_left=3,
                center_x=151,
                top=10,
                row_height=38,
            )
            y = tabs[side].centery
            self.assertEqual(tuple(surface.get_at((151, y)))[:3], TOUCH_YELLOW)
            # The middle pip is symmetric about the centre.
            self.assertEqual(
                tuple(surface.get_at((149, y)))[:3], tuple(surface.get_at((153, y)))[:3]
            )
        self.assertEqual(tabs["home"], tabs["away"])
        self.assertEqual(tabs["home"].centerx, 151)

    def test_unknown_side_is_refused(self) -> None:
        """``possession`` must be home, away or None."""
        with self.assertRaises(ValueError):
            _draw(pygame.Surface((800, 120)), possession="left")


if __name__ == "__main__":
    unittest.main()
