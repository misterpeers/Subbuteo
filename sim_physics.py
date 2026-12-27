"""Headless physics for flicking Subbuteo pieces and the ball.

The board, its bodies and the match rules that belong to it (goals, goal-line
possession changes, the contact record). The motion itself, from one contact
to the next, is worked out by ``sim_motion``.
"""

from dataclasses import dataclass, replace
from math import hypot, sqrt
from typing import Literal

from sim_motion import LEFT, TOUCH_MM, Motion, Mover, Pocket, box_gap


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
GOALKEEPER_SPEED_MM_S = 300.0
# How far its centre may be from the middle of the goal: its outer edge stops
# at the post (Q66).
GOALKEEPER_RANGE_MM = GOAL_WIDTH_MM / 2.0 - GOALKEEPER_WIDTH_MM / 2.0
# Q114, Q121, Q122 and Q125: during a shot the defending goalkeeper slides along its
# rod toward where the ball will pass, a reaction time after the ball is struck
# or its course changes. With ``GOALKEEPER_SEES_THE_FLICK`` the time counts from
# the flick itself, though it never moves before the ball does (measured with
# 0.10 s and not kept: it nearly shut the goal). The reaction time suits the
# speed of the shots, so it goes with the weights below: 0.15 s with the old,
# heavier pieces, whose shots were half as fast again.
GOALKEEPER_REACTS = True
GOALKEEPER_SEES_THE_FLICK = False
GOALKEEPER_REACTION_S = 0.25
# It stops this far short of a piece in its way, and does not bother with a
# slide shorter than this (mm).
GOALKEEPER_SLIDE_GAP_MM = 0.5
# Never used in a collision: nothing can push the goalkeeper off its rod.
GOALKEEPER_MASS = 30.0
# Q124 and Q125: what a field piece and the ball weigh, in grams. The 1995 FISTF
# rules give a figure 1.4 to 2.8 g and the ball 1.5 g. Only the ratio matters: it
# sets how far the ball pushes a piece it hits, and how fast a flicked piece sends
# it. The original uses 22 and 2.7, so its pieces hardly move when the ball hits.
PIECE_MASS = 2.1
BALL_MASS = 1.5
DUMMY_GOALKEEPER_KIND = "dummy_goalkeeper"
WALL_RESTITUTION = 0.65
PIECE_RESTITUTION = 0.6
NET_RESTITUTION = 0.3
# Q99: a dummy goalkeeper may stand behind its own goal line within the
# goal-area width (inside the net, or in the frame beside it), not only
# level with the goal mouth (``GOAL_WIDTH_MM / 2.0`` before Q99).
DUMMY_BEHIND_LINE_HALF_WIDTH_MM = GOAL_AREA_WIDTH_MM / 2.0
MAX_FLICK_SPEED_MM_S = 1200.0
MAX_DRAG_MM = 300.0
MIN_FLICK_DRAG_MM = 4.0
PIECE_FRICTION_MM_S2 = 1200.0
# Q119: chosen by watching 600, 450 and 270. The original uses 900; the ball in
# the user's video slowed at about 270.
BALL_FRICTION_MM_S2 = 450.0
# The longest a board is run when asked to run until everything stops (s).
MAX_SETTLE_SECONDS = 10.0
# How many times overlapping bodies on a newly placed board are moved apart
# at most. It stops as soon as nothing overlaps, so legal boards need one.
MAX_SEPARATION_PASSES = 200
# What lies beyond the goal lines for the ball: the goal mouth, narrowed by
# the ball's radius either side, and the net behind it.
# Q117, kept in Q120: round goalposts, standing just outside the opening with
# their fronts level with the goal line, so nothing sticks out into the pitch
# and only the ball can meet them. Off, the opening has a flat, square edge.
# Measured over 120 matches: goals 118 to 126, 27 of them in off a post.
ROUND_GOALPOSTS = True
GOALPOST_RADIUS_MM = 2.0
FLAT_BALL_POCKET, POSTS_BALL_POCKET = (
    Pocket(
        GOAL_WIDTH_MM / 2.0 - BALL_RADIUS_MM,
        GOAL_DEPTH_MM - BALL_RADIUS_MM,
        left=True,
        right=True,
        back_restitution=NET_RESTITUTION,
        is_goal=True,
        post_radius=post_radius,
        body_radius=BALL_RADIUS_MM,
    )
    for post_radius in (None, GOALPOST_RADIUS_MM)
)
# And for a dummy goalkeeper: the strip behind its own goal line (Q75, Q99).
HOME_DUMMY_POCKET, AWAY_DUMMY_POCKET = (
    Pocket(
        DUMMY_BEHIND_LINE_HALF_WIDTH_MM - PIECE_RADIUS_MM,
        GOAL_DEPTH_MM - PIECE_RADIUS_MM,
        left=left,
        right=not left,
        back_restitution=WALL_RESTITUTION,
        is_goal=False,
    )
    for left in (True, False)
)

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


