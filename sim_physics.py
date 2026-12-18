"""Headless physics for flicking Subbuteo pieces and the ball."""

from dataclasses import dataclass, replace
from math import ceil, hypot
from typing import Literal


PITCH_LENGTH_MM = 1200.0
PITCH_WIDTH_MM = 800.0
BALL_RADIUS_MM = 11.0
PIECE_RADIUS_MM = 9.25
GOAL_WIDTH_MM = 120.0
GOAL_DEPTH_MM = 60.0
PENALTY_AREA_WIDTH_MM = 390.0
GOAL_AREA_WIDTH_MM = 240.0
SHOOTING_AREA_DEPTH_MM = 280.0
GOALKEEPER_WIDTH_MM = 21.0
GOALKEEPER_DEPTH_MM = 8.0
GOALKEEPER_LINE_OFFSET_MM = 22.0
GOALKEEPER_MASS = 30.0
DUMMY_GOALKEEPER_KIND = "dummy_goalkeeper"
WALL_RESTITUTION = 0.65
PIECE_RESTITUTION = 0.6
NET_RESTITUTION = 0.3
# Q99: a dummy goalkeeper may stand behind its own goal line within the
# goal-area width (inside the net, or in the frame beside it), not only
# level with the goal mouth (``GOAL_WIDTH_MM / 2.0`` before Q99).
DUMMY_BEHIND_LINE_HALF_WIDTH_MM = GOAL_AREA_WIDTH_MM / 2.0
# Q103: the goal lines, outside the goal mouth, always hold the ball's
# centre on its limit (as the touchlines do), not only while the ball moves
# toward the line. Kept 2026-12-18 (Q103 B, measured on 120 seeds).
GOAL_LINE_HOLDS_BALL = True
MAX_FLICK_SPEED_MM_S = 1200.0
MAX_DRAG_MM = 300.0
MIN_FLICK_DRAG_MM = 4.0
PIECE_FRICTION_MM_S2 = 1200.0
BALL_FRICTION_MM_S2 = 900.0
FIXED_STEP_S = 1.0 / 120.0

HOME = "home"
AWAY = "away"
ATTACK_TOWARD_INCREASING_X = 1
ATTACK_TOWARD_DECREASING_X = -1


def opposing_team(team: str) -> str:
    """Return the team opposing the given team.

    Args:
        team: ``HOME`` or ``AWAY``.

    Returns:
        str: The other team identifier.

    Raises:
        ValueError: If the team identifier is not recognised.
    """
    if team == HOME:
        return AWAY
    if team == AWAY:
        return HOME
    raise ValueError(f"Unknown team: {team}")


def attack_direction(team: str) -> int:
    """Return the X direction in which a team attacks.

    Args:
        team: ``HOME`` or ``AWAY``.

    Returns:
        int: ``ATTACK_TOWARD_INCREASING_X`` for the home team and
            ``ATTACK_TOWARD_DECREASING_X`` for the away team.

    Raises:
        ValueError: If the team identifier is not recognised.
    """
    if team == HOME:
        return ATTACK_TOWARD_INCREASING_X
    if team == AWAY:
        return ATTACK_TOWARD_DECREASING_X
    raise ValueError(f"Unknown team: {team}")

@dataclass(frozen=True, slots=True)
class Vector2:
    """A small immutable 2D vector used by the headless physics engine.

    Slots keep creation and attribute access fast, because the physics step
    creates many short-lived vectors.
    """

    x: float
    y: float

    def __add__(self, other: "Vector2") -> "Vector2":
        """Return the sum of this vector and another vector."""
        return Vector2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: "Vector2") -> "Vector2":
        """Return the difference between this vector and another vector."""
        return Vector2(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar: float) -> "Vector2":
        """Return this vector scaled by a scalar."""
        return Vector2(self.x * scalar, self.y * scalar)

    def __truediv__(self, scalar: float) -> "Vector2":
        """Return this vector divided by a scalar."""
        return Vector2(self.x / scalar, self.y / scalar)

    @property
    def length(self) -> float:
        """Return this vector's magnitude."""
        return hypot(self.x, self.y)

    def normalized(self) -> "Vector2":
        """Return a unit vector, or the zero vector when this vector is empty."""
        magnitude = self.length
        if magnitude == 0:
            return Vector2(0.0, 0.0)
        return self / magnitude

    def dot(self, other: "Vector2") -> float:
        """Return the dot product with another vector."""
        return self.x * other.x + self.y * other.y


@dataclass
class Body:
    """A physical body whose position is normalized to the pitch.

    Most bodies are circles of ``radius_mm``. A goalkeeper is an axis-aligned
    rectangle: ``half_length_mm`` (along the pitch length, X) and
    ``half_width_mm`` (across it, Y) give its half-extents, and
    ``radius_mm`` is then its bounding radius, used only for quick
    rejection and the field boundaries.

    A body that is not ``movable`` but has a velocity slides kinematically
    (a goalkeeper's knock along its rod, Q75): it moves at that velocity
    with no friction, is never pushed, and stops when its Y reaches
    ``slide_stop_y``.
    """

    body_id: str
    position: Vector2
    radius_mm: float
    mass: float
    team: str | None = None
    velocity: Vector2 = Vector2(0.0, 0.0)
    movable: bool = True
    kind: str = "piece"
    friction_mm_s2: float = PIECE_FRICTION_MM_S2
    half_length_mm: float | None = None
    half_width_mm: float | None = None
    slide_stop_y: float | None = None

    @property
    def is_rectangle(self) -> bool:
        """Return whether the body is a rectangle (a goalkeeper)."""
        return self.half_length_mm is not None

    @property
    def position_mm(self) -> Vector2:
        """Return the normalized position converted to pitch millimeters."""
        return Vector2(
            self.position.x * PITCH_LENGTH_MM,
            self.position.y * PITCH_WIDTH_MM,
        )


