"""Tests for the headless match flow in ``sim_match``."""

import unittest

from sim_match import (
    ATTACK_DECISION_SECONDS,
    GOAL_RESTART_SECONDS,
    FORMATION_2_2,
    FORMATION_LINE_DEFENCE,
    Formation,
    FormationLine,
    Match,
    build_match_world,
    coin_toss,
    formation_spots,
    kick_off_positions,
    kick_off_spot,
    kick_off_taker_id,
    kick_off_taker_number,
    kick_off_taker_spot,
    kick_off_violations,
    kicking_spots,
    line_defence,
    line_y_positions,
    play_match,
    to_engine_frame,
)
from sim_physics import (
    AWAY,
    BALL_RADIUS_MM,
    HOME,
    PIECE_RADIUS_MM,
    PITCH_LENGTH_MM,
    SHOOTING_AREA_DEPTH_MM,
    Vector2,
)
from sim_turns import TurnEvent

STEP = 1.0 / 60.0


def _run_until(match: Match, kind: str, limit_seconds: float = 120.0) -> list:
    """Update a match until an event of a kind appears; return all events.

    Args:
        match: The match to step.
        kind: The match event kind to wait for.
        limit_seconds: Simulated time after which the test fails.

    Returns:
        list: Every event up to and including the first of that kind.
    """
    events = []
    stepped = 0.0
    while stepped < limit_seconds:
        new = match.update(STEP)
        events.extend(new)
        stepped += STEP
        if any(event.kind == kind for event in new):
            return events
    raise AssertionError(f"No {kind} event within {limit_seconds} s")


class FormationTests(unittest.TestCase):
    """Formation spots, kick-off spots and frames."""

    def test_even_line_spacing(self) -> None:
        """A line of n pieces sits at k / (n + 1) across the width."""
        self.assertEqual(line_y_positions(1), (0.5,))
        self.assertEqual(line_y_positions(2), (1 / 3, 2 / 3))
        self.assertEqual(line_y_positions(4), (0.2, 0.4, 0.6, 0.8))
        with self.assertRaises(ValueError):
            line_y_positions(0)

    def test_formation_spots_line_by_line(self) -> None:
        """2-2 gives the defenders then the forwards, each in increasing Y."""
        self.assertEqual(
            formation_spots(FORMATION_2_2),
            [
                Vector2(0.20, 1 / 3),
                Vector2(0.20, 2 / 3),
                Vector2(0.45, 1 / 3),
                Vector2(0.45, 2 / 3),
            ],
        )

    def test_explicit_y_positions_win(self) -> None:
        """Explicit Y values are used, and must match the count."""
        diamond = Formation(
            "1-2-1",
            (
                FormationLine(0.18, 1),
                FormationLine(0.33, 2, (0.25, 0.75)),
                FormationLine(0.48, 1, (0.5,)),
            ),
        )
        self.assertEqual(formation_spots(diamond)[1:3], [
            Vector2(0.33, 0.25), Vector2(0.33, 0.75),
        ])
        broken = Formation("bad", (FormationLine(0.3, 2, (0.5,)),))
        with self.assertRaises(ValueError):
            formation_spots(broken)

    def test_line_defence(self) -> None:
        """One line at the shooting line, spread 0.15 to 0.85 (0.10 to 0.90 for ten)."""
        spots = formation_spots(FORMATION_LINE_DEFENCE)
        self.assertEqual(len(spots), 4)
        for spot in spots:
            self.assertAlmostEqual(spot.x * PITCH_LENGTH_MM, SHOOTING_AREA_DEPTH_MM)
        self.assertAlmostEqual(spots[0].y, 0.15)
        self.assertAlmostEqual(spots[-1].y, 0.85)
        gaps = [b.y - a.y for a, b in zip(spots, spots[1:])]
        for gap in gaps:
            self.assertAlmostEqual(gap, gaps[0])
        ten = formation_spots(line_defence(10))
        self.assertAlmostEqual(ten[0].y, 0.10)
        self.assertAlmostEqual(ten[-1].y, 0.90)
        with self.assertRaises(ValueError):
            line_defence(1)

    def test_line_defence_kicks_off_legally(self) -> None:
        """The line moves just out of the shooting area and is a legal kick-off."""
        world = build_match_world(FORMATION_LINE_DEFENCE, FORMATION_LINE_DEFENCE)
        self.assertEqual(kick_off_violations(world, HOME), [])
        self.assertEqual(kick_off_violations(world, AWAY), [])
        xs = {
            round(piece.position.x, 6)
            for piece in world.pieces
            if piece.team == HOME and piece.kind == "piece"
        }
        self.assertEqual(xs, {0.25})
        match = Match(
            use_coin_toss=False,
            home_formation=FORMATION_LINE_DEFENCE,
            away_formation=FORMATION_LINE_DEFENCE,
        )
        match.update(STEP)
        self.assertEqual(match.controller.decision_stats.planned
                         + match.controller.decision_stats.sampled, 1)

    def test_kick_off_spot_leaves_the_shooting_area(self) -> None:
        """A spot inside the own shooting area moves out; others stay."""
        moved = kick_off_spot(Vector2(0.20, 1 / 3))
        self.assertAlmostEqual(
            moved.x * PITCH_LENGTH_MM, SHOOTING_AREA_DEPTH_MM + 20.0
        )
        self.assertEqual(moved.y, 1 / 3)
        self.assertEqual(kick_off_spot(Vector2(0.45, 0.5)), Vector2(0.45, 0.5))

    def test_away_frame_is_mirrored_along_x(self) -> None:
        """Away positions mirror home ones along X only."""
        position = Vector2(0.25, 0.3)
        self.assertEqual(to_engine_frame(HOME, position), position)
        self.assertEqual(to_engine_frame(AWAY, position), Vector2(0.75, 0.3))
        with self.assertRaises(ValueError):
            to_engine_frame("referee", position)
        home = kick_off_positions(FORMATION_2_2, HOME)
        away = kick_off_positions(FORMATION_2_2, AWAY)
        for number in range(1, 5):
            self.assertAlmostEqual(
                home[f"home-{number}"].x, 1.0 - away[f"away-{number}"].x
            )