def _gap_between(first: Mover, second: Mover) -> tuple[float, float, float]:
    """Return the gap between two engine bodies and its direction.

    Args:
        first: One body.
        second: The other; two rectangles never meet.

    Returns:
        tuple[float, float, float]: The gap (mm, below zero when they
        overlap) and the unit vector from the second toward the first.
    """
    dx, dy = first.x - second.x, first.y - second.y
    if first.half_x is not None and first.half_y is not None:
        if second.half_x is not None:
            return PITCH_LENGTH_MM, 1.0, 0.0
        gap, nx, ny = box_gap(-dx, -dy, first.half_x, first.half_y, second.radius)
        return gap, -nx, -ny
    if second.half_x is not None and second.half_y is not None:
        return box_gap(dx, dy, second.half_x, second.half_y, first.radius)
    reach = first.radius + second.radius
    if abs(dx) >= reach or abs(dy) >= reach:
        return max(abs(dx), abs(dy)) - reach, 1.0, 0.0
    distance = hypot(dx, dy)
    if distance == 0.0:
        return -reach, 1.0, 0.0
    return distance - reach, dx / distance, dy / distance


def _clear_slide(motion: Motion, keeper: Mover, here: float, target: float) -> float:
    """Return how far along its rod a goalkeeper can slide without a collision.

    Args:
        motion: The motion under way.
        keeper: The goalkeeper's rectangle.
        here: Y of its centre now (mm).
        target: Y it would like to reach.

    Returns:
        float: The target, or the last Y before ``GOALKEEPER_SLIDE_GAP_MM`` from
        a piece in the way as the pieces stand now. The ball is not in the way.
    """
    assert keeper.half_x is not None and keeper.half_y is not None
    onward = 1.0 if target > here else -1.0
    free = abs(target - here)
    for other in motion.movers[:-1]:
        if other is keeper or other.half_x is not None:
            continue
        x, y = other.position_at(motion.now)
        beside = max(0.0, abs(x - keeper.x) - keeper.half_x)
        ahead = (y - here) * onward
        if beside >= other.radius or ahead <= 0.0:
            continue
        reach = keeper.half_y + sqrt(other.radius**2 - beside**2)
        free = min(free, max(0.0, ahead - reach - GOALKEEPER_SLIDE_GAP_MM))
    return here + onward * free


def _hold_inside(mover: Mover) -> bool:
    """Put an engine body back inside the area it may occupy.

    A body with a goal pocket may also be behind the goal line, within the
    pocket's width and depth, and clear of any round goalposts. Q103: anywhere else the goal line holds the
    ball, as the touchlines do.

    Args:
        mover: The body, moved in place.

    Returns:
        bool: Whether it had to be moved.
    """
    radius = mover.radius
    x = mover.x
    y = max(radius, min(PITCH_WIDTH_MM - radius, mover.y))
    if not radius <= x <= PITCH_LENGTH_MM - radius:
        leftward = x < radius
        depth = x if leftward else PITCH_LENGTH_MM - x
        offset = y - PITCH_WIDTH_MM / 2.0
        pocket = mover.pocket
        if pocket is not None and not (pocket.left if leftward else pocket.right):
            pocket = None
        beside_post = (
            pocket is not None
            and pocket.post_radius is not None
            and depth > -pocket.post_radius
            and pocket.half_width < abs(offset) < pocket.mouth
        )
        if pocket is not None and beside_post:
            # Between the opening and the flat goal line: clear of the post.
            post = pocket.mouth if offset > 0.0 else -pocket.mouth
            dx, dy = depth + pocket.post_radius, offset - post
            distance = hypot(dx, dy)
            if distance < pocket.post_reach:
                depth = dx / distance * pocket.post_reach - pocket.post_radius
                y = PITCH_WIDTH_MM / 2.0 + post + dy / distance * pocket.post_reach
        elif pocket is not None and (depth < 0.0 or abs(offset) <= pocket.half_width):
            offset = max(-pocket.half_width, min(pocket.half_width, offset))
            y = PITCH_WIDTH_MM / 2.0 + offset
            depth = max(-pocket.depth, depth)
        else:
            depth = radius
        x = depth if leftward else PITCH_LENGTH_MM - depth
    moved = abs(x - mover.x) > TOUCH_MM or abs(y - mover.y) > TOUCH_MM
    if x != mover.x or y != mover.y:
        mover.x, mover.y = x, y
        mover.changed = True
    return moved


