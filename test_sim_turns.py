"""Focused tests for the headless attacking turn controller."""

import time
import unittest
from concurrent.futures import Executor, Future
from unittest.mock import patch

from sim_ai_brain import FlickPlan
from sim_physics import (
    AWAY,
    BALL_RADIUS_MM,
    HOME,
    PIECE_RADIUS_MM,
    Body,
    PhysicsWorld,
    Vector2,
    PIECE_MASS,
    BALL_MASS,
)
from sim_scenarios import build_world, random_setup
from sim_turns import TurnController

STEP_SECONDS = 1.0 / 60.0
MAX_UPDATES = 60 * 120


def _piece(body_id: str, team: str, position: Vector2) -> Body:
    """Create a movable player piece for a test world."""
    return Body(
        body_id=body_id,
        position=position,
        radius_mm=PIECE_RADIUS_MM,
        mass=PIECE_MASS,
        team=team,
    )


def _world(pieces: list[Body], ball_position: Vector2) -> PhysicsWorld:
    """Create a world containing the given pieces and a ball."""
    ball = Body(
        body_id="ball",
        position=ball_position,
        radius_mm=BALL_RADIUS_MM,
        mass=BALL_MASS,
        kind="ball",
    )
    return PhysicsWorld(pieces, ball)


def _run_until_finished(controller: TurnController) -> list:
    """Update a controller until it records an outcome; return all events."""
    events = []
    for _ in range(MAX_UPDATES):
        events.extend(controller.update(STEP_SECONDS))
        if controller.finished:
            return events
    raise AssertionError("The controller did not finish.")