def goalkeeper_body(team: str, y: float = 0.5) -> Body:
    """Create a team's goalkeeper in front of the goal it defends.

    In the engine frame home defends ``X = 0`` and away ``X = 1``. The
    keeper is a 21 x 8 mm rectangle (Q11) on its rod, centred
    ``GOALKEEPER_LINE_OFFSET_MM`` (22 mm) out from its goal line. It cannot
    be flicked or pushed (``movable=False``); it moves only by sliding on
    its rod (``sim_ai_defence``).

    Args:
        team: ``HOME`` or ``AWAY``.
        y: Normalized position across the pitch; the goal centre by default.

    Returns:
        Body: The goalkeeper, with id ``"<team>-goalkeeper"``.

    Raises:
        ValueError: If the team is unknown.
    """
    offset = GOALKEEPER_LINE_OFFSET_MM / PITCH_LENGTH_MM
    if team == HOME:
        x = offset
    elif team == AWAY:
        x = 1.0 - offset
    else:
        raise ValueError(f"Unknown team: {team}")
    half_length = GOALKEEPER_DEPTH_MM / 2.0
    half_width = GOALKEEPER_WIDTH_MM / 2.0
    return Body(
        body_id=f"{team}-goalkeeper",
        position=Vector2(x, y),
        radius_mm=hypot(half_length, half_width),
        mass=GOALKEEPER_MASS,
        team=team,
        movable=False,
        kind="goalkeeper",
        half_length_mm=half_length,
        half_width_mm=half_width,
    )


def dummy_goalkeeper_id(team: str) -> str:
    """Return the body id of a team's dummy goalkeeper.

    Args:
        team: ``HOME`` or ``AWAY``.

    Returns:
        str: ``"<team>-dummy-goalkeeper"``.
    """
    return f"{team}-dummy-goalkeeper"


def _rectangle_contact(
    rectangle: Body,
    circle: Body,
) -> tuple[float, float, float] | None:
    """Return how a circle overlaps a rectangle, if it does.

    The nearest point of the rectangle to the circle's centre gives the
    contact normal, so a face rebounds straight back and a corner
    diagonally. A centre inside the rectangle is pushed out through the
    nearest face.

    Args:
        rectangle: A rectangular body.
        circle: A circular body.

    Returns:
        tuple[float, float, float] | None: The unit normal pointing from
        the rectangle toward the circle (x, y) and the overlap in mm, or
        ``None`` if they do not overlap.
    """
    half_x = rectangle.half_length_mm or 0.0
    half_y = rectangle.half_width_mm or 0.0
    radius = circle.radius_mm
    offset_x = (circle.position.x - rectangle.position.x) * PITCH_LENGTH_MM
    if offset_x >= half_x + radius or -offset_x >= half_x + radius:
        return None
    offset_y = (circle.position.y - rectangle.position.y) * PITCH_WIDTH_MM
    if offset_y >= half_y + radius or -offset_y >= half_y + radius:
        return None
    nearest_x = max(-half_x, min(half_x, offset_x))
    nearest_y = max(-half_y, min(half_y, offset_y))
    gap_x = offset_x - nearest_x
    gap_y = offset_y - nearest_y
    distance = hypot(gap_x, gap_y)
    if distance > 0.0:
        if distance >= radius:
            return None
        return gap_x / distance, gap_y / distance, radius - distance
    inside_x = half_x - abs(offset_x)
    inside_y = half_y - abs(offset_y)
    if inside_x <= inside_y:
        return (1.0 if offset_x >= 0.0 else -1.0), 0.0, inside_x + radius
    return 0.0, (1.0 if offset_y >= 0.0 else -1.0), inside_y + radius


def bodies_overlap(first: Body, second: Body) -> bool:
    """Return whether two bodies overlap, whatever their shapes.

    Args:
        first: One body.
        second: The other body.

    Returns:
        bool: ``True`` if they overlap. Two rectangles never do (there are
        only the two goalkeepers, at opposite ends).
    """
    if first.is_rectangle:
        return not second.is_rectangle and _rectangle_contact(first, second) is not None
    if second.is_rectangle:
        return _rectangle_contact(second, first) is not None
    return _circles_overlap(first, second)


def _pair_apart(
    bodies: tuple[Body, ...],
    xs: list[float],
    ys: list[float],
    rectangles: list[bool],
    first: int,
    second: int,
) -> bool:
    """Return whether two bodies are too far apart to touch, cheaply.

    Repeats, with the same arithmetic, the first rejection the full checks
    make: ``_resolve_collision`` and ``_circles_overlap`` for two circles,
    ``_rectangle_contact`` for a circle and a rectangle (two rectangles
    never touch). When this returns ``True`` those checks would all report
    no contact and change nothing, so ``PhysicsWorld._step_once`` skips them.

    Args:
        bodies: The bodies in step order (pieces, then the ball).
        xs: Each body's X position in mm (``position.x * PITCH_LENGTH_MM``).
        ys: Each body's Y position in mm (``position.y * PITCH_WIDTH_MM``).
        rectangles: Whether each body is a rectangle.
        first: Index of the first body of the pair, as the full check
            receives it.
        second: Index of the second body.

    Returns:
        bool: ``True`` if the pair certainly does not touch; ``False`` if
        the full check must decide.
    """
    first_rectangle = rectangles[first]
    second_rectangle = rectangles[second]
    if first_rectangle or second_rectangle:
        if first_rectangle and second_rectangle:
            return True
        if first_rectangle:
            rectangle, circle = bodies[first], bodies[second]
        else:
            rectangle, circle = bodies[second], bodies[first]
        half_x = rectangle.half_length_mm or 0.0
        half_y = rectangle.half_width_mm or 0.0
        radius = circle.radius_mm
        offset_x = (circle.position.x - rectangle.position.x) * PITCH_LENGTH_MM
        if offset_x >= half_x + radius or -offset_x >= half_x + radius:
            return True
        offset_y = (circle.position.y - rectangle.position.y) * PITCH_WIDTH_MM
        return offset_y >= half_y + radius or -offset_y >= half_y + radius
    minimum_distance = bodies[first].radius_mm + bodies[second].radius_mm
    offset_x = xs[first] - xs[second]
    if offset_x >= minimum_distance or -offset_x >= minimum_distance:
        return True
    offset_y = ys[first] - ys[second]
    return offset_y >= minimum_distance or -offset_y >= minimum_distance


