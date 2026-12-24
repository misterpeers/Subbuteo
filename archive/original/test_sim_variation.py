"""Tests for seeded flick variation (step 5.6 part 1, Q52, Q61 to Q63, Q88)."""

import unittest
from math import atan2, degrees, hypot
from random import Random
from statistics import mean, pstdev
from unittest.mock import patch

import sim_turns
from sim_ai_brain import block_flick_cap
from sim_ai_defence import SHOT_LINE_CAP_BONUS, ball_near_shooting_area
from sim_ai_flick import distance_between_mm
from sim_match import Match, play_match
from sim_physics import (
    AWAY,
    BALL_RADIUS_MM,
    HOME,
    PIECE_RADIUS_MM,
    PITCH_LENGTH_MM,
    PITCH_WIDTH_MM,
    Vector2,
)
from sim_scenarios import ScenarioResult, random_setup, run_batch, run_scenario
from sim_turns import TurnController
from sim_variation import (
    EQUAL_PLAYER_VARIATION,
    NO_ERROR,
    FlickError,
    FlickVariation,
    apply_flick_error,
    close_range_aim_factor,
    draw_flick_error,
)
from test_sim_turns import STEP_SECONDS, _piece, _run_until_finished, _world


class FixedGaussRandom(Random):
    """A generator whose normal draws always return one value."""

    def __init__(self, value: float) -> None:
        """Remember the value every ``gauss`` call returns.

        Args:
            value: The standard-normal value to return.
        """
        super().__init__(0)
        self.value = value

    def gauss(self, mu: float = 0.0, sigma: float = 1.0) -> float:
        """Return ``mu + value * sigma`` every time."""
        return mu + self.value * sigma


def _comparable(result: ScenarioResult) -> tuple:
    """Return the seeded parts of a scenario result (not the wall times)."""
    return (
        result.outcome,
        result.reason,
        result.flicks,
        result.elapsed_seconds,
        result.planned_decisions,
        result.sampled_decisions,
        result.no_move_decisions,
        result.blocks,
        result.illegal_blocks,
        result.no_blocks,
        result.closing_moves,
    )


class FlickVariationSettingsTests(unittest.TestCase):
    """The variation settings and the drawn errors."""

    def test_defaults_are_the_equal_player_figures(self) -> None:
        """Q77: limits of 1.5 degrees and 4.5%; Q61: spread half the limit."""
        self.assertEqual(EQUAL_PLAYER_VARIATION.aim_limit_deg, 1.5)
        self.assertEqual(EQUAL_PLAYER_VARIATION.strength_limit, 0.045)
        self.assertEqual(EQUAL_PLAYER_VARIATION.spread, 0.5)
        self.assertEqual(EQUAL_PLAYER_VARIATION.close_range_mm, 100.0)

    def test_bad_settings_are_refused(self) -> None:
        """Negative figures, or a strength limit of 100%, are refused."""
        with self.assertRaises(ValueError):
            FlickVariation(aim_limit_deg=-1.0)
        with self.assertRaises(ValueError):
            FlickVariation(spread=-0.1)
        with self.assertRaises(ValueError):
            FlickVariation(strength_limit=1.0)
        with self.assertRaises(ValueError):
            FlickVariation(close_range_mm=-1.0)

    def test_errors_stay_within_the_limits_and_are_bell_shaped(self) -> None:
        """Errors never pass the limit; most are well inside it."""
        rng = Random("test")
        errors = [draw_flick_error(EQUAL_PLAYER_VARIATION, rng) for _ in range(4000)]
        aims = [error.aim_deg for error in errors]
        factors = [error.strength_factor for error in errors]
        aim_limit = EQUAL_PLAYER_VARIATION.aim_limit_deg
        strength_limit = EQUAL_PLAYER_VARIATION.strength_limit
        self.assertLessEqual(max(abs(aim) for aim in aims), aim_limit)
        self.assertLessEqual(
            max(abs(factor - 1.0) for factor in factors), strength_limit + 1e-12
        )
        self.assertAlmostEqual(mean(aims), 0.0, delta=0.05 * aim_limit)
        # A normal with sigma half the limit, cut at the limit, has a
        # deviation of about 0.44 of the limit; an even spread would give
        # about 0.58 of it.
        self.assertAlmostEqual(pstdev(aims), 0.44 * aim_limit, delta=0.04 * aim_limit)
        inside_half = sum(abs(aim) <= aim_limit / 2 for aim in aims) / len(aims)
        self.assertGreater(inside_half, 0.6)

    def test_same_seed_gives_the_same_errors(self) -> None:
        """A seeded generator replays the same errors."""
        first = [draw_flick_error(EQUAL_PLAYER_VARIATION, Random(7)) for _ in range(3)]
        second = [draw_flick_error(EQUAL_PLAYER_VARIATION, Random(7)) for _ in range(3)]
        self.assertEqual(first, second)
        self.assertNotEqual(
            draw_flick_error(EQUAL_PLAYER_VARIATION, Random(7)),
            draw_flick_error(EQUAL_PLAYER_VARIATION, Random(8)),
        )

    def test_zero_limits_give_no_error(self) -> None:
        """With zero limits the error is exactly none."""
        error = draw_flick_error(FlickVariation(0.0, 0.0), Random(1))
        self.assertEqual(error, NO_ERROR)