class KickOffRuleTests(unittest.TestCase):
    """The kick-off placement check."""

    def test_match_world_is_a_legal_kick_off_for_either_team(self) -> None:
        """Both teams' kick-off positions, with goalkeepers, pass every check."""
        world = build_match_world()
        self.assertEqual(len(world.pieces), 10)
        self.assertEqual(
            sorted(piece.body_id for piece in world.pieces),
            sorted(
                [f"home-{n}" for n in range(1, 5)]
                + [f"away-{n}" for n in range(1, 5)]
                + ["home-goalkeeper", "away-goalkeeper"]
            ),
        )
        self.assertEqual(len(build_match_world(goalkeepers=False).pieces), 8)
        self.assertEqual(world.ball.position, Vector2(0.5, 0.5))
        self.assertEqual(kick_off_violations(world, HOME), [])
        self.assertEqual(kick_off_violations(world, AWAY), [])

    def test_each_violation_is_reported(self) -> None:
        """Shooting area, own half, centre circle and ball are all checked."""
        world = build_match_world()
        pieces = {piece.body_id: piece for piece in world.pieces}
        pieces["home-1"].position = Vector2(0.20, 1 / 3)
        pieces["home-3"].position = Vector2(0.55, 0.2)
        pieces["away-3"].position = Vector2(0.55, 0.5)
        world.ball.position = Vector2(0.5, 0.45)
        problems = kick_off_violations(world, HOME)

        self.assertIn("home-1 is in its own shooting area", problems)
        self.assertIn("home-3 is not in its own half", problems)
        self.assertIn("away-3 is inside the centre circle", problems)
        self.assertIn("ball is not on the centre spot", problems)
        self.assertNotIn(
            "away-3 is inside the centre circle",
            kick_off_violations(world, AWAY),
        )