def _refresh_mm(
    bodies: tuple[Body, ...],
    xs: list[float],
    ys: list[float],
    first: int,
    second: int,
) -> None:
    """Update two bodies' cached millimetre positions after a full check.

    Args:
        bodies: The bodies in step order.
        xs: Cached X positions in mm, updated in place.
        ys: Cached Y positions in mm, updated in place.
        first: Index of one body.
        second: Index of the other.
    """
    for index in (first, second):
        position = bodies[index].position
        xs[index] = position.x * PITCH_LENGTH_MM
        ys[index] = position.y * PITCH_WIDTH_MM


def _circles_overlap(first: Body, second: Body) -> bool:
    """Return whether two circular bodies overlap.

    Uses the same millimetre arithmetic as the collision response, and skips
    the distance calculation when the bodies are further apart than their
    combined radii along either axis.

    Args:
        first: One body.
        second: The other body.

    Returns:
        bool: ``True`` if the centres are closer than the combined radii.
    """
    minimum_distance = first.radius_mm + second.radius_mm
    offset_x = (
        first.position.x * PITCH_LENGTH_MM
        - second.position.x * PITCH_LENGTH_MM
    )
    if offset_x >= minimum_distance or -offset_x >= minimum_distance:
        return False
    offset_y = (
        first.position.y * PITCH_WIDTH_MM
        - second.position.y * PITCH_WIDTH_MM
    )
    if offset_y >= minimum_distance or -offset_y >= minimum_distance:
        return False
    return hypot(offset_x, offset_y) < minimum_distance


@dataclass(frozen=True)
class ContactEvent:
    """Record one contact between two bodies, in the order contacts happen.

    Attributes:
        time_s: World time at the end of the sub-step in which the contact
            happened (``PhysicsWorld.time_s``).
        first_id: The piece involved. For a ball contact this is the piece.
        second_id: The other piece, or the ball's identifier.
        kind: ``"ball"`` for a piece touching the ball, ``"piece"`` for two
            pieces touching.
    """

    time_s: float
    first_id: str
    second_id: str
    kind: Literal["ball", "piece"]

    def involves(self, body_id: str) -> bool:
        """Return whether the given body took part in this contact.

        Args:
            body_id: Identifier of a body.

        Returns:
            bool: ``True`` if it is either body of the contact.
        """
        return body_id in (self.first_id, self.second_id)

    def other(self, body_id: str) -> str:
        """Return the body that the given body touched.

        Args:
            body_id: Identifier of one body of the contact.

        Returns:
            str: Identifier of the other body.

        Raises:
            ValueError: If the body took no part in this contact.
        """
        if body_id == self.first_id:
            return self.second_id
        if body_id == self.second_id:
            return self.first_id
        raise ValueError(f"{body_id} is not part of this contact.")


@dataclass(frozen=True)
class WorldSnapshot:
    """A saved board state that a world can be put back to.

    Attributes:
        bodies: Position and velocity of every piece and the ball, by id.
        possession: The team in possession.
        last_flick_team: The team that flicked last.
        shot_start_x: Ball X position when the last flick began.
        ball_in_net: Which net the ball is in, if any.
        home_score: The home team's goals.
        away_score: The away team's goals.
    """

    bodies: dict[str, tuple[Vector2, Vector2]]
    possession: str | None
    last_flick_team: str | None
    shot_start_x: float | None
    ball_in_net: str | None
    home_score: int = 0
    away_score: int = 0


@dataclass(frozen=True)
class GoalEvent:
    """Describe a goal scored by one team."""

    scoring_team: str
    goal_side: str