class TurnControllerTests(unittest.TestCase):
    """Check flick sequencing, possession handling, and attack direction."""

    def test_eligible_shot_scores_and_ends_the_sequence(self) -> None:
        """A piece in range of a clear goal shoots and the goal ends play."""
        world = _world(
            [_piece("home-1", HOME, Vector2(0.82, 0.5))],
            Vector2(0.85, 0.5),
        )
        controller = TurnController(world, HOME, flick_delay_seconds=0.0)

        events = _run_until_finished(controller)

        self.assertEqual(events[0].kind, "flick")
        self.assertEqual(events[0].plan.action, "shot")
        self.assertEqual(controller.outcome.kind, "goal")
        self.assertEqual(controller.outcome.team, HOME)
        self.assertEqual(world.home_score, 1)

    def test_away_team_attacks_toward_decreasing_x(self) -> None:
        """The away team's planned flick moves the ball toward X = 0."""
        world = _world(
            [_piece("away-1", AWAY, Vector2(0.18, 0.5))],
            Vector2(0.15, 0.5),
        )
        controller = TurnController(world, AWAY, flick_delay_seconds=0.0)

        events = _run_until_finished(controller)

        self.assertEqual(events[0].plan.action, "shot")
        self.assertLess(events[0].plan.ball_target.x, 0.15)
        self.assertEqual(controller.outcome.kind, "goal")
        self.assertEqual(controller.outcome.team, AWAY)
        self.assertEqual(world.away_score, 1)

    def test_a_flick_that_misses_the_ball_loses_possession(self) -> None:
        """A flick without ball contact ends the attack as a missed flick."""
        world = _world(
            [_piece("home-1", HOME, Vector2(0.4, 0.5))],
            Vector2(0.6, 0.5),
        )
        controller = TurnController(
            world,
            HOME,
            flick_delay_seconds=0.0,
            verify_flicks=False,
        )
        miss = FlickPlan(
            piece_target=Vector2(0.4, 0.9),
            ball_target=Vector2(0.6, 0.5),
            strength=0.2,
            flicking_piece_id="home-1",
        )

        with patch("sim_turns.plan_team_flick", return_value=miss):
            _run_until_finished(controller)

        self.assertEqual(controller.outcome.kind, "possession_lost")
        self.assertEqual(controller.outcome.reason, "missed_flick")
        self.assertEqual(controller.outcome.team, HOME)

    def test_ball_contact_with_an_opposing_piece_loses_possession(self) -> None:
        """The ball striking an opposing piece hands the ball over."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.4, 0.5)),
                _piece("away-1", AWAY, Vector2(0.55, 0.5)),
            ],
            Vector2(0.45, 0.5),
        )
        controller = TurnController(
            world,
            HOME,
            flick_delay_seconds=0.0,
            verify_flicks=False,
        )
        long_pass = FlickPlan(
            piece_target=Vector2(0.45, 0.5),
            ball_target=Vector2(0.6, 0.5),
            strength=0.6,
            flicking_piece_id="home-1",
        )

        with patch("sim_turns.plan_team_flick", return_value=long_pass):
            _run_until_finished(controller)

        self.assertEqual(controller.outcome.kind, "possession_lost")
        self.assertEqual(controller.outcome.reason, "opponent_contact")

    def _forced_flick_outcome(
        self,
        pieces: list[Body],
        ball_position: Vector2,
        plan: FlickPlan,
    ) -> TurnController:
        """Play one forced, unverified flick and return the finished controller.

        Args:
            pieces: Pieces of the test world.
            ball_position: Normalized ball position.
            plan: The flick the planner is made to return.

        Returns:
            TurnController: The controller after the attack has ended.
        """
        world = _world(pieces, ball_position)
        controller = TurnController(
            world, HOME, flick_delay_seconds=0.0, verify_flicks=False
        )
        with patch("sim_turns.plan_team_flick", return_value=plan):
            _run_until_finished(controller)
        return controller

    def test_hitting_an_opposing_piece_before_the_ball_is_a_foul(self) -> None:
        """Illegal contact ends the attack with that reason."""
        controller = self._forced_flick_outcome(
            [
                _piece("home-1", HOME, Vector2(0.40, 0.5)),
                _piece("away-1", AWAY, Vector2(0.45, 0.5)),
            ],
            Vector2(0.60, 0.5),
            FlickPlan(
                piece_target=Vector2(0.60, 0.5),
                ball_target=Vector2(0.7, 0.5),
                strength=0.5,
                flicking_piece_id="home-1",
            ),
        )

        self.assertEqual(controller.outcome.kind, "possession_lost")
        self.assertEqual(controller.outcome.reason, "illegal_contact")

    def test_hitting_a_teammate_before_the_ball_is_a_foul(self) -> None:
        """Teammate contact ends the attack with that reason."""
        controller = self._forced_flick_outcome(
            [
                _piece("home-1", HOME, Vector2(0.40, 0.5)),
                _piece("home-2", HOME, Vector2(0.45, 0.5)),
            ],
            Vector2(0.60, 0.5),
            FlickPlan(
                piece_target=Vector2(0.60, 0.5),
                ball_target=Vector2(0.7, 0.5),
                strength=0.5,
                flicking_piece_id="home-1",
            ),
        )

        self.assertEqual(controller.outcome.reason, "teammate_contact")

    def _smash_pieces(self) -> tuple[list[Body], Vector2]:
        """Return a flicker, the ball and two defenders just beyond the ball."""
        defender_x = 0.6 + 30.0 / 1200.0
        return (
            [
                _piece("home-1", HOME, Vector2(0.6 - 21.0 / 1200.0, 0.5)),
                _piece("away-1", AWAY, Vector2(defender_x, 0.5 - 10.0 / 800.0)),
                _piece("away-2", AWAY, Vector2(defender_x, 0.5 + 10.0 / 800.0)),
            ],
            Vector2(0.6, 0.5),
        )

    def test_smashing_through_two_defenders_is_a_foul(self) -> None:
        """A non-shot that knocks two defenders away is ruled as smashing."""
        pieces, ball = self._smash_pieces()
        controller = self._forced_flick_outcome(
            pieces,
            ball,
            FlickPlan(
                piece_target=ball,
                ball_target=Vector2(0.7, 0.5),
                strength=0.8,
                flicking_piece_id="home-1",
            ),
        )

        self.assertEqual(controller.outcome.reason, "smashing")

    def test_a_planned_shot_through_defenders_is_not_smashing(self) -> None:
        """The same flick planned as a shot is only an opponent contact."""
        pieces, ball = self._smash_pieces()
        controller = self._forced_flick_outcome(
            pieces,
            ball,
            FlickPlan(
                piece_target=ball,
                ball_target=Vector2(1.02, 0.5),
                strength=0.8,
                action="shot",
                flicking_piece_id="home-1",
            ),
        )

        self.assertEqual(controller.outcome.reason, "opponent_contact")

    def _defended_world(self) -> PhysicsWorld:
        """Return three home attackers around a midfield ball and two defenders.

        One defender stands close enough to the shot line to block it within
        its strength cap.

        Returns:
            PhysicsWorld: The world.
        """
        return _world(
            [
                _piece("home-1", HOME, Vector2(0.47, 0.5)),
                _piece("home-2", HOME, Vector2(0.40, 0.3)),
                _piece("home-3", HOME, Vector2(0.40, 0.7)),
                _piece("away-1", AWAY, Vector2(0.80, 0.45)),
                _piece("away-2", AWAY, Vector2(0.80, 0.67)),
            ],
            Vector2(0.5, 0.5),
        )

    def _run_until(self, controller, kinds, limit=MAX_UPDATES):
        """Update until an event of one of the kinds occurs; return all events.

        Args:
            controller: The controller to update.
            kinds: Event kinds to stop at.
            limit: Most updates to run.

        Returns:
            list: Every event produced, the stopping one last.
        """
        events = []
        for _ in range(limit):
            new = controller.update(STEP_SECONDS)
            events.extend(new)
            if any(event.kind in kinds for event in new) or controller.finished:
                return events
        raise AssertionError(f"No event of kinds {kinds}.")

    def test_defender_block_flicks_after_a_kept_flick(self) -> None:
        """After a legal attacking flick the defender moves one piece."""
        world = self._defended_world()
        controller = TurnController(world, HOME, flick_delay_seconds=0.0)
        starts = {p.body_id: p.position for p in world.pieces}

        events = self._run_until(controller, {"block_flick"})

        self.assertEqual(
            [event.kind for event in events if event.kind != "pass_received"],
            ["flick", "block_flick"],
        )
        block_event = events[-1]
        self.assertEqual(block_event.team, AWAY)
        self.assertTrue(block_event.piece_id.startswith("away"))

        after = self._run_until(controller, {"flick"})
        moved = next(p for p in world.pieces if p.body_id == block_event.piece_id)
        self.assertNotEqual(moved.position, starts[block_event.piece_id])
        self.assertNotIn("block_illegal", [event.kind for event in after])
        self.assertEqual(after[-1].team, HOME)
        self.assertEqual(world.possession, HOME)
        self.assertEqual(controller.block_stats.planned, 1)

    def test_response_window_and_blocking_piece_are_reported(self) -> None:
        """The window is open after a kept flick; the mover is named in motion."""
        world = self._defended_world()
        controller = TurnController(world, HOME, flick_delay_seconds=0.0)
        self.assertFalse(controller.response_window_open)
        self.assertIsNone(controller.blocking_piece_id)

        window_seen = False
        block_event = None
        for _ in range(MAX_UPDATES):
            events = controller.update(STEP_SECONDS)
            if controller.response_window_open:
                window_seen = True
                self.assertGreater(controller.delay_remaining, 0.0)
            block_event = next(
                (event for event in events if event.kind == "block_flick"),
                None,
            )
            if block_event is not None:
                break
        self.assertTrue(window_seen)
        self.assertIsNotNone(block_event)
        self.assertFalse(controller.response_window_open)
        self.assertEqual(controller.blocking_piece_id, block_event.piece_id)

        self._run_until(controller, {"flick"})
        self.assertIsNone(controller.blocking_piece_id)

    def test_illegal_block_is_undone_and_attacking_touches_reset(self) -> None:
        """A block into the ball is undone and every attacking count reset."""
        world = self._defended_world()
        controller = TurnController(world, HOME, flick_delay_seconds=0.0)

        def into_the_ball(world, defending_team, attacking_team, last_touch_id):
            """Return a full-strength block-flick aimed at the ball."""
            from sim_ai_defence import BlockPlan, BlockRoute

            ball = world.ball.position
            return BlockPlan(
                "away-1", ball, 1.0, BlockRoute("shot", ball, Vector2(1.0, 0.5))
            )

        with patch("sim_turns.plan_defender_block", side_effect=into_the_ball):
            events = self._run_until(controller, {"block_flick"})
            before = {p.body_id: p.position for p in (*world.pieces, world.ball)}
            self.assertGreater(sum(controller.touch_counts.values()), 0)
            events += self._run_until(controller, {"block_illegal"})

        self.assertEqual(events[-1].kind, "block_illegal")
        after = {p.body_id: p.position for p in (*world.pieces, world.ball)}
        self.assertEqual(after, before)
        self.assertTrue(
            all(controller.touch_counts[p.body_id] == 0
                for p in controller.attacking_pieces())
        )
        self.assertEqual(world.possession, HOME)
        self.assertFalse(controller.finished)

    def test_no_legal_block_means_the_defender_does_not_move(self) -> None:
        """With no legal block, a block_none event is reported and play goes on."""
        world = self._defended_world()
        controller = TurnController(world, HOME, flick_delay_seconds=0.0)

        with patch("sim_turns.plan_defender_block", return_value=None):
            events = self._run_until(controller, {"block_none"})
            events += self._run_until(controller, {"flick"})

        self.assertIn("block_none", [event.kind for event in events])
        self.assertEqual(events[-1].kind, "flick")
        self.assertEqual(controller.block_stats.none, 1)

    def test_defender_can_be_switched_off(self) -> None:
        """With the response off, opposing pieces never move by themselves."""
        world = self._defended_world()
        controller = TurnController(
            world, HOME, flick_delay_seconds=0.0, defender_responds=False
        )

        events = self._run_until(controller, {"flick"})
        events += self._run_until(controller, {"flick"})

        self.assertFalse(
            any(event.kind.startswith("block") for event in events)
        )
        self.assertEqual(controller.block_stats.decisions, 0)

    def test_stuck_attacker_moves_a_piece_then_loses_possession(self) -> None:
        """No legal flick: a block-flick style move, then possession changes."""
        world = self._defended_world()
        world.pieces[1].position = Vector2(0.66, 0.43)
        controller = TurnController(world, HOME, flick_delay_seconds=0.0)

        with patch("sim_turns.plan_verified_team_flick", return_value=None), \
                patch("sim_turns.plan_last_resort_flick", return_value=None):
            events = _run_until_finished(controller)

        kinds = [event.kind for event in events]
        self.assertEqual(kinds, ["stuck_move", "possession_lost"])
        self.assertEqual(events[0].team, HOME)
        self.assertEqual(controller.outcome.reason, "stuck")

    def test_stuck_attacker_without_a_legal_move_loses_possession(self) -> None:
        """No flick and no legal move: possession changes straight away."""
        world = self._defended_world()
        controller = TurnController(world, HOME, flick_delay_seconds=0.0)

        with patch("sim_turns.plan_verified_team_flick", return_value=None), \
                patch("sim_turns.plan_last_resort_flick", return_value=None), \
                patch("sim_turns.plan_stuck_attacker_move", return_value=None), \
                patch("sim_turns.plan_approach_move", return_value=None), \
                patch("sim_turns.plan_make_way", return_value=None):
            events = _run_until_finished(controller)

        self.assertEqual([event.kind for event in events], ["possession_lost"])
        self.assertEqual(controller.outcome.reason, "stuck")

    def test_no_safe_flick_plays_a_last_resort_flick(self) -> None:
        """Q65: with no flick that keeps the ball, one that touches it is played."""
        world = self._defended_world()
        controller = TurnController(world, HOME, flick_delay_seconds=0.0)

        with patch("sim_turns.plan_verified_team_flick", return_value=None):
            events = controller.update(STEP_SECONDS)

        self.assertEqual(events[0].kind, "flick")
        self.assertEqual(controller.decision_stats.last_resort, 1)
        self.assertNotIn("stuck_move", [event.kind for event in events])

    def test_without_a_defence_there_is_no_last_resort(self) -> None:
        """With no responding defence the attack still ends ``no_plan``."""
        world = self._defended_world()
        controller = TurnController(
            world, HOME, flick_delay_seconds=0.0, defender_responds=False
        )

        with patch("sim_turns.plan_verified_team_flick", return_value=None):
            events = _run_until_finished(controller)

        self.assertEqual([event.kind for event in events], ["no_plan"])
        self.assertEqual(controller.decision_stats.last_resort, 0)

    def test_hand_over_gives_the_attack_to_the_opposing_team(self) -> None:
        """With hand-over enabled, a lost ball starts the other team's attack."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.4, 0.5)),
                _piece("away-1", AWAY, Vector2(0.8, 0.5)),
            ],
            Vector2(0.6, 0.5),
        )
        controller = TurnController(
            world,
            HOME,
            flick_delay_seconds=0.0,
            hand_over_on_loss=True,
            verify_flicks=False,
        )
        miss = FlickPlan(
            piece_target=Vector2(0.4, 0.9),
            ball_target=Vector2(0.6, 0.5),
            strength=0.2,
            flicking_piece_id="home-1",
        )

        events = []
        with patch("sim_turns.plan_team_flick", return_value=miss):
            for _ in range(MAX_UPDATES):
                events.extend(controller.update(STEP_SECONDS))
                if any(event.kind == "possession_lost" for event in events):
                    break

        self.assertFalse(controller.finished)
        self.assertEqual(controller.attacking_team, AWAY)
        self.assertEqual(world.possession, AWAY)
        self.assertEqual(
            [piece.body_id for piece in controller.attacking_pieces()],
            ["away-1"],
        )
        self.assertTrue(all(count == 0 for count in controller.touch_counts.values()))

    def test_no_piece_ever_exceeds_three_consecutive_touches(self) -> None:
        """The controller never plans a fourth consecutive touch."""
        for seed in range(4):
            with self.subTest(seed=seed):
                setup = random_setup(seed)
                controller = TurnController(
                    build_world(setup),
                    setup.team,
                    flick_delay_seconds=0.0,
                )
                for _ in range(MAX_UPDATES):
                    controller.update(STEP_SECONDS)
                    self.assertLessEqual(
                        max(controller.touch_counts.values()),
                        3,
                    )
                    if controller.finished:
                        break

    def test_decision_stats_count_each_decision_by_source(self) -> None:
        """Every flick decision is timed and attributed to a source."""
        world = _world(
            [_piece("home-1", HOME, Vector2(0.82, 0.5))],
            Vector2(0.85, 0.5),
        )
        controller = TurnController(world, HOME, flick_delay_seconds=0.0)

        _run_until_finished(controller)

        stats = controller.decision_stats
        self.assertEqual(stats.decisions, 1)
        self.assertEqual(stats.planned, 1)
        self.assertEqual(stats.sampled + stats.none, 0)
        self.assertGreaterEqual(stats.durations_seconds[0], 0.0)

    def test_decision_stats_count_a_decision_with_no_move(self) -> None:
        """A decision that finds nothing is recorded as no move."""
        world = _world(
            [_piece("home-1", HOME, Vector2(0.05, 0.5))],
            Vector2(0.7, 0.5),
        )
        controller = TurnController(world, HOME, flick_delay_seconds=0.0)

        _run_until_finished(controller)

        self.assertEqual(controller.outcome.kind, "no_plan")
        self.assertEqual(controller.decision_stats.none, 1)

    def test_ball_stops_record_each_decision_and_clear_on_reset(self) -> None:
        """The controller remembers where the ball stood before each flick."""
        setup = random_setup(0)
        controller = TurnController(
            build_world(setup),
            setup.team,
            flick_delay_seconds=0.0,
        )
        for _ in range(MAX_UPDATES):
            controller.update(STEP_SECONDS)
            if controller.flicks_taken >= 2 or controller.finished:
                break

        self.assertGreaterEqual(len(controller.ball_stops), 2)
        self.assertEqual(controller.ball_stops[0], setup.ball_position)
        controller.reset()
        self.assertEqual(controller.ball_stops, [])

    def test_unknown_team_is_rejected(self) -> None:
        """A controller can only be created for a known team."""
        world = _world([], Vector2(0.5, 0.5))
        with self.assertRaises(ValueError):
            TurnController(world, "neutral")