class KickOffRoutineTests(unittest.TestCase):
    """The kick-off taker and closing the gap (Q55)."""

    def test_line_defence_taker_and_line_of_three(self) -> None:
        """A middle piece takes it; the rest close up at 0.15, 0.50, 0.85."""
        self.assertEqual(kick_off_taker_number(FORMATION_LINE_DEFENCE), 2)
        spots = kicking_spots(FORMATION_LINE_DEFENCE)
        self.assertEqual(spots[1], kick_off_taker_spot())
        others = [spots[0], spots[2], spots[3]]
        self.assertEqual({round(spot.x, 6) for spot in others}, {0.25})
        for spot, y in zip(others, (0.15, 0.50, 0.85)):
            self.assertAlmostEqual(spot.y, y)

    def test_taker_stands_two_millimetres_behind_the_ball(self) -> None:
        """The taker's base is 2 mm from the ball, on the centre line."""
        spot = kick_off_taker_spot()
        self.assertEqual(spot.y, 0.5)
        gap_mm = (0.5 - spot.x) * PITCH_LENGTH_MM - BALL_RADIUS_MM - PIECE_RADIUS_MM
        self.assertAlmostEqual(gap_mm, 2.0)

    def test_two_two_forward_moves_back_out_of_the_circle(self) -> None:
        """In the 2-2 a forward takes it; the other goes to Y 0.50 outside the circle (Q56)."""
        self.assertEqual(kick_off_taker_number(FORMATION_2_2), 3)
        spots = kicking_spots(FORMATION_2_2)
        self.assertEqual(spots[2], kick_off_taker_spot())
        forward = spots[3]
        self.assertEqual(forward.y, 0.5)
        distance_mm = (0.5 - forward.x) * PITCH_LENGTH_MM
        self.assertGreaterEqual(distance_mm, 120.0 + PIECE_RADIUS_MM)
        self.assertLess(distance_mm, 120.0 + PIECE_RADIUS_MM + 3.0)

    def test_away_kick_off_is_mirrored(self) -> None:
        """The away taker stands behind the ball on its own side."""
        home = kick_off_positions(FORMATION_LINE_DEFENCE, HOME, kicking=True)
        away = kick_off_positions(FORMATION_LINE_DEFENCE, AWAY, kicking=True)
        self.assertLess(home["home-2"].x, 0.5)
        self.assertGreater(away["away-2"].x, 0.5)
        self.assertAlmostEqual(home["home-2"].x, 1.0 - away["away-2"].x)
        self.assertEqual(kick_off_taker_id(FORMATION_LINE_DEFENCE, AWAY), "away-2")

    def test_kick_offs_are_legal_and_a_second_kicker_in_the_circle_is_not(self) -> None:
        """Both formations kick off legally; a second kicking piece inside the circle is reported."""
        for formation in (FORMATION_LINE_DEFENCE, FORMATION_2_2):
            match = Match(
                use_coin_toss=False,
                home_formation=formation,
                away_formation=formation,
            )
            self.assertEqual(kick_off_violations(match.world, HOME), [])
        pieces = {piece.body_id: piece for piece in match.world.pieces}
        pieces["home-4"].position = Vector2(0.45, 0.5)
        problems = kick_off_violations(match.world, HOME)
        self.assertEqual(
            problems, ["home-4 is inside the centre circle (only the taker may be)"]
        )

    def test_first_flick_is_the_takers_into_the_opponents_half(self) -> None:
        """The taker plays the kick-off and the whole ball ends in the away half."""
        match = Match(use_coin_toss=False, half_seconds=60.0)
        self.assertEqual(match.controller.kick_off_piece_id, "home-2")
        self.assertEqual(match.controller.active_piece_id, "home-2")
        flicks = []
        while not flicks:
            flicks = [
                event.turn
                for event in match.update(STEP)
                if event.kind == "turn" and event.turn.kind == "flick"
            ]
        self.assertEqual(flicks[0].piece_id, "home-2")
        self.assertIsNone(match.controller.kick_off_piece_id)
        while any(
            body.velocity.length > 0.0
            for body in (*match.world.pieces, match.world.ball)
        ):
            events = match.update(STEP)
            self.assertNotIn(
                "possession_lost",
                [event.turn.kind for event in events if event.kind == "turn"],
            )
        self.assertGreaterEqual(
            match.world.ball.position.x, 0.5 + BALL_RADIUS_MM / PITCH_LENGTH_MM
        )
        self.assertEqual(match.attacking_team, HOME)


