"""Tests for the match statistics and their panels (Q140)."""

import unittest
from collections import Counter

import pygame

from sim_ai_brain import FlickPlan
from sim_match import MatchEvent, play_match
from sim_match_harness import MatchSettings, build_match
from sim_physics import AWAY, HOME, Vector2
from sim_pitch import draw_pitch
from sim_replay import MatchRecording
from sim_stats import FOUL_REASONS, MatchStats, TeamStats
from sim_stats_panel import (
    MIN_PANEL_WIDTH,
    SIDE_PADDING,
    _font,
    draw_side_panels,
    draw_stats_table,
    side_panel_rects,
)
from sim_turns import TurnEvent

NAMES = {HOME: "Home", AWAY: "Away"}
PLAYERS = {HOME: "Player name", AWAY: "Player name"}
ROW_COUNT = len(MatchStats().rows())
COLORS = {HOME: ((0, 0, 255), (255, 255, 255)), AWAY: ((255, 0, 0), (0, 0, 0))}


def flick(team: str, piece_id: str, action: str = "advance") -> MatchEvent:
    """Return the match event for a flick."""
    middle = Vector2(0.5, 0.5)
    plan = FlickPlan(middle, middle, 0.5, action, flicking_piece_id=piece_id)
    turn = TurnEvent("flick", team, piece_id=piece_id, plan=plan)
    return MatchEvent("turn", team, 1, 0.0, turn)


def lost(team: str, reason: str) -> MatchEvent:
    """Return the match event for a team losing the ball."""
    turn = TurnEvent("possession_lost", team, reason=reason)
    return MatchEvent("turn", team, 1, 0.0, turn)


def goal(team: str) -> MatchEvent:
    """Return the match event for a goal."""
    return MatchEvent("goal", team, 1, 0.0)


def counted(*events: MatchEvent) -> dict[str, TeamStats]:
    """Return both teams' counts after some events."""
    stats = MatchStats()
    stats.observe(events)
    return stats.teams


class CountingTests(unittest.TestCase):
    """What each event adds."""

    def test_a_pass_is_the_next_flick_by_another_piece(self) -> None:
        """The same piece again is no pass, nor is the first flick after a loss."""
        teams = counted(
            flick(HOME, "home-1"),
            flick(HOME, "home-1"),
            flick(HOME, "home-2"),
            lost(HOME, "missed_flick"),
            flick(AWAY, "away-1"),
            lost(AWAY, "stuck"),
            flick(HOME, "home-3"),
        )
        self.assertEqual(teams[HOME], TeamStats(flicks=4, passes=1, missed_flicks=1))
        self.assertEqual(teams[AWAY], TeamStats(flicks=1))

    def test_a_kick_off_starts_a_new_attack(self) -> None:
        """The first flick after a goal and its kick-off is not a pass."""
        teams = counted(
            flick(HOME, "home-1", "shot"),
            goal(HOME),
            MatchEvent("kick_off", HOME, 1, 0.0),
            flick(HOME, "home-2"),
        )
        self.assertEqual(teams[HOME], TeamStats(flicks=2, shots=1))

    def test_every_goal_and_save_comes_from_one_shot(self) -> None:
        """A planned shot counts once; any other flick counts if it scores or is saved."""
        teams = counted(
            flick(HOME, "home-1", "shot"),
            goal(HOME),
            flick(HOME, "home-1"),
            goal(HOME),
            flick(HOME, "home-1"),
            lost(HOME, "save"),
            flick(HOME, "home-1", "shot"),
            lost(HOME, "save"),
            flick(HOME, "home-1", "shot"),
        )
        self.assertEqual(teams[HOME].shots, 5)
        self.assertEqual(teams[AWAY], TeamStats(saves=2))

    def test_an_own_goal_is_nobodys_shot(self) -> None:
        """Away score from Home's flick: no shot for either team."""
        teams = counted(flick(HOME, "home-1"), goal(AWAY))
        self.assertEqual((teams[HOME].shots, teams[AWAY].shots), (0, 0))

    def test_blocks_and_fouls_go_to_the_right_team(self) -> None:
        """The defenders get the block; the team in possession commits the foul."""
        teams = counted(
            lost(HOME, "opponent_contact"),
            *(lost(AWAY, reason) for reason in sorted(FOUL_REASONS)),
        )
        self.assertEqual(teams[HOME], TeamStats())
        self.assertEqual(teams[AWAY], TeamStats(blocks=1, fouls=3))

    def test_possession_shares_add_up_to_100(self) -> None:
        """Shares are whole per cent; before play starts there is none to show."""
        stats = MatchStats()
        self.assertIsNone(stats.possession(HOME))
        self.assertEqual(stats.rows()[0], ("Possession", "-", "-"))
        stats.add_possession(HOME, 2.0)
        stats.add_possession(AWAY, 1.0)
        stats.show_possession(60.0)
        self.assertEqual(stats.rows()[0], ("Possession", "67%", "33%"))

    def test_possession_on_show_changes_once_a_minute(self) -> None:
        """It waits for the next whole minute, or for the end of a half."""
        stats = MatchStats()
        shown = []
        for clock in (30.0, 59.9, 60.0, 119.0, 121.0, 125.0):
            stats.add_possession(HOME if clock < 60.0 else AWAY, 10.0)
            stats.show_possession(clock)
            shown.append(stats.possession(HOME))
        self.assertEqual(shown, [None, None, 67, 67, 40, 40])
        stats.show_possession(126.0, now=True)
        self.assertEqual(stats.possession(HOME), 33)


