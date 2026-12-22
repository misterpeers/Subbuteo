"""Headless attacking-foul rulings shared by the turn controller and the AI.

A ``FoulTracker`` follows one attacking flick from the moment it is applied
until play settles. It reads the world's ordered contact log after every
step, so it knows what the flicking piece touched first, and it compares the
defending pieces' positions at the start and the end of the flick for the
smashing foul. The controller uses it to rule on fouls in play; the
simulation verifier uses the same tracker so the AI rejects exactly the
flicks that the controller would penalise.
"""

from typing import Literal

from sim_ai_flick import distance_between_mm
from sim_physics import HOME, Body, PhysicsWorld, Vector2

SMASH_DISPLACEMENT_MM = 5.0
SMASH_MIN_PIECES = 2

FoulReason = Literal["illegal_contact", "teammate_contact", "smashing"]


def _in_own_half(position: Vector2, team: str) -> bool:
    """Return whether a position lies in a team's own half.

    The home team defends the goal at ``X = 0`` and the away team the goal at
    ``X = 1``. A position exactly on the halfway line counts for neither.

    Args:
        position: Normalized position.
        team: The team whose half is asked about.

    Returns:
        bool: ``True`` if the position is strictly inside the team's half.
    """
    if team == HOME:
        return position.x < 0.5
    return position.x > 0.5


class FoulTracker:
    """Follow one attacking flick and rule on the attacking fouls.

    The fouls are, in the rules' order: illegal contact (the flicking piece
    touches an opposing piece before the ball), teammate contact (it touches
    a teammate before the ball) and smashing (two or more defending pieces in
    their own half end at least ``SMASH_DISPLACEMENT_MM`` from where they
    stood, unless the flick is a shot or scores).
    """

    def __init__(
        self,
        world: PhysicsWorld,
        piece_id: str,
        *,
        is_shot: bool = False,
        ball_already_touched: bool = False,
    ) -> None:
        """Start tracking a flick that has just been applied.

        Args:
            world: The world in which the flick was applied, before stepping.
            piece_id: Identifier of the flicking piece.
            is_shot: Whether the flick was planned as a shot on goal, which
                exempts it from the smashing foul.
            ball_already_touched: Whether the flicking piece was already in
                contact with the ball when the flick began, so the ball counts
                as its first contact.

        Raises:
            ValueError: If the piece is unknown or has no team.
        """
        piece = next(
            (body for body in world.pieces if body.body_id == piece_id),
            None,
        )
        if piece is None:
            raise ValueError(f"Unknown piece: {piece_id}")
        if piece.team is None:
            raise ValueError("The flicking piece must belong to a team.")
        self.piece_id = piece_id
        self.team = piece.team
        self.is_shot = is_shot
        self.ball_id = world.ball.body_id
        self._teams = {body.body_id: body.team for body in world.pieces}
        self.ball_touched = ball_already_touched
        self.contact_foul: FoulReason | None = None
        self._defender_starts: dict[str, Vector2] = {
            body.body_id: body.position
            for body in world.pieces
            if self._is_defending_field_piece(body)
            and _in_own_half(body.position, body.team or "")
        }

    def _is_defending_field_piece(self, body: Body) -> bool:
        """Return whether a body is a flicked field piece of the other team."""
        return (
            body.team is not None
            and body.team != self.team
            and body.movable
            and body.kind == "piece"
        )

    def observe(self, world: PhysicsWorld) -> None:
        """Read the contacts of the step just taken, in the order they happened.

        Call once after every ``world.step``. Only the flicking piece's first
        contact matters: the ball makes the flick legal so far; any other
        piece is a foul.

        Args:
            world: The world that was just stepped.
        """
        if self.ball_touched or self.contact_foul is not None:
            return
        for contact in world.contact_log:
            if not contact.involves(self.piece_id):
                continue
            other_id = contact.other(self.piece_id)
            if other_id == self.ball_id:
                self.ball_touched = True
                return
            other_team = self._teams.get(other_id)
            self.contact_foul = (
                "teammate_contact" if other_team == self.team
                else "illegal_contact"
            )
            return

    def displaced_defenders(self, world: PhysicsWorld) -> list[str]:
        """List defending pieces in their half that the flick displaced.

        Args:
            world: The world after the flick has settled.

        Returns:
            list[str]: Identifiers of pieces that started in their own half
                and now stand at least ``SMASH_DISPLACEMENT_MM`` away.
        """
        positions = {body.body_id: body.position for body in world.pieces}
        return [
            body_id
            for body_id, start in self._defender_starts.items()
            if distance_between_mm(start, positions[body_id])
            >= SMASH_DISPLACEMENT_MM
        ]

    def ruling(self, world: PhysicsWorld, *, goal: bool = False) -> FoulReason | None:
        """Return the foul committed by the flick, if any.

        Call once play has settled. A contact foul takes precedence over
        smashing, because it happened first.

        Args:
            world: The world after the flick has settled.
            goal: Whether the flick scored, which exempts it from smashing.

        Returns:
            FoulReason | None: The foul, or ``None`` if the flick was legal.
        """
        if self.contact_foul is not None:
            return self.contact_foul
        if self.is_shot or goal:
            return None
        if len(self.displaced_defenders(world)) >= SMASH_MIN_PIECES:
            return "smashing"
        return None