class KickOffControllerTests(unittest.TestCase):
    """The controller's kick-off flick (Q55)."""

    def _kick_off_world(self) -> PhysicsWorld:
        """Return a world with a home taker 2 mm behind a centre-spot ball."""
        gap = (BALL_RADIUS_MM + PIECE_RADIUS_MM + 2.0) / 1200.0
        return _world(
            [
                _piece("home-1", HOME, Vector2(0.25, 0.15)),
                _piece("home-2", HOME, Vector2(0.5 - gap, 0.5)),
                _piece("home-3", HOME, Vector2(0.25, 0.85)),
            ],
            Vector2(0.5, 0.5),
        )

    def test_taker_plays_the_kick_off_once(self) -> None:
        """The first flick is the taker's; afterwards play is normal."""
        world = self._kick_off_world()
        controller = TurnController(world, HOME, flick_delay_seconds=0.0)
        controller.reset(HOME, kick_off_piece_id="home-2")
        self.assertEqual(controller.active_piece_id, "home-2")

        events = controller.update(STEP_SECONDS)

        flicks = [event for event in events if event.kind == "flick"]
        self.assertEqual(flicks[0].piece_id, "home-2")
        self.assertIsNone(controller.kick_off_piece_id)
        self.assertEqual(controller.touch_counts["home-2"], 1)

    def test_ball_left_in_own_half_loses_possession(self) -> None:
        """If the kick-off does not end wholly in the opponent's half, the ball goes over."""
        world = self._kick_off_world()
        world.pieces.append(_piece("away-1", AWAY, Vector2(0.75, 0.15)))
        controller = TurnController(
            world, HOME, flick_delay_seconds=0.0, hand_over_on_loss=False
        )
        controller.reset(HOME, kick_off_piece_id="home-2")
        controller.update(STEP_SECONDS)
        for _ in range(MAX_UPDATES):
            if "home-2" in world.last_ball_contacts:
                break
            controller.update(STEP_SECONDS)
        world.ball.position = Vector2(0.45, 0.3)
        world.ball.velocity = Vector2(0.0, 0.0)

        events = _run_until_finished(controller)

        losses = [event for event in events if event.kind == "possession_lost"]
        self.assertEqual(losses[0].reason, "kick_off")
        self.assertEqual(controller.outcome.reason, "kick_off")

    def test_ordinary_reset_has_no_kick_off(self) -> None:
        """Without a taker, nothing restricts the next flick."""
        controller = TurnController(self._kick_off_world(), HOME)
        self.assertIsNone(controller.kick_off_piece_id)