class CoinTossTests(unittest.TestCase):
    """The seeded coin toss."""

    def test_toss_repeats_for_a_seed_and_varies_across_seeds(self) -> None:
        """Same seed, same toss; both outcomes occur over a few seeds."""
        self.assertEqual(coin_toss(7), coin_toss(7))
        tosses = [coin_toss(seed) for seed in range(20)]
        self.assertEqual({toss.kick_off_team for toss in tosses}, {HOME, AWAY})
        self.assertEqual({toss.home_attacks_right for toss in tosses}, {True, False})

    def test_match_uses_the_toss(self) -> None:
        """A full match kicks off as tossed; the demo match does not toss."""
        for seed in range(6):
            toss = coin_toss(seed)
            match = Match(seed=seed)
            self.assertEqual(match.attacking_team, toss.kick_off_team)
            self.assertEqual(match.home_attacks_right, toss.home_attacks_right)
        demo = Match(seed=3, use_coin_toss=False)
        self.assertEqual(demo.attacking_team, HOME)
        self.assertTrue(demo.attacks_right(HOME))
        self.assertFalse(demo.attacks_right(AWAY))


class TimeUpPlayOutTests(unittest.TestCase):
    """A dummy goalkeeper flick caught by time up (Q50, Q75)."""

    def test_abandoning_turns_a_slide_in_round_where_it_is(self) -> None:
        """A dummy sliding in turns back from the same point; no flick follows."""
        controller = Match(use_coin_toss=False).controller
        spot = Vector2(1.01, 0.5)
        controller._dummy_due = object()
        controller._dummy_slide = (AWAY, spot, "in", 0.1)
        self.assertAlmostEqual(controller.dummy_slide.fraction, 0.8)

        controller.abandon_play_out()

        self.assertIsNone(controller._dummy_due)
        slide = controller.dummy_slide
        self.assertEqual((slide.team, slide.spot, slide.phase), (AWAY, spot, "out"))
        # 80% of the way in is 20% of the way back out.
        self.assertAlmostEqual(slide.fraction, 0.2)
        controller.advance_dummy_slide(0.5)
        self.assertIsNone(controller.dummy_slide)

    def test_abandoning_leaves_a_slide_out_alone(self) -> None:
        """A dummy already sliding back carries on as it was."""
        controller = Match(use_coin_toss=False).controller
        controller._dummy_slide = (HOME, Vector2(-0.01, 0.5), "out", 0.2)
        controller.abandon_play_out()
        self.assertEqual(controller._dummy_slide[2:], ("out", 0.2))

    def test_time_up_during_the_slide_in_drops_the_flick(self) -> None:
        """Seed 8's case: no dummy flick, and the dummy is back before half time."""
        match = Match(use_coin_toss=False, half_seconds=60.0, half_time_break=True)
        for _ in range(5):
            match.update(STEP)
        match.clock_seconds = match.half_seconds - 0.05
        controller = match.controller
        controller._dummy_due = object()
        controller._dummy_slide = (HOME, Vector2(-0.01, 0.5), "in", 0.3)

        events = _run_until(match, "time_up", limit_seconds=1.0)
        self.assertIsNone(controller._dummy_due)
        self.assertEqual(controller.dummy_slide.phase, "out")
        self.assertEqual(match.phase, "time_up")

        events += _run_until(match, "half_time", limit_seconds=30.0)
        self.assertIsNone(controller.dummy_slide)
        self.assertEqual(match.phase, "half_time")
        turn_kinds = [event.turn.kind for event in events if event.turn is not None]
        self.assertNotIn("dummy_flick", turn_kinds)
        self.assertFalse(
            any(body.kind == "dummy_goalkeeper" for body in match.world.pieces)
        )


