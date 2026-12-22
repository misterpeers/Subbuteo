"""Contact-to-contact motion: the offshoot's physics engine.

Between contacts every body slides in a straight line and slows at a steady
rate, so its position at any moment is a formula. This engine works out when
the next contact, rebound or stop happens and jumps straight to it, instead of
moving everything in small time steps and noticing overlaps afterwards.

Two consequences matter to the rest of the simulator:

- **Contacts are exact.** The ball leaves a piece along the true line between
  their centres, however fast the piece was moving.
- **Frame length does not matter.** Each body keeps the start of its current
  slide (its *anchor*); asking where it is at some moment only reads the
  formula. The sequence of contacts is therefore bit-for-bit the same whether
  the motion is drawn at 60 frames a second or run in one go.

The engine works in pitch millimetres and seconds, knows nothing about teams,
possession or goals, and imports nothing from the simulator.
``sim_physics.PhysicsWorld`` hands it the board and rules on the events it
reports.
"""

from heapq import heappop, heappush
from math import hypot, inf, sqrt


# Bodies closer than this are touching (mm).
TOUCH_MM = 1e-7
# How closely a meeting time between two moving bodies is solved (mm of gap).
SOLVE_MM = 1e-9
# Two events closer together than this count as simultaneous (s), so the
# lower rank goes first (Q12: a defending touch wins a tie).
TIE_S = 1e-9
# After any contact two bodies part at this speed at least (mm/s). Without it
# a body squeezed between two others would need endless ever-smaller contacts.
# At 3 mm/s a body slides about 0.005 mm, so it cannot be seen.
MIN_PARTING_MM_S = 3.0
# A body meeting a wall slower than this stays against it (mm/s).
WALL_REST_MM_S = 5.0
# A ball stopped as it enters the net is placed this far behind the line (mm).
NET_ENTRY_MM = 0.01
# If this many events in a row take no measurable time, the bodies involved
# are jammed and are stopped. A safety net; not seen in play.
JAM_EVENTS = 400

LEFT = "left"
RIGHT = "right"

# Event ranks for simultaneous events: lower goes first.
RANK_DEFENDER = 0
RANK_CONTACT = 1
RANK_SOLO = 2


class Pocket:
    """An opening in a goal line that a body may pass into.

    For the ball it is the goal mouth and the net behind it; for a dummy
    goalkeeper it is the strip behind its own goal line.

    With ``post_radius`` set, a round post stands at each side of the opening,
    just behind the goal line so that its front is level with the line. The
    body then rebounds along the true line between the two centres, instead of
    off a square edge. ``post_reach`` is the distance between those centres when
    they touch, and ``mouth`` how far from the middle the body can be and still
    meet a post, or pass, rather than the flat goal line.
    """

    __slots__ = (
        "half_width", "depth", "left", "right", "back_restitution", "is_goal",
        "post_radius", "post_reach", "mouth",
    )

    def __init__(
        self,
        half_width: float,
        depth: float,
        *,
        left: bool,
        right: bool,
        back_restitution: float,
        is_goal: bool,
        post_radius: float | None = None,
        body_radius: float = 0.0,
    ) -> None:
        """Describe the opening for one body, measured to the body's centre.

        Args:
            half_width: How far from the middle of the goal line the body's
                centre may be and still pass (mm).
            depth: How far behind the goal line its centre may go (mm).
            left: Whether the goal line at X = 0 is open to it.
            right: Whether the goal line at the far end is open to it.
            back_restitution: Rebound speed kept at the back.
            is_goal: Whether crossing the goal line is reported (the ball).
            post_radius: Radius of the round posts (mm), or ``None`` for the
                flat, square edge.
            body_radius: Radius of the body itself (mm); used with posts.
        """
        self.half_width = half_width
        self.depth = depth
        self.left = left
        self.right = right
        self.back_restitution = back_restitution
        self.is_goal = is_goal
        self.post_radius = post_radius
        self.post_reach = 0.0 if post_radius is None else post_radius + body_radius
        self.mouth = half_width + self.post_reach


