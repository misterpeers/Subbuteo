"""Match view: watch two AI players play a match (step 5.3).

The view draws a ``sim_match.Match`` and forwards nothing but time to it; all
rules, the clock, kick-offs and the score live in ``sim_match``. It has two
screens:

- **Setup:** choose the formation (LINE DEFENCE, the default, or 2-2; both
  teams use it), the half length (1, 2, 5 or 15 minutes, default 2; Q53),
  each team's ratings (Q136; click or drag a bar for steps of 5, or turn the
  mouse wheel over it for steps of 1; OVERALL sets all five) and its Risk style
  (Q148; from cautious at 0 to bold at 100), and START.
  RANDOM gives a team random ratings and style, and HIDE RATINGS keeps both teams' secret
  until full time, to see whether the difference shows in the play. Or
  type a seed (digits go straight into the REPLAY SEED box; BACKSPACE
  deletes) and press REPLAY or ENTER to watch that seed's harness match with
  the same choices. ``--home`` and ``--away`` set the ratings it opens with.
  A coin toss, decided by the seed, says who kicks off and which way each
  team attacks first, as in a replay of the same seed (Q146).
- **Match:** the pitch, the pieces in team colours, the ball, the score bug
  with the timer counting up through the match (Q51), and a message line.
  MENU returns to setup, PAUSE stops and restarts the match, RESTART plays
  the same length again. SPACE pauses; ESC returns to setup (and quits from
  setup). At half time the match holds with a HALF TIME panel until
  CONTINUE (or SPACE or ENTER) starts the second half. At full time a
  FULL TIME panel offers REMATCH (or ENTER: the same settings again) and
  MENU (back to setup).

Ends: the engine always has home attacking toward increasing X. When the
match says home attacks the left-hand goal (the second half), the view turns
the picture round by half a turn, as if the camera had moved to the other
side, so each team's pieces and goal swap sides on screen.

Time: the match clock follows real time (Q18), so the AI's thinking time
counts. The AI plans in a background thread (step 5.4), so the picture keeps
drawing while it thinks; the board is at rest then. The simulated step per
frame is still capped at ``MAX_FRAME_SECONDS``, so a late frame for any
other reason slows the picture instead of making pieces jump.

Replay (Q79): ``python demo_match.py --replay SEED`` (with
``--half-minutes`` and ``--formation`` if the harness run used others) shows
exactly the match ``sim_match_harness`` plays for that seed, recorded by
``sim_replay`` on a background thread while it plays. PAUSE (SPACE), BACK 10S
(LEFT: ten seconds back, as often as you like, Q145), NEXT EVENT
(N: jump to the play before the next goal, save, foul, stuck attack, change
of possession or other key event), SPEED 0.5X to 4X (UP and DOWN) and FROM
START (R). RIGHT, which has no button, plays on and stops before the next
attacking flick. The clock is the harness's, so decisions show as short pauses.
UNSEEDED on the setup screen (or ``--unseeded``, alias ``--exact``) plays the
exact match instead: no flick error and no coin toss, so the AI and physics
with no randomness;
there is one such match for each formation and half length.

Seed (step 5.6, Q63): every new match (START, RESTART, REMATCH) gets a new
seed, shown at the right of the lower frame. It seeds the flick variation,
so play differs from match to match. With the real-time clock the same seed
gives the same flicks but not exactly the same match.
"""

import argparse
import sys
from dataclasses import replace
from pathlib import Path
from random import SystemRandom

import pygame

import sim_ai_brain
import sim_match
import sim_physics
from sim_match import (
    FORMATION_2_2,
    FORMATION_LINE_DEFENCE,
    HALF_SECONDS,
    Formation,
    Match,
    MatchEvent,
)
from sim_physics import (
    AWAY,
    DUMMY_GOALKEEPER_KIND,
    HOME,
    GOAL_WIDTH_MM,
    GOALPOST_RADIUS_MM,
    PITCH_WIDTH_MM,
    Body,
    Vector2,
    opposing_team,
)
from sim_pitch import FRAME_BORDER_MM, PITCH_LENGTH_MM, draw_pitch
from sim_match_harness import FORMATIONS, MatchSettings
from sim_replay import MatchRecording, ReplayFrame
from sim_scorebug import MAX_TOUCHES, draw_match_timer, draw_scorebug
from sim_stats_panel import draw_side_panels, draw_stats_table, side_panel_rects
from sim_traits import AVERAGE_TEAM, MAX_RATING, TeamRatings, parse_ratings
from sim_turns import MISSED_BLOCK

WINDOW_SIZE = (1280, 900)
MIN_WINDOW_SIZE = (640, 480)
MAX_FRAME_SECONDS = 1.0 / 30.0
# Python lets one thread run at a time; a shorter switch interval than the
# 5 ms default gives the drawing loop its turn sooner while the AI plans in
# the background (measured: frames while planning about 28 ms, not 42 ms).
THREAD_SWITCH_INTERVAL_SECONDS = 0.001
MAX_MATCH_SEED = 99_999

HALF_LENGTH_CHOICES_MINUTES = (1, 2, 5, 15)
DEFAULT_HALF_LENGTH_MINUTES = 2
# The attack, judgement and defence ratings of both teams for the ``--skill`` trial.
SKILL_LEVELS = {"weak": 20.0, "average": 50.0, "expert": 100.0}
FORMATION_CHOICES: tuple[tuple[str, str, Formation], ...] = (
    ("line", "LINE DEFENCE", FORMATION_LINE_DEFENCE),
    ("2-2", "2-2", FORMATION_2_2),
)
DEFAULT_FORMATION_KEY = "line"

TEAM_NAMES = {HOME: "Home", AWAY: "Away"}
# Placeholders until AI players have names (Q140).
PLAYER_NAMES = {HOME: "Player name", AWAY: "Player name"}
TEAM_COLORS = {
    HOME: ((57, 126, 224), (245, 245, 245)),
    AWAY: ((218, 74, 62), (20, 20, 20)),
}
PIECE_DIAMETER_MM = 21.0
PIECE_INNER_DIAMETER_MM = 16.0
PIECE_BORDER_MM = 2.5
BALL_RADIUS_MM = 11.0
PIECE_OUTLINE = (24, 35, 29)
BALL_COLOR = (248, 248, 240)
GOALPOST_COLOR = (255, 255, 255)
ACTIVE_RING_COLOR = (255, 205, 63)
DUMMY_RING_COLOR = (242, 245, 229)
DUMMY_REST_DEPTH_MM = 30.0
DUMMY_REST_SIDE_MM = 85.0

BACKGROUND = (19, 31, 25)
BUTTON_GREEN = (27, 145, 75)
BUTTON_ACTIVE_GREEN = (35, 162, 85)
SELECTED_COLOR = (255, 205, 63)
TEXT_COLOR = (242, 245, 229)
DARK_TEXT = (24, 35, 29)
FONT_DIRECTORY = Path(__file__).resolve().parent / "assets" / "fonts"
UI_FONT_PATH = FONT_DIRECTORY / "BarlowCondensed-Medium.ttf"
TITLE_FONT_PATH = FONT_DIRECTORY / "Barlow-Black.ttf"

SETUP_CONTENT_HEIGHT = 424
SETUP_CONTENT_WIDTH = 900
SETUP_TITLE_OFFSET = 86
HIDDEN_RATINGS_LABEL = "RATINGS HIDDEN"
# The setup screen's rating bars, left to right: all five at once, then each on its own.
OVERALL = "overall"
RATING_COLUMNS = (OVERALL, *(name for name, _ in AVERAGE_TEAM.items()))
# The styles' bars follow the ratings', a little apart (Q148).
STYLE_COLUMNS = tuple(name for name, _ in AVERAGE_TEAM.styles())
BAR_COLUMNS = (*RATING_COLUMNS, *STYLE_COLUMNS)
# A click or drag on a rating bar goes to the nearest multiple of this.
RATING_STEP = 5
REPLAY_LABEL_WIDTH = 150
MAX_SEED_DIGITS = 6
DISABLED_GREEN = (32, 74, 52)
DIM_TEXT = (140, 160, 148)

SETUP_SCREEN = "setup"
MATCH_SCREEN = "match"
REPLAY_SCREEN = "replay"

LOSS_MESSAGES = {
    "missed_flick": "{team} miss the ball - {other} to play",
    "opponent_contact": "{other} win the ball",
    "possession_transfer": "Possession to {other}",
    "illegal_contact": "Foul by {team} (contact before the ball) - {other} to play",
    "teammate_contact": "Foul by {team} (teammate first) - {other} to play",
    "smashing": "Foul by {team} (smashing) - {other} to play",
    "stuck": "{team} cannot reach the ball - {other} to play",
    "save": "Save by the {other} goalkeeper - {other} to play",
    "kick_off": "{team} kick-off does not cross the halfway line - {other} to play",
}
PLAY_OUT_MESSAGE = "{team} goalkeeper plays the ball out"


def dummy_rest_position(team: str) -> Vector2:
    """Return where a team's dummy goalkeeper rests, in the engine frame.

    It rests in the frame beside its own goal, outside the goal line and
    clear of the dashed goal outline: ``DUMMY_REST_DEPTH_MM`` (30 mm) behind
    the goal line and ``DUMMY_REST_SIDE_MM`` (85 mm) from the goal centre,
    on the side that keeps the two dummies symmetric when the picture is
    turned round (home toward increasing Y, away toward decreasing Y).

    Args:
        team: ``HOME`` or ``AWAY``.

    Returns:
        Vector2: The normalized resting position (X outside 0 to 1).
    """
    if team == HOME:
        x_mm, y_mm = -DUMMY_REST_DEPTH_MM, PITCH_WIDTH_MM / 2.0 + DUMMY_REST_SIDE_MM
    else:
        x_mm = PITCH_LENGTH_MM + DUMMY_REST_DEPTH_MM
        y_mm = PITCH_WIDTH_MM / 2.0 - DUMMY_REST_SIDE_MM
    return Vector2(x_mm / PITCH_LENGTH_MM, y_mm / PITCH_WIDTH_MM)


