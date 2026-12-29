"""Draw the match statistics: a panel each side of the board, and a table (Q140).

Drawing only: the figures come from ``sim_stats.MatchStats.rows``. The side panels stand
in the empty margins beside the board, so they appear only when the window is wide enough;
the pitch is never made smaller for them. The table is for the half-time and full-time
panels, at any window size.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import pygame

from sim_physics import AWAY, HOME
from sim_pitch import FRAME_BORDER_MM, FRAME_GREEN, PITCH_LENGTH_MM

Rows = list[tuple[str, str, str]]
Color = tuple[int, int, int]

FONT_PATH = (
    Path(__file__).resolve().parent
    / "assets"
    / "fonts"
    / "BarlowCondensed-Medium.ttf"
)
TEXT_COLOR = (242, 245, 229)
PLAYER_COLOR = (140, 160, 148)
FIGURE_COLOR = (255, 205, 63)
MIN_PANEL_WIDTH = 186  # room for the longest label beside a three-digit figure
MAX_PANEL_WIDTH = 230
PANEL_GAP = 16  # least space between a panel and the board, and the window's edge
HEADER_HEIGHT = 82
BADGE_Y = 26  # centre of the badge and the team name, from the panel's top
ROW_HEIGHT = 34
PANEL_PADDING = 12
SIDE_PADDING = 16


def _font(size: int) -> pygame.font.Font:
    """Return Barlow Condensed Medium at a size (not cached: see ``demo_match``)."""
    return pygame.font.Font(str(FONT_PATH), size)


def side_panel_rects(
    surface_size: tuple[int, int], field: pygame.Rect, row_count: int
) -> dict[str, pygame.Rect] | None:
    """Return where the side panels go, if the window is wide enough for them.

    Args:
        surface_size: Window size in pixels.
        field: Screen rectangle of the playing area.
        row_count: How many statistics each panel lists.

    Returns:
        dict[str, pygame.Rect] | None: ``HOME`` on the left and ``AWAY`` on the right, as
            on the score bug, level with the top of the pitch; ``None`` if either margin
            beside the board is too narrow.
    """
    frame = round(FRAME_BORDER_MM * field.width / PITCH_LENGTH_MM)
    left_margin = field.left - frame
    right_margin = surface_size[0] - field.right - frame
    width = min(MAX_PANEL_WIDTH, min(left_margin, right_margin) - 2 * PANEL_GAP)
    if width < MIN_PANEL_WIDTH:
        return None
    height = min(field.height, HEADER_HEIGHT + row_count * ROW_HEIGHT + PANEL_PADDING)
    left = pygame.Rect(0, 0, width, height)
    left.midtop = (left_margin // 2, field.top)
    right = left.copy()
    right.midtop = (surface_size[0] - right_margin // 2, field.top)
    return {HOME: left, AWAY: right}


@lru_cache(maxsize=4)
def _side_panel(
    size: tuple[int, int],
    name: str,
    player: str,
    colors: tuple[Color, Color],
    figures: tuple[tuple[str, str], ...],
) -> pygame.Surface:
    """Return one team's panel as a picture, drawn again only when something changes.

    Drawing the text takes longer than the rest of the screen, and the figures stay the
    same for many frames.

    Args:
        size: The panel's width and height.
        name: The team's name.
        player: The name of the AI player in charge of it.
        colors: The team's centre and border colours.
        figures: The label and the team's figure of each statistic.

    Returns:
        pygame.Surface: The panel, transparent outside its rounded corners. Shared, so it
            must not be drawn on.
    """
    width, height = size
    panel = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.rect(panel, FRAME_GREEN, panel.get_rect(), border_radius=12)
    inner, border = colors
    badge = (SIDE_PADDING + 10, BADGE_Y)
    pygame.draw.circle(panel, border, badge, 11)
    pygame.draw.circle(panel, inner, badge, 8)
    title = _font(28).render(name.upper(), True, TEXT_COLOR)
    panel.blit(title, title.get_rect(midleft=(badge[0] + 20, badge[1])))
    under = _font(18).render(player, True, PLAYER_COLOR)
    panel.blit(under, under.get_rect(midleft=(badge[0] + 20, badge[1] + 26)))
    line_y = HEADER_HEIGHT - 8
    pygame.draw.line(
        panel,
        FIGURE_COLOR,
        (SIDE_PADDING - 2, line_y),
        (width - SIDE_PADDING + 2, line_y),
        2,
    )
    label_font, figure_font = _font(20), _font(24)
    row_height = (height - HEADER_HEIGHT - PANEL_PADDING) / len(figures)
    for index, (text, figure) in enumerate(figures):
        y = round(HEADER_HEIGHT + (index + 0.5) * row_height)
        label = label_font.render(text, True, TEXT_COLOR)
        panel.blit(label, label.get_rect(midleft=(SIDE_PADDING, y)))
        # Right-aligned, so nothing else moves when a figure changes.
        drawn = figure_font.render(figure, True, FIGURE_COLOR)
        panel.blit(drawn, drawn.get_rect(midright=(width - SIDE_PADDING, y)))
    return panel


def draw_side_panels(
    surface: pygame.Surface,
    rects: dict[str, pygame.Rect],
    rows: Rows,
    names: dict[str, str],
    players: dict[str, str],
    colors: dict[str, tuple[Color, Color]],
) -> None:
    """Draw both teams' panels: badge, team name and player name, then the figures.

    Args:
        surface: The surface to draw on.
        rects: The panels, from ``side_panel_rects``.
        rows: The label, home's figure and away's figure of each statistic.
        names: Each team's name.
        players: The name of the AI player in charge of each team, shown under it.
        colors: Each team's centre and border colours.
    """
    for team, column in ((HOME, 1), (AWAY, 2)):
        figures = tuple((row[0], row[column]) for row in rows)
        panel = _side_panel(
            rects[team].size, names[team], players[team], colors[team], figures
        )
        surface.blit(panel, rects[team])


def draw_stats_table(surface: pygame.Surface, area: pygame.Rect, rows: Rows) -> None:
    """Draw the statistics as a table: home's figure, the label, away's figure.

    Args:
        surface: The surface to draw on.
        area: The rectangle to fill; the text shrinks to suit it.
        rows: The label, home's figure and away's figure of each statistic.
    """
    row_height = area.height / len(rows)
    label_font = _font(max(11, min(20, round(row_height * 0.62))))
    figure_font = _font(max(12, min(24, round(row_height * 0.72))))
    for index, (text, home, away) in enumerate(rows):
        y = round(area.top + (index + 0.5) * row_height)
        label = label_font.render(text, True, TEXT_COLOR)
        surface.blit(label, label.get_rect(center=(area.centerx, y)))
        for figure, x in (
            (home, area.left + area.width // 8),
            (away, area.right - area.width // 8),
        ):
            drawn = figure_font.render(figure, True, FIGURE_COLOR)
            surface.blit(drawn, drawn.get_rect(center=(x, y)))