class Mover:
    """One body's shape and its current straight-line slide.

    Attributes:
        index: Position in the engine's list of bodies.
        x: X at the anchor (mm).
        y: Y at the anchor (mm).
        ux: X part of the direction of travel (unit vector).
        uy: Y part of the direction of travel.
        speed: Speed at the anchor (mm/s); 0 when at rest.
        slowing: Steady deceleration (mm/s²); 0 for a driven body.
        start: Engine time of the anchor (s).
        rest_at: Engine time at which it will stop by itself.
        radius: Radius of a circle (mm); unused for a rectangle.
        inverse_mass: 1 / mass, or 0 if it cannot be pushed.
        half_x: Half the length of a rectangle along X, or ``None``.
        half_y: Half its width along Y.
        stop_y: Where a driven rectangle's slide ends (mm), if anywhere.
        pocket: The goal-line opening it may use, if any.
        netted: Whether the ball counts as inside the net.
        solo_at: Time of its next event on its own (wall, line or stop).
        version: Goes up whenever its slide changes, so events worked out
            for an earlier slide are ignored.
        changed: Whether it has been touched since the caller last looked.
    """

    __slots__ = (
        "index", "x", "y", "ux", "uy", "speed", "slowing", "start", "rest_at",
        "radius", "inverse_mass", "half_x", "half_y", "stop_y", "pocket",
        "netted", "solo_at", "version", "changed",
    )

    def __init__(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        radius: float,
        inverse_mass: float,
        slowing: float,
        *,
        half_x: float | None = None,
        half_y: float | None = None,
        stop_y: float | None = None,
        pocket: Pocket | None = None,
        netted: bool = False,
    ) -> None:
        """Create a body from its position and velocity.

        Args:
            x: X position (mm).
            y: Y position (mm).
            vx: X velocity (mm/s).
            vy: Y velocity (mm/s).
            radius: Radius of a circle (mm).
            inverse_mass: 1 / mass, or 0 for a body that cannot be pushed.
            slowing: Steady deceleration (mm/s²).
            half_x: Half-length along X of a rectangle.
            half_y: Half-width along Y of a rectangle.
            stop_y: Where a driven rectangle stops (mm).
            pocket: The goal-line opening it may use.
            netted: Whether it starts inside the net.
        """
        self.index = 0
        self.x = x
        self.y = y
        self.slowing = slowing
        self.start = 0.0
        self.radius = radius
        self.inverse_mass = inverse_mass
        self.half_x = half_x
        self.half_y = half_y
        self.stop_y = stop_y
        self.pocket = pocket
        self.netted = netted
        self.solo_at = inf
        self.version = 0
        self.changed = False
        self.set_velocity(vx, vy)

    def set_velocity(self, vx: float, vy: float) -> None:
        """Start a new slide from the current anchor.

        Args:
            vx: X velocity (mm/s).
            vy: Y velocity (mm/s).
        """
        speed = hypot(vx, vy)
        if speed < 1e-9:
            self.ux = self.uy = self.speed = 0.0
            self.rest_at = self.start
            return
        self.ux = vx / speed
        self.uy = vy / speed
        self.speed = speed
        self.rest_at = self.start + speed / self.slowing if self.slowing > 0.0 else inf

    def position_at(self, time: float) -> tuple[float, float]:
        """Return where the body is at an engine time during this slide.

        Args:
            time: Engine time, not before the anchor.

        Returns:
            tuple[float, float]: X and Y (mm).
        """
        speed = self.speed
        if speed == 0.0:
            return self.x, self.y
        elapsed = time - self.start
        if time >= self.rest_at:
            travelled = speed * speed / (2.0 * self.slowing)
        else:
            travelled = elapsed * (speed - self.slowing * elapsed / 2.0)
        return self.x + self.ux * travelled, self.y + self.uy * travelled

    def velocity_at(self, time: float) -> tuple[float, float]:
        """Return the body's velocity at an engine time during this slide.

        Args:
            time: Engine time, not before the anchor.

        Returns:
            tuple[float, float]: X and Y velocity (mm/s).
        """
        if self.speed == 0.0 or time >= self.rest_at:
            return 0.0, 0.0
        speed = self.speed - self.slowing * (time - self.start)
        return self.ux * speed, self.uy * speed

    def anchor(self, time: float) -> None:
        """Move the anchor to an engine time, keeping the same motion.

        Args:
            time: Engine time, not before the current anchor.
        """
        if self.speed != 0.0:
            self.x, self.y = self.position_at(time)
            if time >= self.rest_at:
                self.speed = self.ux = self.uy = 0.0
            else:
                self.speed -= self.slowing * (time - self.start)
        self.start = time


def travel_time(distance: float, speed: float, slowing: float) -> float:
    """Return how long a slowing body takes to cover a distance.

    Args:
        distance: Distance to cover (mm); below zero counts as zero.
        speed: Starting speed (mm/s), above zero.
        slowing: Steady deceleration (mm/s²).

    Returns:
        float: Seconds, or infinity if it stops first.
    """
    if distance <= 0.0:
        return 0.0
    left = speed * speed - 2.0 * slowing * distance
    if left < 0.0:
        return inf
    return 2.0 * distance / (speed + sqrt(left))


def distance_to_circle(
    x: float,
    y: float,
    ux: float,
    uy: float,
    centre_x: float,
    centre_y: float,
    reach: float,
) -> float:
    """Return how far a point travels before it is ``reach`` from a centre.

    Args:
        x: Starting X (mm).
        y: Starting Y (mm).
        ux: X part of the direction of travel.
        uy: Y part of the direction of travel.
        centre_x: X of the centre.
        centre_y: Y of the centre.
        reach: Contact distance between the two centres (mm).

    Returns:
        float: Distance along the path (mm), 0 if already touching and still
        approaching, or infinity if it passes by or moves away.
    """
    dx = centre_x - x
    dy = centre_y - y
    along = dx * ux + dy * uy
    if along <= 0.0:
        return inf
    across = dx * uy - dy * ux
    spare = reach * reach - across * across
    if spare <= 0.0:
        return inf
    outside = dx * dx + dy * dy - reach * reach
    if outside <= 0.0:
        return 0.0
    return outside / (along + sqrt(spare))