class GoalResetTests(unittest.TestCase):
    """After a goal the board slides back to its kick-off spots (Q86)."""

    def test_goal_banner_fades_in_and_out(self) -> None:
        """The view's GOAL! banner shows from the goal to the kick-off (Q93 B).

        Seed 6 (no coin toss, 120-second halves) scores at about 19 s. The
        banner is off before the goal, fades in, stays full until the last
        second of the goal pause, fades out, and is off at the kick-off.
        """
        match = Match(seed=6, use_coin_toss=False, half_seconds=120.0)
        alphas = []
        while not match.goals:
            self.assertLess(match.clock_seconds, 60.0, "this seed no longer scores")
            alphas.append(match.goal_banner_alpha)
            match.update(STEP)
        self.assertEqual(max(alphas), 0.0)
        self.assertLess(match.goal_banner_alpha, 1.0)
        during = []
        kicked_off = False
        while not kicked_off:
            during.append((match.resetting, match.goal_banner_alpha))
            kicked_off = any(e.kind == "kick_off" for e in match.update(STEP))
        self.assertEqual(match.goal_banner_alpha, 0.0)
        self.assertEqual(max(alpha for _, alpha in during), 1.0)
        pause = [alpha for resetting, alpha in during if resetting]
        last_second = round(1.0 / STEP)
        self.assertTrue(all(alpha == 1.0 for alpha in pause[:-last_second - 1]))
        tail = pause[-last_second:]
        self.assertEqual(tail, sorted(tail, reverse=True))
        self.assertLess(tail[-1], 0.1)

    def test_board_slides_back_over_the_pause(self) -> None:
        """Once the ball stops, everything slides to its spot, then kick-off.

        The slide is parked (off by default), so it is switched on here.
        Seed 6 (no coin toss, 120-second halves) scores at about 19 s.
        The slide starts once everything has stopped and lasts
        ``GOAL_RESTART_SECONDS`` of match time; halfway, each body is
        halfway along its straight line; at the end the kick-off is taken
        by the conceding team with every body on its kick-off spot.
        """
        match = Match(
            seed=6,
            use_coin_toss=False,
            half_seconds=120.0,
            goal_reset_slide=True,
        )
        events = _run_until(match, "goal")
        goal = next(event for event in events if event.kind == "goal")
        while not match.resetting:
            self.assertEqual(match.update(STEP), [])
        start = {
            body.body_id: body.position
            for body in [*match.world.pieces, match.world.ball]
        }
        targets = {
            body.body_id: spot
            for body, spot in match._kick_off_targets(match._restart_team)
        }
        self.assertEqual(set(targets), set(start))
        slid = 0.0
        while slid < GOAL_RESTART_SECONDS / 2 - STEP / 2:
            self.assertEqual(match.update(STEP), [])
            slid += STEP
        for body in [*match.world.pieces, match.world.ball]:
            a, b = start[body.body_id], targets[body.body_id]
            self.assertAlmostEqual(body.position.x, (a.x + b.x) / 2, places=6)
            self.assertAlmostEqual(body.position.y, (a.y + b.y) / 2, places=6)
            self.assertEqual(body.velocity.length, 0.0)
        events = _run_until(match, "kick_off", GOAL_RESTART_SECONDS)
        kick_off = next(event for event in events if event.kind == "kick_off")
        self.assertNotEqual(kick_off.team, goal.team)
        self.assertFalse(match.resetting)
        self.assertEqual(match.phase, "play")
        for body in match.world.pieces:
            self.assertEqual(body.position, targets[body.body_id])
        self.assertEqual(match.world.ball.position, Vector2(0.5, 0.5))
        self.assertIsNone(match.world.ball_in_net)

    def test_board_stays_put_without_the_slide(self) -> None:
        """By default the board waits where it stopped, then kicks off.

        The pause lasts ``GOAL_RESTART_SECONDS`` of match time from the
        moment everything has stopped, and nothing moves during it.
        """
        match = Match(seed=6, use_coin_toss=False, half_seconds=120.0)
        self.assertFalse(match.goal_reset_slide)
        _run_until(match, "goal")
        while not match.resetting:
            match.update(STEP)
        bodies = [*match.world.pieces, match.world.ball]
        start = {body.body_id: body.position for body in bodies}
        clock = match.clock_seconds
        waited = 0.0
        while waited < GOAL_RESTART_SECONDS / 2:
            self.assertEqual(match.update(STEP), [])
            waited += STEP
        for body in bodies:
            self.assertEqual(body.position, start[body.body_id])
        events = _run_until(match, "kick_off", GOAL_RESTART_SECONDS)
        self.assertEqual(events[-1].kind, "kick_off")
        self.assertAlmostEqual(
            match.clock_seconds - clock, GOAL_RESTART_SECONDS, delta=2 * STEP
        )

    def test_time_up_during_the_slide_stops_it(self) -> None:
        """Time up during the slide ends the half where the board stands."""
        match = Match(seed=6, use_coin_toss=False, half_seconds=120.0)
        _run_until(match, "goal")
        while not match.resetting:
            match.update(STEP)
        match.clock_seconds = match.half_seconds - STEP / 2
        events = _run_until(match, "half_time", 1.0)
        self.assertFalse(match.resetting)
        self.assertNotIn("kick_off", [event.kind for event in events[:-1]])