class WholeMatchTests(unittest.TestCase):
    """Real matches."""

    def test_a_match_agrees_with_its_own_records(self) -> None:
        """Seed 34 (45-second halves): checked against its events, saves and goals."""
        match = build_match(34, MatchSettings(half_seconds=45.0, use_coin_toss=False))
        events = play_match(match)
        turns = [event.turn for event in events if event.turn is not None]
        flicks = Counter(t.team for t in turns if t.kind in ("flick", "dummy_flick"))
        goals = Counter(g.team for g in match.goals if not g.own_goal)
        saves = Counter()
        for keeper_id, count in match.controller.saves.items():
            saves[keeper_id.split("-")[0]] += count
        self.assertTrue(goals)
        for team, opponent in ((HOME, AWAY), (AWAY, HOME)):
            counts = match.stats.teams[team]
            self.assertEqual(counts.flicks, flicks[team])
            self.assertEqual(counts.saves, saves[team])
            self.assertGreaterEqual(
                counts.shots, goals[team] + match.stats.teams[opponent].saves
            )
            self.assertGreater(counts.passes, 0)
            blocked = sum(
                t.kind == "possession_lost"
                and t.team == opponent
                and t.reason == "opponent_contact"
                for t in turns
            )
            self.assertEqual(counts.blocks, blocked)
        in_play = sum(match.stats.possession_seconds.values())
        self.assertGreater(in_play, 45.0)
        self.assertLess(in_play, 90.0)  # The pause after a goal is left out.
        # The halves are not whole minutes, but the final figure is up to date.
        self.assertEqual(match.stats.shown_seconds, match.stats.possession_seconds)

    def test_replay_frames_carry_the_figures_of_their_moment(self) -> None:
        """Each frame shows what the match showed then, and earlier ones do not change."""
        recording = MatchRecording(4, MatchSettings(half_seconds=15.0))
        seen = [recording.match.stats.rows()]
        while recording.step():
            seen.append(recording.match.stats.rows())
        seen.append(recording.match.stats.rows())
        self.assertEqual(len(seen), recording.frame_count)
        for index in range(0, len(seen), 97):
            self.assertEqual(recording.frame(index).stats.rows(), seen[index])
        self.assertEqual(recording.frame(len(seen) - 1).stats.rows(), seen[-1])
        self.assertNotEqual(seen[0], seen[-1])


class PanelTests(unittest.TestCase):
    """Where the figures are drawn."""

    @classmethod
    def setUpClass(cls) -> None:
        """Start pygame for its fonts."""
        pygame.init()

    def test_side_panels_need_a_wide_window(self) -> None:
        """They stand clear of the board, inside the window, or are left out."""
        for size, fits in (
            ((1920, 1017), True),
            ((1200, 480), True),
            ((1280, 900), False),
            ((640, 480), False),
        ):
            with self.subTest(size=size):
                field = draw_pitch(pygame.Surface(size))
                rects = side_panel_rects(size, field, ROW_COUNT)
                self.assertEqual(rects is not None, fits)
                if rects is None:
                    continue
                board = field.inflate(field.width * 160 // 1200, 0)
                window = pygame.Rect((0, 0), size)
                self.assertLess(rects[HOME].right, board.left)
                self.assertGreater(rects[AWAY].left, board.right)
                self.assertEqual(rects[HOME].size, rects[AWAY].size)
                for rect in rects.values():
                    self.assertTrue(window.contains(rect))
                    self.assertLessEqual(rect.bottom, field.bottom)

    def test_panels_and_table_draw_the_figures(self) -> None:
        """Both change when a figure does."""
        size = (1920, 1017)
        field = draw_pitch(pygame.Surface(size))
        rects = side_panel_rects(size, field, ROW_COUNT)
        pictures = []
        for stats in (MatchStats(), MatchStats({HOME: TeamStats(shots=7), AWAY: TeamStats()})):
            panels, table = pygame.Surface(size), pygame.Surface((400, 300))
            draw_side_panels(panels, rects, stats.rows(), NAMES, PLAYERS, COLORS)
            draw_stats_table(table, table.get_rect(), stats.rows())
            pictures.append(
                [pygame.image.tobytes(panels.subsurface(rects[team]), "RGB") for team in (HOME, AWAY)]
                + [pygame.image.tobytes(table, "RGB")]
            )
        self.assertNotEqual(pictures[0][0], pictures[1][0])
        self.assertEqual(pictures[0][1], pictures[1][1])
        self.assertNotEqual(pictures[0][2], pictures[1][2])

    def test_every_label_fits_the_narrowest_panel(self) -> None:
        """The longest label leaves a gap before a three-digit figure."""
        room = MIN_PANEL_WIDTH - 2 * SIDE_PADDING - _font(24).size("999")[0]
        for label, _, _ in MatchStats().rows()[1:]:
            self.assertLessEqual(_font(20).size(label)[0] + 8, room, label)

    def test_the_player_name_is_drawn_under_the_team(self) -> None:
        """Changing one player's name changes only that team's panel."""
        size = (1920, 1017)
        rects = side_panel_rects(size, draw_pitch(pygame.Surface(size)), ROW_COUNT)
        pictures = []
        for players in (PLAYERS, {**PLAYERS, HOME: "Someone else"}):
            surface = pygame.Surface(size)
            draw_side_panels(surface, rects, MatchStats().rows(), NAMES, players, COLORS)
            pictures.append(
                {t: pygame.image.tobytes(surface.subsurface(rects[t]), "RGB") for t in rects}
            )
        self.assertNotEqual(pictures[0][HOME], pictures[1][HOME])
        self.assertEqual(pictures[0][AWAY], pictures[1][AWAY])


if __name__ == "__main__":
    unittest.main()
