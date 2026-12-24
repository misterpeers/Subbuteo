"""Focused tests for the headless attacking-foul rulings."""

import unittest

from sim_ai_flick import flick_toward_target
from sim_fouls import SMASH_DISPLACEMENT_MM, FoulTracker
from sim_physics import (
    AWAY,
    BALL_RADIUS_MM,
    HOME,
    PIECE_RADIUS_MM,
    PITCH_LENGTH_MM,
    PITCH_WIDTH_MM,
    Body,
    PhysicsWorld,
    Vector2,
    PIECE_MASS,
    BALL_MASS,
)

STEP_SECONDS = 1.0 / 60.0


def _piece(body_id: str, team: str, position: Vector2) -> Body:
    """Create a movable player piece.

    Args:
        body_id: Identifier of the piece.
        team: Team of the piece.
        position: Normalized position.

    Returns:
        Body: The piece.
    """
    return Body(body_id, position, PIECE_RADIUS_MM, PIECE_MASS, team=team)


def _world(pieces: list[Body], ball_position: Vector2) -> PhysicsWorld:
    """Create a world with the given pieces and a ball.

    Args:
        pieces: The pieces.
        ball_position: Normalized ball position.

    Returns:
        PhysicsWorld: The world.
    """
    ball = Body("ball", ball_position, BALL_RADIUS_MM, BALL_MASS, kind="ball")
    return PhysicsWorld(pieces, ball)


def _flick_and_track(
    world: PhysicsWorld,
    piece_id: str,
    target: Vector2,
    strength: float,
    *,
    is_shot: bool = False,
) -> FoulTracker:
    """Flick a piece, step until everything stops, and return the tracker.

    Args:
        world: The world to play in.
        piece_id: The flicking piece.
        target: Normalized point the piece is flicked toward.
        strength: Flick strength from 0.0 to 1.0.
        is_shot: Whether the flick counts as a planned shot.

    Returns:
        FoulTracker: The tracker after the flick has settled.
    """
    flick_toward_target(world, piece_id, target, strength)
    tracker = FoulTracker(world, piece_id, is_shot=is_shot)
    for _ in range(600):
        world.step(STEP_SECONDS)
        tracker.observe(world)
    return tracker


def _smash_world() -> PhysicsWorld:
    """Return a ball just ahead of a home piece, with two away pieces behind it.

    The away pieces stand side by side 30 mm beyond the ball, in the away
    team's half, so a firm flick drives the ball and the piece through both.

    Returns:
        PhysicsWorld: The world.
    """
    ball_x = 0.6
    defender_x = ball_x + 30.0 / PITCH_LENGTH_MM
    return _world(
        [
            _piece("home-1", HOME, Vector2(ball_x - 21.0 / PITCH_LENGTH_MM, 0.5)),
            _piece("away-1", AWAY, Vector2(defender_x, 0.5 - 10.0 / PITCH_WIDTH_MM)),
            _piece("away-2", AWAY, Vector2(defender_x, 0.5 + 10.0 / PITCH_WIDTH_MM)),
        ],
        Vector2(ball_x, 0.5),
    )