def box_gap(
    dx: float,
    dy: float,
    half_x: float,
    half_y: float,
    radius: float,
) -> tuple[float, float, float]:
    """Return the gap between a circle and a rectangle, and its direction.

    Args:
        dx: Circle centre minus rectangle centre, along X (mm).
        dy: The same along Y.
        half_x: Half the rectangle's length along X.
        half_y: Half its width along Y.
        radius: The circle's radius.

    Returns:
        tuple[float, float, float]: The gap (mm, below zero when they
        overlap) and the unit vector from the rectangle toward the circle.
    """
    out_x = dx - max(-half_x, min(half_x, dx))
    out_y = dy - max(-half_y, min(half_y, dy))
    distance = hypot(out_x, out_y)
    if distance > 0.0:
        return distance - radius, out_x / distance, out_y / distance
    inside_x = half_x - abs(dx)
    inside_y = half_y - abs(dy)
    if inside_x <= inside_y:
        return -inside_x - radius, (1.0 if dx >= 0.0 else -1.0), 0.0
    return -inside_y - radius, 0.0, (1.0 if dy >= 0.0 else -1.0)


def distance_to_box(
    dx: float,
    dy: float,
    ux: float,
    uy: float,
    half_x: float,
    half_y: float,
    radius: float,
) -> float:
    """Return how far a circle travels before touching a resting rectangle.

    The circle's centre meets the rectangle grown by the radius: two flat
    faces each way, and a rounded corner at each corner.

    Args:
        dx: Circle centre minus rectangle centre, along X (mm).
        dy: The same along Y.
        ux: X part of the circle's direction of travel.
        uy: Y part.
        half_x: Half the rectangle's length along X.
        half_y: Half its width along Y.
        radius: The circle's radius.

    Returns:
        float: Distance along the path (mm), or infinity if it misses.
    """
    gap, nx, ny = box_gap(dx, dy, half_x, half_y, radius)
    if gap <= TOUCH_MM:
        return 0.0 if ux * nx + uy * ny < 0.0 else inf
    bounding = radius + hypot(half_x, half_y)
    if abs(dx * uy - dy * ux) >= bounding:
        return inf
    if dx * ux + dy * uy >= 0.0 and dx * dx + dy * dy >= bounding * bounding:
        # Moving away, and too far off for a corner to be in the way.
        return inf
    best = inf
    if ux != 0.0:
        face = half_x + radius if ux < 0.0 else -half_x - radius
        distance = (face - dx) / ux
        if distance >= 0.0 and abs(dy + uy * distance) <= half_y:
            best = distance
    if uy != 0.0:
        face = half_y + radius if uy < 0.0 else -half_y - radius
        distance = (face - dy) / uy
        if 0.0 <= distance < best and abs(dx + ux * distance) <= half_x:
            best = distance
    for corner_x in (-half_x, half_x):
        for corner_y in (-half_y, half_y):
            distance = distance_to_circle(dx, dy, ux, uy, corner_x, corner_y, radius)
            if distance < best:
                best = distance
    return best


def meeting_time(
    px: float,
    py: float,
    vx: float,
    vy: float,
    ax: float,
    ay: float,
    reach: float,
    horizon: float,
) -> float:
    """Return when two moving circles first touch.

    With both bodies slowing in straight lines, the line between their
    centres is ``p + v t + a t²``, so its squared length less ``reach``
    squared is a curve of the fourth degree. The curve bends at most twice.
    Between bends it is a plain cup or a plain cap, and in each stretch, in
    order, Newton's method closes in on a crossing from one side without
    ever passing it. The earliest contact, however slight, is always found.

    Args:
        px: One centre minus the other, along X (mm).
        py: The same along Y.
        vx: Relative velocity along X (mm/s).
        vy: Relative velocity along Y.
        ax: Half the relative acceleration along X (mm/s²).
        ay: Half the relative acceleration along Y.
        reach: Contact distance between the centres (mm).
        horizon: How long both slides last (s).

    Returns:
        float: Seconds from now, or infinity if they do not touch in time.
    """
    c0 = px * px + py * py - reach * reach
    c1 = 2.0 * (px * vx + py * vy)
    c2 = vx * vx + vy * vy + 2.0 * (px * ax + py * ay)
    c3 = 2.0 * (vx * ax + vy * ay)
    c4 = ax * ax + ay * ay
    close = 2.0 * reach * SOLVE_MM
    touching = 2.0 * reach * TOUCH_MM
    time = 0.0
    if c0 <= touching:
        if c1 < 0.0:
            return 0.0
        if c0 < -touching:
            return inf
        # Touching but parting: step to a moment by which they have
        # certainly not met again, then search from there.
        bend = 2.0 * abs(c2) + 6.0 * abs(c3) * horizon + 12.0 * c4 * horizon * horizon
        if c1 == 0.0 or bend == 0.0:
            return inf
        time = c1 / bend
        if time >= horizon:
            return inf

    # Where the curve changes between cup and cap: 6 c4 t² + 3 c3 t + c2 = 0.
    ends = []
    if c4 > 0.0:
        root = 9.0 * c3 * c3 - 24.0 * c4 * c2
        if root > 0.0:
            root = sqrt(root)
            ends = [
                bend_at
                for bend_at in (
                    (-3.0 * c3 - root) / (12.0 * c4),
                    (-3.0 * c3 + root) / (12.0 * c4),
                )
                if time < bend_at < horizon
            ]
    ends.append(horizon)

    for end in ends:
        middle = (time + end) / 2.0
        is_cup = c2 + middle * (3.0 * c3 + middle * 6.0 * c4) >= 0.0
        if not is_cup:
            # A cap lies above the line between its ends, so it is crossed
            # only if its far end is below zero; close in from there.
            value = c0 + end * (c1 + end * (c2 + end * (c3 + end * c4)))
            if value > 0.0:
                time = end
                continue
            time = end
        for _ in range(100):
            value = c0 + time * (c1 + time * (c2 + time * (c3 + time * c4)))
            if abs(value) <= close:
                return time
            slope = c1 + time * (2.0 * c2 + time * (3.0 * c3 + time * 4.0 * c4))
            if slope >= 0.0:
                break
            time -= value / slope
            if time > end:
                break
        else:
            return time
        time = end
    return inf