class ApplyFlickErrorTests(unittest.TestCase):
    """Turning the aim and scaling the strength."""

    def test_no_error_keeps_the_flick(self) -> None:
        """A zero error plays the planned flick exactly."""
        target, strength = apply_flick_error(
            Vector2(0.3, 0.4), Vector2(0.5, 0.6), 0.4, NO_ERROR
        )
        self.assertAlmostEqual(target.x, 0.5)
        self.assertAlmostEqual(target.y, 0.6)
        self.assertEqual(strength, 0.4)

    def test_aim_turns_about_the_piece_in_millimetres(self) -> None:
        """The target turns by the aim error and keeps its distance."""
        origin = Vector2(0.5, 0.5)
        target, _ = apply_flick_error(
            origin, Vector2(0.6, 0.5), 0.5, FlickError(aim_deg=90.0)
        )
        self.assertAlmostEqual(target.x, 0.5)
        self.assertAlmostEqual(target.y, 0.5 + 120.0 / PITCH_WIDTH_MM)

        target, _ = apply_flick_error(
            origin, Vector2(0.6, 0.55), 0.5, FlickError(aim_deg=1.0)
        )
        dx = (target.x - origin.x) * PITCH_LENGTH_MM
        dy = (target.y - origin.y) * PITCH_WIDTH_MM
        self.assertAlmostEqual(hypot(dx, dy), hypot(120.0, 40.0))
        self.assertAlmostEqual(degrees(atan2(dy, dx)), degrees(atan2(40.0, 120.0)) + 1.0)

    def test_strength_is_scaled_and_capped(self) -> None:
        """The strength scales, but never passes the cap or 1.0."""
        _, strength = apply_flick_error(
            Vector2(0.5, 0.5), Vector2(0.6, 0.5), 0.5, FlickError(strength_factor=1.02)
        )
        self.assertAlmostEqual(strength, 0.51)
        _, strength = apply_flick_error(
            Vector2(0.5, 0.5),
            Vector2(0.6, 0.5),
            0.3,
            FlickError(strength_factor=1.03),
            max_strength=0.3,
        )
        self.assertEqual(strength, 0.3)
        _, strength = apply_flick_error(
            Vector2(0.5, 0.5), Vector2(0.6, 0.5), 0.99, FlickError(strength_factor=1.03)
        )
        self.assertEqual(strength, 1.0)