class ManualExecutor(Executor):
    """A worker that runs submitted jobs only when the test says so."""

    def __init__(self) -> None:
        """Start with no jobs."""
        self.jobs: list = []

    def submit(self, fn, /, *args, **kwargs) -> Future:
        """Queue a job and return its future, not yet run."""
        future: Future = Future()
        self.jobs.append((future, fn, args, kwargs))
        return future

    def run_all(self) -> int:
        """Run every queued job that was not cancelled; return how many ran."""
        ran = 0
        while self.jobs:
            future, fn, args, kwargs = self.jobs.pop(0)
            if future.set_running_or_notify_cancel():
                future.set_result(fn(*args, **kwargs))
                ran += 1
        return ran


def _signature(events: list) -> list[tuple]:
    """Reduce events to what was decided, without timing."""
    return [
        (
            event.kind,
            event.team,
            event.piece_id,
            event.reason,
            event.plan,
            event.block,
        )
        for event in events
    ]


def _board(world: PhysicsWorld) -> list[tuple]:
    """Return every body's id and position."""
    return [(body.body_id, body.position) for body in [*world.pieces, world.ball]]


class BackgroundPlanningTests(unittest.TestCase):
    """Step 5.4: planning in a worker gives the same play as in step."""

    def _controller(
        self,
        seed: int,
        executor: Executor | None = None,
        *,
        pieces: int = 3,
        defenders: int = 2,
        **kwargs,
    ):
        """Build a controller for a seeded scenario (3 v 2 by default)."""
        setup = random_setup(seed, piece_count=pieces, defender_count=defenders)
        return TurnController(
            build_world(setup),
            setup.team,
            planning_executor=executor,
            **kwargs,
        )

    def test_same_play_as_planning_in_step(self) -> None:
        """Attacks, block-flicks and stuck moves match exactly, flick by flick.

        Three 3 v 2 seeds, and 4 v 4 seed 157, which ends with a stuck
        attacker's move.
        """
        for seed, pieces, defenders in ((0, 3, 2), (2, 3, 2), (7, 3, 2), (157, 4, 4)):
            with self.subTest(seed=seed, pieces=pieces, defenders=defenders):
                sizes = {"pieces": pieces, "defenders": defenders}
                in_step = self._controller(seed, **sizes)
                expected = _run_until_finished(in_step)
                if pieces == 4:
                    self.assertIn("stuck_move", [e.kind for e in expected])
                executor = ManualExecutor()
                background = self._controller(
                    seed, executor, background_planning=True, **sizes
                )
                events = []
                for _ in range(MAX_UPDATES * 2):
                    events.extend(background.update(STEP_SECONDS))
                    executor.run_all()
                    if background.finished:
                        break
                self.assertTrue(background.finished)
                self.assertEqual(_signature(events), _signature(expected))
                self.assertEqual(_board(background.world), _board(in_step.world))
                self.assertEqual(
                    background.decision_stats.decisions,
                    in_step.decision_stats.decisions,
                )
                self.assertEqual(
                    background.block_stats.decisions,
                    in_step.block_stats.decisions,
                )

    def test_board_waits_while_the_plan_is_made(self) -> None:
        """Nothing moves and no flick starts until the worker has finished."""
        executor = ManualExecutor()
        controller = self._controller(0, executor, background_planning=True)
        self.assertEqual(controller.update(STEP_SECONDS), [])
        self.assertTrue(controller.planning)
        board = _board(controller.world)
        for _ in range(30):
            self.assertEqual(controller.update(STEP_SECONDS), [])
        self.assertEqual(_board(controller.world), board)
        self.assertEqual(controller.decision_stats.decisions, 0)
        self.assertEqual(executor.run_all(), 1)
        events = controller.update(STEP_SECONDS)
        self.assertEqual([event.kind for event in events], ["flick"])
        self.assertFalse(controller.planning)
        self.assertEqual(controller.decision_stats.decisions, 1)

    def test_reset_drops_a_plan_in_progress(self) -> None:
        """A plan still being made when play is reset is never used."""
        executor = ManualExecutor()
        controller = self._controller(0, executor, background_planning=True)
        controller.update(STEP_SECONDS)
        self.assertTrue(controller.planning)
        dropped = executor.jobs[0][0]
        controller.reset(AWAY)
        self.assertFalse(controller.planning)
        self.assertTrue(dropped.cancelled())
        self.assertEqual(executor.run_all(), 0)
        self.assertEqual(controller.decision_stats.decisions, 0)

    def test_plan_finishing_after_reset_is_ignored(self) -> None:
        """A plan that was already running when play was reset is ignored."""
        executor = ManualExecutor()
        controller = self._controller(0, executor, background_planning=True)
        controller.update(STEP_SECONDS)
        future, fn, args, kwargs = executor.jobs.pop(0)
        future.set_running_or_notify_cancel()
        controller.reset()
        future.set_result(fn(*args, **kwargs))
        board = _board(controller.world)
        events = controller.update(STEP_SECONDS)
        self.assertEqual(events, [])
        self.assertEqual(_board(controller.world), board)
        self.assertEqual(controller.decision_stats.decisions, 0)
        self.assertTrue(controller.planning)

    def test_real_worker_thread_and_close(self) -> None:
        """With its own thread the controller finishes the attack, then closes."""
        controller = self._controller(0, background_planning=True)
        in_step = self._controller(0)
        expected = _run_until_finished(in_step)
        events = []
        deadline = time.perf_counter() + 60.0
        while not controller.finished and time.perf_counter() < deadline:
            events.extend(controller.update(STEP_SECONDS))
            if controller.planning:
                time.sleep(0.001)
        self.assertTrue(controller.finished)
        self.assertEqual(_signature(events), _signature(expected))
        controller.close()
        controller.close()
        self.assertFalse(controller.planning)

    def test_in_step_is_the_default(self) -> None:
        """Without the setting, nothing is handed to a worker."""
        executor = ManualExecutor()
        controller = self._controller(0, executor)
        controller.update(STEP_SECONDS)
        self.assertFalse(controller.planning)
        self.assertEqual(executor.jobs, [])
        self.assertEqual(controller.decision_stats.decisions, 1)


if __name__ == "__main__":
    unittest.main()