class PhysicsWorld:
    """Advance piece and ball motion without importing a graphics library."""

    def __init__(self, pieces: list[Body], ball: Body) -> None:
        """Create a physics world from field pieces and a ball.

        Args:
            pieces: The movable field pieces and stationary goalkeepers.
            ball: The ball body.
        """
        self.pieces = pieces
        self._starting_piece_positions = {
            piece.body_id: piece.position for piece in pieces
        }
        self.ball = ball
        self.possession: str | None = None
        self.home_score = 0
        self.away_score = 0
        self.last_goal: GoalEvent | None = None
        self.ball_in_net: str | None = None
        self.last_flick_team: str | None = None
        self.last_ball_contacts: set[str] = set()
        self.last_piece_contacts: set[frozenset[str]] = set()
        self.contact_log: list[ContactEvent] = []
        self.time_s = 0.0
        self._shot_start_x: float | None = None
        # Whether the current flick has already scored, so a ball that
        # rebounds out of the net and back in is not counted twice.
        self._goal_this_flick = False

    @classmethod
    def demo_match(cls) -> "PhysicsWorld":
        """Create a default 11-a-side layout for the physics match demo."""
        pieces: list[Body] = []
        for index in range(10):
            y = 0.1 + index * (0.8 / 9)
            pieces.append(
                Body(
                    body_id=f"home-{index}",
                    position=Vector2(0.25, y),
                    radius_mm=PIECE_RADIUS_MM,
                    mass=22.0,
                    team=HOME,
                    friction_mm_s2=PIECE_FRICTION_MM_S2,
                )
            )
            pieces.append(
                Body(
                    body_id=f"away-{index}",
                    position=Vector2(0.75, y),
                    radius_mm=PIECE_RADIUS_MM,
                    mass=22.0,
                    team=AWAY,
                    friction_mm_s2=PIECE_FRICTION_MM_S2,
                )
            )

        pieces.extend((goalkeeper_body(HOME), goalkeeper_body(AWAY)))
        ball = Body(
            body_id="ball",
            position=Vector2(0.5, 0.5),
            radius_mm=BALL_RADIUS_MM,
            mass=2.7,
            kind="ball",
            friction_mm_s2=BALL_FRICTION_MM_S2,
        )
        return cls(pieces, ball)

    def clone(self) -> "PhysicsWorld":
        """Create an independent copy of the world for what-if simulation.

        Bodies are copied, so stepping or flicking the clone never changes this
        world. ``Vector2`` is immutable and is shared safely.

        Returns:
            PhysicsWorld: A world with the same bodies, scores, possession,
                net state, last-contact record and shot-start state.
        """
        clone = PhysicsWorld.__new__(PhysicsWorld)
        clone.pieces = [replace(piece) for piece in self.pieces]
        clone._starting_piece_positions = dict(self._starting_piece_positions)
        clone.ball = replace(self.ball)
        clone.possession = self.possession
        clone.home_score = self.home_score
        clone.away_score = self.away_score
        clone.last_goal = self.last_goal
        clone.ball_in_net = self.ball_in_net
        clone.last_flick_team = self.last_flick_team
        clone.last_ball_contacts = set(self.last_ball_contacts)
        clone.last_piece_contacts = set(self.last_piece_contacts)
        clone.contact_log = list(self.contact_log)
        clone.time_s = self.time_s
        clone._shot_start_x = self._shot_start_x
        clone._goal_this_flick = self._goal_this_flick
        return clone

    def snapshot(self) -> WorldSnapshot:
        """Save the board so it can be put back later.

        Used to undo an illegal block-flick. The clock and the contact
        records are not saved; undoing a move does not change them.

        Returns:
            WorldSnapshot: Every body's position and velocity, the possession
                and flick state, and the scores.
        """
        return WorldSnapshot(
            bodies={
                body.body_id: (body.position, body.velocity)
                for body in (*self.pieces, self.ball)
            },
            possession=self.possession,
            last_flick_team=self.last_flick_team,
            shot_start_x=self._shot_start_x,
            ball_in_net=self.ball_in_net,
            home_score=self.home_score,
            away_score=self.away_score,
        )

    def restore(
        self,
        snapshot: WorldSnapshot,
        *,
        include_bodies: bool = True,
    ) -> None:
        """Put the board back to a saved state.

        Args:
            snapshot: A state saved by ``snapshot()`` on this world.
            include_bodies: When ``False``, only possession and the flick
                state are put back and every body stays where it is (used
                after a legal block-flick, which leaves its piece in place but
                must not change possession).

        Raises:
            KeyError: If the snapshot does not list a body of this world.
        """
        if include_bodies:
            for body in (*self.pieces, self.ball):
                body.position, body.velocity = snapshot.bodies[body.body_id]
        self.possession = snapshot.possession
        self.last_flick_team = snapshot.last_flick_team
        self._shot_start_x = snapshot.shot_start_x
        self.ball_in_net = snapshot.ball_in_net
        self.home_score = snapshot.home_score
        self.away_score = snapshot.away_score
        self.last_goal = None

    def flick(self, piece_id: str, pull_mm: Vector2) -> bool:
        """Apply a drag-and-release flick to one field piece.

        The pull vector points from the piece toward the cursor; the piece moves
        in the opposite direction when released.

        Args:
            piece_id: Identifier of the field piece to flick.
            pull_mm: Drag vector in pitch millimeters.

        Returns:
            bool: Whether a flick impulse was applied.

        Raises:
            ValueError: If the identifier is unknown or refers to a goalkeeper.
        """
        piece = next(
            (body for body in self.pieces if body.body_id == piece_id),
            None,
        )
        if piece is None:
            raise ValueError(f"Unknown piece: {piece_id}")
        if not piece.movable:
            raise ValueError("Goalkeeper pieces cannot be flicked.")

        pull_length = pull_mm.length
        if pull_length < MIN_FLICK_DRAG_MM:
            return False

        drag = pull_mm if pull_length <= MAX_DRAG_MM else (
            pull_mm * (MAX_DRAG_MM / pull_length)
        )
        self.last_flick_team = piece.team
        self._shot_start_x = self.ball.position.x
        self._goal_this_flick = False
        self.possession = piece.team
        self.ball_in_net = None
        piece.velocity = piece.velocity - (
            drag.normalized()
            * (drag.length * MAX_FLICK_SPEED_MM_S / MAX_DRAG_MM)
        )
        return True

    def start_goalkeeper_knock(
        self,
        keeper_id: str,
        velocity_y_mm_s: float,
        stop_y: float,
    ) -> None:
        """Start a goalkeeper's sideways knock along its rod (Q75).

        The keeper slides kinematically across the pitch at the given speed
        until its centre reaches ``stop_y``; a ball it meets rebounds with
        the keeper's speed added. Like a flick, the move belongs to the
        keeper's team: it takes possession and records the ball's start
        position for the goal rules.

        Args:
            keeper_id: The goalkeeper.
            velocity_y_mm_s: Speed across the pitch, signed (mm/s).
            stop_y: Normalized Y where the slide stops.

        Raises:
            ValueError: If the body is unknown or not a goalkeeper.
        """
        keeper = next(
            (body for body in self.pieces if body.body_id == keeper_id),
            None,
        )
        if keeper is None or keeper.kind != "goalkeeper":
            raise ValueError(f"Not a goalkeeper: {keeper_id}")
        keeper.velocity = Vector2(0.0, velocity_y_mm_s)
        keeper.slide_stop_y = stop_y
        self.last_flick_team = keeper.team
        self._shot_start_x = self.ball.position.x
        self._goal_this_flick = False
        self.possession = keeper.team
        self.ball_in_net = None

    def add_dummy_goalkeeper(self, team: str, position: Vector2) -> Body:
        """Put a team's dummy goalkeeper on the board (Q73, Q75).

        The dummy is a circular figure of a field piece's size, the only
        figure allowed inside its own net. It is flicked like a field piece
        and removed with ``remove_body`` once play has stopped.

        Args:
            team: ``HOME`` or ``AWAY``.
            position: Its normalized position, usually inside its own net.

        Returns:
            Body: The dummy goalkeeper.
        """
        dummy = Body(
            body_id=dummy_goalkeeper_id(team),
            position=position,
            radius_mm=PIECE_RADIUS_MM,
            mass=22.0,
            team=team,
            kind=DUMMY_GOALKEEPER_KIND,
        )
        self.pieces.append(dummy)
        return dummy

    def remove_body(self, body_id: str) -> None:
        """Take a piece off the board (a dummy goalkeeper after its flick).

        Args:
            body_id: The piece to remove; an unknown id is ignored.
        """
        self.pieces = [body for body in self.pieces if body.body_id != body_id]

    def remove_dummy_goalkeepers(self) -> None:
        """Take every dummy goalkeeper off the board."""
        if any(body.kind == DUMMY_GOALKEEPER_KIND for body in self.pieces):
            self.pieces = [
                body
                for body in self.pieces
                if body.kind != DUMMY_GOALKEEPER_KIND
            ]

    def step(self, elapsed_seconds: float) -> None:
        """Advance the world in small steps and resolve collisions.

        Args:
            elapsed_seconds: Wall-clock seconds to simulate. Non-positive values
                do not advance the world.
        """
        self.last_goal = None
        self.last_ball_contacts.clear()
        self.last_piece_contacts.clear()
        self.contact_log = []
        if elapsed_seconds <= 0:
            return

        step_count = max(1, ceil(elapsed_seconds / FIXED_STEP_S))
        step_seconds = elapsed_seconds / step_count
        for _ in range(step_count):
            self._step_once(step_seconds)

    def reset_ball(self) -> None:
        """Place a stationary ball at the center spot for a restart."""
        self.ball.position = Vector2(0.5, 0.5)
        self.ball.velocity = Vector2(0.0, 0.0)
        self.ball_in_net = None
        self.last_flick_team = None
        self._shot_start_x = None
        self._goal_this_flick = False

    def reset_pieces(self) -> None:
        """Restore every game piece to its starting position and stop it."""
        for piece in self.pieces:
            piece.position = self._starting_piece_positions[piece.body_id]
            piece.velocity = Vector2(0.0, 0.0)

    def reset_pieces_and_ball(self) -> None:
        """Restore the game pieces and place a stationary ball at center."""
        self.reset_pieces()
        self.reset_ball()

    def _step_once(self, elapsed_seconds: float) -> None:
        """Advance every body by one fixed sub-step and resolve contacts.

        Bodies at rest are not moved or slowed, because neither would change
        them. A body that is not movable but has a velocity slides
        kinematically (``_slide_kinematic``). Ball contacts are recorded in ``last_ball_contacts`` and piece
        contacts in ``last_piece_contacts``. Both are also appended to
        ``contact_log`` in order; contacts within the same sub-step that
        involve a defending piece (a team other than the last to flick) are
        listed first, so a defending touch wins a tie.

        Args:
            elapsed_seconds: Length of the sub-step in seconds.
        """
        self.time_s += elapsed_seconds
        time_s = self.time_s
        step_contacts: list[ContactEvent] = []
        ball = self.ball
        for body in (*self.pieces, ball):
            velocity = body.velocity
            if velocity.x != 0.0 or velocity.y != 0.0:
                if not body.movable:
                    self._slide_kinematic(body, elapsed_seconds)
                    continue
                body.position = Vector2(
                    body.position.x
                    + body.velocity.x * elapsed_seconds / PITCH_LENGTH_MM,
                    body.position.y
                    + body.velocity.y * elapsed_seconds / PITCH_WIDTH_MM,
                )
                body.velocity = self._apply_friction(
                    body.velocity,
                    body.friction_mm_s2 * elapsed_seconds,
                )

        # Every pair is first given the same "too far apart" test, with the
        # same arithmetic, that the full checks (``_resolve_collision``,
        # ``_resolve_rectangle_collision`` via ``_rectangle_contact``, and
        # ``bodies_overlap``) start with; a pair it rejects would return
        # False there with no change, so the call is skipped. Positions
        # change only in a call that finds contact, so each body's cached
        # millimetre position is refreshed after every call that is made.
        # Results are identical; it saves the calls for the many pairs that
        # are far apart (candidate 5).
        pieces = self.pieces
        bodies = (*pieces, ball)
        count = len(pieces)
        xs = [body.position.x * PITCH_LENGTH_MM for body in bodies]
        ys = [body.position.y * PITCH_WIDTH_MM for body in bodies]
        rectangles = [body.half_length_mm is not None for body in bodies]
        ball_index = count
        for index in range(count):
            first = pieces[index]
            for other in range(index + 1, count):
                if _pair_apart(bodies, xs, ys, rectangles, index, other):
                    continue
                second = pieces[other]
                touched = self._resolve_collision(first, second)
                _refresh_mm(bodies, xs, ys, index, other)
                if touched:
                    self.last_piece_contacts.add(
                        frozenset((first.body_id, second.body_id))
                    )
                    step_contacts.append(
                        ContactEvent(
                            time_s, first.body_id, second.body_id, "piece"
                        )
                    )
            if _pair_apart(bodies, xs, ys, rectangles, index, ball_index):
                continue
            if bodies_overlap(first, ball):
                self.last_ball_contacts.add(first.body_id)
                step_contacts.append(
                    ContactEvent(time_s, first.body_id, ball.body_id, "ball")
                )
            self._resolve_collision(first, ball)
            _refresh_mm(bodies, xs, ys, index, ball_index)

        if step_contacts:
            if len(step_contacts) > 1:
                step_contacts.sort(key=self._defending_contact_rank)
            self.contact_log.extend(step_contacts)

        for piece in self.pieces:
            self._resolve_field_boundaries(piece)
        self._resolve_ball_boundaries()

    @staticmethod
    def _slide_kinematic(body: Body, elapsed_seconds: float) -> None:
        """Move a non-movable body along its slide, without friction.

        It stops, and its velocity becomes zero, when its Y reaches
        ``slide_stop_y`` (if set).

        Args:
            body: A goalkeeper making a knock.
            elapsed_seconds: Length of the sub-step in seconds.
        """
        velocity = body.velocity
        x = body.position.x + velocity.x * elapsed_seconds / PITCH_LENGTH_MM
        y = body.position.y + velocity.y * elapsed_seconds / PITCH_WIDTH_MM
        stop = body.slide_stop_y
        if stop is not None and (
            (velocity.y > 0.0 and y >= stop) or (velocity.y < 0.0 and y <= stop)
        ):
            y = stop
            body.velocity = Vector2(0.0, 0.0)
            body.slide_stop_y = None
        body.position = Vector2(x, y)

    def _defending_contact_rank(self, contact: ContactEvent) -> int:
        """Return 0 for a contact involving a defending piece, otherwise 1.

        Used as a stable sort key, so contacts in the same sub-step keep
        their detection order apart from defending touches moving first.

        Args:
            contact: A contact from the current sub-step.

        Returns:
            int: The sort rank.
        """
        flicking_team = self.last_flick_team
        if flicking_team is None:
            return 1
        for body in self.pieces:
            if (
                contact.involves(body.body_id)
                and body.team is not None
                and body.team != flicking_team
            ):
                return 0
        return 1

    @staticmethod
    def _apply_friction(velocity: Vector2, drop: float) -> Vector2:
        """Reduce speed by rolling friction without reversing direction."""
        speed = velocity.length
        if speed <= drop:
            return Vector2(0.0, 0.0)
        return velocity * ((speed - drop) / speed)

    @staticmethod
    def _resolve_collision(first: Body, second: Body) -> bool:
        """Separate overlapping circles and apply a restitution impulse.

        Pairs further apart than their combined radii along either axis are
        rejected before any vector is built; the result is the same as the
        full distance test, which never reports such pairs as touching.

        Args:
            first: One body.
            second: The other body.

        Returns:
            bool: Whether the two bodies were overlapping.
        """
        if first.is_rectangle or second.is_rectangle:
            return PhysicsWorld._resolve_rectangle_collision(first, second)
        minimum_distance = first.radius_mm + second.radius_mm
        first_x = first.position.x * PITCH_LENGTH_MM
        second_x = second.position.x * PITCH_LENGTH_MM
        offset_x = first_x - second_x
        if offset_x >= minimum_distance or -offset_x >= minimum_distance:
            return False
        first_y = first.position.y * PITCH_WIDTH_MM
        second_y = second.position.y * PITCH_WIDTH_MM
        offset_y = first_y - second_y
        if offset_y >= minimum_distance or -offset_y >= minimum_distance:
            return False
        distance = hypot(offset_x, offset_y)
        if distance >= minimum_distance:
            return False

        first_position = Vector2(first_x, first_y)
        second_position = Vector2(second_x, second_y)
        offset = Vector2(offset_x, offset_y)

        normal = offset.normalized()
        if distance == 0:
            normal = Vector2(1.0, 0.0)
        inverse_first = 1.0 / first.mass if first.movable else 0.0
        inverse_second = 1.0 / second.mass if second.movable else 0.0
        inverse_total = inverse_first + inverse_second
        if inverse_total == 0:
            return True

        overlap = minimum_distance - distance
        first_position = first_position + normal * (
            overlap * inverse_first / inverse_total
        )
        second_position = second_position - normal * (
            overlap * inverse_second / inverse_total
        )
        first.position = Vector2(
            first_position.x / PITCH_LENGTH_MM,
            first_position.y / PITCH_WIDTH_MM,
        )
        second.position = Vector2(
            second_position.x / PITCH_LENGTH_MM,
            second_position.y / PITCH_WIDTH_MM,
        )

        relative_velocity = first.velocity - second.velocity
        speed_along_normal = relative_velocity.dot(normal)
        if speed_along_normal >= 0:
            return True

        restitution = PIECE_RESTITUTION
        impulse = -(1.0 + restitution) * speed_along_normal / inverse_total
        impulse_vector = normal * impulse
        if first.movable:
            first.velocity = first.velocity + impulse_vector * inverse_first
        if second.movable:
            second.velocity = second.velocity - impulse_vector * inverse_second
        return True

    @staticmethod
    def _resolve_rectangle_collision(first: Body, second: Body) -> bool:
        """Separate a circle from a rectangle and apply a restitution impulse.

        Uses the same mass split and ``PIECE_RESTITUTION`` as two circles.
        The goalkeeper is not movable, so the circle takes all of it.

        Args:
            first: One body.
            second: The other body; exactly one of the two is a rectangle
                (two rectangles never touch).

        Returns:
            bool: Whether the two bodies were overlapping.
        """
        if first.is_rectangle and second.is_rectangle:
            return False
        if first.is_rectangle:
            contact = _rectangle_contact(first, second)
            if contact is None:
                return False
            # Normal from the rectangle (first) toward the circle (second);
            # the circle path below wants it from second toward first.
            normal = Vector2(-contact[0], -contact[1])
        else:
            contact = _rectangle_contact(second, first)
            if contact is None:
                return False
            normal = Vector2(contact[0], contact[1])
        overlap = contact[2]
        inverse_first = 1.0 / first.mass if first.movable else 0.0
        inverse_second = 1.0 / second.mass if second.movable else 0.0
        inverse_total = inverse_first + inverse_second
        if inverse_total == 0:
            return True
        first_shift = normal * (overlap * inverse_first / inverse_total)
        second_shift = normal * (overlap * inverse_second / inverse_total)
        first.position = Vector2(
            first.position.x + first_shift.x / PITCH_LENGTH_MM,
            first.position.y + first_shift.y / PITCH_WIDTH_MM,
        )
        second.position = Vector2(
            second.position.x - second_shift.x / PITCH_LENGTH_MM,
            second.position.y - second_shift.y / PITCH_WIDTH_MM,
        )
        speed_along_normal = (first.velocity - second.velocity).dot(normal)
        if speed_along_normal >= 0:
            return True
        impulse = -(1.0 + PIECE_RESTITUTION) * speed_along_normal / inverse_total
        impulse_vector = normal * impulse
        if first.movable:
            first.velocity = first.velocity + impulse_vector * inverse_first
        if second.movable:
            second.velocity = second.velocity - impulse_vector * inverse_second
        return True

    @staticmethod
    def _reflect_velocity(body: Body, axis: str, restitution: float) -> None:
        """Reflect one velocity component using the requested restitution."""
        component = body.velocity.x if axis == "x" else body.velocity.y
        reflected = -component * restitution
        if axis == "x":
            body.velocity = Vector2(reflected, body.velocity.y)
        else:
            body.velocity = Vector2(body.velocity.x, reflected)

    def _resolve_field_boundaries(self, body: Body) -> None:
        """Keep a field piece inside the pitch with perimeter rebound."""
        if not body.movable:
            return
        if body.kind == DUMMY_GOALKEEPER_KIND:
            self._resolve_dummy_boundaries(body)
            return
        radius_x = body.radius_mm / PITCH_LENGTH_MM
        radius_y = body.radius_mm / PITCH_WIDTH_MM
        if body.position.x < radius_x:
            body.position = Vector2(radius_x, body.position.y)
            if body.velocity.x < 0:
                self._reflect_velocity(body, "x", WALL_RESTITUTION)
        elif body.position.x > 1.0 - radius_x:
            body.position = Vector2(1.0 - radius_x, body.position.y)
            if body.velocity.x > 0:
                self._reflect_velocity(body, "x", WALL_RESTITUTION)
        if body.position.y < radius_y:
            body.position = Vector2(body.position.x, radius_y)
            if body.velocity.y < 0:
                self._reflect_velocity(body, "y", WALL_RESTITUTION)
        elif body.position.y > 1.0 - radius_y:
            body.position = Vector2(body.position.x, 1.0 - radius_y)
            if body.velocity.y > 0:
                self._reflect_velocity(body, "y", WALL_RESTITUTION)

    def _resolve_dummy_boundaries(self, body: Body) -> None:
        """Keep a dummy goalkeeper on the board or behind its own goal line.

        The dummy may stand behind its own goal line (Q75, Q99): within
        ``DUMMY_BEHIND_LINE_HALF_WIDTH_MM`` of the goal centre (the
        goal-area width, so in the net or in the frame beside it) the goal
        line does not stop it, and it is held within the net's depth and
        that width. Elsewhere it meets the perimeter as a field piece does.

        Args:
            body: The dummy goalkeeper.
        """
        radius_x = body.radius_mm / PITCH_LENGTH_MM
        radius_y = body.radius_mm / PITCH_WIDTH_MM
        home = body.team == HOME
        net_depth = (GOAL_DEPTH_MM - body.radius_mm) / PITCH_LENGTH_MM
        half_mouth = (
            DUMMY_BEHIND_LINE_HALF_WIDTH_MM - body.radius_mm
        ) / PITCH_WIDTH_MM
        in_net = body.position.x < 0.0 if home else body.position.x > 1.0
        if in_net:
            if body.position.y < 0.5 - half_mouth:
                body.position = Vector2(body.position.x, 0.5 - half_mouth)
                if body.velocity.y < 0:
                    self._reflect_velocity(body, "y", NET_RESTITUTION)
            elif body.position.y > 0.5 + half_mouth:
                body.position = Vector2(body.position.x, 0.5 + half_mouth)
                if body.velocity.y > 0:
                    self._reflect_velocity(body, "y", NET_RESTITUTION)
        in_mouth = abs(body.position.y - 0.5) <= half_mouth
        lower_x = -net_depth if home and in_mouth else radius_x
        upper_x = 1.0 + net_depth if not home and in_mouth else 1.0 - radius_x
        if body.position.x < lower_x:
            body.position = Vector2(lower_x, body.position.y)
            if body.velocity.x < 0:
                self._reflect_velocity(body, "x", WALL_RESTITUTION)
        elif body.position.x > upper_x:
            body.position = Vector2(upper_x, body.position.y)
            if body.velocity.x > 0:
                self._reflect_velocity(body, "x", WALL_RESTITUTION)
        if body.position.y < radius_y:
            body.position = Vector2(body.position.x, radius_y)
            if body.velocity.y < 0:
                self._reflect_velocity(body, "y", WALL_RESTITUTION)
        elif body.position.y > 1.0 - radius_y:
            body.position = Vector2(body.position.x, 1.0 - radius_y)
            if body.velocity.y > 0:
                self._reflect_velocity(body, "y", WALL_RESTITUTION)

    def _resolve_ball_boundaries(self) -> None:
        """Resolve touchline, goal-line, and post-goal net contacts."""
        ball = self.ball
        radius_x = ball.radius_mm / PITCH_LENGTH_MM
        radius_y = ball.radius_mm / PITCH_WIDTH_MM
        goal_half_opening = (GOAL_WIDTH_MM / 2.0 - ball.radius_mm)
        ball_y_mm = ball.position.y * PITCH_WIDTH_MM
        in_goal_mouth = abs(ball_y_mm - PITCH_WIDTH_MM / 2.0) <= goal_half_opening
        goal_line_offset_mm = abs(ball_y_mm - PITCH_WIDTH_MM / 2.0)
        in_penalty_area_span = (
            goal_line_offset_mm <= PENALTY_AREA_WIDTH_MM / 2.0
        )
        in_goal_area_span = goal_line_offset_mm <= GOAL_AREA_WIDTH_MM / 2.0
        goal_kick_contact = in_penalty_area_span and in_goal_area_span

        if ball.position.y < radius_y:
            ball.position = Vector2(ball.position.x, radius_y)
            if ball.velocity.y < 0:
                self._reflect_velocity(ball, "y", WALL_RESTITUTION)
        elif ball.position.y > 1.0 - radius_y:
            ball.position = Vector2(ball.position.x, 1.0 - radius_y)
            if ball.velocity.y > 0:
                self._reflect_velocity(ball, "y", WALL_RESTITUTION)

        if self.ball_in_net is not None:
            self._resolve_net_boundaries()
            return

        if ball.position.x < 0.0 and ball.velocity.x < 0:
            if in_goal_mouth:
                self._handle_goal_line("home")
            else:
                ball.position = Vector2(radius_x, ball.position.y)
                self._reflect_velocity(ball, "x", WALL_RESTITUTION)
                if goal_kick_contact:
                    self._transfer_possession()
        elif ball.position.x > 1.0 and ball.velocity.x > 0:
            if in_goal_mouth:
                self._handle_goal_line("away")
            else:
                ball.position = Vector2(1.0 - radius_x, ball.position.y)
                self._reflect_velocity(ball, "x", WALL_RESTITUTION)
                if goal_kick_contact:
                    self._transfer_possession()

        if ball.position.x >= 0.0 and ball.velocity.x < 0:
            if ball.position.x < radius_x and not in_goal_mouth:
                ball.position = Vector2(radius_x, ball.position.y)
                self._reflect_velocity(ball, "x", WALL_RESTITUTION)
                if goal_kick_contact:
                    self._transfer_possession()
        elif ball.position.x <= 1.0 and ball.velocity.x > 0:
            if ball.position.x > 1.0 - radius_x and not in_goal_mouth:
                ball.position = Vector2(1.0 - radius_x, ball.position.y)
                self._reflect_velocity(ball, "x", WALL_RESTITUTION)
                if goal_kick_contact:
                    self._transfer_possession()

        # Q103: outside the goal mouth, hold the ball's centre on its limit
        # whichever way it moves, as the touchlines do. A push from a piece
        # or the keeper could otherwise leave it past the line. Only the
        # position is corrected: no rebound and no goal-line contact.
        if GOAL_LINE_HOLDS_BALL and self.ball_in_net is None and not in_goal_mouth:
            if ball.position.x < radius_x:
                ball.position = Vector2(radius_x, ball.position.y)
            elif ball.position.x > 1.0 - radius_x:
                ball.position = Vector2(1.0 - radius_x, ball.position.y)

    def _handle_goal_line(self, goal_side: str) -> None:
        """Score an eligible shot or stop an ineligible attempt in the net.

        A flick scores at most once: after a goal, a ball that rebounds out
        of the net and goes back in (for example off the goalkeeper's back)
        re-enters the net without scoring again.

        Args:
            goal_side: ``"home"`` or ``"away"``, the goal the ball entered.
        """
        if self._goal_this_flick:
            self.ball_in_net = goal_side
            return
        target_team = HOME if goal_side == "home" else AWAY
        own_goal = self.last_flick_team == target_team
        shot_start_x = self._shot_start_x
        if self.last_flick_team is None:
            valid_goal = False
        elif own_goal:
            valid_goal = True
        elif shot_start_x is None:
            valid_goal = False
        elif self.last_flick_team == HOME:
            valid_goal = (
                shot_start_x
                > 1.0 - SHOOTING_AREA_DEPTH_MM / PITCH_LENGTH_MM
            )
        else:
            valid_goal = shot_start_x < SHOOTING_AREA_DEPTH_MM / PITCH_LENGTH_MM

        if valid_goal:
            scoring_team = AWAY if target_team == HOME else HOME
            if scoring_team == HOME:
                self.home_score += 1
            else:
                self.away_score += 1
            self.last_goal = GoalEvent(scoring_team, goal_side)
            self._goal_this_flick = True
            self.ball_in_net = goal_side
        else:
            self.ball_in_net = goal_side
            self.ball.velocity = Vector2(0.0, 0.0)
            self._transfer_possession()

    def _resolve_net_boundaries(self) -> None:
        """Apply damped rebounds inside the goal net."""
        goal_side = self.ball_in_net
        if goal_side is None:
            return

        ball = self.ball
        radius_x = ball.radius_mm / PITCH_LENGTH_MM
        half_net_width = (GOAL_WIDTH_MM / 2.0 - ball.radius_mm) / PITCH_WIDTH_MM
        lower_y = 0.5 - half_net_width
        upper_y = 0.5 + half_net_width
        if ball.position.y < lower_y:
            ball.position = Vector2(ball.position.x, lower_y)
            if ball.velocity.y < 0:
                self._reflect_velocity(ball, "y", NET_RESTITUTION)
        elif ball.position.y > upper_y:
            ball.position = Vector2(ball.position.x, upper_y)
            if ball.velocity.y > 0:
                self._reflect_velocity(ball, "y", NET_RESTITUTION)

        if goal_side == "home":
            back_wall = (-GOAL_DEPTH_MM + ball.radius_mm) / PITCH_LENGTH_MM
            if ball.position.x < back_wall:
                ball.position = Vector2(back_wall, ball.position.y)
                if ball.velocity.x < 0:
                    self._reflect_velocity(ball, "x", NET_RESTITUTION)
            elif ball.position.x > 0.0:
                self.ball_in_net = None
        else:
            back_wall = 1.0 + (GOAL_DEPTH_MM - ball.radius_mm) / PITCH_LENGTH_MM
            if ball.position.x > back_wall:
                ball.position = Vector2(back_wall, ball.position.y)
                if ball.velocity.x > 0:
                    self._reflect_velocity(ball, "x", NET_RESTITUTION)
            elif ball.position.x < 1.0:
                self.ball_in_net = None

    def _transfer_possession(self) -> None:
        """Give possession to the player opposing the last flicking team."""
        if self.last_flick_team is not None:
            self.possession = AWAY if self.last_flick_team == HOME else HOME