class CloseRangeAimTests(unittest.TestCase):
    """Q88 C: a flick at the ball from close has a smaller aim error."""

    def test_factor_grows_with_distance_up_to_the_close_range(self) -> None:
        """The factor is distance over the close range, at most 1."""
        variation = FlickVariation()
        self.assertAlmostEqual(close_range_aim_factor(variation, 20.25), 0.2025)
        self.assertAlmostEqual(close_range_aim_factor(variation, 50.0), 0.5)
        self.assertEqual(close_range_aim_factor(variation, 100.0), 1.0)
        self.assertEqual(close_range_aim_factor(variation, 300.0), 1.0)
        off = FlickVariation(close_range_mm=0.0)
        self.assertEqual(close_range_aim_factor(off, 20.25), 1.0)

    def _first_flick_error(self, gap_mm: float, variation: FlickVariation):
        """Return the error of the first flick by a piece at a distance.

        Args:
            gap_mm: Centre-to-centre distance from the piece to the ball,
                along the pitch.
            variation: The flick variation to use.

        Returns:
            FlickError: The error the ``flick`` event carries.
        """
        controller = TurnController(
            _world(
                [_piece("home-1", HOME, Vector2(0.5 - gap_mm / PITCH_LENGTH_MM, 0.5))],
                Vector2(0.5, 0.5),
            ),
            HOME,
            flick_delay_seconds=0.0,
            flick_variation=variation,
            flick_rng=FixedGaussRandom(1.0),
        )
        flick = next(
            event
            for event in controller.update(STEP_SECONDS)
            if event.kind == "flick"
        )
        return flick.error

    def test_attacking_flick_close_to_the_ball_is_more_precise(self) -> None:
        """Touching distance scales the aim error; far away it is full.

        A fixed draw of one standard deviation gives 0.75 degrees of aim
        (half the 1.5 degree limit). The strength error is unchanged.
        """
        near = self._first_flick_error(25.0, EQUAL_PLAYER_VARIATION)
        far = self._first_flick_error(250.0, EQUAL_PLAYER_VARIATION)
        self.assertAlmostEqual(far.aim_deg, 0.75, places=6)
        self.assertAlmostEqual(near.aim_deg, 0.75 * 0.25, places=3)
        self.assertEqual(near.strength_factor, far.strength_factor)
        off = self._first_flick_error(25.0, FlickVariation(close_range_mm=0.0))
        self.assertAlmostEqual(off.aim_deg, 0.75, places=6)


class ControllerVariationTests(unittest.TestCase):
    """The turn controller applies the error to real flicks only."""

    def test_zero_variation_matches_no_variation(self) -> None:
        """Variation with zero limits gives the same seeded results as none."""
        for seed in (0, 2, 7):
            setup = random_setup(seed, HOME, 3, 0, 2)
            exact = run_scenario(setup)
            zero = run_scenario(
                setup,
                flick_variation=FlickVariation(0.0, 0.0),
                flick_rng=Random(seed),
            )
            self.assertEqual(_comparable(exact), _comparable(zero))

    def test_same_seed_replays_and_events_carry_the_error(self) -> None:
        """A seed replays the attack; each real flick records its error."""
        setup = random_setup(3, HOME, 3, 0, 2)
        results = [
            run_scenario(
                setup,
                flick_variation=EQUAL_PLAYER_VARIATION,
                flick_rng=Random("flicks:3"),
            )
            for _ in range(2)
        ]
        self.assertEqual(_comparable(results[0]), _comparable(results[1]))

        controller = TurnController(
            _world(
                [
                    _piece("home-1", HOME, Vector2(0.45, 0.5)),
                    _piece("home-2", HOME, Vector2(0.4, 0.3)),
                ],
                Vector2(0.5, 0.5),
            ),
            HOME,
            flick_delay_seconds=0.0,
            flick_variation=EQUAL_PLAYER_VARIATION,
            flick_rng=Random(1),
        )
        flicks = [
            event
            for event in controller.update(STEP_SECONDS)
            if event.kind == "flick"
        ]
        self.assertIsNotNone(flicks[0].error)
        self.assertNotEqual(flicks[0].error, NO_ERROR)

    def test_no_variation_records_no_error(self) -> None:
        """Without variation the events carry no error."""
        controller = TurnController(
            _world([_piece("home-1", HOME, Vector2(0.45, 0.5))], Vector2(0.5, 0.5)),
            HOME,
            flick_delay_seconds=0.0,
        )
        flicks = [
            event
            for event in controller.update(STEP_SECONDS)
            if event.kind == "flick"
        ]
        self.assertIsNone(flicks[0].error)

    def test_varied_block_flicks_stay_within_their_cap(self) -> None:
        """Q62: an error never takes a block-flick above its strength cap.

        A shot-line move near goal may use the cap plus the shot-line bonus
        (Q82); every other block-flick stays within the usual cap.
        """
        applied: list[tuple[float, float]] = []
        real_apply = sim_turns.apply_block_flick

        def recording_apply(world, plan):
            piece = next(body for body in world.pieces if body.body_id == plan.piece_id)
            cap = block_flick_cap(
                distance_between_mm(piece.position, world.ball.position)
            )
            if plan.route.kind == "shot" and ball_near_shooting_area(
                world.ball.position, piece.team
            ):
                cap = min(1.0, cap + SHOT_LINE_CAP_BONUS)
            applied.append((plan.strength, cap))
            return real_apply(world, plan)

        variation = FlickVariation(aim_limit_deg=0.0, strength_limit=0.5, spread=1.0)
        with patch.object(sim_turns, "apply_block_flick", recording_apply):
            for seed in range(4):
                run_scenario(
                    random_setup(seed, HOME, 3, 0, 2),
                    flick_variation=variation,
                    flick_rng=FixedGaussRandom(0.45),
                )
        self.assertTrue(applied)
        for strength, cap in applied:
            self.assertLessEqual(strength, cap + 1e-9)

    def test_a_weak_kick_off_falls_short_and_loses_the_ball(self) -> None:
        """Q62: the kick-off varies too, and a short one loses possession."""
        gap = (BALL_RADIUS_MM + PIECE_RADIUS_MM + 2.0) / PITCH_LENGTH_MM
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.25, 0.15)),
                _piece("home-2", HOME, Vector2(0.5 - gap, 0.5)),
                _piece("home-3", HOME, Vector2(0.25, 0.85)),
                _piece("away-1", AWAY, Vector2(0.75, 0.15)),
            ],
            Vector2(0.5, 0.5),
        )
        controller = TurnController(
            world,
            HOME,
            flick_delay_seconds=0.0,
            flick_variation=FlickVariation(
                aim_limit_deg=0.0, strength_limit=0.9, spread=1.0
            ),
            flick_rng=FixedGaussRandom(-0.7),
        )
        controller.reset(HOME, kick_off_piece_id="home-2")

        events = _run_until_finished(controller)

        # The strength is cut to 37%: the taker reaches the ball, but the
        # ball stops short of the opponent's half.
        losses = [event for event in events if event.kind == "possession_lost"]
        self.assertEqual(losses[0].reason, "kick_off")
        self.assertEqual(controller.flicks_taken, 1)