class ContactFoulTests(unittest.TestCase):
    """Check what the flicking piece touches first."""

    def test_hitting_an_opposing_piece_first_is_illegal_contact(self) -> None:
        """An opposing piece between the flicker and the ball is a foul."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.40, 0.5)),
                _piece("away-1", AWAY, Vector2(0.45, 0.5)),
            ],
            Vector2(0.60, 0.5),
        )

        tracker = _flick_and_track(world, "home-1", Vector2(0.60, 0.5), 0.5)

        self.assertEqual(tracker.contact_foul, "illegal_contact")
        self.assertEqual(tracker.ruling(world), "illegal_contact")

    def test_hitting_a_teammate_first_is_teammate_contact(self) -> None:
        """A teammate between the flicker and the ball is a foul."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.40, 0.5)),
                _piece("home-2", HOME, Vector2(0.45, 0.5)),
            ],
            Vector2(0.60, 0.5),
        )

        tracker = _flick_and_track(world, "home-1", Vector2(0.60, 0.5), 0.5)

        self.assertEqual(tracker.ruling(world), "teammate_contact")

    def test_touching_the_ball_first_is_legal(self) -> None:
        """Reaching the ball first is legal, even if pieces are hit later."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.40, 0.5)),
                _piece("away-1", AWAY, Vector2(0.40 + 80.0 / PITCH_LENGTH_MM, 0.5)),
            ],
            Vector2(0.40 + 25.0 / PITCH_LENGTH_MM, 0.5),
        )

        tracker = _flick_and_track(
            world, "home-1", Vector2(0.40 + 25.0 / PITCH_LENGTH_MM, 0.5), 0.5
        )

        self.assertTrue(tracker.ball_touched)
        self.assertIsNone(tracker.contact_foul)

    def test_defender_and_ball_at_the_same_moment_is_a_foul(self) -> None:
        """Touching a defender and the ball in the same instant: defender wins."""
        flicker = _piece("home-1", HOME, Vector2(0.5, 0.5))
        defender = _piece(
            "away-1", AWAY, Vector2(0.5, 0.5 + 15.0 / PITCH_WIDTH_MM)
        )
        world = _world(
            [flicker, defender],
            Vector2(0.5 + 17.0 / PITCH_LENGTH_MM, 0.5),
        )
        world.last_flick_team = HOME
        tracker = FoulTracker(world, "home-1")

        world.step(1.0 / 120.0)
        tracker.observe(world)

        self.assertEqual(tracker.contact_foul, "illegal_contact")

    def test_unknown_piece_is_rejected(self) -> None:
        """A tracker cannot follow a piece that is not on the pitch."""
        world = _world([_piece("home-1", HOME, Vector2(0.4, 0.5))], Vector2(0.5, 0.5))
        with self.assertRaises(ValueError):
            FoulTracker(world, "missing")


class SmashingTests(unittest.TestCase):
    """Check the smashing foul and its exemptions."""

    def test_driving_through_two_defenders_is_smashing(self) -> None:
        """Two defending pieces knocked well away in their half is smashing."""
        world = _smash_world()

        tracker = _flick_and_track(world, "home-1", Vector2(0.6, 0.5), 0.8)

        self.assertEqual(
            sorted(tracker.displaced_defenders(world)), ["away-1", "away-2"]
        )
        self.assertEqual(tracker.ruling(world), "smashing")

    def test_a_planned_shot_is_exempt(self) -> None:
        """The same displacement from a planned shot is not a foul."""
        world = _smash_world()

        tracker = _flick_and_track(
            world, "home-1", Vector2(0.6, 0.5), 0.8, is_shot=True
        )

        self.assertIsNone(tracker.ruling(world))

    def test_a_flick_that_scores_is_exempt(self) -> None:
        """The same displacement from a flick that scores is not a foul."""
        world = _smash_world()

        tracker = _flick_and_track(world, "home-1", Vector2(0.6, 0.5), 0.8)

        self.assertIsNone(tracker.ruling(world, goal=True))

    def test_one_displaced_defender_is_not_smashing(self) -> None:
        """Only one defending piece moved far enough: no foul."""
        world = _smash_world()
        tracker = FoulTracker(world, "home-1")
        moved = world.pieces[1]
        moved.position = Vector2(moved.position.x + 10.0 / PITCH_LENGTH_MM, moved.position.y)

        self.assertIsNone(tracker.ruling(world))

    def test_small_nudges_do_not_count(self) -> None:
        """Pieces ending under the 5 mm threshold are not displaced."""
        world = _smash_world()
        tracker = FoulTracker(world, "home-1")
        nudge = (SMASH_DISPLACEMENT_MM - 0.5) / PITCH_LENGTH_MM
        for piece in world.pieces[1:]:
            piece.position = Vector2(piece.position.x + nudge, piece.position.y)

        self.assertEqual(tracker.displaced_defenders(world), [])
        self.assertIsNone(tracker.ruling(world))

    def test_defenders_outside_their_half_do_not_count(self) -> None:
        """Away pieces standing in the home half are not counted."""
        world = _world(
            [
                _piece("home-1", HOME, Vector2(0.20, 0.5)),
                _piece("away-1", AWAY, Vector2(0.30, 0.4)),
                _piece("away-2", AWAY, Vector2(0.30, 0.6)),
            ],
            Vector2(0.25, 0.5),
        )
        tracker = FoulTracker(world, "home-1")
        for piece in world.pieces[1:]:
            piece.position = Vector2(piece.position.x + 0.05, piece.position.y)

        self.assertIsNone(tracker.ruling(world))

    def test_away_attacker_smashes_in_the_home_half(self) -> None:
        """For an away attack the defending half is the home half."""
        world = _world(
            [
                _piece("away-1", AWAY, Vector2(0.30, 0.5)),
                _piece("home-1", HOME, Vector2(0.20, 0.4)),
                _piece("home-2", HOME, Vector2(0.20, 0.6)),
            ],
            Vector2(0.25, 0.5),
        )
        tracker = FoulTracker(world, "away-1")
        for piece in world.pieces[1:]:
            piece.position = Vector2(piece.position.x - 0.05, piece.position.y)

        self.assertEqual(tracker.ruling(world), "smashing")


if __name__ == "__main__":
    unittest.main()