def driven_box_time(
    circle: Mover,
    box: Mover,
    now: float,
    horizon: float,
) -> float:
    """Return when a circle and a sliding rectangle first touch.

    Used for a goalkeeper driven along its rod. The gap divided by the
    greatest closing speed is always a safe step, so the search approaches
    the contact from before it.

    Args:
        circle: The circular body, moving or at rest.
        box: The driven rectangle.
        now: Engine time to search from.
        horizon: How long both slides last (s).

    Returns:
        float: Seconds from now, or infinity if they do not touch in time.
    """
    assert box.half_x is not None and box.half_y is not None
    if horizon == inf:
        horizon = 60.0
    time = 0.0
    for step in range(400):
        moment = now + time
        cx, cy = circle.position_at(moment)
        bx, by = box.position_at(moment)
        gap, nx, ny = box_gap(cx - bx, cy - by, box.half_x, box.half_y, circle.radius)
        cvx, cvy = circle.velocity_at(moment)
        bvx, bvy = box.velocity_at(moment)
        rvx, rvy = cvx - bvx, cvy - bvy
        fastest = hypot(cvx, cvy) + hypot(bvx, bvy)
        if fastest == 0.0:
            return inf
        if gap <= TOUCH_MM:
            normal_speed = rvx * nx + rvy * ny
            if normal_speed < 0.0 or step > 0:
                return time
            if gap < -TOUCH_MM or normal_speed == 0.0:
                return inf
            time += normal_speed / (
                2.0 * (circle.slowing + fastest * fastest / circle.radius)
            )
        else:
            time += gap / fastest
        if time > horizon:
            return inf
    return inf