def dummy_view_positions(match: Match) -> dict[str, Vector2]:
    """Return where to draw each team's dummy goalkeeper off the board.

    A dummy on the board (making its flick) is drawn with the other pieces
    and is left out here. One sliding in or out is drawn part way between
    its resting place and its spot in the net; otherwise it is at rest.

    Args:
        match: The match.

    Returns:
        dict[str, Vector2]: Engine positions by team.
    """
    on_board = {
        body.team
        for body in match.world.pieces
        if body.kind == DUMMY_GOALKEEPER_KIND
    }
    slide = match.controller.dummy_slide
    positions: dict[str, Vector2] = {}
    for team in (HOME, AWAY):
        if team in on_board:
            continue
        rest = dummy_rest_position(team)
        if slide is not None and slide.team == team:
            start, end = (
                (rest, slide.spot) if slide.phase == "in" else (slide.spot, rest)
            )
            f = slide.fraction
            positions[team] = Vector2(
                start.x + (end.x - start.x) * f, start.y + (end.y - start.y) * f
            )
        else:
            positions[team] = rest
    return positions


def view_position(position: Vector2, home_attacks_right: bool) -> Vector2:
    """Convert an engine position to the position drawn on screen.

    The engine always has home attacking toward increasing X. When home
    attacks the left-hand goal this half, the picture is turned half a turn
    (both X and Y reversed), as if seen from the other side of the table.

    Args:
        position: A normalized engine position.
        home_attacks_right: Whether home attacks the right-hand goal now.

    Returns:
        Vector2: The normalized position to draw.
    """
    if home_attacks_right:
        return position
    return Vector2(1.0 - position.x, 1.0 - position.y)


def score_line(match: Match) -> str:
    """Return the score as ``"Home 1 - 0 Away"``.

    Args:
        match: The match.

    Returns:
        str: Team names and goals.
    """
    return (
        f"{TEAM_NAMES[HOME]} {match.home_score} - "
        f"{match.away_score} {TEAM_NAMES[AWAY]}"
    )


def event_message(event: MatchEvent, match: Match) -> str | None:
    """Return the message line for a match event, if it deserves one.

    Kick-offs, goals, the end of each half, hand-overs, possession changes,
    fouls, undone block-flicks and blocks a weak defence missed get a message;
    ordinary flicks, passes and legal block-flicks do not, so the line is not
    constantly changing.

    Args:
        event: An event from ``Match.update``.
        match: The match, for the score and the latest goal.

    Returns:
        str | None: The message, or ``None`` to keep the current one.
    """
    team = TEAM_NAMES.get(event.team or "", "")
    if event.kind == "kick_off":
        if event.clock_seconds > 0.0:
            return f"{team} kick off"
        half = "first" if event.half == 1 else "second"
        return f"{team} kick off the {half} half"
    if event.kind == "goal":
        own_goal = bool(match.goals) and match.goals[-1].own_goal
        suffix = " (own goal)" if own_goal else ""
        return f"GOAL! {team}{suffix}  {score_line(match)}"
    if event.kind == "time_up":
        return "Time up - play runs out"
    if event.kind == "half_time":
        return f"Half time: {score_line(match)}"
    if event.kind == "full_time":
        return f"Full time: {score_line(match)}"
    if event.kind == "hand_over":
        return f"{team} to play"
    turn = event.turn
    if event.kind != "turn" or turn is None:
        return None
    if turn.kind == "possession_lost" and turn.reason in LOSS_MESSAGES:
        return LOSS_MESSAGES[turn.reason].format(
            team=TEAM_NAMES[turn.team],
            other=TEAM_NAMES[opposing_team(turn.team)],
        )
    if turn.kind == "block_none" and turn.reason == MISSED_BLOCK:
        return f"{TEAM_NAMES[turn.team]} miss their block"
    if turn.kind == "block_illegal":
        return f"Illegal block by {TEAM_NAMES[turn.team]} - undone"
    if turn.kind in ("goalkeeper_knock", "dummy_flick"):
        return PLAY_OUT_MESSAGE.format(team=TEAM_NAMES[turn.team])
    return None


def half_label(match: Match) -> str:
    """Return the period shown at the top right.

    1ST HALF, HALF TIME (during the break), 2ND HALF or FULL TIME.

    Args:
        match: The match.

    Returns:
        str: The label.
    """
    if match.finished:
        return "FULL TIME"
    if match.at_half_time:
        return "HALF TIME"
    return "1ST HALF" if match.half == 1 else "2ND HALF"