@dataclass(frozen=True)
class ContactEvent:
    """Record one contact between two bodies, in the order contacts happen.

    Attributes:
        time_s: World time of the contact (``PhysicsWorld.time_s``).
        first_id: The piece involved. For a ball contact this is the piece.
        second_id: The other piece, or the ball's identifier.
        kind: ``"ball"`` for a piece touching the ball, ``"piece"`` for two
            pieces touching.
        ball_position: Where the ball was at that moment, for a ball
            contact. Rules that depend on how far the ball had gone read
            this, so they do not depend on the frame length.
    """

    time_s: float
    first_id: str
    second_id: str
    kind: Literal["ball", "piece"]
    ball_position: Vector2 | None = None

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
    """Describe a goal scored by one team.

    Attributes:
        scoring_team: The team that scored.
        goal_side: The goal the ball entered, ``"home"`` or ``"away"``.
        speed_mm_s: How fast the ball was moving as it crossed the line.
    """

    scoring_team: str
    goal_side: str
    speed_mm_s: float = 0.0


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
        # When the current flick was made, for the goalkeeper's reaction.
        self._flicked_at_s = 0.0
        # How long each team's goalkeeper takes to react, in seconds, if not the usual
        # ``GOALKEEPER_REACTION_S`` (a team's goalkeeping rating sets it).
        self.goalkeeper_reactions: dict[str, float] = {}
        # The motion under way (``None`` when everything is at rest), its
        # clock, and the board as it was last left, to notice changes.
        self._motion: Motion | None = None
        self._motion_clock = 0.0
        self._motion_origin_s = 0.0
        self._seen: list[tuple[Body, Vector2, Vector2]] = []
        self._seen_net: str | None = None
        self._clean: tuple[Vector2, ...] = ()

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
                    mass=PIECE_MASS,
                    team=HOME,
                    friction_mm_s2=PIECE_FRICTION_MM_S2,
                )
            )
            pieces.append(
                Body(
                    body_id=f"away-{index}",
                    position=Vector2(0.75, y),
                    radius_mm=PIECE_RADIUS_MM,
                    mass=PIECE_MASS,
                    team=AWAY,
                    friction_mm_s2=PIECE_FRICTION_MM_S2,
                )
            )

        pieces.extend((goalkeeper_body(HOME), goalkeeper_body(AWAY)))
        ball = Body(
            body_id="ball",
            position=Vector2(0.5, 0.5),
            radius_mm=BALL_RADIUS_MM,
            mass=BALL_MASS,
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
        clone._flicked_at_s = self._flicked_at_s
        clone.goalkeeper_reactions = self.goalkeeper_reactions
        clone._motion = None
        clone._motion_clock = 0.0
        clone._motion_origin_s = 0.0
        clone._seen = []
        clone._seen_net = None
        clone._clean = self._clean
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
        self._flicked_at_s = self.time_s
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
            mass=PIECE_MASS,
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
        """Advance the world by a length of time.

        Every contact inside that time is handled at the moment it happens,
        so how a run is divided into steps does not change its result.

        Args:
            elapsed_seconds: Seconds to simulate. Non-positive values do not
                advance the world.
        """
        self._clear_records()
        if elapsed_seconds <= 0:
            return
        self._run(elapsed_seconds, to_rest=False, stop_at_goal=False)

    def run_until_settled(
        self,
        max_seconds: float = MAX_SETTLE_SECONDS,
        *,
        stop_at_goal: bool = True,
    ) -> bool:
        """Run the world in one go until every body has stopped.

        Gives exactly the result of repeated ``step`` calls, only faster.
        The contact records and ``last_goal`` then cover the whole run.

        Args:
            max_seconds: The most time to simulate.
            stop_at_goal: Whether to stop at the moment a goal is scored
                (call again to carry on from there).

        Returns:
            bool: Whether everything has stopped.
        """
        self._clear_records()
        return self._run(max_seconds, to_rest=True, stop_at_goal=stop_at_goal)

    def _clear_records(self) -> None:
        """Start new contact and goal records for the next step."""
        self.last_goal = None
        self.last_ball_contacts.clear()
        self.last_piece_contacts.clear()
        self.contact_log = []

    def _run(self, seconds: float, *, to_rest: bool, stop_at_goal: bool) -> bool:
        """Advance the motion, ruling on each contact and goal as it happens.

        Args:
            seconds: Time to simulate.
            to_rest: Whether to end the run as soon as everything stops,
                instead of letting the clock run on.
            stop_at_goal: Whether to end the run at a goal.

        Returns:
            bool: Whether everything has stopped.
        """
        motion = self._current_motion()
        if motion is None:
            if not to_rest:
                self.time_s += seconds
            return True
        started = self._motion_clock
        until = started + seconds
        while (event := motion.next_event(until)) is not None:
            self._rule_on(motion, event)
            if stop_at_goal and self.last_goal is not None:
                until = motion.now
                break
        settled = not motion.moving
        if to_rest and settled:
            until = max(started, motion.now)
        self._motion_clock = until
        self.time_s += until - started
        self._write_back(motion, until)
        if settled:
            self._motion = None
            self._clean = tuple(body.position for body in self._bodies())
        return settled

    def _bodies(self) -> tuple[Body, ...]:
        """Return every piece, then the ball, in the engine's order."""
        return (*self.pieces, self.ball)

    def _current_motion(self) -> Motion | None:
        """Return the motion under way, starting afresh if the board changed.

        The engine keeps its own exact record of each slide. If anything has
        been moved, flicked, added or taken off since the last step, that
        record is replaced by one read from the bodies.

        Returns:
            Motion | None: The motion, or ``None`` if everything is at rest.
        """
        bodies = self._bodies()
        seen = self._seen
        if len(seen) == len(bodies) and self._seen_net == self.ball_in_net:
            for body, (known, position, velocity) in zip(bodies, seen):
                if (
                    body is not known
                    or body.position is not position
                    or body.velocity is not velocity
                ):
                    break
            else:
                return self._motion

        movers = [self._mover(body) for body in bodies]
        flicking_team = self.last_flick_team
        defenders = frozenset(
            index
            for index, body in enumerate(bodies)
            if flicking_team is not None
            and body.team is not None
            and body.team != flicking_team
        )
        if self._clean != tuple(body.position for body in bodies):
            self._separate(movers, defenders)
        self._motion_origin_s = self.time_s
        self._motion_clock = 0.0
        self._motion = None
        if any(mover.speed != 0.0 for mover in movers):
            keeper = self._reacting_goalkeeper() if GOALKEEPER_REACTS else None
            reaction = GOALKEEPER_REACTION_S
            if keeper is not None:
                team = self.pieces[keeper].team
                reaction = self.goalkeeper_reactions.get(team, reaction)
            self._motion = Motion(
                movers,
                length=PITCH_LENGTH_MM,
                width=PITCH_WIDTH_MM,
                contact_restitution=PIECE_RESTITUTION,
                wall_restitution=WALL_RESTITUTION,
                net_restitution=NET_RESTITUTION,
                defenders=defenders,
                watched=None if keeper is None else len(movers) - 1,
                reaction=reaction,
                first_look=(
                    self._flicked_at_s - self.time_s + reaction
                    if GOALKEEPER_SEES_THE_FLICK
                    else None
                ),
            )
        self._store(bodies, movers, 0.0)
        self._clean = tuple(body.position for body in bodies)
        return self._motion

    def _mover(self, body: Body) -> Mover:
        """Describe one body to the motion engine, in millimetres.

        Args:
            body: A piece, a goalkeeper or the ball.

        Returns:
            Mover: The engine's version of it.
        """
        pocket: Pocket | None = None
        if body is self.ball:
            pocket = POSTS_BALL_POCKET if ROUND_GOALPOSTS else FLAT_BALL_POCKET
        elif body.kind == DUMMY_GOALKEEPER_KIND:
            pocket = HOME_DUMMY_POCKET if body.team == HOME else AWAY_DUMMY_POCKET
        stop = body.slide_stop_y
        return Mover(
            body.position.x * PITCH_LENGTH_MM,
            body.position.y * PITCH_WIDTH_MM,
            body.velocity.x,
            body.velocity.y,
            body.radius_mm,
            1.0 / body.mass if body.movable else 0.0,
            body.friction_mm_s2 if body.movable else 0.0,
            half_x=body.half_length_mm,
            half_y=body.half_width_mm,
            stop_y=None if stop is None else stop * PITCH_WIDTH_MM,
            pocket=pocket,
            netted=body is self.ball and self.ball_in_net is not None,
        )

    def _write_back(self, motion: Motion, clock: float) -> None:
        """Show the bodies where they are at an engine time.

        Args:
            motion: The motion under way.
            clock: The engine time to show.
        """
        self._store(self._bodies(), motion.movers, clock)

    def _store(
        self, bodies: tuple[Body, ...], movers: list[Mover], clock: float
    ) -> None:
        """Copy the engine's positions and velocities to the bodies.

        Bodies at rest that nothing has touched keep the very same position
        object, which is how ``_current_motion`` tells that nobody else has
        moved them.

        Args:
            bodies: The bodies, in engine order.
            movers: The engine's bodies.
            clock: The engine time to read them at.
        """
        for body, mover in zip(bodies, movers):
            if mover.speed != 0.0 or mover.changed:
                x, y = mover.position_at(clock)
                body.position = Vector2(x / PITCH_LENGTH_MM, y / PITCH_WIDTH_MM)
                body.velocity = Vector2(*mover.velocity_at(clock))
                if mover.stop_y is None:
                    body.slide_stop_y = None
                elif body.slide_stop_y is None:
                    body.slide_stop_y = mover.stop_y / PITCH_WIDTH_MM
                mover.changed = False
        self._seen = [(body, body.position, body.velocity) for body in bodies]
        self._seen_net = self.ball_in_net

    def _rule_on(self, motion: Motion, event: tuple) -> None:
        """Apply the match rules to something the engine reports.

        Args:
            motion: The motion under way.
            event: An event from ``Motion.next_event``.
        """
        kind = event[0]
        if kind == "contact":
            first, second = sorted(event[1:])
            self._record_contact(
                self._motion_origin_s + motion.now, first, second, motion.movers
            )
        elif kind == "line":
            offset = abs(event[3] - PITCH_WIDTH_MM / 2.0)
            if offset <= min(PENALTY_AREA_WIDTH_MM, GOAL_AREA_WIDTH_MM) / 2.0:
                self._transfer_possession()
        elif kind == "goal":
            runs_on = self._handle_goal_line(
                HOME if event[2] == LEFT else AWAY,
                hypot(*motion.movers[event[1]].velocity_at(motion.now)),
            )
            motion.enter_net(event[1], stop=not runs_on)
        elif kind == "out":
            self.ball_in_net = None
        elif kind == "look":
            self._goalkeeper_looks(motion, *event[1:])

    def _reacting_goalkeeper(self) -> int | None:
        """Return the index of the goalkeeper facing the current flick, if any."""
        if self.last_flick_team is None:
            return None
        for index, body in enumerate(self.pieces):
            if (
                body.kind == "goalkeeper"
                and body.team != self.last_flick_team
                and body.is_rectangle
            ):
                return index
        return None

    def _goalkeeper_looks(
        self, motion: Motion, x: float, y: float, vx: float, vy: float
    ) -> None:
        """Set the defending goalkeeper sliding toward a shot, or stop it.

        It goes by the course it saw a reaction time ago, so a deflection sends
        it the wrong way for a moment. A ball is a shot if that course starts in
        front of the goalkeeper and reaches the goal mouth or a post. The
        goalkeeper slides to where the ball would pass it, no further than the
        post, and stops short of any piece now in its way. For any other ball it
        stops where it is.

        Args:
            motion: The motion under way.
            x: Where the ball was when it set off on that course (mm).
            y: The same along Y.
            vx: Its velocity then, along X (mm/s).
            vy: The same along Y.
        """
        index = self._reacting_goalkeeper()
        assert index is not None
        keeper, ball = motion.movers[index], motion.movers[-1]
        middle = PITCH_WIDTH_MM / 2.0
        if self.pieces[index].team == HOME:
            depth, keeper_depth, toward = x, keeper.x, -vx
        else:
            depth, keeper_depth = PITCH_LENGTH_MM - x, PITCH_LENGTH_MM - keeper.x
            toward = vx
        speed = hypot(vx, vy)
        if (
            toward <= 0.0
            or depth <= keeper_depth
            or speed * speed <= 2.0 * ball.slowing * depth * speed / toward
            or abs(y + vy / toward * depth - middle)
            > GOAL_WIDTH_MM / 2.0 + GOALPOST_RADIUS_MM
        ):
            motion.halt(index)
            return
        _, here = keeper.position_at(motion.now)
        target = y + vy / toward * (depth - keeper_depth)
        target = max(
            middle - GOALKEEPER_RANGE_MM, min(middle + GOALKEEPER_RANGE_MM, target)
        )
        stop = _clear_slide(motion, keeper, here, target)
        if abs(stop - here) < GOALKEEPER_SLIDE_GAP_MM:
            motion.halt(index)
        else:
            motion.drive(index, GOALKEEPER_SPEED_MM_S, stop)

    def _record_contact(
        self, time_s: float, first: int, second: int, movers: list[Mover]
    ) -> None:
        """Add a contact to the step's records.

        Args:
            time_s: World time of the contact.
            first: Engine index of one body.
            second: Engine index of the other; the ball has the last index.
            movers: The engine's bodies, at the moment of the contact.
        """
        first_id = self.pieces[first].body_id
        if second == len(self.pieces):
            ball = movers[second]
            self.last_ball_contacts.add(first_id)
            self.contact_log.append(
                ContactEvent(
                    time_s,
                    first_id,
                    self.ball.body_id,
                    "ball",
                    Vector2(ball.x / PITCH_LENGTH_MM, ball.y / PITCH_WIDTH_MM),
                )
            )
            return
        second_id = self.pieces[second].body_id
        self.last_piece_contacts.add(frozenset((first_id, second_id)))
        self.contact_log.append(ContactEvent(time_s, first_id, second_id, "piece"))

    def _separate(
        self,
        movers: list[Mover],
        defenders: frozenset[int],
    ) -> None:
        """Put a newly placed board in order before it moves.

        The engine never lets bodies overlap, but a board can be handed over
        that way (a piece dragged onto another in the editor, or a test).
        Bodies outside the pitch are put back on its edge and overlapping
        ones are moved apart, the lighter one further. An overlapping pair
        counts as a contact; if it is closing, the engine records it.

        Args:
            movers: The engine's bodies, moved in place.
            defenders: Indices whose contacts are listed first (Q12).
        """
        touched: list[tuple[int, int]] = []
        for _ in range(MAX_SEPARATION_PASSES):
            moved = False
            for mover in movers:
                if mover.inverse_mass > 0.0 and _hold_inside(mover):
                    moved = True
            for index, first in enumerate(movers):
                for slot in range(index + 1, len(movers)):
                    second = movers[slot]
                    total = first.inverse_mass + second.inverse_mass
                    if total == 0.0:
                        continue
                    gap, nx, ny = _gap_between(first, second)
                    if gap >= -TOUCH_MM:
                        continue
                    share = -gap / total
                    first.x += nx * share * first.inverse_mass
                    first.y += ny * share * first.inverse_mass
                    second.x -= nx * share * second.inverse_mass
                    second.y -= ny * share * second.inverse_mass
                    first.changed = second.changed = moved = True
                    closing = (
                        (second.ux * second.speed - first.ux * first.speed) * nx
                        + (second.uy * second.speed - first.uy * first.speed) * ny
                    )
                    pair = (index, slot)
                    if closing <= 0.0 and pair not in touched:
                        touched.append(pair)
            if not moved:
                break
        touched.sort(
            key=lambda pair: 0 if pair[0] in defenders or pair[1] in defenders else 1
        )
        for first_index, second_index in touched:
            self._record_contact(self.time_s, first_index, second_index, movers)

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

    def _handle_goal_line(self, goal_side: str, speed_mm_s: float) -> bool:
        """Score an eligible shot or stop an ineligible attempt in the net.

        A flick scores at most once: after a goal, a ball that rebounds out
        of the net and goes back in (for example off the goalkeeper's back)
        re-enters the net without scoring again.

        Args:
            goal_side: ``"home"`` or ``"away"``, the goal the ball entered.
            speed_mm_s: The ball's speed as it crosses the line.

        Returns:
            bool: Whether the ball runs on into the net; otherwise it stops
            just behind the line.
        """
        self.ball_in_net = goal_side
        if self._goal_this_flick:
            return True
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

        if not valid_goal:
            self._transfer_possession()
            return False
        scoring_team = AWAY if target_team == HOME else HOME
        if scoring_team == HOME:
            self.home_score += 1
        else:
            self.away_score += 1
        self.last_goal = GoalEvent(scoring_team, goal_side, speed_mm_s)
        self._goal_this_flick = True
        return True

    def _transfer_possession(self) -> None:
        """Give possession to the player opposing the last flicking team."""
        if self.last_flick_team is not None:
            self.possession = AWAY if self.last_flick_team == HOME else HOME