class MatchVariationTests(unittest.TestCase):
    """The match owns a seeded generator (Q63)."""

    @staticmethod
    def _play(seed: int, variation: FlickVariation | None = EQUAL_PLAYER_VARIATION) -> tuple:
        """Play a short match and return what identifies its course."""
        match = Match(
            seed=seed,
            use_coin_toss=False,
            half_seconds=8.0,
            flick_variation=variation,
        )
        events = play_match(match)
        ball = match.world.ball.position
        return (
            match.home_score,
            match.away_score,
            len(events),
            round(ball.x, 9),
            round(ball.y, 9),
        )

    def test_variation_is_on_by_default_and_seeded(self) -> None:
        """The same seed replays the match; another seed, or none, differs."""
        self.assertIs(Match(seed=1).flick_variation, EQUAL_PLAYER_VARIATION)
        first = self._play(1)
        self.assertEqual(first, self._play(1))
        self.assertNotEqual(first, self._play(1, None))
        self.assertNotEqual(first, self._play(2))


class HarnessVariationTests(unittest.TestCase):
    """The attack harness keeps variation off unless asked (Q63)."""

    def test_variation_is_off_by_default(self) -> None:
        """Without the option, results are those of exact flicks."""
        default = run_batch(2, seed=0, defender_count=2)
        explicit = run_batch(2, seed=0, defender_count=2, flick_variation=None)
        for seed in (0, 1):
            self.assertEqual(
                _comparable(default.results[seed]),
                _comparable(explicit.results[seed]),
            )

    def test_variation_option_is_seeded(self) -> None:
        """With variation, the same seeds give the same results."""
        runs = [
            run_batch(2, seed=0, defender_count=2, flick_variation=EQUAL_PLAYER_VARIATION)
            for _ in range(2)
        ]
        for seed in (0, 1):
            self.assertEqual(
                _comparable(runs[0].results[seed]),
                _comparable(runs[1].results[seed]),
            )


if __name__ == "__main__":
    unittest.main()