class MatchFlowTests(unittest.TestCase):
    """Kick-offs, goals, halves and the clock."""

    def test_first_update_reports_the_kick_off(self) -> None:
        """The opening kick-off event comes out of the first update."""
        match = Match(use_coin_toss=False)
        events = match.update(STEP)
        self.assertEqual(events[0].kind, "kick_off")
        self.assertEqual(events[0].team, HOME)
        self.assertEqual(events[0].half, 1)

    def test_goal_then_conceding_team_kicks_off(self) -> None:
        """After a goal, the board is reset and the other team kicks off.

        Seed 6 scores first (about 19 s, not an own goal) since the lighter
        pieces (Q125); seed 19 with the slower ball (Q119); seed 8 since the
        smaller close-range aim error (Q88 C); seed 19 with the
        2-second flick delay (Q84); seed 5 was used after the near-goal
        shot-line order (Q81), seed 0 with the Q77 flick error limits,
        and seed 5 before them.
        """
        match = Match(seed=6, use_coin_toss=False, half_seconds=120.0)
        events = _run_until(match, "goal")
        goal = next(event for event in events if event.kind == "goal")
        conceding = AWAY if goal.team == HOME else HOME
        score = (1, 0) if goal.team == HOME else (0, 1)
        self.assertEqual((match.home_score, match.away_score), score)
        self.assertEqual(match.phase, "goal")
        self.assertEqual(len(match.goals), 1)
        self.assertFalse(match.goals[0].own_goal)

        events = _run_until(match, "kick_off")
        kick_off = next(event for event in events if event.kind == "kick_off")
        self.assertEqual(kick_off.team, conceding)
        self.assertEqual(match.phase, "play")
        self.assertEqual(match.attacking_team, conceding)
        self.assertEqual(kick_off_violations(match.world, conceding), [])
        self.assertIsNone(match.world.ball_in_net)
        self.assertEqual((match.home_score, match.away_score), score)

    def test_half_time_changes_ends_and_kicker(self) -> None:
        """At half time the ends change and the other team kicks off."""
        seed = next(s for s in range(20) if coin_toss(s).kick_off_team == AWAY)
        match = Match(seed=seed, half_seconds=3.0)
        first_half_right = match.home_attacks_right
        events = _run_until(match, "half_time")
        events += match.update(STEP)
        kinds = [event.kind for event in events if event.kind != "turn"]
        self.assertIn("half_time", kinds)
        second_kick_off = [
            event for event in events if event.kind == "kick_off" and event.half == 2
        ]
        self.assertEqual(len(second_kick_off), 1)
        self.assertEqual(second_kick_off[0].team, HOME)
        self.assertEqual(match.half, 2)
        self.assertLess(match.clock_seconds, 1.0)
        self.assertEqual(match.home_attacks_right, not first_half_right)
        self.assertEqual(kick_off_violations(match.world, HOME), [])

    def test_half_time_break_holds_until_continued(self) -> None:
        """With the break on, the match waits at half time for the view."""
        match = Match(use_coin_toss=False, half_seconds=3.0, half_time_break=True)
        _run_until(match, "half_time")
        self.assertTrue(match.at_half_time)
        self.assertEqual(match.half, 1)
        self.assertEqual(match.match_clock_seconds, 3.0)
        board = [body.position for body in [*match.world.pieces, match.world.ball]]
        right = match.home_attacks_right
        for _ in range(120):
            self.assertEqual(match.update(STEP, wall_seconds=STEP), [])
        self.assertEqual(
            [body.position for body in [*match.world.pieces, match.world.ball]],
            board,
        )
        self.assertEqual(match.match_clock_seconds, 3.0)
        events = match.start_second_half()
        self.assertEqual([event.kind for event in events], ["kick_off"])
        self.assertEqual(events[0].team, AWAY)
        self.assertEqual(events[0].half, 2)
        self.assertFalse(match.at_half_time)
        self.assertEqual(match.half, 2)
        self.assertEqual(match.home_attacks_right, not right)
        self.assertEqual(kick_off_violations(match.world, AWAY), [])
        with self.assertRaises(RuntimeError):
            match.start_second_half()

    def test_break_off_goes_straight_on(self) -> None:
        """Headless (the default) there is no break."""
        match = Match(use_coin_toss=False, half_seconds=3.0)
        self.assertFalse(match.half_time_break)
        _run_until(match, "half_time")
        self.assertFalse(match.at_half_time)
        self.assertEqual(match.half, 2)

    def test_background_planning_is_passed_on_and_closed(self) -> None:
        """The match's setting reaches the controller; close is repeatable."""
        self.assertFalse(Match().controller.background_planning)
        match = Match(background_planning=True)
        self.assertTrue(match.controller.background_planning)
        match.update(STEP, wall_seconds=STEP)
        match.close()
        match.close()
        self.assertFalse(match.controller.planning)

    def test_full_time_ends_the_match(self) -> None:
        """After the second half the match is finished and stays still."""
        match = Match(use_coin_toss=False, half_seconds=2.0)
        events = play_match(match)
        self.assertEqual(events[-1].kind, "full_time")
        self.assertTrue(match.finished)
        self.assertEqual(match.remaining_seconds, 0.0)
        ball = match.world.ball.position
        self.assertEqual(match.update(STEP), [])
        self.assertEqual(match.world.ball.position, ball)

    def test_headless_clock_counts_decision_allowances(self) -> None:
        """Headless, a decision adds its fixed allowance to the clock (Q46)."""
        match = Match(use_coin_toss=False)
        match.update(STEP)
        self.assertEqual(match.controller.decision_stats.decisions, 1)
        self.assertAlmostEqual(
            match.clock_seconds, STEP + ATTACK_DECISION_SECONDS
        )

    def test_match_clock_counts_up_through_both_halves(self) -> None:
        """The timer value runs on from the first half into the second."""
        match = Match(use_coin_toss=False, half_seconds=60.0)
        match.update(STEP, wall_seconds=20.0)
        self.assertAlmostEqual(match.match_clock_seconds, 20.0)
        match.half = 2
        match.clock_seconds = 5.0
        self.assertAlmostEqual(match.match_clock_seconds, 65.0)

    def test_view_clock_follows_wall_time(self) -> None:
        """With wall time given, the clock advances by exactly that."""
        match = Match(use_coin_toss=False)
        match.update(STEP, wall_seconds=0.75)
        match.update(STEP, wall_seconds=0.25)
        self.assertAlmostEqual(match.clock_seconds, 1.0)

    def test_headless_step_stops_at_the_end_of_the_half(self) -> None:
        """Play is not stepped past the end of the half before time is up."""
        match = Match(use_coin_toss=False, half_seconds=0.5)
        events = match.update(1.0)
        self.assertLessEqual(match.world.time_s, 0.5 + 1e-9)
        self.assertIn("time_up", [event.kind for event in events])
        self.assertEqual(match.phase, "time_up")
        self.assertEqual(match.clock_seconds, 0.5)

    def test_time_up_plays_out_then_half_time(self) -> None:
        """After time is up, moving play runs out with the clock stopped."""
        match = Match(use_coin_toss=False, half_seconds=0.5)
        events = match.update(1.0)
        self.assertEqual(match.half, 1)
        decisions = match.controller.decision_stats.decisions
        moving_updates = 0
        while match.phase == "time_up":
            events += match.update(STEP)
            moving_updates += 1
            if match.phase == "time_up":
                self.assertEqual(match.clock_seconds, 0.5)
        kinds = [event.kind for event in events if event.kind != "turn"]
        self.assertLess(kinds.index("time_up"), kinds.index("half_time"))
        self.assertGreater(moving_updates, 1)
        self.assertEqual(match.controller.decision_stats.decisions, decisions)
        self.assertEqual(match.half, 2)

    def test_ball_going_in_after_time_up_does_not_count(self) -> None:
        """A shot still moving when time is up does not score (Q50 C)."""
        match = Match(use_coin_toss=False, half_seconds=100.0)
        match.update(STEP)
        for piece in match.world.pieces:
            piece.velocity = Vector2(0.0, 0.0)
        world = match.world
        # 35 mm off centre: past the goalkeeper, inside the post.
        world.ball.position = Vector2(0.95, 0.5 + 35.0 / 800.0)
        world.ball.velocity = Vector2(600.0, 0.0)
        world.last_flick_team = HOME
        world._shot_start_x = 0.95
        match.clock_seconds = match.half_seconds - 1e-6
        events = match.update(STEP)
        self.assertEqual(match.phase, "time_up")
        went_in = False
        while match.phase == "time_up":
            events += match.update(STEP)
            went_in = went_in or match.world.ball_in_net == "away"
        self.assertTrue(went_in)
        self.assertEqual((match.home_score, match.away_score), (0, 0))
        self.assertEqual(match.goals, [])
        self.assertNotIn("goal", [event.kind for event in events])

    def test_controller_stop_hands_the_ball_over(self) -> None:
        """A sequence ending without a goal passes the ball to the other team."""
        match = Match(use_coin_toss=False)
        match.update(STEP)
        match.controller.outcome = TurnEvent("no_plan", HOME)
        events = match.update(STEP)
        hand_overs = [event for event in events if event.kind == "hand_over"]
        self.assertEqual(len(hand_overs), 1)
        self.assertEqual(hand_overs[0].team, AWAY)
        self.assertEqual(match.attacking_team, AWAY)
        self.assertEqual(match.hand_overs, 1)

    def test_seeded_matches_repeat(self) -> None:
        """Two headless matches with the same seed give the same record."""
        first = Match(seed=4, half_seconds=10.0)
        second = Match(seed=4, half_seconds=10.0)
        play_match(first)
        play_match(second)
        self.assertEqual(first.goals, second.goals)
        self.assertEqual(
            [(piece.body_id, piece.position) for piece in first.world.pieces],
            [(piece.body_id, piece.position) for piece in second.world.pieces],
        )

    def test_bad_settings_are_refused(self) -> None:
        """A non-positive half or a negative allowance is an error."""
        with self.assertRaises(ValueError):
            Match(half_seconds=0.0)
        with self.assertRaises(ValueError):
            Match(attack_decision_seconds=-0.1)
        with self.assertRaises(ValueError):
            play_match(Match(half_seconds=1.0), step_seconds=0.0)


if __name__ == "__main__":
    unittest.main()