def setup_button_rects(size: tuple[int, int]) -> dict[str, pygame.Rect]:
    """Return the setup screen's buttons and rating bars for a window size.

    Args:
        size: Window width and height in pixels.

    Returns:
        dict[str, pygame.Rect]: ``"formation-<key>"`` for each formation
            choice and, to their right in the same row, ``"half-<minutes>"``
            for each half length; ``"rating-<team>-<column>"`` for each of
            ``BAR_COLUMNS``, home above away, with ``"random-<team>"`` at
            the end of each row; ``"start"`` under them, with ``"hide"`` to
            its right; and the replay row at the bottom: the ``"seed"`` box, ``"replay"``
            and ``"exact"`` (the exact match, no randomness).
    """
    width, height = size
    content_width = min(SETUP_CONTENT_WIDTH, width - 40)
    left = (width - content_width) // 2
    gap = 8 if content_width < SETUP_CONTENT_WIDTH else 14
    # Everything from the title to the replay hint; centre it, keeping the
    # title on screen.
    top = (
        max(8, (height - SETUP_CONTENT_HEIGHT) // 2) + SETUP_TITLE_OFFSET
    )
    choice_height = 38
    formation_count = len(FORMATION_CHOICES)
    formation_width = content_width // 5 - gap // 2
    rects = {
        f"formation-{key}": pygame.Rect(
            left + index * (formation_width + gap), top, formation_width, choice_height
        )
        for index, (key, _, _) in enumerate(FORMATION_CHOICES)
    }
    count = len(HALF_LENGTH_CHOICES_MINUTES)
    halves_left = left + formation_count * (formation_width + gap) + 2 * gap
    half_width = (left + content_width - halves_left - (count - 1) * gap) // count
    rects.update({
        f"half-{minutes}": pygame.Rect(
            halves_left + index * (half_width + gap), top, half_width, choice_height
        )
        for index, minutes in enumerate(HALF_LENGTH_CHOICES_MINUTES)
    })
    team_label_width = random_width = content_width // 9
    bar_height = 30
    bar_width = (
        content_width - team_label_width - random_width - (len(BAR_COLUMNS) + 2) * gap
    ) // len(BAR_COLUMNS)
    bars_top = top + choice_height + 40
    for row, team in enumerate((HOME, AWAY)):
        for index, column in enumerate(BAR_COLUMNS):
            # OVERALL stands a little apart from the five ratings it sets, and the
            # styles from the ratings.
            offset = gap * ((column != OVERALL) + (column in STYLE_COLUMNS))
            rects[f"rating-{team}-{column}"] = pygame.Rect(
                left + team_label_width + index * (bar_width + gap) + offset,
                bars_top + row * (bar_height + 8),
                bar_width,
                bar_height,
            )
        rects[f"random-{team}"] = pygame.Rect(
            left + content_width - random_width,
            bars_top + row * (bar_height + 8),
            random_width,
            bar_height,
        )
    start_width = min(280, max(180, width // 3))
    rects["start"] = pygame.Rect(
        (width - start_width) // 2, bars_top + 2 * bar_height + 8 + 38, start_width, 52
    )
    hide_width = 140
    rects["hide"] = pygame.Rect(
        left + content_width - hide_width, rects["start"].top + 9, hide_width, 34
    )
    replay_top = rects["start"].bottom + 42
    seed_width, replay_width, replay_height = 150, 130, 40
    row_width = seed_width + 2 * (gap + replay_width)
    left = (width - row_width) // 2 + REPLAY_LABEL_WIDTH // 2
    rects["seed"] = pygame.Rect(left, replay_top, seed_width, replay_height)
    rects["replay"] = pygame.Rect(
        left + seed_width + gap, replay_top, replay_width, replay_height
    )
    rects["exact"] = pygame.Rect(
        rects["replay"].right + gap, replay_top, replay_width, replay_height
    )
    return rects


def rating_bar_at(
    rects: dict[str, pygame.Rect], position: tuple[int, int]
) -> tuple[str, str] | None:
    """Return which rating bar of the setup screen is at a position.

    Args:
        rects: The setup screen's rectangles.
        position: A position in the window, in pixels.

    Returns:
        tuple[str, str] | None: The team and one of ``BAR_COLUMNS``, or
            ``None`` if no bar is there.
    """
    for team in (HOME, AWAY):
        for column in BAR_COLUMNS:
            if rects[f"rating-{team}-{column}"].collidepoint(position):
                return team, column
    return None


def rating_from_bar(rect: pygame.Rect, x: int) -> float:
    """Return the rating a click or drag on a bar sets.

    Args:
        rect: The bar, 0 at its left end and 100 at its right.
        x: The cursor's horizontal position; beyond an end counts as the end.

    Returns:
        float: The rating, to the nearest ``RATING_STEP``.
    """
    share = min(1.0, max(0.0, (x - rect.left) / (rect.width - 1)))
    return float(RATING_STEP * round(share * MAX_RATING / RATING_STEP))


def with_rating(ratings: TeamRatings, column: str, rating: float) -> TeamRatings:
    """Return a team with one bar of the setup screen set.

    Args:
        ratings: The team's ratings so far.
        column: One of ``BAR_COLUMNS``; ``OVERALL`` sets all five ratings and leaves
            the styles alone.
        rating: The new rating; one below 0 or above 100 counts as 0 or 100.

    Returns:
        TeamRatings: The new ratings.
    """
    rating = min(MAX_RATING, max(0.0, rating))
    if column == OVERALL:
        return replace(TeamRatings.level(rating), **dict(ratings.styles()))
    return replace(ratings, **{column: rating})


def random_team() -> TeamRatings:
    """Return a team with each of its ratings and styles picked at random.

    Returns:
        TeamRatings: Each from 0 to 100, every value equally likely, in steps of
            ``RATING_STEP``, drawn from the operating system's random source.
    """
    rng = SystemRandom()
    steps = int(MAX_RATING) // RATING_STEP
    return TeamRatings(
        **{
            name: float(RATING_STEP * rng.randint(0, steps))
            for name, _ in (*AVERAGE_TEAM.items(), *AVERAGE_TEAM.styles())
        }
    )


def match_button_rects(
    field: pygame.Rect,
    keys: tuple[str, ...] = ("menu", "pause", "restart"),
) -> dict[str, pygame.Rect]:
    """Return the match screen's buttons, at the left of the lower frame.

    Args:
        field: Screen rectangle of the playing area.
        keys: The buttons, left to right (the replay viewer has more).

    Returns:
        dict[str, pygame.Rect]: One rectangle per key, by default
            ``"menu"``, ``"pause"`` and ``"restart"``.
    """
    frame_height = round(FRAME_BORDER_MM * field.width / PITCH_LENGTH_MM)
    ui_scale = min(1.0, field.width / 700)
    button_height = min(30, max(20, frame_height - 10))
    button_width = max(62, round(88 * ui_scale))
    gap = max(3, round(6 * ui_scale))
    top = field.bottom + (frame_height - button_height) // 2
    left = field.left + 5
    return {
        key: pygame.Rect(
            left + index * (button_width + gap), top, button_width, button_height
        )
        for index, key in enumerate(keys)
    }


def _panel_rect(field: pygame.Rect) -> pygame.Rect:
    """Return the break panel's rectangle, centred on the pitch.

    It is tall enough for the statistics between the score and the buttons.
    """
    width = min(field.width - 20, max(260, field.width * 2 // 5))
    height = min(field.height - 20, max(270, field.height * 4 // 5))
    panel = pygame.Rect(0, 0, width, height)
    panel.center = field.center
    return panel


def _panel_buttons(
    panel: pygame.Rect,
    keys: tuple[str, ...],
) -> dict[str, pygame.Rect]:
    """Lay out a row of equal buttons near the bottom of a panel.

    Args:
        panel: The panel rectangle.
        keys: Button names, left to right.

    Returns:
        dict[str, pygame.Rect]: One rectangle per key.
    """
    gap = 16
    count = len(keys)
    button_width = min(220, (panel.width - 40 - (count - 1) * gap) // count)
    button_height = max(30, min(48, panel.height // 9))
    row_width = count * button_width + (count - 1) * gap
    left = panel.centerx - row_width // 2
    top = panel.bottom - max(12, panel.height // 24) - button_height
    return {
        key: pygame.Rect(
            left + index * (button_width + gap), top, button_width, button_height
        )
        for index, key in enumerate(keys)
    }


def half_time_rects(field: pygame.Rect) -> dict[str, pygame.Rect]:
    """Return the half-time panel and its CONTINUE button, centred on the pitch.

    Args:
        field: Screen rectangle of the playing area.

    Returns:
        dict[str, pygame.Rect]: ``"panel"`` and ``"continue"``.
    """
    panel = _panel_rect(field)
    return {"panel": panel, **_panel_buttons(panel, ("continue",))}


def full_time_rects(field: pygame.Rect) -> dict[str, pygame.Rect]:
    """Return the full-time panel and its REMATCH and MENU buttons.

    Args:
        field: Screen rectangle of the playing area.

    Returns:
        dict[str, pygame.Rect]: ``"panel"``, ``"rematch"`` and
            ``"full_time_menu"`` (named apart from the lower frame's MENU).
    """
    panel = _panel_rect(field)
    return {"panel": panel, **_panel_buttons(panel, ("rematch", "full_time_menu"))}


PANEL_BUTTON_LABELS = {
    "continue": "CONTINUE",
    "rematch": "REMATCH",
    "full_time_menu": "MENU",
}


def _draw_break_panel(
    surface: pygame.Surface,
    match: Match,
    rects: dict[str, pygame.Rect],
    title_text: str,
    mouse_position: tuple[int, int],
) -> None:
    """Draw a panel over the pitch: title, score, statistics and its buttons.

    Used for the half-time break (CONTINUE) and full time (REMATCH, MENU).

    Args:
        surface: The surface to draw on.
        match: The match, for the score and the statistics (Q140).
        rects: ``"panel"`` and the button rectangles, from
            ``half_time_rects`` or ``full_time_rects``.
        title_text: HALF TIME or FULL TIME.
        mouse_position: Cursor position, for the button highlight.
    """
    panel = rects["panel"]
    shade = pygame.Surface(panel.size, pygame.SRCALPHA)
    pygame.draw.rect(
        shade, (*BACKGROUND, 225), shade.get_rect(), border_radius=14
    )
    surface.blit(shade, panel.topleft)
    title_size = max(22, min(48, panel.height // 11))
    title = pygame.font.Font(str(TITLE_FONT_PATH), title_size).render(
        title_text, True, TEXT_COLOR
    )
    title_rect = title.get_rect(
        midtop=(panel.centerx, panel.top + max(6, panel.height // 40))
    )
    surface.blit(title, title_rect)
    font = _ui_font(max(15, min(24, panel.height // 22)))
    text = font.render(score_line(match), True, TEXT_COLOR)
    text_rect = text.get_rect(midtop=(panel.centerx, title_rect.bottom))
    surface.blit(text, text_rect)
    gap = max(4, panel.height // 50)
    top = text_rect.bottom + gap
    bottom = min(rect.top for key, rect in rects.items() if key != "panel") - gap
    table = pygame.Rect(panel.left, top, panel.width, bottom - top)
    draw_stats_table(surface, table, match.stats.rows())
    for key, rect in rects.items():
        if key == "panel":
            continue
        _draw_button(
            surface,
            rect,
            PANEL_BUTTON_LABELS[key],
            mouse_position,
            font_size=max(16, min(24, rect.height // 2)),
        )


GOAL_BANNER_FILL = (7, 82, 43)
GOAL_BANNER_FILL_ALPHA = 225
GOAL_BANNER_EDGE = (255, 205, 63)
GOAL_BANNER_TEXT = (245, 245, 245)


def goal_banner_text(match: Match | ReplayFrame) -> tuple[str, str] | None:
    """Return the GOAL! banner's title and scorer line, or ``None`` (Q93 B).

    Args:
        match: The match, or a replay frame.

    Returns:
        tuple[str, str] | None: ``("GOAL!", "AWAY  0 - 1")`` (with "OWN
            GOAL" added for an own goal) while the banner shows, else
            ``None``.
    """
    if match.goal_banner_alpha <= 0.0 or not match.goals:
        return None
    goal = match.goals[-1]
    scorer = TEAM_NAMES[goal.team].upper()
    score = f"{match.home_score} - {match.away_score}"
    line = f"{scorer}  {score}"
    if goal.own_goal:
        line += "  (OWN GOAL)"
    return "GOAL!", line


def _banner_font(path: str, size: int) -> pygame.font.Font:
    """Return a font for the GOAL! banner.

    Not cached: a cached font dies with ``pygame.quit()`` (see
    ``test_sim_scorebug``), and the banner shows only for a few seconds.
    """
    return pygame.font.Font(path, size)


def _draw_goal_banner(
    surface: pygame.Surface, field: pygame.Rect, match: Match | ReplayFrame
) -> None:
    """Draw the GOAL! banner across the middle of the pitch (Q93 B).

    A translucent dark-green band, a quarter of the pitch tall, with yellow
    edges, a yellow "GOAL!" in Barlow Black and the scorer and score below
    in Barlow Condensed Medium. Its opacity follows
    ``match.goal_banner_alpha``.

    Args:
        surface: The surface to draw on.
        field: The playing area in pixels.
        match: The match, or a replay frame.
    """
    text = goal_banner_text(match)
    if text is None:
        return
    title, line = text
    alpha = round(255 * match.goal_banner_alpha)
    height = max(40, field.height // 4)
    band = pygame.Surface((field.width, height), pygame.SRCALPHA)
    band.fill((*GOAL_BANNER_FILL, GOAL_BANNER_FILL_ALPHA))
    edge = max(2, height // 60)
    pygame.draw.rect(band, GOAL_BANNER_EDGE, (0, 0, field.width, edge))
    pygame.draw.rect(band, GOAL_BANNER_EDGE, (0, height - edge, field.width, edge))
    title_image = _banner_font(str(TITLE_FONT_PATH), round(height * 0.55)).render(
        title, True, GOAL_BANNER_EDGE
    )
    band.blit(
        title_image,
        title_image.get_rect(center=(field.width // 2, round(height * 0.4))),
    )
    line_image = _banner_font(str(UI_FONT_PATH), max(10, round(height * 0.2))).render(
        line, True, GOAL_BANNER_TEXT
    )
    band.blit(
        line_image,
        line_image.get_rect(center=(field.width // 2, round(height * 0.8))),
    )
    if alpha < 255:
        faded = pygame.Surface(band.get_size(), pygame.SRCALPHA)
        faded.fill((255, 255, 255, alpha))
        band.blit(faded, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    surface.blit(band, (field.left, field.centery - height // 2))


def _ui_font(size: int) -> pygame.font.Font:
    """Return the Barlow Condensed Medium UI font at a size."""
    return pygame.font.Font(str(UI_FONT_PATH), size)


def _draw_button(
    surface: pygame.Surface,
    rect: pygame.Rect,
    label: str,
    mouse_position: tuple[int, int],
    *,
    selected: bool = False,
    font_size: int = 14,
    disabled: bool = False,
) -> None:
    """Draw one rounded button in the demo style.

    Args:
        surface: The surface to draw on.
        rect: The button rectangle.
        label: Its text.
        mouse_position: Cursor position, for the hover highlight.
        selected: Whether it is the chosen option (drawn in yellow).
        font_size: Label size in points.
        disabled: Whether it cannot be used now (drawn dimmed, no hover).
    """
    if disabled:
        pygame.draw.rect(surface, DISABLED_GREEN, rect, border_radius=rect.height // 2)
        text = _ui_font(font_size).render(label, True, DIM_TEXT)
        surface.blit(text, text.get_rect(center=rect.center))
        return
    if selected:
        color = SELECTED_COLOR
    elif rect.collidepoint(mouse_position):
        color = BUTTON_ACTIVE_GREEN
    else:
        color = BUTTON_GREEN
    pygame.draw.rect(surface, color, rect, border_radius=rect.height // 2)
    text = _ui_font(font_size).render(
        label, True, DARK_TEXT if selected else TEXT_COLOR
    )
    surface.blit(text, text.get_rect(center=rect.center))


def draw_setup(
    surface: pygame.Surface,
    half_minutes: int,
    mouse_position: tuple[int, int],
    formation_key: str = DEFAULT_FORMATION_KEY,
    seed_text: str = "",
    home_ratings: TeamRatings = AVERAGE_TEAM,
    away_ratings: TeamRatings = AVERAGE_TEAM,
    hidden: bool = False,
) -> dict[str, pygame.Rect]:
    """Draw the setup screen: title, formation and half-length choices, both
    teams' ratings, START, and the replay row (a seed box and REPLAY, Q79).

    Args:
        surface: The surface to draw on.
        half_minutes: The chosen half length.
        mouse_position: Cursor position, for hover highlights.
        formation_key: The chosen formation (a key of ``FORMATION_CHOICES``).
        seed_text: The digits typed into the seed box so far.
        home_ratings: The home team's ratings so far.
        away_ratings: The away team's ratings so far.
        hidden: Whether to keep both teams' ratings secret.

    Returns:
        dict[str, pygame.Rect]: The button and bar rectangles.
    """
    surface.fill(BACKGROUND)
    width, height = surface.get_size()
    rects = setup_button_rects((width, height))
    formations = [rects[f"formation-{key}"] for key, _, _ in FORMATION_CHOICES]
    halves = [rects[f"half-{minutes}"] for minutes in HALF_LENGTH_CHOICES_MINUTES]
    top = formations[0].top
    title_font = pygame.font.Font(
        str(TITLE_FONT_PATH), min(56, max(30, width // 18))
    )
    title = title_font.render("MATCH DEMO", True, TEXT_COLOR)
    surface.blit(title, title.get_rect(midbottom=(width // 2, top - 54)))
    subtitle = _ui_font(20).render(
        "5-a-side. A coin toss decides who kicks off.", True, TEXT_COLOR
    )
    surface.blit(subtitle, subtitle.get_rect(center=(width // 2, top - 43)))
    label_font = _ui_font(18)
    for text, row in (("FORMATION (BOTH TEAMS)", formations), ("HALF LENGTH", halves)):
        label = label_font.render(text, True, TEXT_COLOR)
        middle = (row[0].left + row[-1].right) // 2
        surface.blit(label, label.get_rect(center=(middle, top - 14)))
    for (key, text, _), rect in zip(FORMATION_CHOICES, formations):
        _draw_button(
            surface, rect, text, mouse_position, selected=key == formation_key, font_size=18
        )
    for minutes, rect in zip(HALF_LENGTH_CHOICES_MINUTES, halves):
        _draw_button(
            surface,
            rect,
            f"{minutes} MIN",
            mouse_position,
            selected=minutes == half_minutes,
            font_size=18,
        )
    _draw_ratings(
        surface, rects, {HOME: home_ratings, AWAY: away_ratings}, mouse_position, hidden
    )
    _draw_button(surface, rects["start"], "START", mouse_position, font_size=26)
    _draw_button(
        surface,
        rects["hide"],
        "SHOW RATINGS" if hidden else "HIDE RATINGS",
        mouse_position,
        selected=hidden,
        font_size=17,
    )
    note = _ui_font(15).render(
        f"A full match is two {round(HALF_SECONDS / 60)}-minute halves. "
        "SPACE pauses, ESC returns here.",
        True,
        TEXT_COLOR,
    )
    surface.blit(note, note.get_rect(center=(width // 2, rects["start"].bottom + 20)))
    _draw_replay_row(surface, rects, seed_text, mouse_position)
    return rects


def _draw_ratings(
    surface: pygame.Surface,
    rects: dict[str, pygame.Rect],
    ratings: dict[str, TeamRatings],
    mouse_position: tuple[int, int],
    hidden: bool,
) -> None:
    """Draw the setup screen's ratings and styles: a row of bars for each team, and a hint.

    A rating's bar fills from the left. A style's fills from the middle, where a balanced
    team is, because neither end is better.

    Args:
        surface: The surface to draw on.
        rects: The setup screen's rectangles.
        ratings: Each team's ratings.
        mouse_position: Cursor position, for the hover highlight.
        hidden: Whether to draw empty bars with a question mark instead.
    """
    heading_font, font = _ui_font(14), _ui_font(20)
    for column in BAR_COLUMNS:
        bar = rects[f"rating-{HOME}-{column}"]
        heading = heading_font.render(column.upper(), True, TEXT_COLOR)
        surface.blit(heading, heading.get_rect(center=(bar.centerx, bar.top - 12)))
    content_left = rects[f"formation-{FORMATION_CHOICES[0][0]}"].left
    for team in (HOME, AWAY):
        values = {
            OVERALL: ratings[team].overall,
            **dict(ratings[team].items()),
            **dict(ratings[team].styles()),
        }
        row = rects[f"rating-{team}-{OVERALL}"]
        center_color, border_color = TEAM_COLORS[team]
        pygame.draw.circle(surface, border_color, (content_left + 9, row.centery), 9)
        pygame.draw.circle(surface, center_color, (content_left + 9, row.centery), 7)
        name = font.render(TEAM_NAMES[team].upper(), True, TEXT_COLOR)
        surface.blit(name, name.get_rect(midleft=(content_left + 24, row.centery)))
        for column, rating in values.items():
            bar = rects[f"rating-{team}-{column}"]
            hovered = bar.collidepoint(mouse_position) and not hidden
            pygame.draw.rect(surface, DISABLED_GREEN, bar, border_radius=8)
            filled = bar.copy()
            filled.width = 0 if hidden else round(bar.width * rating / MAX_RATING)
            if column in STYLE_COLUMNS and not hidden:
                middle, edge = bar.centerx, bar.left + filled.width
                filled.left, filled.width = min(middle, edge) - 1, abs(edge - middle) + 2
            surface.set_clip(filled)
            pygame.draw.rect(
                surface, BUTTON_ACTIVE_GREEN if hovered else BUTTON_GREEN, bar, border_radius=8
            )
            surface.set_clip(None)
            if hovered:
                pygame.draw.rect(surface, SELECTED_COLOR, bar, width=2, border_radius=8)
            number = font.render("?" if hidden else f"{rating:.0f}", True, TEXT_COLOR)
            surface.blit(number, number.get_rect(center=bar.center))
        _draw_button(surface, rects[f"random-{team}"], "RANDOM", mouse_position, font_size=16)
    hint = _ui_font(15).render(
        "Both teams' ratings are secret until full time. RANDOM still changes them."
        if hidden
        else "Click, drag or turn the mouse wheel. OVERALL sets the five ratings. "
        "RISK is a style: 0 is cautious, 50 balanced, 100 bold.",
        True,
        TEXT_COLOR,
    )
    below = rects[f"rating-{AWAY}-{OVERALL}"].bottom
    surface.blit(hint, hint.get_rect(center=(surface.get_width() // 2, below + 16)))


def _draw_replay_row(
    surface: pygame.Surface,
    rects: dict[str, pygame.Rect],
    seed_text: str,
    mouse_position: tuple[int, int],
) -> None:
    """Draw the setup screen's replay row: label, seed box, REPLAY, EXACT
    and a hint.

    Args:
        surface: The surface to draw on.
        rects: The setup screen's rectangles (``"seed"``, ``"replay"`` and
            ``"exact"``).
        seed_text: The digits typed so far.
        mouse_position: Cursor position, for the hover highlight.
    """
    box = rects["seed"]
    label = _ui_font(20).render("REPLAY SEED", True, TEXT_COLOR)
    surface.blit(label, label.get_rect(midright=(box.left - 14, box.centery)))
    pygame.draw.rect(surface, TEXT_COLOR, box, border_radius=8)
    font = _ui_font(22)
    if seed_text:
        caret = "|" if (pygame.time.get_ticks() // 500) % 2 == 0 else " "
        text = font.render(seed_text + caret, True, DARK_TEXT)
    else:
        text = _ui_font(17).render("type a number", True, (120, 130, 124))
    surface.blit(text, text.get_rect(midleft=(box.left + 14, box.centery)))
    _draw_button(
        surface,
        rects["replay"],
        "REPLAY",
        mouse_position,
        font_size=20,
        disabled=not seed_text,
    )
    _draw_button(surface, rects["exact"], "UNSEEDED", mouse_position, font_size=20)
    hint = _ui_font(15).render(
        "REPLAY: a seed's harness match. UNSEEDED: no randomness. "
        "Both use the choices above.",
        True,
        TEXT_COLOR,
    )
    surface.blit(hint, hint.get_rect(center=(surface.get_width() // 2, box.bottom + 18)))


def seed_text_after_key(seed_text: str, key: int, unicode: str) -> str:
    """Return the seed box's text after a key press on the setup screen.

    Digits are added (up to ``MAX_SEED_DIGITS``; a leading zero is dropped
    once another digit follows), BACKSPACE removes the last one and DELETE
    clears the box. Other keys leave it unchanged.

    Args:
        seed_text: The digits typed so far.
        key: The Pygame key code.
        unicode: The character the key typed, if any.

    Returns:
        str: The new text.
    """
    if key == pygame.K_BACKSPACE:
        return seed_text[:-1]
    if key == pygame.K_DELETE:
        return ""
    if len(unicode) == 1 and unicode.isdigit() and len(seed_text) < MAX_SEED_DIGITS:
        return str(int(seed_text + unicode))
    return seed_text


def formation_for(key: str) -> Formation:
    """Return the formation for a setup choice.

    Args:
        key: A key of ``FORMATION_CHOICES``.

    Returns:
        Formation: The formation template.

    Raises:
        KeyError: If the key is not a choice.
    """
    for choice_key, _, formation in FORMATION_CHOICES:
        if choice_key == key:
            return formation
    raise KeyError(key)


def _screen_point(
    field: pygame.Rect,
    position: Vector2,
    home_attacks_right: bool,
) -> tuple[int, int]:
    """Convert an engine position to a pixel position for the current ends."""
    shown = view_position(position, home_attacks_right)
    return (
        field.left + round(shown.x * field.width),
        field.top + round(shown.y * field.height),
    )


def _draw_piece(
    surface: pygame.Surface,
    field: pygame.Rect,
    piece: Body,
    home_attacks_right: bool,
    active: bool,
) -> None:
    """Draw one field piece as a two-colour disc (rendering standard).

    Args:
        surface: The surface to draw on.
        field: Screen rectangle of the playing area.
        piece: The piece.
        home_attacks_right: Whether home attacks the right-hand goal now.
        active: Whether it is the attacking team's piece to play, which gets
            a thin yellow ring.
    """
    scale = field.width / PITCH_LENGTH_MM
    center = _screen_point(field, piece.position, home_attacks_right)
    fill, border = TEAM_COLORS.get(piece.team or "", TEAM_COLORS[HOME])
    if piece.is_rectangle:
        _draw_goalkeeper(surface, piece, center, scale, fill, border)
        return
    outer = max(2, round(PIECE_DIAMETER_MM * scale / 2))
    inner = max(1, round(PIECE_INNER_DIAMETER_MM * scale / 2))
    if active:
        pygame.draw.circle(
            surface, ACTIVE_RING_COLOR, center, outer + max(2, round(3 * scale)),
            max(1, round(1.5 * scale)),
        )
    if piece.kind == DUMMY_GOALKEEPER_KIND:
        _draw_dummy_ring(surface, center, outer, scale)
    pygame.draw.circle(surface, border, center, outer)
    pygame.draw.circle(surface, fill, center, inner)


def _draw_dummy_ring(
    surface: pygame.Surface,
    center: tuple[int, int],
    outer: int,
    scale: float,
) -> None:
    """Draw the thin ring that marks a dummy goalkeeper.

    Args:
        surface: The surface to draw on.
        center: The dummy's screen position.
        outer: Its disc radius in pixels.
        scale: Pixels per millimetre.
    """
    pygame.draw.circle(
        surface, DUMMY_RING_COLOR, center, outer + max(2, round(2 * scale)),
        max(1, round(scale)),
    )


def _draw_resting_dummy(
    surface: pygame.Surface,
    field: pygame.Rect,
    team: str,
    position: Vector2,
    home_attacks_right: bool,
) -> None:
    """Draw a dummy goalkeeper off the board: resting or sliding (Q75).

    Args:
        surface: The surface to draw on.
        field: Screen rectangle of the playing area.
        team: The dummy's team.
        position: Its engine position.
        home_attacks_right: Whether home attacks the right-hand goal now.
    """
    dummy = Body(
        f"{team}-dummy-view", position, PIECE_DIAMETER_MM / 2.0, 1.0,
        team=team, kind=DUMMY_GOALKEEPER_KIND,
    )
    _draw_piece(surface, field, dummy, home_attacks_right, False)


def _draw_goalkeeper(
    surface: pygame.Surface,
    piece: Body,
    center: tuple[int, int],
    scale: float,
    fill: tuple[int, int, int],
    border: tuple[int, int, int],
) -> None:
    """Draw a goalkeeper as a two-colour rectangle (rendering standard).

    It is ``2 * half_length_mm`` (8 mm) along the pitch and
    ``2 * half_width_mm`` (21 mm) across it, the same as its collision
    footprint, with the centre colour inset by 2.5 mm where space permits.
    Turning the picture half a turn leaves a centred rectangle unchanged.

    Args:
        surface: The surface to draw on.
        piece: The goalkeeper.
        center: Its screen position.
        scale: Pixels per millimetre.
        fill: Team centre colour.
        border: Team border colour.
    """
    depth = max(3, round(2.0 * (piece.half_length_mm or 0.0) * scale))
    width = max(3, round(2.0 * (piece.half_width_mm or 0.0) * scale))
    rect = pygame.Rect(0, 0, depth, width)
    rect.center = center
    pygame.draw.rect(surface, border, rect)
    inset = max(1, round(PIECE_BORDER_MM * scale))
    inner = rect.inflate(-2 * inset, -2 * inset)
    if inner.width > 0 and inner.height > 0:
        pygame.draw.rect(surface, fill, inner)


def goalpost_circles(field: pygame.Rect) -> tuple[list[tuple[int, int]], int]:
    """Return where the four round goalposts are drawn, and how big.

    Each post stands just behind its goal line, its front level with the line
    and its inner side level with the opening, as in the physics. On a small
    window it is drawn at least 2 pixels in radius, growing away from the pitch
    and the opening, so the opening is always shown at its true width.

    Args:
        field: The playing area on screen.

    Returns:
        tuple[list[tuple[int, int]], int]: The four centres (pixels) and the
        radius (pixels).
    """
    scale = field.width / PITCH_LENGTH_MM
    radius = max(2, round(GOALPOST_RADIUS_MM * scale))
    across = round(GOAL_WIDTH_MM / 2.0 * scale) + radius
    centres = [
        (x, field.centery + side * across)
        for x in (field.left - radius, field.right + radius)
        for side in (-1, 1)
    ]
    return centres, radius


def _draw_goalposts(surface: pygame.Surface, field: pygame.Rect) -> None:
    """Draw the round goalposts the ball can rebound off (Q120).

    Side effects:
        Draws nothing if ``sim_physics.ROUND_GOALPOSTS`` is off.
    """
    if not sim_physics.ROUND_GOALPOSTS:
        return
    centres, radius = goalpost_circles(field)
    for centre in centres:
        pygame.draw.circle(surface, PIECE_OUTLINE, centre, radius + 1)
        pygame.draw.circle(surface, GOALPOST_COLOR, centre, radius)


def _draw_ball(
    surface: pygame.Surface,
    field: pygame.Rect,
    position: Vector2,
    home_attacks_right: bool,
) -> None:
    """Draw the ball with a thin dark outline."""
    scale = field.width / PITCH_LENGTH_MM
    center = _screen_point(field, position, home_attacks_right)
    radius = max(3, round(BALL_RADIUS_MM * scale))
    pygame.draw.circle(surface, PIECE_OUTLINE, center, radius + max(1, round(scale)))
    pygame.draw.circle(surface, BALL_COLOR, center, radius)


def touch_indicator(match: Match) -> tuple[str, int] | None:
    """Return the score bug's touch indicator for a match or replay frame (Q89).

    The team in possession and the touches its piece in play (the ringed
    piece, ``active_piece_id``) has left: 3 before its first touch, 0 after
    its third. ``None`` (no indicator) at half time, at full time and when
    there is no team in possession.

    Args:
        match: A match, or a replay frame shaped like one.

    Returns:
        tuple[str, int] | None: ``(team, touches_left)`` or ``None``.
    """
    if match.finished or match.at_half_time:
        return None
    controller = match.controller
    team = getattr(controller, "attacking_team", None)
    if team is None:
        return None
    active = controller.active_piece_id
    used = controller.touch_counts.get(active, 0) if active is not None else 0
    return team, max(0, MAX_TOUCHES - used)


def draw_match(
    surface: pygame.Surface,
    match: Match,
    message: str,
    paused: bool,
    mouse_position: tuple[int, int],
    buttons: dict[str, str] | None = None,
    side_text: str | None = None,
    hide_ratings: bool = False,
) -> dict[str, pygame.Rect]:
    """Draw the match screen.

    Order: pitch, goalposts, pieces, ball, the GOAL! banner after a goal (Q93 B), then
    the upper frame (timer, score bug with its touch indicator, half),
    the lower frame (buttons, message) and, if the window is wide enough, each
    team's statistics beside the board (Q140).

    Args:
        surface: The surface to draw on.
        match: The match to show.
        message: The message line.
        paused: Whether the match is paused (the PAUSE button then reads
            RESUME and the message says so).
        mouse_position: Cursor position, for hover highlights.
        buttons: Button keys and labels, left to right; ``None`` gives
            MENU, PAUSE (or RESUME) and RESTART. A ``"pause"`` key is
            labelled RESUME while paused whatever its label.
        side_text: Text at the right of the lower frame; ``None`` gives
            the seed label.
        hide_ratings: Whether to keep the ratings secret until full time.

    Returns:
        dict[str, pygame.Rect]: The button rectangles, with ``"continue"``
            during the half-time break and ``"rematch"`` and
            ``"full_time_menu"`` at full time.
    """
    field = draw_pitch(surface)
    _draw_goalposts(surface, field)
    right = match.home_attacks_right
    active_id = None if match.finished else match.controller.active_piece_id
    for team, position in dummy_view_positions(match).items():
        _draw_resting_dummy(surface, field, team, position, right)
    for piece in match.world.pieces:
        _draw_piece(surface, field, piece, right, piece.body_id == active_id)
    _draw_ball(surface, field, match.world.ball.position, right)
    _draw_goal_banner(surface, field, match)

    scale = field.width / PITCH_LENGTH_MM
    frame_height = round(FRAME_BORDER_MM * scale)
    row_height = min(38, max(16, frame_height - 6))
    row_top = field.top - frame_height + (frame_height - row_height) // 2
    draw_match_timer(
        surface,
        seconds_remaining=int(match.match_clock_seconds),
        left=field.left,
        top=row_top,
        height=row_height,
    )
    indicator = touch_indicator(match)
    score_bug = draw_scorebug(
        surface,
        home_name=TEAM_NAMES[HOME],
        home_score=match.home_score,
        home_piece_color=TEAM_COLORS[HOME][0],
        away_score=match.away_score,
        away_piece_color=TEAM_COLORS[AWAY][0],
        away_name=TEAM_NAMES[AWAY],
        center_x=field.centerx,
        top=row_top,
        height=row_height,
        possession=None if indicator is None else indicator[0],
        touches_left=MAX_TOUCHES if indicator is None else indicator[1],
    )
    period = _ui_font(max(12, min(18, row_height // 2))).render(
        half_label(match), True, TEXT_COLOR
    )
    period_rect = period.get_rect(midright=(field.right, row_top + row_height // 2))
    surface.blit(period, period_rect)
    rated_font = _ui_font(max(11, min(15, row_height // 2 - 2)))
    secret = hide_ratings and not match.finished
    for styles in (True, False):
        # In a small window there is no room for the styles beside the score bug.
        pairing = ratings_label(match.ratings[HOME], match.ratings[AWAY], secret, styles)
        rated = rated_font.render(pairing, True, TEXT_COLOR)
        rated_rect = rated.get_rect(midright=(period_rect.left - 14, period_rect.centery))
        if rated_rect.left >= score_bug.right + 8:
            break
    if pairing:
        surface.blit(rated, rated_rect)

    labels = dict(
        buttons
        if buttons is not None
        else {"menu": "MENU", "pause": "PAUSE", "restart": "RESTART"}
    )
    if "pause" in labels and paused:
        labels["pause"] = "RESUME"
    rects = match_button_rects(field, tuple(labels))
    for key, rect in rects.items():
        _draw_button(surface, rect, labels[key], mouse_position, font_size=13)
    paused = paused and not match.finished and not match.at_half_time
    shown = f"Paused - {message}" if paused and message else ("Paused" if paused else message)
    message_left = max(rect.right for rect in rects.values()) + 10
    message_right = field.right - 8
    seed_text = _ui_font(13).render(
        seed_label(match) if side_text is None else side_text, True, TEXT_COLOR
    )
    seed_rect = seed_text.get_rect(
        midright=(field.right - 8, rects["menu"].centery)
    )
    surface.blit(seed_text, seed_rect)
    message_right = seed_rect.left - 12
    size = 16
    font = _ui_font(size)
    while font.size(shown)[0] > message_right - message_left and size > 10:
        size -= 1
        font = _ui_font(size)
    text = font.render(shown, True, TEXT_COLOR)
    surface.blit(
        text,
        text.get_rect(
            center=((message_left + message_right) // 2, rects["menu"].centery)
        ),
    )
    stat_rows = match.stats.rows()
    side_rects = side_panel_rects(surface.get_size(), field, len(stat_rows))
    if side_rects is not None:
        draw_side_panels(
            surface, side_rects, stat_rows, TEAM_NAMES, PLAYER_NAMES, TEAM_COLORS
        )
    panel_rects = None
    if match.at_half_time:
        panel_rects, title_text = half_time_rects(field), "HALF TIME"
    elif match.finished:
        panel_rects, title_text = full_time_rects(field), "FULL TIME"
    if panel_rects is not None:
        _draw_break_panel(surface, match, panel_rects, title_text, mouse_position)
        rects.update(
            {key: rect for key, rect in panel_rects.items() if key != "panel"}
        )
    return rects


def seed_label(match: Match) -> str:
    """Return the lower frame's seed label for a match (Q63).

    Args:
        match: The match shown.

    Returns:
        str: For example ``"Seed 48213"``.
    """
    return f"Seed {match.seed}"


def ratings_label(
    home: TeamRatings, away: TeamRatings, hidden: bool = False, styles: bool = True
) -> str:
    """Return both teams' overall ratings and styles for the upper frame, home first.

    Args:
        home: The home team's ratings.
        away: The away team's ratings.
        hidden: Whether to keep them secret.
        styles: Whether to name a style that is not balanced.

    Returns:
        str: For example ``"RATED 80 v 40"``, or ``"RATED 50 BOLD v 50"``; empty if
            both teams are average and balanced; ``HIDDEN_RATINGS_LABEL`` if they are
            secret, average or not.
    """
    if hidden:
        return HIDDEN_RATINGS_LABEL
    if home == away == AVERAGE_TEAM:
        return ""
    if not styles:
        return f"RATED {home.overall:.0f} v {away.overall:.0f}"
    return f"RATED {_rated(home)} v {_rated(away)}"


def _rated(team: TeamRatings) -> str:
    """Return a team's overall rating, and its Risk style unless it is balanced."""
    if team.risk == AVERAGE_TEAM.risk:
        return f"{team.overall:.0f}"
    word = "BOLD" if team.risk > AVERAGE_TEAM.risk else "CAUTIOUS"
    return f"{team.overall:.0f} {word}"


def new_match_seed() -> int:
    """Pick a fresh seed for a match in the view (Q63).

    Returns:
        int: A seed from 1 to ``MAX_MATCH_SEED``, drawn from the operating
        system's random source, so each match plays differently.
    """
    return SystemRandom().randint(1, MAX_MATCH_SEED)


def _new_match(
    half_minutes: int,
    formation_key: str,
    seed: int | None = None,
    home_ratings: TeamRatings = AVERAGE_TEAM,
    away_ratings: TeamRatings = AVERAGE_TEAM,
) -> Match:
    """Create a match to watch live: the chosen formation, halves and ratings.

    The match holds at half time for the break, and the AI plans in a
    background thread (step 5.4); close it with ``Match.close`` when done.
    Flick variation is on (the match default, Q63), and the seed's coin toss
    decides the kick-off and the ends, as in the harness (Q146).

    Args:
        half_minutes: Length of each half in minutes.
        formation_key: The formation both teams use.
        seed: The match seed; ``None`` picks a new one.
        home_ratings: The home team's ratings.
        away_ratings: The away team's ratings.

    Returns:
        Match: A match ready to kick off.
    """
    formation = formation_for(formation_key)
    return Match(
        seed=new_match_seed() if seed is None else seed,
        half_seconds=half_minutes * 60.0,
        home_formation=formation,
        away_formation=formation,
        half_time_break=True,
        background_planning=True,
        home_ratings=home_ratings,
        away_ratings=away_ratings,
    )


def _continue_after_break(match: Match) -> str | None:
    """Start the second half after the half-time break.

    Args:
        match: A match at half time.

    Returns:
        str | None: The message for the second-half kick-off.
    """
    message = None
    for match_event in match.start_second_half():
        text = event_message(match_event, match)
        if text is not None:
            message = text
    return message


REPLAY_SPEEDS = (0.5, 1.0, 2.0, 4.0)
REPLAY_BUTTONS = ("menu", "pause", "back", "event", "speed", "restart")
REPLAY_BACK_SECONDS = 10.0


class ReplayPlayer:
    """Play back a recorded harness match (Q79): the replay viewer's state.

    It holds the playhead (a frame of the recording and its playback time),
    pause, speed, and the jumps. It draws nothing and never runs the
    match: the frames come from ``sim_replay.MatchRecording``, which may
    still be recording on its own thread.

    - **Back:** jump ``REPLAY_BACK_SECONDS`` back, and stay paused if it was.
    - **Next flick** (a key only, with no button): play on (at the chosen speed) and pause just before
      the next attacking flick starts.
    - **Next event:** jump to just before the flick that leads to the next
      key event (a goal, save, foul, stuck attack, change of possession,
      play-out, kick-off, time up), and play from there. If that event is
      not recorded yet, play on until it is.

    Attributes:
        recording: The recording.
        frame: The frame shown.
        paused: Whether playback is paused.
        speed_index: Index into ``REPLAY_SPEEDS``.
    """

    def __init__(self, recording: MatchRecording) -> None:
        """Start at the first frame, playing at normal speed.

        Args:
            recording: The recording to play (started or not).
        """
        self.recording = recording
        self.frame = 0
        self.paused = False
        self.speed_index = REPLAY_SPEEDS.index(1.0)
        self._time = 0.0
        self._pause_at: int | None = None
        self._want_flick_stop = False
        self._want_event = False
        self._last_event_frame = -1
        self._messages: list[tuple[int, str]] = []
        self._events_read = 0

    @property
    def speed(self) -> float:
        """Return the playback speed (1.0 is real match time)."""
        return REPLAY_SPEEDS[self.speed_index]

    @property
    def waiting(self) -> bool:
        """Return whether playback has caught up with the recording."""
        return (
            not self.paused
            and not self.recording.done
            and self.frame >= self.recording.frame_count - 1
        )

    def view(self) -> ReplayFrame:
        """Return the frame shown, for drawing."""
        return self.recording.frame(self.frame)

    def toggle_pause(self) -> None:
        """Pause or resume playback."""
        self.paused = not self.paused
        self._pause_at = None
        self._want_flick_stop = False

    def change_speed(self, step: int = 1) -> None:
        """Move to the next (or previous) speed, wrapping round.

        Args:
            step: +1 for faster, -1 for slower.
        """
        self.speed_index = (self.speed_index + step) % len(REPLAY_SPEEDS)

    def restart(self) -> None:
        """Go back to the first frame and play."""
        self._go_to(0)
        self.paused = False
        self._pause_at = None
        self._want_flick_stop = self._want_event = False
        self._last_event_frame = -1

    def back(self, seconds: float = REPLAY_BACK_SECONDS) -> None:
        """Go back by some match time, or to the first frame if that is nearer.

        It stays paused if it was, so a moment can be looked at again. Any jump
        still waiting is dropped, and NEXT EVENT then finds the events gone back over.

        Args:
            seconds: How far, in playback time.
        """
        time = max(0.0, self.recording.replay_seconds(self.frame) - seconds)
        self._go_to(self.recording.frame_at_time(time))
        self._pause_at = None
        self._want_flick_stop = self._want_event = False
        self._last_event_frame = -1

    def next_flick(self) -> None:
        """Play on and pause just before the next attacking flick."""
        self._want_event = False
        self._want_flick_stop = True
        self.paused = False
        self._update_flick_stop()

    def next_event(self) -> None:
        """Jump to the play leading to the next key event, and play it."""
        self._want_flick_stop = False
        self._pause_at = None
        self._want_event = True
        self.paused = False
        self._update_event_jump()

    def tick(self, real_seconds: float) -> None:
        """Advance playback by some real time.

        Args:
            real_seconds: Real time since the last tick.
        """
        self._read_messages()
        if self._want_event:
            self._update_event_jump()
        if self._want_flick_stop:
            self._update_flick_stop()
        if self.paused:
            return
        count = self.recording.frame_count
        self._time += real_seconds * self.speed
        frame = self.recording.frame_at_time(self._time)
        if self._pause_at is not None and frame >= self._pause_at:
            frame = self._pause_at
            self._pause_at = None
            self.paused = True
            self._time = self.recording.replay_seconds(frame)
        self.frame = frame
        if frame >= count - 1:
            # Caught up with the recording (or at full time): hold here so
            # play resumes smoothly when more frames arrive.
            self._time = min(self._time, self.recording.replay_seconds(frame))

    def message(self) -> str:
        """Return the message line for the frame shown."""
        self._read_messages()
        text = ""
        for frame, message in self._messages:
            if frame > self.frame:
                break
            text = message
        return text

    def _go_to(self, frame: int) -> None:
        """Move the playhead to a frame."""
        self.frame = max(0, min(frame, self.recording.frame_count - 1))
        self._time = self.recording.replay_seconds(self.frame)

    def _update_flick_stop(self) -> None:
        """Set the pause point before the next flick, once it is recorded."""
        target = self.recording.next_flick_frame(self.frame + 1)
        if target is not None:
            self._pause_at = target - 1
            self._want_flick_stop = False
        elif self.recording.done:
            self._want_flick_stop = False

    def _update_event_jump(self) -> None:
        """Make the event jump, once the next key event is recorded."""
        after = max(self.frame, self._last_event_frame)
        event_frame = self.recording.next_key_frame(after)
        if event_frame is None:
            if self.recording.done:
                self._want_event = False
            return
        self._want_event = False
        self._last_event_frame = event_frame
        # Only a flick after the previous event leads to this one; if the
        # same flick led to both (time up, then half time), go to the event.
        start = self.recording.last_flick_frame_before(event_frame, after)
        target = event_frame if start is None else start - 1
        if target > self.frame:
            self._go_to(target)

    def _read_messages(self) -> None:
        """Turn newly recorded events into message-line texts."""
        events = self.recording.events
        while self._events_read < len(events):
            frame, event = events[self._events_read]
            self._events_read += 1
            text = event_message(event, self.recording.frame(frame))
            if text is not None:
                self._messages.append((frame, text))


def replay_button_labels(player: ReplayPlayer) -> dict[str, str]:
    """Return the replay viewer's buttons, left to right, with their labels.

    Args:
        player: The replay player.

    Returns:
        dict[str, str]: MENU, PAUSE, BACK 10S, NEXT EVENT, the speed (for
            example SPEED 2X) and FROM START.
    """
    speed = player.speed
    shown = f"{speed:g}X" if speed >= 1.0 else "0.5X"
    return {
        "menu": "MENU",
        "pause": "PAUSE",
        "back": f"BACK {REPLAY_BACK_SECONDS:.0f}S",
        "event": "NEXT EVENT",
        "speed": f"SPEED {shown}",
        "restart": "FROM START",
    }


def replay_side_text(player: ReplayPlayer) -> str:
    """Return the replay viewer's label at the right of the lower frame.

    Args:
        player: The replay player.

    Returns:
        str: For example ``"Replay seed 4"``, with ``" (recording)"`` while
            the recording has not reached full time.
    """
    suffix = "" if player.recording.done else " (recording)"
    if is_exact(player.recording.settings):
        return f"Unseeded match, no randomness{suffix}"
    return f"Replay seed {player.recording.seed}{suffix}"


def exact_settings(half_minutes: float, formation_key: str) -> MatchSettings:
    """Return the harness settings for the exact match (no randomness).

    No flick error and no coin toss: home kicks off attacking left to
    right, as in the demo match. With nothing random left, every seed
    plays the same match, so there is one exact match for each formation
    and half length.

    Args:
        half_minutes: Length of each half in minutes.
        formation_key: ``"line"`` or ``"2-2"``.

    Returns:
        MatchSettings: The settings, with variation and coin toss off.
    """
    return MatchSettings(
        half_seconds=half_minutes * 60.0,
        formation=formation_key,
        variation=False,
        use_coin_toss=False,
    )


def is_exact(settings: MatchSettings) -> bool:
    """Return whether harness settings give the exact match (no randomness).

    Args:
        settings: The match settings.

    Returns:
        bool: True when both the flick error and the coin toss are off.
    """
    return not settings.variation and not settings.use_coin_toss


REPLAY_KEYS = {
    "pause": (pygame.K_SPACE,),
    "back": (pygame.K_LEFT,),
    "flick": (pygame.K_RIGHT,),
    "event": (pygame.K_n,),
    "faster": (pygame.K_UP, pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS),
    "slower": (pygame.K_DOWN, pygame.K_MINUS, pygame.K_KP_MINUS),
    "restart": (pygame.K_r, pygame.K_HOME),
}


def replay_key(player: ReplayPlayer, key: int) -> bool:
    """Apply a replay viewer key press.

    SPACE pauses or resumes, LEFT goes ten seconds back, RIGHT plays to the
    next flick, N jumps to the next event, UP or + is faster, DOWN or - slower, R or HOME starts again.

    Args:
        player: The replay player.
        key: A Pygame key code.

    Returns:
        bool: Whether the key was a replay key.
    """
    actions = {
        "pause": player.toggle_pause,
        "back": player.back,
        "flick": player.next_flick,
        "event": player.next_event,
        "faster": lambda: player.change_speed(1),
        "slower": lambda: player.change_speed(-1),
        "restart": player.restart,
    }
    for name, keys in REPLAY_KEYS.items():
        if key in keys:
            actions[name]()
            return True
    return False


def replay_click(
    player: ReplayPlayer, field: pygame.Rect, position: tuple[int, int]
) -> str | None:
    """Apply a click on the replay screen.

    Args:
        player: The replay player.
        field: Screen rectangle of the playing area.
        position: The click position.

    Returns:
        str | None: ``"menu"`` if MENU (or the full-time panel's MENU) was
            clicked, so the caller returns to setup; otherwise ``None``.
    """
    rects = match_button_rects(field, REPLAY_BUTTONS)
    if player.view().finished:
        panel = full_time_rects(field)
        if panel["full_time_menu"].collidepoint(position):
            return "menu"
        if panel["rematch"].collidepoint(position):
            player.restart()
            return None
    if rects["menu"].collidepoint(position):
        return "menu"
    actions = {
        "pause": player.toggle_pause,
        "back": player.back,
        "event": player.next_event,
        "speed": player.change_speed,
        "restart": player.restart,
    }
    for key, action in actions.items():
        if rects[key].collidepoint(position):
            action()
            break
    return None


def replay_message(player: ReplayPlayer) -> str:
    """Return the replay screen's message line.

    Args:
        player: The replay player.

    Returns:
        str: The latest event message, noting when playback has caught up
            with the recording.
    """
    text = player.message()
    if player.waiting:
        return f"{text} (recording...)" if text else "Recording..."
    return text


EXACT_SEED = 0


def new_replay(
    seed: int,
    half_minutes: float,
    formation_key: str,
    exact: bool = False,
    home_ratings: TeamRatings = AVERAGE_TEAM,
    away_ratings: TeamRatings = AVERAGE_TEAM,
) -> ReplayPlayer:
    """Start recording a harness match and return a player for it (Q79).

    The match is the one ``sim_match_harness`` plays for the seed with
    these settings (coin toss, goalkeepers, flick variation, the fixed
    decision allowance), recorded on a background thread. With ``exact``
    it is the exact match instead: no flick error and no coin toss (see
    ``exact_settings``); the seed then changes nothing, and
    ``EXACT_SEED`` is used.

    Args:
        seed: The match seed (ignored when ``exact``).
        half_minutes: Length of each half in minutes.
        formation_key: ``"line"`` or ``"2-2"``.
        exact: Whether to play the exact match, with no randomness.
        home_ratings: The home team's ratings.
        away_ratings: The away team's ratings.

    Returns:
        ReplayPlayer: A player at the first frame.
    """
    if exact:
        seed = EXACT_SEED
        settings = exact_settings(half_minutes, formation_key)
    else:
        settings = MatchSettings(
            half_seconds=half_minutes * 60.0, formation=formation_key
        )
    settings = replace(settings, home_ratings=home_ratings, away_ratings=away_ratings)
    recording = MatchRecording(seed, settings)
    recording.start()
    return ReplayPlayer(recording)


def _stop_replay(player: ReplayPlayer | None) -> None:
    """Stop a replay's recording thread, if there is one."""
    if player is not None:
        player.recording.stop()


def parse_arguments(argv: list[str] | None = None) -> argparse.Namespace:
    """Read the command line.

    Args:
        argv: Arguments (default: ``sys.argv[1:]``).

    Returns:
        argparse.Namespace: ``replay`` (a seed or ``None``),
            ``half_minutes``, ``formation``, ``exact``, ``ball`` (a trial
            ball friction in mm/s², or ``None``), ``skill`` (a trial
            skill level for both teams, or ``None``), and ``home`` and
            ``away`` (each team's ``TeamRatings``, from ``skill`` if given).
    """
    parser = argparse.ArgumentParser(description="Subbuteo match view.")
    parser.add_argument(
        "--replay",
        type=int,
        metavar="SEED",
        help="watch the match the match harness plays for this seed",
    )
    parser.add_argument(
        "--half-minutes",
        type=float,
        default=2.0,
        help="half length for --replay, in minutes (default 2, as the harness)",
    )
    parser.add_argument(
        "--formation",
        choices=sorted(FORMATIONS),
        default="line",
        help="formation for --replay or --unseeded (default line)",
    )
    parser.add_argument(
        "--unseeded",
        "--exact",
        dest="exact",
        action="store_true",
        help=(
            "watch the unseeded (exact) match: no flick error and no coin toss, so the "
            "AI and physics with no randomness (any --replay seed is ignored)"
        ),
    )
    parser.add_argument(
        "--ball",
        type=float,
        metavar="MM_S2",
        help=(
            "trial: how quickly the ball slows, in mm/s2 "
            f"(default {sim_physics.BALL_FRICTION_MM_S2:.0f}; lower rolls further)"
        ),
    )
    parser.add_argument(
        "--skill",
        choices=tuple(SKILL_LEVELS),
        help="trial: how sharp both teams are (default average, as in a normal match)",
    )
    for team in ("home", "away"):
        parser.add_argument(
            f"--{team}",
            type=parse_ratings,
            metavar="RATINGS",
            help=(
                f"the {team} team's ratings, 0 to 100 (default 50, average): one number "
                "for every rating, such as 80, or named, such as attack=80,defence=30 "
                "(accuracy, attack, judgement, defence, goalkeeping); and its style, "
                "risk=0 (cautious) to risk=100 (bold)"
            ),
        )
    arguments = parser.parse_args(argv)
    if arguments.ball is not None and arguments.ball <= 0.0:
        parser.error("--ball must be greater than zero")
    if arguments.skill is not None and (arguments.home or arguments.away):
        parser.error("use --skill for both teams, or --home and --away, not both")
    both = skill_ratings(arguments.skill or "average")
    arguments.home = arguments.home or both
    arguments.away = arguments.away or both
    return arguments


def skill_ratings(level: str) -> TeamRatings:
    """Return the ratings of a team at a trial skill level (Q129 to Q131).

    Args:
        level: A key of ``SKILL_LEVELS``.

    Returns:
        TeamRatings: The level as attack, judgement and defence; the rest average.
    """
    rating = SKILL_LEVELS[level]
    return TeamRatings(attack=rating, judgement=rating, defence=rating)


def use_ball_friction(mm_s2: float) -> None:
    """Play every match in this window with a trial ball friction (Q118).

    Args:
        mm_s2: How quickly the ball slows, in millimeters per second squared.

    Side effects:
        Replaces ``BALL_FRICTION_MM_S2`` in each module that reads it: the
        physics, the planner and the match set-up.
    """
    for module in (sim_physics, sim_ai_brain, sim_match):
        module.BALL_FRICTION_MM_S2 = mm_s2


def window_title(
    ball: float | None,
    home_ratings: TeamRatings,
    away_ratings: TeamRatings,
    hidden: bool = False,
) -> str:
    """Return the window's title, naming any setting that is not the usual one.

    Args:
        ball: The trial ball friction in mm/s², or ``None``.
        home_ratings: The home team's ratings.
        away_ratings: The away team's ratings.
        hidden: Whether to keep the ratings secret.

    Returns:
        str: The title.
    """
    title = "Subbuteo Simulator - Match Demo"
    if ball is not None:
        title += f", ball slows at {ball:g} mm/s²"
    if hidden:
        title += ", ratings hidden"
    elif ratings_label(home_ratings, away_ratings):
        title += f", Home {home_ratings.describe()} v Away {away_ratings.describe()}"
    return title


def _close(match: Match | None) -> None:
    """Close a match that is being left, if there is one."""
    if match is not None:
        match.close()


def _rating_change(
    event: pygame.event.Event,
    rects: dict[str, pygame.Rect],
    dragged: tuple[str, str] | None,
    mouse_position: tuple[int, int],
    ratings: dict[str, TeamRatings],
) -> dict[str, TeamRatings] | None:
    """Return what a mouse event does to the ratings on the setup screen.

    Args:
        event: A press, a movement or a turn of the wheel.
        rects: The setup screen's rectangles.
        dragged: The bar being dragged (see ``rating_bar_at``), or ``None``.
        mouse_position: Where the cursor is; the wheel turns the bar there.
        ratings: ``"home_ratings"`` and ``"away_ratings"``.

    Returns:
        dict[str, TeamRatings] | None: The changed team's entry of ``ratings``,
            or ``None`` if the event changes nothing.
    """
    wheel = event.type == pygame.MOUSEWHEEL
    bar = rating_bar_at(rects, mouse_position) if wheel else dragged
    if bar is None:
        return None
    team, column = bar
    before = ratings[f"{team}_ratings"]
    if wheel:
        now = before.overall if column == OVERALL else getattr(before, column)
        rating = round(now) + event.y
    else:
        rating = rating_from_bar(rects[f"rating-{team}-{column}"], event.pos[0])
    return {f"{team}_ratings": with_rating(before, column, float(rating))}


def main(argv: list[str] | None = None) -> None:
    """Run the match view until the window is closed.

    With ``--replay SEED`` it opens on the replay screen for that seed
    (see ``parse_arguments``); MENU then leads to the usual setup screen.
    ``--skill``, ``--home`` and ``--away`` set the ratings the setup screen
    opens with; with ``--ball`` every match uses that setting. The window title
    names both.

    Args:
        argv: Command-line arguments (default: ``sys.argv[1:]``).

    Side effects:
        Opens a Pygame window and runs its event loop. Shortens Python's
        thread switch interval while it runs (restored on exit).
    """
    arguments = parse_arguments(argv)
    previous_switch_interval = sys.getswitchinterval()
    sys.setswitchinterval(THREAD_SWITCH_INTERVAL_SECONDS)
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE, pygame.RESIZABLE)
    if arguments.ball is not None:
        use_ball_friction(arguments.ball)
    ratings = {"home_ratings": arguments.home, "away_ratings": arguments.away}
    hidden = False
    dragged: tuple[str, str] | None = None
    title = window_title(arguments.ball, **ratings)
    pygame.display.set_caption(title)
    clock = pygame.time.Clock()
    screen_mode = SETUP_SCREEN
    half_minutes = DEFAULT_HALF_LENGTH_MINUTES
    formation_key = DEFAULT_FORMATION_KEY
    match: Match | None = None
    message = ""
    paused = False
    running = True
    replay: ReplayPlayer | None = None
    seed_text = "" if arguments.replay is None else str(arguments.replay)
    if arguments.replay is not None or arguments.exact:
        replay = new_replay(
            arguments.replay or EXACT_SEED,
            arguments.half_minutes,
            arguments.formation,
            exact=arguments.exact,
            **ratings,
        )
        screen_mode = REPLAY_SCREEN

    while running:
        real_seconds = clock.tick(60) / 1000.0
        mouse_position = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.VIDEORESIZE:
                screen = pygame.display.set_mode(
                    (
                        max(event.w, MIN_WINDOW_SIZE[0]),
                        max(event.h, MIN_WINDOW_SIZE[1]),
                    ),
                    pygame.RESIZABLE,
                )
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if screen_mode == SETUP_SCREEN:
                    running = False
                else:
                    screen_mode = SETUP_SCREEN
                    _close(match)
                    match = None
                    _stop_replay(replay)
                    replay = None
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                dragged = None
            elif screen_mode == SETUP_SCREEN and event.type in (
                pygame.MOUSEMOTION, pygame.MOUSEWHEEL
            ):
                rects = setup_button_rects(screen.get_size())
                change = _rating_change(event, rects, dragged, mouse_position, ratings)
                if change is not None and not hidden:
                    ratings.update(change)
            elif screen_mode == SETUP_SCREEN and event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and seed_text:
                    replay = new_replay(
                        int(seed_text), half_minutes, formation_key, **ratings
                    )
                    screen_mode = REPLAY_SCREEN
                    clock.tick(60)
                else:
                    seed_text = seed_text_after_key(
                        seed_text, event.key, getattr(event, "unicode", "")
                    )
            elif screen_mode == REPLAY_SCREEN and replay is not None:
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        if replay.view().finished:
                            replay.restart()
                    else:
                        replay_key(replay, event.key)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    field = draw_pitch(screen)
                    if replay_click(replay, field, event.pos) == "menu":
                        screen_mode = SETUP_SCREEN
                        _stop_replay(replay)
                        replay = None
            elif (
                event.type == pygame.KEYDOWN
                and event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER)
                and screen_mode == MATCH_SCREEN
                and match is not None
                and match.at_half_time
            ):
                message = _continue_after_break(match) or message
            elif (
                event.type == pygame.KEYDOWN
                and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER)
                and screen_mode == MATCH_SCREEN
                and match is not None
                and match.finished
            ):
                _close(match)
                match = _new_match(half_minutes, formation_key, **ratings)
                message, paused = "", False
            elif (
                event.type == pygame.KEYDOWN
                and event.key == pygame.K_SPACE
                and screen_mode == MATCH_SCREEN
            ):
                paused = not paused
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if screen_mode == SETUP_SCREEN:
                    rects = setup_button_rects(screen.get_size())
                    dragged = rating_bar_at(rects, event.pos)
                    change = _rating_change(event, rects, dragged, event.pos, ratings)
                    if change is not None and not hidden:
                        ratings.update(change)
                    for team in (HOME, AWAY):
                        if rects[f"random-{team}"].collidepoint(event.pos):
                            ratings[f"{team}_ratings"] = random_team()
                    if rects["hide"].collidepoint(event.pos):
                        hidden = not hidden
                    for key, _, _ in FORMATION_CHOICES:
                        if rects[f"formation-{key}"].collidepoint(event.pos):
                            formation_key = key
                    for minutes in HALF_LENGTH_CHOICES_MINUTES:
                        if rects[f"half-{minutes}"].collidepoint(event.pos):
                            half_minutes = minutes
                    if rects["replay"].collidepoint(event.pos) and seed_text:
                        replay = new_replay(
                            int(seed_text), half_minutes, formation_key, **ratings
                        )
                        screen_mode = REPLAY_SCREEN
                        clock.tick(60)
                    elif rects["exact"].collidepoint(event.pos):
                        replay = new_replay(
                            EXACT_SEED,
                            half_minutes,
                            formation_key,
                            exact=True,
                            **ratings,
                        )
                        screen_mode = REPLAY_SCREEN
                        clock.tick(60)
                    if rects["start"].collidepoint(event.pos):
                        _close(match)
                        match = _new_match(half_minutes, formation_key, **ratings)
                        message, paused = "", False
                        screen_mode = MATCH_SCREEN
                        clock.tick(60)
                else:
                    field = draw_pitch(screen)
                    rects = match_button_rects(field)
                    at_break = match is not None and match.at_half_time
                    at_full_time = match is not None and match.finished
                    full_time = full_time_rects(field)
                    if rects["menu"].collidepoint(event.pos) or (
                        at_full_time
                        and full_time["full_time_menu"].collidepoint(event.pos)
                    ):
                        screen_mode = SETUP_SCREEN
                        _close(match)
                        match = None
                    elif rects["pause"].collidepoint(event.pos):
                        if not at_break:
                            paused = not paused
                    elif rects["restart"].collidepoint(event.pos) or (
                        at_full_time
                        and full_time["rematch"].collidepoint(event.pos)
                    ):
                        _close(match)
                        match = _new_match(half_minutes, formation_key, **ratings)
                        message, paused = "", False
                    elif (
                        at_break
                        and match is not None
                        and half_time_rects(field)["continue"].collidepoint(
                            event.pos
                        )
                    ):
                        message = _continue_after_break(match) or message

        at_full_time = False
        if screen_mode == REPLAY_SCREEN and replay is not None:
            replay.tick(real_seconds)
            view = replay.view()
            at_full_time = view.finished
            draw_match(
                screen,
                view,
                replay_message(replay),
                replay.paused,
                mouse_position,
                buttons=replay_button_labels(replay),
                side_text=replay_side_text(replay),
                hide_ratings=hidden,
            )
        elif screen_mode == MATCH_SCREEN and match is not None:
            if not paused and not match.finished:
                for match_event in match.update(
                    min(real_seconds, MAX_FRAME_SECONDS),
                    wall_seconds=real_seconds,
                ):
                    text = event_message(match_event, match)
                    if text is not None:
                        message = text
            at_full_time = match.finished
            draw_match(
                screen, match, message, paused, mouse_position, hide_ratings=hidden
            )
        else:
            draw_setup(
                screen,
                half_minutes,
                mouse_position,
                formation_key,
                seed_text,
                **ratings,
                hidden=hidden,
            )
        now = window_title(arguments.ball, **ratings, hidden=hidden and not at_full_time)
        if now != title:
            title = now
            pygame.display.set_caption(title)
        pygame.display.flip()

    _close(match)
    _stop_replay(replay)
    pygame.quit()
    sys.setswitchinterval(previous_switch_interval)


if __name__ == "__main__":
    main()