class Motion:
    """Run a board from one event to the next.

    Create it with the bodies and their restitutions, then call
    ``next_event`` repeatedly. Rebounds, contacts and stops are carried out
    here; the ones the match rules care about are returned.
    """

    def __init__(
        self,
        movers: list[Mover],
        *,
        length: float,
        width: float,
        contact_restitution: float,
        wall_restitution: float,
        net_restitution: float,
        defenders: frozenset[int] = frozenset(),
        watched: int | None = None,
        reaction: float = 0.0,
        first_look: float | None = None,
    ) -> None:
        """Take over a board whose bodies do not overlap.

        Args:
            movers: Every body.
            length: Pitch length along X (mm).
            width: Pitch width along Y (mm).
            contact_restitution: Speed kept when two bodies meet.
            wall_restitution: Speed kept at the pitch boundary.
            net_restitution: Speed kept at the sides of a pocket behind the
                goal line.
            defenders: Indices of the bodies whose contacts win a tie.
            watched: A body someone is watching (the ball). A ``"look"`` is
                reported ``reaction`` seconds after each change in its course,
                with the course as it was then, even if it has changed since.
            reaction: That delay (s).
            first_look: Engine time of the look after it is first set moving,
                if that differs: the watcher saw the hit coming. Never before
                the hit itself.
        """
        self.movers = movers
        self.length = length
        self.width = width
        self.contact_restitution = contact_restitution
        self.wall_restitution = wall_restitution
        self.net_restitution = net_restitution
        self.defenders = defenders
        self.now = 0.0
        self.events_run = 0
        self._jam_count = 0
        self._jam_since = 0.0
        self._queue: list[tuple] = []
        self._serial = 0
        self._watched = None if watched is None else movers[watched]
        self._reaction = reaction
        self._first_look = first_look
        if self._watched is not None and self._watched.speed != 0.0:
            self._first_look = None
            self._queue_look(0.0)
        for index, mover in enumerate(movers):
            mover.index = index
            self._plan_solo(mover)
        for mover in movers:
            if mover.speed != 0.0:
                self._plan_pairs(mover, moving_from=mover.index)

    @property
    def moving(self) -> bool:
        """Whether any body is still sliding."""
        return any(mover.speed != 0.0 for mover in self.movers)

    def next_event(self, until: float) -> tuple | None:
        """Carry out events up to a time, stopping at one that matters.

        Args:
            until: Engine time to run to.

        Returns:
            tuple | None: One of

            - ``("contact", first, second)``: two bodies met (indices).
            - ``("line", index, side, y)``: a body with a goal pocket hit
              the goal line outside the opening, at this Y.
            - ``("goal", index, side)``: it crossed the goal line inward.
              The caller decides what that means and calls ``enter_net``.
            - ``("out", index, side)``: it came back out of the net.
            - ``("look", x, y, vx, vy)``: the watcher now takes in a course
              the watched body set off on a moment ago, from this place at
              this velocity. The caller may answer with ``drive`` or ``halt``.

            or ``None`` once nothing more happens before ``until``. ``now``
            stays at the last event, so asking changes nothing.
        """
        queue = self._queue
        movers = self.movers
        while queue:
            if queue[0][0] > until:
                break
            entry = heappop(queue)
            time, _, first, second, first_version, second_version, detail = entry
            if movers[first].version != first_version or (
                second >= 0 and movers[second].version != second_version
            ):
                if detail.__class__ is not tuple:
                    continue  # a look still counts after another change
            if queue and queue[0][0] <= time + TIE_S:
                entry = self._first_of_tie(entry)
                time, _, first, second, _, _, detail = entry
            if time > self.now:
                self.now = time
            self.events_run += 1
            if detail.__class__ is tuple:
                return detail
            self._watch_for_jam(first, second)
            if second >= 0:
                self._meet(movers[first], movers[second])
                return "contact", first, second
            result = self._solo(movers[first], detail)
            if result is not None:
                return result
        return None

    def stop(self, index: int) -> None:
        """Bring a body to rest where it is now.

        Args:
            index: The body.
        """
        mover = self.movers[index]
        mover.anchor(self.now)
        self._change(mover, 0.0, 0.0)
        self._replan(mover)

    def drive(self, index: int, speed: float, stop_y: float) -> None:
        """Set a rectangle sliding along Y at a steady speed from now.

        Args:
            index: The body.
            speed: How fast it slides (mm/s).
            stop_y: Where its centre stops (mm).
        """
        mover = self.movers[index]
        mover.anchor(self.now)
        mover.stop_y = stop_y
        self._change(mover, 0.0, speed if stop_y > mover.y else -speed)
        self._replan(mover)

    def halt(self, index: int) -> None:
        """End a rectangle's slide where it is now, if it is sliding.

        Args:
            index: The body.
        """
        mover = self.movers[index]
        if mover.speed != 0.0:
            mover.stop_y = None
            self.stop(index)

    # -- Working out events ------------------------------------------------

    def _queue_look(self, now: float) -> None:
        """Queue the next look at the watched body, whose course just changed.

        Args:
            now: The engine time.
        """
        assert self._watched is not None
        if self._watched.speed == 0.0 and not any(
            mover.speed != 0.0 for mover in self.movers if mover.half_x is not None
        ):
            return  # nothing to watch, and no slide to end
        time = now + self._reaction
        if self._first_look is not None:
            time, self._first_look = max(now, self._first_look), None
        ball = self._watched
        seen = ("look", ball.x, ball.y, ball.ux * ball.speed, ball.uy * ball.speed)
        self._push(time, ball, None, seen)

    def _push(self, time: float, first: Mover, second: Mover | None, detail) -> None:
        """Queue an event for one or two bodies' current slides."""
        self._serial += 1
        heappush(
            self._queue,
            (
                time,
                self._serial,
                first.index,
                -1 if second is None else second.index,
                first.version,
                0 if second is None else second.version,
                detail,
            ),
        )

    def _plan_solo(self, mover: Mover) -> None:
        """Queue a body's next wall, goal-line or stopping event.

        Args:
            mover: The body, anchored at the current time.
        """
        speed = mover.speed
        if speed == 0.0:
            mover.solo_at = inf
            return
        if mover.half_x is not None:
            # A driven rectangle only stops, where its slide ends.
            if mover.stop_y is not None:
                left = (mover.stop_y - mover.y) / (mover.uy or 1.0)
                mover.solo_at = mover.start + max(0.0, left) / speed
                self._push(mover.solo_at, mover, None, "drive_end")
            else:
                mover.solo_at = inf
            return
        distance, detail = self._next_boundary(mover)
        time = mover.start + travel_time(distance, speed, mover.slowing)
        if time > mover.rest_at:
            time, detail = mover.rest_at, "rest"
        mover.solo_at = time
        if time != inf:
            self._push(time, mover, None, detail)

    def _next_boundary(self, mover: Mover) -> tuple[float, str]:
        """Return how far a circle slides before a boundary, and which one.

        Args:
            mover: The body, anchored at the current time.

        Returns:
            tuple[float, str]: The distance (mm) and one of ``"low_y"``,
            ``"high_y"``, ``"left"``, ``"right"`` (a wall), ``"side"``,
            ``"back"`` (inside a pocket), ``"post"`` (a round goalpost),
            ``"zone"`` (moving between the pitch and a pocket: nothing
            happens, but the walls change),
            ``"goal"`` or ``"out"`` (crossing the goal line).
        """
        x, y, ux, uy, radius = mover.x, mover.y, mover.ux, mover.uy, mover.radius
        best = inf
        detail = "rest"
        pocket = mover.pocket
        if pocket is not None:
            near_left = pocket.left and (x < radius or (x == radius and ux < 0.0))
            high = self.length - radius
            near_right = pocket.right and (x > high or (x == high and ux > 0.0))
            offset = y - self.width / 2.0
            if (near_left or near_right) and abs(offset) <= pocket.mouth + 1e-9:
                # Depth is measured from the goal line into the pitch.
                depth = x if near_left else self.length - x
                rate = ux if near_left else -ux
                if uy != 0.0:
                    side = pocket.half_width if uy > 0.0 else -pocket.half_width
                    distance = max(0.0, (side - offset) / uy)
                    # Beside a round post there is no straight side to meet.
                    if (
                        pocket.post_radius is None
                        or depth + rate * distance <= 1e-9 - pocket.post_radius
                    ):
                        best, detail = distance, "side"
                if pocket.post_radius is not None:
                    for post in (pocket.mouth, -pocket.mouth):
                        distance = distance_to_circle(
                            depth, offset, rate, uy,
                            -pocket.post_radius, post, pocket.post_reach,
                        )
                        if distance < best:
                            best, detail = distance, "post"
                if rate > 0.0:
                    distance = (radius - depth) / rate
                    if distance <= best:
                        best, detail = distance, "zone"
                    if mover.netted:
                        distance = max(0.0, -depth / rate)
                        if distance < best:
                            best, detail = distance, "out"
                elif rate < 0.0:
                    distance = (-pocket.depth - depth) / rate
                    if distance < best:
                        best, detail = max(0.0, distance), "back"
                    if pocket.is_goal and not mover.netted:
                        distance = max(0.0, -depth / rate)
                        if distance < best:
                            best, detail = distance, "goal"
                return best, detail
        if uy > 0.0:
            best, detail = (self.width - radius - y) / uy, "high_y"
        elif uy < 0.0:
            best, detail = (radius - y) / uy, "low_y"
        if ux != 0.0:
            leftward = ux < 0.0
            limit = radius if leftward else self.length - radius
            distance = (limit - x) / ux
            if distance < best:
                best, detail = distance, LEFT if leftward else RIGHT
                if pocket is not None and (pocket.left if leftward else pocket.right):
                    offset = y + uy * max(0.0, distance) - self.width / 2.0
                    if abs(offset) <= pocket.mouth:
                        detail = "zone"
        return max(0.0, best), detail

    def _plan_pairs(
        self,
        mover: Mover,
        moving_from: int = -1,
        skip: Mover | None = None,
    ) -> None:
        """Queue a body's next contact with each other body.

        Only contacts before either body's own next event are queued; after
        that event the pair is worked out again.

        Args:
            mover: The body, anchored at the current time.
            moving_from: While first setting up, pairs of two moving bodies
                are left to the one with the lower index.
            skip: A body whose pair with this one is already worked out.
        """
        now = self.now
        x, y, ux, uy = mover.x, mover.y, mover.ux, mover.uy
        speed, slowing, radius = mover.speed, mover.slowing, mover.radius
        solo_at = mover.solo_at + TIE_S
        limit = inf if slowing == 0.0 else speed * speed / (2.0 * slowing)
        boxed = mover.half_x is not None
        for other in self.movers:
            if other is mover or other is skip:
                continue
            if other.speed == 0.0:
                if speed == 0.0:
                    continue
                if boxed:
                    if other.half_x is None:
                        time = now + driven_box_time(other, mover, now, solo_at - now)
                        if time <= solo_at:
                            self._push(time, mover, other, None)
                    continue
                dx = other.x - x
                dy = other.y - y
                if other.half_x is not None:
                    distance = distance_to_box(
                        -dx, -dy, ux, uy, other.half_x, other.half_y, radius
                    )
                else:
                    along = dx * ux + dy * uy
                    if along <= 0.0:
                        continue
                    reach = radius + other.radius
                    across = dx * uy - dy * ux
                    spare = reach * reach - across * across
                    if spare <= 0.0:
                        continue
                    outside = dx * dx + dy * dy - reach * reach
                    distance = (
                        outside / (along + sqrt(spare)) if outside > 0.0 else 0.0
                    )
                if distance > limit:
                    continue
                time = now + travel_time(distance, speed, slowing)
                if time <= solo_at:
                    self._push(time, mover, other, None)
                continue
            if moving_from >= 0 and other.index < moving_from:
                continue
            horizon = max(0.0, min(solo_at, other.solo_at + TIE_S) - now)
            if boxed or other.half_x is not None:
                if boxed and other.half_x is not None:
                    continue
                circle, box = (other, mover) if boxed else (mover, other)
                time = now + driven_box_time(circle, box, now, horizon)
            else:
                other_x, other_y = other.position_at(now)
                other_vx, other_vy = other.velocity_at(now)
                if speed == 0.0:
                    other_speed = hypot(other_vx, other_vy)
                    if other_speed == 0.0:
                        continue
                    distance = distance_to_circle(
                        other_x, other_y, other.ux, other.uy, x, y, radius + other.radius
                    )
                    time = now + travel_time(distance, other_speed, other.slowing)
                else:
                    time = now + self._moving_pair_time(
                        x - other_x,
                        y - other_y,
                        ux * speed - other_vx,
                        uy * speed - other_vy,
                        mover,
                        other,
                        horizon,
                    )
            if time <= now + horizon:
                self._push(time, mover, other, None)

    @staticmethod
    def _moving_pair_time(
        px: float,
        py: float,
        vx: float,
        vy: float,
        mover: Mover,
        other: Mover,
        horizon: float,
    ) -> float:
        """Return when two moving circles meet, with a quick rejection.

        Args:
            px: One centre minus the other, along X (mm).
            py: The same along Y.
            vx: Relative velocity along X (mm/s).
            vy: Relative velocity along Y.
            mover: The first body.
            other: The second body.
            horizon: How long both slides last (s).

        Returns:
            float: Seconds from now, or infinity.
        """
        reach = mover.radius + other.radius
        ax = -(mover.slowing * mover.ux - other.slowing * other.ux) / 2.0
        ay = -(mover.slowing * mover.uy - other.slowing * other.uy) / 2.0
        # The relative speed is greatest at one end of the time considered.
        fastest = max(
            hypot(vx, vy),
            hypot(vx + 2.0 * ax * horizon, vy + 2.0 * ay * horizon),
        )
        if hypot(px, py) - reach > fastest * horizon:
            return inf
        return meeting_time(px, py, vx, vy, ax, ay, reach, horizon)

    # -- Carrying out events -----------------------------------------------

    def _first_of_tie(self, entry: tuple) -> tuple:
        """Pick which of several simultaneous events happens first (Q12).

        Args:
            entry: The earliest event, already taken from the queue.

        Returns:
            tuple: The event to carry out; the others go back in the queue.
        """
        queue = self._queue
        tied = [entry]
        latest = entry[0] + TIE_S
        while queue and queue[0][0] <= latest:
            other = heappop(queue)
            first, second = self.movers[other[2]], other[3]
            if first.version != other[4] or (
                second >= 0 and self.movers[second].version != other[5]
            ):
                if other[6].__class__ is not tuple:
                    continue
            tied.append(other)
        chosen = min(tied, key=self._rank)
        for other in tied:
            if other is not chosen:
                heappush(queue, other)
        return chosen

    def _rank(self, entry: tuple) -> tuple[int, float, int]:
        """Return the order of an event among simultaneous ones."""
        first, second = entry[2], entry[3]
        if second < 0:
            rank = RANK_SOLO
        elif first in self.defenders or second in self.defenders:
            rank = RANK_DEFENDER
        else:
            rank = RANK_CONTACT
        return rank, entry[0], entry[1]

    def _watch_for_jam(self, first: int, second: int) -> None:
        """Stop bodies that keep meeting without any time passing.

        Args:
            first: Index of a body in the current event.
            second: Index of the other body, or -1.
        """
        if self.now > self._jam_since + 1e-7:
            self._jam_since = self.now
            self._jam_count = 0
            return
        self._jam_count += 1
        if self._jam_count > JAM_EVENTS:
            for index in (first, second):
                if index >= 0:
                    self.stop(index)

    def _change(self, mover: Mover, vx: float, vy: float) -> None:
        """Give an anchored body a new velocity and drop its old events."""
        mover.set_velocity(vx, vy)
        mover.version += 1
        mover.changed = True
        if mover is self._watched:
            self._queue_look(self.now)

    def _replan(self, mover: Mover) -> None:
        """Queue a changed body's next events."""
        self._plan_solo(mover)
        self._plan_pairs(mover)

    def _meet(self, first: Mover, second: Mover) -> None:
        """Exchange momentum between two touching bodies.

        Args:
            first: One body.
            second: The other.
        """
        now = self.now
        first.anchor(now)
        second.anchor(now)
        if first.half_x is not None:
            _, nx, ny = box_gap(
                second.x - first.x, second.y - first.y,
                first.half_x, first.half_y, second.radius,
            )
            nx, ny = -nx, -ny
        elif second.half_x is not None:
            _, nx, ny = box_gap(
                first.x - second.x, first.y - second.y,
                second.half_x, second.half_y, first.radius,
            )
        else:
            dx, dy = first.x - second.x, first.y - second.y
            distance = hypot(dx, dy)
            nx, ny = (dx / distance, dy / distance) if distance else (1.0, 0.0)
        first_vx, first_vy = first.ux * first.speed, first.uy * first.speed
        second_vx, second_vy = second.ux * second.speed, second.uy * second.speed
        closing = (second_vx - first_vx) * nx + (second_vy - first_vy) * ny
        total = first.inverse_mass + second.inverse_mass
        if closing > 0.0 and total > 0.0:
            parting = max(self.contact_restitution * closing, MIN_PARTING_MM_S)
            impulse = (closing + parting) / total
            push = impulse * first.inverse_mass
            first_vx += push * nx
            first_vy += push * ny
            push = impulse * second.inverse_mass
            second_vx -= push * nx
            second_vy -= push * ny
        self._change(first, first_vx, first_vy)
        self._change(second, second_vx, second_vy)
        self._plan_solo(first)
        self._plan_solo(second)
        self._plan_pairs(first)
        # The pair itself has just been worked out from the first body.
        self._plan_pairs(second, skip=first)

    def _solo(self, mover: Mover, detail: str) -> tuple | None:
        """Carry out a body's own event: a stop, a rebound or a crossing.

        Args:
            mover: The body.
            detail: The kind of event, from ``_next_boundary``, or
                ``"rest"`` or ``"drive_end"``.

        Returns:
            tuple | None: An event the caller must know about.
        """
        mover.anchor(self.now)
        if detail == "rest":
            self._change(mover, 0.0, 0.0)
            self._plan_solo(mover)
            self._plan_pairs(mover)
            return None
        if detail == "drive_end":
            assert mover.stop_y is not None
            mover.y = mover.stop_y
            mover.stop_y = None
            self._change(mover, 0.0, 0.0)
            self._replan(mover)
            return None
        vx, vy = mover.ux * mover.speed, mover.uy * mover.speed
        radius = mover.radius
        leftward = mover.x < self.length / 2.0
        side = LEFT if leftward else RIGHT
        goal_line = 0.0 if leftward else self.length
        result: tuple | None = None
        if detail in ("low_y", "high_y"):
            mover.y = radius if detail == "low_y" else self.width - radius
            vy = self._rebound(vy, self.wall_restitution)
        elif detail in (LEFT, RIGHT):
            mover.x = radius if detail == LEFT else self.length - radius
            vx = self._rebound(vx, self.wall_restitution)
            if mover.pocket is not None and mover.pocket.is_goal:
                result = ("line", mover.index, detail, mover.y)
        elif detail == "zone":
            mover.x = radius if leftward else self.length - radius
        else:
            pocket = mover.pocket
            assert pocket is not None
            if detail == "side":
                middle = self.width / 2.0
                mover.y = middle + (pocket.half_width if vy > 0.0 else -pocket.half_width)
                behind = mover.x < 0.0 if leftward else mover.x > self.length
                vy = self._rebound(
                    vy, self.net_restitution if behind else self.wall_restitution
                )
            elif detail == "post":
                toward_goal = vx < 0.0 if leftward else vx > 0.0
                vx, vy = self._off_post(mover, pocket, goal_line, vx, vy)
                back_out = vx > 0.0 if leftward else vx < 0.0
                if pocket.is_goal and toward_goal and back_out:
                    # It met the goal line and came back; one that goes on in
                    # is ruled on when it crosses the line.
                    result = ("line", mover.index, side, mover.y)
            elif detail == "back":
                mover.x = goal_line + (-pocket.depth if leftward else pocket.depth)
                vx = self._rebound(vx, pocket.back_restitution)
            elif detail == "goal":
                mover.x = goal_line
                result = ("goal", mover.index, side)
            else:
                mover.x = goal_line
                mover.netted = False
                result = ("out", mover.index, side)
        self._change(mover, vx, vy)
        if detail == "goal":
            # The caller rules on it, then calls ``enter_net``.
            return result
        self._replan(mover)
        return result

    def enter_net(self, index: int, *, stop: bool = False) -> None:
        """Let a body that has just crossed the goal line into the net.

        Args:
            index: The body reported by a ``"goal"`` event.
            stop: Whether it stops there, just behind the line, instead of
                running on.
        """
        mover = self.movers[index]
        mover.netted = True
        if stop:
            mover.x += -NET_ENTRY_MM if mover.x < self.length / 2.0 else NET_ENTRY_MM
            self._change(mover, 0.0, 0.0)
        self._replan(mover)

    def _off_post(
        self, mover: Mover, pocket: Pocket, goal_line: float, vx: float, vy: float
    ) -> tuple[float, float]:
        """Rebound a body off the round goalpost it is touching.

        Args:
            mover: The body, anchored at the moment of contact. It is placed
                exactly on the post's surface.
            pocket: The opening whose post it is.
            goal_line: X of the goal line (mm).
            vx: Its velocity along X (mm/s).
            vy: Its velocity along Y.

        Returns:
            tuple[float, float]: The velocity after the rebound. Only the part
            along the line between the centres changes, as off a wall.
        """
        middle = self.width / 2.0
        behind = -pocket.post_radius if goal_line == 0.0 else pocket.post_radius
        post_x = goal_line + behind
        post_y = middle + (pocket.mouth if mover.y > middle else -pocket.mouth)
        dx, dy = mover.x - post_x, mover.y - post_y
        distance = hypot(dx, dy)
        nx, ny = dx / distance, dy / distance
        mover.x = post_x + nx * pocket.post_reach
        mover.y = post_y + ny * pocket.post_reach
        closing = -(vx * nx + vy * ny)
        if closing > 0.0:
            push = closing + max(self.wall_restitution * closing, MIN_PARTING_MM_S)
            vx += push * nx
            vy += push * ny
        return vx, vy

    @staticmethod
    def _rebound(speed: float, restitution: float) -> float:
        """Return a velocity component after meeting a wall head-on."""
        if abs(speed) <= WALL_REST_MM_S:
            return 0.0
        return -speed * restitution
