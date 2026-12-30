"""Headless what-if simulation of candidate flicks.

The planners propose flicks from geometry. This module checks a proposal by
cloning the physics world, applying the flick through the same code path the
match uses, running physics until everything stops, and reporting what really
happened. Nothing here changes the world it is given.
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field, replace
from math import atan2, degrees, sqrt
from random import Random

from sim_ai_brain import (
    BALANCED_LIMITS,
    FlickLimits,
    FlickPlan,
    Obstacle,
    bank_pass_candidates,
    block_flick_cap,
    long_pass_candidates,
    opposing_goalkeeper_obstacles,
    opposing_piece_circles,
    plan_team_flick_candidates,
    progress_steps,
    same_travel_strength,
    sample_flick_candidates,
)
from sim_ai_defence import (
    apply_goalkeeper_move,
    plan_defender_block,
    plan_goalkeeper_move,
    play_block_flick,
)
from sim_ai_flick import distance_between_mm, flick_toward_target
from sim_fouls import FoulTracker
from sim_physics import (
    ATTACK_TOWARD_DECREASING_X,
    BALL_RADIUS_MM,
    GOAL_WIDTH_MM,
    MAX_FLICK_SPEED_MM_S,
    PIECE_FRICTION_MM_S2,
    PITCH_LENGTH_MM,
    PITCH_WIDTH_MM,
    SHOOTING_AREA_DEPTH_MM,
    Body,
    PhysicsWorld,
    Vector2,
    attack_direction,
    opposing_team,
)
from sim_variation import (
    EQUAL_PLAYER_VARIATION,
    FlickVariation,
    apply_flick_error,
    close_range_aim_factor,
    draw_flick_error,
)

_RankKey = tuple[int, int, int, int, int, int, int, int, float, float]

CONTACT_TOLERANCE_MM = 1.0
PASS_MOVEMENT_THRESHOLD_MM = 3.0
MAX_CONSECUTIVE_TOUCHES = 3
MAX_VERIFIED_CANDIDATES = 12
MAX_SAMPLED_CANDIDATES = 40
MIN_SAMPLED_PROGRESS_MM = 10.0
STEP_BACK_MM = 50.0
STEP_BACK_CATEGORY = 4
REPEAT_CATEGORY = 5
REPEAT_RADIUS_MM = 8.0
DEAD_END_CATEGORY = 6
MAX_SHOT_CHECKS = 3
LONG_SAMPLE_STRENGTHS = (0.5, 0.7, 0.9)
BANK_ONLY_WHEN_NO_DIRECT = True
MAX_BANK_CANDIDATES = 20
# Q44: before a flick that uses up its piece's touches, play the defender's
# real reply and check a teammate can still reach the ball. One setting so
# the intelligence trait (T1) can drive it later.
ANTICIPATE_DEFENDER_ON_FINAL_TOUCH = True
# Q69: the same check before any flick that leaves only one attacking piece
# with a clear, in-range path to the ball, so a forward does not advance
# ahead of its support into a single lane the defender can cut.
ANTICIPATE_DEFENDER_ON_SINGLE_ROUTE = True
# Q71: among flicks that keep the ball safely, prefer one that leaves at
# least SUPPORT_MIN_ROUTES attacking pieces (the flicker included, while it
# has touches left) with a clear, in-range path to the ball, ranked before
# progress, so the attack moves up in a group rather than one piece running
# alone. One setting so a later passing-style trait (T9), for example a
# long-ball style, can turn it down or off. Measured on 2026-12-08: it did
# not reduce stuck attacks at 5-a-side, so it is off (Q72); kept for traits.
PREFER_SUPPORT = False
SUPPORT_MIN_ROUTES = 2
# Q96: a flick whose ball touches the team's own goalkeeper is never
# played: no player banks the ball off their own keeper, because a small
# flick error turns it into an own goal (seed 6, 2-2, 01:50). With this on
# such a flick neither keeps the ball nor counts as a legal last resort.
NEVER_PLAY_OFF_OWN_KEEPER = True
MAX_DEFENDER_CHECKS = 4
# Q94 C, Q98: the one-two lookahead. Among the best equally safe flicks (the
# same rank up to and including the safety keys), up to MAX_ONE_TWO_CHECKS
# are played out on a copy of the board with the defender's real reply and
# the goalkeeper's slide; then up to ONE_TWO_FOLLOWUP_CANDIDATES planner
# flicks by a different piece with touches left are simulated. The first
# checked flick with a good follow-up (a goal, or the ball kept, a next
# contact left and at least ONE_TWO_MIN_PROGRESS_MM of progress) is chosen
# ahead of the progress key. Read at call time, so a trial can switch it.
ONE_TWO_LOOKAHEAD = False
MAX_ONE_TWO_CHECKS = 3
ONE_TWO_FOLLOWUP_CANDIDATES = 6
ONE_TWO_MIN_PROGRESS_MM = 10.0
# Q97 A: shots are planned to stop the ball just behind the goal line, so
# they trickle in. With this on, each planned shot is also offered at
# SHOT_STRENGTH_FACTORS times its strength (at most full strength), and the
# shots are simulated strongest first, so the strongest shot that scores in
# simulation is played. Read at call time, so a trial can switch it.
# Kept on 2026-12-16: over 120 seeds the median shot strength rose from
# 0.66 to 0.91 with scoring about the same.
PREFER_STRONG_SHOTS = True
SHOT_STRENGTH_FACTORS = (1.5, 2.0, 3.0)
# Q107 A, Q108 B: chance-based shooting. With the ball inside the shooting
# area and no shot that scores with perfect aim, up to CHANCE_SHOT_AIMS shots
# (planned with and without the opposing keeper as an obstacle, strongest
# first) are each simulated CHANCE_SHOT_SAMPLES times with flick errors drawn
# as for a real flick, from a generator local to the decision and seeded
# from the board. A shot whose share of goals is at least
# CHANCE_SHOT_MIN_CHANCE may be played even though it may be saved: from
# CHANCE_SHOT_SURE_CHANCE it ranks like a goal; below that it beats a flick
# on the piece's last touch, fallback flicks, step backs and dead ends, but
# not a safe move on touches 1 and 2. Read at call time, so a trial can
# switch it.
CHANCE_BASED_SHOOTING = False
CHANCE_SHOT_AIMS = 3
CHANCE_SHOT_SAMPLES = 8
CHANCE_SHOT_MIN_CHANCE = 0.25
CHANCE_SHOT_SURE_CHANCE = 0.5
CHANCE_SHOT_VARIATION: FlickVariation = EQUAL_PLAYER_VARIATION
# Rank-key elements up to and including the safety keys (category or tier,
# forward contact, near teammate, exposed, support).
_SAFETY_KEY_LENGTH = 5
# Q106 A: measure a flick's progress everywhere as how much nearer the ball
# gets to the centre of the attacked goal mouth (as inside the shooting
# area), not only along the pitch, so inward flicks count. Kept 2026-12-18
# with B: over 120 seeds a tenth more shots, fewer attacks entering the
# shooting area out wide, scoring about the same.
PROGRESS_TOWARD_GOAL_EVERYWHERE = True
# Q106 B: an advance or exploratory flick whose ball travels more than
# FlickLimits.controlled_mm (200 mm for a balanced team) ranks below controlled
# flicks of the same kind, after the safety keys. Goals, shots, passes and
# setup passes are exempt. Kept 2026-12-18 with A.
PREFER_CONTROLLED_FLICKS = True
# Q109 A: the "slow siege". With every shot blocked, progress toward the
# goal mouth was the best thing on offer, so the attack inched the ball to
# the goal line and walked it in. With this on, progress counts only until
# the ball is SLOW_SIEGE_FLOOR_MM from the centre of the goal mouth; nearer
# gains nothing extra (see _ball_progress_mm). Read at call time.
# Kept 2026-12-20 with PREFER_SHOOTING_ANGLE: over 120 seeds goals from under
# 100 mm 19 to 15 (goal area 12 to 10), goals 94 to 87, fewer stuck attacks.
STOP_THE_SLOW_SIEGE = True
SLOW_SIEGE_FLOOR_MM = 150.0
# Q109 B: build toward a shot. When a flick leaves the ball inside the
# shooting area (without scoring), count how much of the goal mouth is
# open from the ball: rays to OPEN_GOAL_RAYS points across the span the
# ball's centre can pass through, each blocked if any piece or keeper (its
# footprint widened by the ball's radius) lies across it; the open part is
# measured as the angle it makes from the ball, and counts nothing within
# OPEN_GOAL_MIN_DEPTH_MM (the goal-area depth) of the goal line, so a ball
# walked to the line beside the post does not score well. With this on,
# more open angle ranks after the safety and controlled-flick keys and
# before progress, in OPEN_GOAL_STEP_DEG steps. Read at call time.
# Kept 2026-12-20 with STOP_THE_SLOW_SIEGE.
PREFER_SHOOTING_ANGLE = True
OPEN_GOAL_RAYS = 25
OPEN_GOAL_STEP_DEG = 3.0
OPEN_GOAL_MIN_DEPTH_MM = 60.0
# Q65: the most flicks simulated for a last-resort flick, when no flick keeps
# the ball but some may still touch it legally.
MAX_LAST_RESORT_CANDIDATES = 48
# Q95 D (narrowed, B): when the chosen flick would be an unaimed exploratory
# flick sending the ball more than ``FlickLimits.controlled_mm`` (a hoof), a
# piece on its last touch plays an aimed long pass that stops just short of
# a teammate instead (``long_pass_candidates``). Measured over 120 seeds on
# 2026-12-21: hoofs on a last touch 95 to 64, goals 87 to 84 (within chance).
LONG_PASSES_ON_LAST_TOUCH = True
MAX_LONG_PASS_CANDIDATES = 20
# Q65: the last resort also tries near-grazing contacts, 18 mm either side
# of the ball's center (contact needs less than 20.25 mm), so a ball wedged
# against the goalkeeper or the goal line can be played from the side.
LAST_RESORT_CONTACT_OFFSETS_MM = (-18.0, -14.0, -7.0, 0.0, 7.0, 14.0, 18.0)
LEVEL_GOAL = 0
LEVEL_ADVANCE = 1
LEVEL_STEP_BACK = 2
LEVEL_REPEAT = 3
LEVEL_DEAD_END = 4


@dataclass(frozen=True)
class VerifiedFlick:
    """A candidate flick together with its simulated result.

    Attributes:
        plan: The chosen flick plan.
        outcome: What simulating that plan did.
        candidates_tried: How many candidates were simulated to find it.
        source: ``"planned"`` for a geometric candidate or ``"sampled"`` for
            an exploratory one.
        chance: For a shot chosen by chance-based shooting (Q107, Q108),
            its estimated chance of scoring; for a flick chosen by
            ``sim_ai_chances``, the chance that it scores or its next shot
            does; ``None`` otherwise.
        planned: Every flick the planner offered for this decision, so that
            ``sim_ai_chances`` need not plan them again.
    """

    plan: FlickPlan
    outcome: "FlickOutcome"
    candidates_tried: int
    source: str = "planned"
    chance: float | None = None
    planned: tuple[FlickPlan, ...] = field(default=(), compare=False, repr=False)


@dataclass(frozen=True)
class FlickOutcome:
    """Describe what a simulated flick did.

    Attributes:
        flick_applied: Whether the physics engine accepted the flick.
        ball_contacted: Whether the flicking piece touched the ball.
        opponent_contact: Whether the ball touched an opposing piece.
        possession_kept: Whether the attacking team still holds possession.
        goal: Whether the attacking team scored.
        receiver_id: Teammate the ball reached after moving, if any.
        ball_position: Where the ball stopped.
        ball_travel_mm: Distance the ball moved from its start.
        ball_in_shooting_area: Whether the ball stopped strictly inside the
            attacked goal's shooting area.
        teammate_gap_mm: Edge-to-edge gap from the stopped ball to the nearest
            teammate who may flick next, or ``None`` if there is none. The
            flicking piece counts while it has touches left after this flick.
        settled: Whether every movable body stopped within the step limit.
        touched_piece_before_ball: Whether the flicking piece hit another piece
            before it touched the ball, which is an attacking foul. Judged
            from the world's ordered contact log (``sim_fouls``).
        smashing: Whether the flick displaced two or more defending pieces in
            their own half without being a planned shot or scoring, which is
            an attacking foul.
        ball_progress_mm: How far the ball moved toward the attacked goal;
            negative when it moved back toward the team's own goal. Outside
            the shooting area this is the change along the pitch length.
            When the ball starts inside the shooting area it is the reduction
            in distance to the goal-mouth center, so moving the ball along
            the goal line toward the goal counts as progress.
        next_contact_available: Whether, once everything has stopped, at
            least one teammate who may flick next can reach the ball within
            flick range along a straight path that no other piece blocks.
        forward_contact_available: Whether such a teammate also stands behind
            the ball, so its next flick can push the ball toward the attacked
            goal.
        dead_end: Whether the flick leaves the attack with no way to go on
            after one more touch: it did not score, the ball stopped outside
            the shooting area, the flicking piece kept the ball and will have
            only its final touch left, and no other piece of the team is
            within flick range of the ball. That final touch can then neither
            shoot nor pass, so the attack would stall.
        needs_shot_check: Whether the flick leaves the flicking piece alone
            on its final touch, as for ``dead_end``, but with the ball inside
            the shooting area. The attack then goes on only if that final
            touch can score, which the chooser checks by looking one flick
            ahead.
        exposed: Whether an opposing piece could put itself between the
            next attacking piece and the ball with one block-flick within
            its strength cap (``block_flick_cap``), so the attack could lose
            its route to the ball. Always ``False`` for a goal or when there
            are no opposing field pieces.
        final_touch: Whether the flick uses up the flicking piece's touches
            without scoring or reaching a teammate, so the attack can only
            go on through another piece. The chooser then checks the
            defender's reply (Q44).
        single_route: Whether, after the flick (no goal), exactly one
            attacking piece that may flick next has a clear, in-range
            straight path to the ball. The chooser then checks the
            defender's reply too (Q69).
        own_goal: Whether the ball went into the team's own goal.
        next_routes: How many attacking pieces that may flick next have a
            clear, in-range straight path to the ball afterwards (0 after a
            goal). Used by the support preference (Q71).
        own_keeper_contact: Whether the ball touched the flicking team's
            own goalkeeper. With ``NEVER_PLAY_OFF_OWN_KEEPER`` such a flick
            neither keeps the ball nor is a legal touch (Q96).
        open_goal_deg: With ``PREFER_SHOOTING_ANGLE`` on (Q109 B), the
            angle of open goal from where the ball stopped inside the
            shooting area (``open_goal_deg``); 0.0 otherwise.
        goal_speed_mm_s: For a goal, how fast the ball crossed the line.
    """

    flick_applied: bool
    ball_contacted: bool
    opponent_contact: bool
    possession_kept: bool
    goal: bool
    receiver_id: str | None
    ball_position: Vector2
    ball_travel_mm: float
    ball_in_shooting_area: bool
    teammate_gap_mm: float | None
    settled: bool
    touched_piece_before_ball: bool = False
    ball_progress_mm: float = 0.0
    next_contact_available: bool = True
    forward_contact_available: bool = True
    dead_end: bool = False
    needs_shot_check: bool = False
    exposed: bool = False
    smashing: bool = False
    final_touch: bool = False
    single_route: bool = False
    own_goal: bool = False
    next_routes: int = 0
    own_keeper_contact: bool = False
    open_goal_deg: float = 0.0
    goal_speed_mm_s: float = 0.0

    @property
    def off_own_keeper(self) -> bool:
        """Return whether the flick is refused for touching the own keeper.

        True when the ball touched the flicking team's own goalkeeper and
        ``NEVER_PLAY_OFF_OWN_KEEPER`` is on (Q96).
        """
        return NEVER_PLAY_OFF_OWN_KEEPER and self.own_keeper_contact

    @property
    def supported(self) -> bool:
        """Return whether the flick leaves the ball in reach of a group.

        True after a goal, or when at least ``SUPPORT_MIN_ROUTES`` pieces
        that may flick next have a clear, in-range path to the ball (Q71).
        """
        return self.goal or self.next_routes >= SUPPORT_MIN_ROUTES

    @property
    def is_legal_touch(self) -> bool:
        """Return whether the flick touched the ball without a foul or own goal.

        Such a flick may still lose the ball (to an opponent, the keeper or
        the goal line); it is what a last-resort flick needs (Q65). A flick
        played off the team's own goalkeeper is not one (Q96).
        """
        return (
            self.flick_applied
            and self.ball_contacted
            and not self.touched_piece_before_ball
            and not self.smashing
            and not self.own_goal
            and not self.off_own_keeper
        )

    @property
    def keeps_possession(self) -> bool:
        """Return whether the flick legally contacted the ball and kept it.

        An own goal never counts as keeping the ball, even though the
        flicking team still has possession in the trial world afterwards.
        Nor does a flick played off the team's own goalkeeper (Q96).
        """
        return (
            self.flick_applied
            and self.ball_contacted
            and not self.touched_piece_before_ball
            and not self.smashing
            and not self.opponent_contact
            and not self.own_goal
            and not self.off_own_keeper
            and self.possession_kept
        )


def ball_wholly_in_opponent_half(ball_position: Vector2, team: str) -> bool:
    """Return whether the whole ball is in the half a team attacks.

    Used for the kick-off (rules, "Kick-off and restarts"): the ball's centre
    must be at least one ball radius past the halfway line, toward the
    attacked goal.

    Args:
        ball_position: The ball's normalized position.
        team: The attacking team.

    Returns:
        bool: ``True`` if no part of the ball is on or behind the line.
    """
    margin = BALL_RADIUS_MM / PITCH_LENGTH_MM
    if attack_direction(team) == ATTACK_TOWARD_DECREASING_X:
        return ball_position.x <= 0.5 - margin
    return ball_position.x >= 0.5 + margin


def _in_shooting_area(ball_position: Vector2, team: str) -> bool:
    """Return whether the ball is strictly inside the attacked shooting area."""
    boundary = SHOOTING_AREA_DEPTH_MM / PITCH_LENGTH_MM
    if attack_direction(team) == ATTACK_TOWARD_DECREASING_X:
        return ball_position.x < boundary
    return ball_position.x > 1.0 - boundary


def _to_mm(position: Vector2) -> tuple[float, float]:
    """Convert a normalized position to pitch millimeters."""
    return position.x * PITCH_LENGTH_MM, position.y * PITCH_WIDTH_MM


def _path_is_blocked(
    piece: Body,
    contact_point: tuple[float, float],
    other: Body,
) -> bool:
    """Return whether a piece sliding to a point would hit another body.

    Args:
        piece: The piece that would move.
        contact_point: Millimeter point where the piece's center would stop.
        other: A body that might lie in the way.

    Returns:
        bool: ``True`` if the moving piece would overlap ``other`` on the way.
    """
    start_x, start_y = _to_mm(piece.position)
    other_x, other_y = _to_mm(other.position)
    end_x, end_y = contact_point
    if other.is_rectangle:
        return _segment_box_distance_mm(
            (start_x, start_y),
            (end_x, end_y),
            (other_x, other_y),
            (other.half_length_mm or 0.0, other.half_width_mm or 0.0),
        ) < piece.radius_mm
    delta_x, delta_y = end_x - start_x, end_y - start_y
    length_squared = delta_x * delta_x + delta_y * delta_y
    if length_squared == 0.0:
        fraction = 0.0
    else:
        fraction = max(
            0.0,
            min(
                1.0,
                (
                    (other_x - start_x) * delta_x
                    + (other_y - start_y) * delta_y
                )
                / length_squared,
            ),
        )
    nearest_x = start_x + fraction * delta_x
    nearest_y = start_y + fraction * delta_y
    distance = sqrt((other_x - nearest_x) ** 2 + (other_y - nearest_y) ** 2)
    return distance < piece.radius_mm + other.radius_mm


def _point_segment_distance_mm(
    point: tuple[float, float],
    start: tuple[float, float],
    end: tuple[float, float],
) -> float:
    """Return the distance from a point to a segment, in millimetres."""
    delta_x, delta_y = end[0] - start[0], end[1] - start[1]
    length_squared = delta_x * delta_x + delta_y * delta_y
    fraction = 0.0
    if length_squared > 0.0:
        fraction = max(
            0.0,
            min(
                1.0,
                (
                    (point[0] - start[0]) * delta_x
                    + (point[1] - start[1]) * delta_y
                )
                / length_squared,
            ),
        )
    return sqrt(
        (point[0] - start[0] - fraction * delta_x) ** 2
        + (point[1] - start[1] - fraction * delta_y) ** 2
    )


def _segment_box_distance_mm(
    start: tuple[float, float],
    end: tuple[float, float],
    centre: tuple[float, float],
    half: tuple[float, float],
) -> float:
    """Return the distance between a segment and an axis-aligned box.

    Zero if the segment enters the box; otherwise the smaller of the
    endpoints' distances to the box and the box corners' distances to the
    segment, which is exact for a segment and a convex box.

    Args:
        start: Segment start (mm).
        end: Segment end (mm).
        centre: Box centre (mm).
        half: Box half-extents along X and Y (mm).

    Returns:
        float: The distance in millimetres.
    """
    low = (centre[0] - half[0], centre[1] - half[1])
    high = (centre[0] + half[0], centre[1] + half[1])
    entry, leave = 0.0, 1.0
    for axis in (0, 1):
        delta = end[axis] - start[axis]
        if delta == 0.0:
            if not low[axis] <= start[axis] <= high[axis]:
                entry, leave = 1.0, 0.0
                break
            continue
        near = (low[axis] - start[axis]) / delta
        far = (high[axis] - start[axis]) / delta
        if near > far:
            near, far = far, near
        entry, leave = max(entry, near), min(leave, far)
    if entry <= leave:
        return 0.0

    def to_box(point: tuple[float, float]) -> float:
        gap_x = max(low[0] - point[0], 0.0, point[0] - high[0])
        gap_y = max(low[1] - point[1], 0.0, point[1] - high[1])
        return sqrt(gap_x * gap_x + gap_y * gap_y)

    corners = (
        (low[0], low[1]),
        (low[0], high[1]),
        (high[0], low[1]),
        (high[0], high[1]),
    )
    return min(
        to_box(start),
        to_box(end),
        *(_point_segment_distance_mm(corner, start, end) for corner in corners),
    )


def _within_flick_range(piece: Body, ball: Body) -> bool:
    """Return whether a full-strength flick could carry a piece to the ball.

    Other pieces in the way are ignored.

    Args:
        piece: The piece that would flick.
        ball: The ball.

    Returns:
        bool: ``True`` if the edge-to-edge gap can be covered by a flick of
            at most full strength.
    """
    gap = max(
        0.0,
        distance_between_mm(piece.position, ball.position)
        - piece.radius_mm
        - ball.radius_mm,
    )
    return sqrt(2.0 * PIECE_FRICTION_MM_S2 * gap) <= MAX_FLICK_SPEED_MM_S


def _is_isolated_final_touch(
    world: PhysicsWorld,
    team: str,
    piece_id: str,
    touches_after_flick: int,
    receiver_id: str | None,
    goal: bool,
) -> bool:
    """Return whether a settled flick leaves one piece alone on its last touch.

    Only one piece can be partway through its consecutive touches, because a
    different piece touching the ball resets the previous piece's count. This
    is true when that piece kept the ball, will be on its final touch, and no
    other piece of the team is within flick range of the ball, so the final
    touch cannot be a pass. The attack can then only go on with a goal: the
    caller treats the flick as a dead end when the ball is outside the
    shooting area, and checks for a scoring shot when it is inside.

    Args:
        world: The settled trial world after the flick.
        team: The attacking team.
        piece_id: The piece that flicked.
        touches_after_flick: That piece's consecutive touches including this
            flick.
        receiver_id: The teammate the ball reached, if any; a pass resets the
            flicking piece's count, so it is never a dead end.
        goal: Whether the flick scored.

    Returns:
        bool: ``True`` if the piece is left alone on its final touch.
    """
    if goal or receiver_id is not None:
        return False
    if touches_after_flick != MAX_CONSECUTIVE_TOUCHES - 1:
        return False
    return not any(
        _within_flick_range(body, world.ball)
        for body in world.pieces
        if body.team == team
        and body.movable
        and body.kind == "piece"
        and body.body_id != piece_id
    )


def has_next_contact(
    world: PhysicsWorld,
    piece_ids: list[str],
    *,
    behind_ball_for: int | None = None,
) -> bool:
    """Return whether any listed piece can make a legal next contact.

    A piece qualifies when the ball is within its flick range and the straight
    path from the piece to the point where it would touch the ball does not
    pass through any other piece. This is a cheap, conservative test: a real
    flick may still succeed at an angle, and simulation decides when that
    flick is actually chosen.

    Args:
        world: A settled world.
        piece_ids: Pieces that may take the next flick.
        behind_ball_for: When set to an attack direction (``1`` or ``-1``),
            only pieces whose center is at least a ball radius behind the ball
            in that direction count, so their flick can push the ball forward.

    Returns:
        bool: ``True`` if at least one listed piece has a clear, in-range
            route to the ball.
    """
    ball = world.ball
    ball_x, ball_y = _to_mm(ball.position)
    for piece in world.pieces:
        if piece.body_id not in piece_ids:
            continue
        piece_x, piece_y = _to_mm(piece.position)
        if (
            behind_ball_for is not None
            and behind_ball_for * (ball_x - piece_x) < ball.radius_mm
        ):
            continue
        to_ball_x, to_ball_y = ball_x - piece_x, ball_y - piece_y
        distance = sqrt(to_ball_x * to_ball_x + to_ball_y * to_ball_y)
        if distance == 0.0:
            continue
        reach = piece.radius_mm + ball.radius_mm
        if not _within_flick_range(piece, ball):
            continue
        contact_point = (
            ball_x - to_ball_x / distance * reach,
            ball_y - to_ball_y / distance * reach,
        )
        if not any(
            _path_is_blocked(piece, contact_point, other)
            for other in world.pieces
            if other.body_id != piece.body_id
        ):
            return True
    return False


def _flick_reach_mm(strength: float) -> float:
    """Return how far a piece slides when flicked at a strength.

    Args:
        strength: Flick strength from 0.0 to 1.0.

    Returns:
        float: Sliding distance in millimeters before friction stops it.
    """
    speed = strength * MAX_FLICK_SPEED_MM_S
    return speed * speed / (2.0 * PIECE_FRICTION_MM_S2)


def _distance_to_segment_mm(
    point: tuple[float, float],
    start: tuple[float, float],
    end: tuple[float, float],
) -> float:
    """Return the distance from a point to a line segment, in millimeters.

    Args:
        point: The point, in millimeters.
        start: One end of the segment, in millimeters.
        end: The other end of the segment, in millimeters.

    Returns:
        float: The shortest distance from the point to the segment.
    """
    delta_x, delta_y = end[0] - start[0], end[1] - start[1]
    length_squared = delta_x * delta_x + delta_y * delta_y
    fraction = 0.0
    if length_squared > 0.0:
        fraction = max(
            0.0,
            min(
                1.0,
                (
                    (point[0] - start[0]) * delta_x
                    + (point[1] - start[1]) * delta_y
                )
                / length_squared,
            ),
        )
    nearest_x = start[0] + fraction * delta_x
    nearest_y = start[1] + fraction * delta_y
    return sqrt((point[0] - nearest_x) ** 2 + (point[1] - nearest_y) ** 2)


def is_exposed(
    world: PhysicsWorld,
    team: str,
    next_pieces: Sequence[Body],
) -> bool:
    """Return whether a defender could block the next attacking contact.

    The next attacking piece is the nearest piece, among those that may flick
    next, that stands behind the ball (so it can push the ball forward), or
    the nearest of them if none stands behind it. The gap is the segment from
    that piece's center to the ball's center. The position is exposed if any
    opposing field piece could slide its base onto that segment with one
    block-flick at its strength cap, which grows with its distance from the
    ball (``block_flick_cap``). This is a quick, cautious estimate: it does
    not check that the blocking flick would itself be legal.

    Args:
        world: A settled world.
        team: The attacking team.
        next_pieces: The attacking pieces that may take the next flick.

    Returns:
        bool: ``True`` if some opposing piece could reach the gap.
    """
    opponents = [
        body
        for body in world.pieces
        if body.team is not None
        and body.team != team
        and body.movable
        and body.kind == "piece"
    ]
    if not opponents or not next_pieces:
        return False
    ball = world.ball
    ball_mm = _to_mm(ball.position)
    direction = attack_direction(team)
    behind = [
        body
        for body in next_pieces
        if direction * (ball_mm[0] - _to_mm(body.position)[0])
        >= ball.radius_mm
    ]
    nearest = min(
        behind or list(next_pieces),
        key=lambda body: distance_between_mm(body.position, ball.position),
    )
    piece_mm = _to_mm(nearest.position)
    for opponent in opponents:
        cap = block_flick_cap(
            distance_between_mm(opponent.position, ball.position)
        )
        gap = (
            _distance_to_segment_mm(_to_mm(opponent.position), piece_mm, ball_mm)
            - opponent.radius_mm
        )
        if gap <= _flick_reach_mm(cap):
            return True
    return False


def _ball_progress_mm(start: Vector2, end: Vector2, team: str) -> float:
    """Return how far the ball moved toward the attacked goal, in mm.

    Args:
        start: Ball position when the flick began.
        end: Ball position once everything stopped.
        team: The attacking team.

    Returns:
        float: Progress along the pitch length, or, when the ball started in
            the shooting area (or everywhere, with
            ``PROGRESS_TOWARD_GOAL_EVERYWHERE``, Q106 A), the reduction in
            distance to the goal-mouth center. Negative values mean the ball
            moved away. With ``STOP_THE_SLOW_SIEGE`` (Q109 A) both distances
            are taken as at least ``SLOW_SIEGE_FLOOR_MM``, so moving the
            ball nearer than that gains nothing.
    """
    direction = attack_direction(team)
    if not PROGRESS_TOWARD_GOAL_EVERYWHERE and not _in_shooting_area(start, team):
        return direction * (end.x - start.x) * PITCH_LENGTH_MM
    goal_center = Vector2(1.0 if direction > 0 else 0.0, 0.5)
    before = distance_between_mm(start, goal_center)
    after = distance_between_mm(end, goal_center)
    if STOP_THE_SLOW_SIEGE:
        before = max(before, SLOW_SIEGE_FLOOR_MM)
        after = max(after, SLOW_SIEGE_FLOOR_MM)
    return before - after


def pass_was_received(
    ball_start: Vector2,
    ball_at_contact: Vector2,
    ball_end: Vector2,
) -> bool:
    """Return whether a teammate's touch of the ball counts as a pass.

    The ball must have been moved, not just brushed against a teammate
    beside it: more than ``PASS_MOVEMENT_THRESHOLD_MM`` from its start, at
    the touch or once everything has stopped. The planner and the turn
    controller both use this, so they always agree.

    Args:
        ball_start: Where the ball was when the flick began.
        ball_at_contact: Where it was when the teammate touched it.
        ball_end: Where it stopped.

    Returns:
        bool: ``True`` if the teammate received the ball.
    """
    return (
        max(
            distance_between_mm(ball_start, ball_at_contact),
            distance_between_mm(ball_start, ball_end),
        )
        > PASS_MOVEMENT_THRESHOLD_MM
    )


def simulate_flick(
    world: PhysicsWorld,
    piece_id: str,
    piece_target: Vector2,
    strength: float,
    touch_counts: dict[str, int] | None = None,
    *,
    is_shot: bool = False,
) -> FlickOutcome:
    """Simulate one flick on a clone of the world and report the result.

    Args:
        world: The current world; it is not modified.
        piece_id: Identifier of the flicking player piece.
        piece_target: Normalized point the piece is flicked toward.
        strength: Flick strength from 0.0 to 1.0.
        touch_counts: Consecutive touches already used by each piece. Used to
            decide which teammates may flick next. Missing pieces count as 0.
        is_shot: Whether the flick is a planned shot, which is exempt from
            the smashing foul.

    Returns:
        FlickOutcome: What the flick did.

    Raises:
        ValueError: If the piece is unknown or has no team, or the strength is
            outside 0.0 to 1.0.
    """
    return _run_flick(
        world, piece_id, piece_target, strength, touch_counts, is_shot=is_shot
    )[0]


def _run_flick(
    world: PhysicsWorld,
    piece_id: str,
    piece_target: Vector2,
    strength: float,
    touch_counts: dict[str, int] | None = None,
    *,
    is_shot: bool = False,
) -> tuple[FlickOutcome, PhysicsWorld]:
    """Simulate one flick on a clone and return its result and the clone.

    Args:
        world: The current world; it is not modified.
        piece_id: Identifier of the flicking player piece.
        piece_target: Normalized point the piece is flicked toward.
        strength: Flick strength from 0.0 to 1.0.
        touch_counts: Consecutive touches already used by each piece.
        is_shot: Whether the flick is a planned shot (smashing exemption).

    Returns:
        tuple[FlickOutcome, PhysicsWorld]: What the flick did, and the cloned
            world as it stood when the simulation stopped.

    Raises:
        ValueError: If the piece is unknown or has no team, or the strength is
            outside 0.0 to 1.0.
    """
    trial = world.clone()
    piece = next(
        (body for body in trial.pieces if body.body_id == piece_id),
        None,
    )
    if piece is None:
        raise ValueError(f"Unknown piece: {piece_id}")
    if piece.team is None:
        raise ValueError("The flicking piece must belong to a team.")
    team = piece.team
    counts = touch_counts or {}

    ball_start = trial.ball.position
    contacted = (
        distance_between_mm(piece.position, ball_start)
        <= piece.radius_mm + trial.ball.radius_mm + CONTACT_TOLERANCE_MM
    )
    applied = flick_toward_target(trial, piece_id, piece_target, strength)
    if not applied:
        outcome = FlickOutcome(
            flick_applied=False,
            ball_contacted=False,
            opponent_contact=False,
            possession_kept=world.possession == team,
            goal=False,
            receiver_id=None,
            ball_position=ball_start,
            ball_travel_mm=0.0,
            ball_in_shooting_area=_in_shooting_area(ball_start, team),
            teammate_gap_mm=None,
            settled=True,
        )
        return outcome, trial

    teams = {body.body_id: body.team for body in trial.pieces}
    own_keepers = {
        body.body_id
        for body in trial.pieces
        if body.team == team and body.kind == "goalkeeper"
    }
    own_keeper_contact = False
    fouls = FoulTracker(
        trial, piece_id, is_shot=is_shot, ball_already_touched=contacted
    )
    opponent_contact = False
    goal = False
    own_goal = False
    receiver_id: str | None = None
    ball_at_receiver = ball_start
    settled = False
    running = True
    while running:
        # One run lasts until everything stops, or a goal: at most two runs,
        # because a flick scores at most once.
        settled = trial.run_until_settled()
        running = trial.last_goal is not None
        fouls.observe(trial)
        for contact in trial.contact_log:
            if contact.kind != "ball":
                continue
            body_id = contact.first_id
            body_team = teams[body_id]
            if body_id == piece_id:
                contacted = True
            elif body_team == team:
                if receiver_id is None and contact.ball_position is not None:
                    receiver_id = body_id
                    ball_at_receiver = contact.ball_position
                if body_id in own_keepers:
                    own_keeper_contact = True
            elif body_team is not None:
                opponent_contact = True
        if trial.last_goal is not None:
            if trial.last_goal.scoring_team == team:
                goal = True
                settled = True
                running = False
            else:
                own_goal = True
    if receiver_id is not None and not pass_was_received(
        ball_start, ball_at_receiver, trial.ball.position
    ):
        receiver_id = None

    foul = fouls.ruling(trial, goal=goal)
    touched_piece_before_ball = fouls.contact_foul is not None
    ball_position = trial.ball.position
    next_pieces = [
        body
        for body in trial.pieces
        if body.team == team
        and body.movable
        and body.kind == "piece"
        and (
            counts.get(body.body_id, 0) + (1 if body.body_id == piece_id else 0)
            < MAX_CONSECUTIVE_TOUCHES
            or body.body_id == receiver_id
            or (receiver_id is not None and body.body_id == piece_id)
        )
    ]
    gaps = [
        distance_between_mm(body.position, ball_position)
        - body.radius_mm
        - trial.ball.radius_mm
        for body in next_pieces
    ]
    in_area = _in_shooting_area(ball_position, team)
    next_ids = [body.body_id for body in next_pieces]
    routes = (
        0
        if goal
        else sum(1 for body_id in next_ids if has_next_contact(trial, [body_id]))
    )
    final_touch_alone = _is_isolated_final_touch(
        trial,
        team,
        piece_id,
        counts.get(piece_id, 0) + 1,
        receiver_id,
        goal,
    )
    outcome = FlickOutcome(
        flick_applied=True,
        ball_contacted=contacted,
        opponent_contact=opponent_contact,
        possession_kept=trial.possession == team,
        goal=goal,
        receiver_id=receiver_id,
        ball_position=ball_position,
        ball_travel_mm=distance_between_mm(ball_start, ball_position),
        ball_in_shooting_area=in_area,
        teammate_gap_mm=max(0.0, min(gaps)) if gaps else None,
        settled=settled,
        touched_piece_before_ball=touched_piece_before_ball,
        ball_progress_mm=_ball_progress_mm(ball_start, ball_position, team),
        next_contact_available=goal or routes > 0,
        forward_contact_available=goal
        or has_next_contact(
            trial,
            [body.body_id for body in next_pieces],
            behind_ball_for=attack_direction(team),
        ),
        dead_end=final_touch_alone and not in_area,
        needs_shot_check=final_touch_alone and in_area,
        exposed=not goal and is_exposed(trial, team, next_pieces),
        smashing=foul == "smashing",
        final_touch=not goal
        and receiver_id is None
        and counts.get(piece_id, 0) + 1 >= MAX_CONSECUTIVE_TOUCHES,
        single_route=routes == 1,
        own_goal=own_goal,
        goal_speed_mm_s=trial.last_goal.speed_mm_s if goal else 0.0,
        next_routes=routes,
        own_keeper_contact=own_keeper_contact,
        open_goal_deg=(
            open_goal_deg(trial, team)
            if PREFER_SHOOTING_ANGLE and in_area and not goal
            else 0.0
        ),
    )
    return outcome, trial


def open_goal_deg(world: PhysicsWorld, team: str) -> float:
    """Return the angle of open goal seen from the ball, in degrees (Q109 B).

    Rays go from the ball's centre to ``OPEN_GOAL_RAYS`` points spread
    evenly across the span of the goal line that the ball's centre can pass
    through (the mouth less a ball radius at each post). A ray is blocked
    if any piece or goalkeeper of either team lies across it: a circular
    piece within its radius plus the ball's, a goalkeeper within the ball's
    radius of its rectangle. A piece the ball rests against from behind
    does not block. Each open ray adds the angle its share of the span
    makes from the ball, so the same open width counts less from wide or
    far out. A ball within ``OPEN_GOAL_MIN_DEPTH_MM`` of the goal line
    (the goal-area depth) counts nothing.

    Args:
        world: The board after a flick.
        team: The attacking team.

    Returns:
        float: The open angle, in degrees.
    """
    span = GOAL_WIDTH_MM / 2.0 - BALL_RADIUS_MM
    goal_x = PITCH_LENGTH_MM if attack_direction(team) > 0 else 0.0
    start = _to_mm(world.ball.position)
    depth = abs(goal_x - start[0])
    if depth < OPEN_GOAL_MIN_DEPTH_MM:
        return 0.0
    spacing = 2.0 * span / (OPEN_GOAL_RAYS - 1)
    bodies = [
        body
        for body in world.pieces
        if body.kind in ("piece", "goalkeeper")
    ]
    shapes = [
        (_to_mm(body.position), body)
        for body in bodies
    ]
    open_angle = 0.0
    for index in range(OPEN_GOAL_RAYS):
        offset = -span + spacing * index
        end = (goal_x, PITCH_WIDTH_MM / 2.0 + offset)
        blocked = False
        for centre, body in shapes:
            if body.is_rectangle:
                distance = _segment_box_distance_mm(
                    start,
                    end,
                    centre,
                    (body.half_length_mm or 0.0, body.half_width_mm or 0.0),
                )
                clearance = BALL_RADIUS_MM
            else:
                distance = _point_segment_distance_mm(centre, start, end)
                clearance = body.radius_mm + BALL_RADIUS_MM
            if distance < clearance - 1e-6:
                blocked = True
                break
        if not blocked:
            low = PITCH_WIDTH_MM / 2.0 + max(-span, offset - spacing / 2.0)
            high = PITCH_WIDTH_MM / 2.0 + min(span, offset + spacing / 2.0)
            open_angle += atan2(high - start[1], depth) - atan2(
                low - start[1], depth
            )
    return degrees(open_angle)


def simulate_plan(
    world: PhysicsWorld,
    plan: FlickPlan,
    touch_counts: dict[str, int] | None = None,
) -> FlickOutcome:
    """Simulate a planned flick on a clone of the world.

    Args:
        world: The current world; it is not modified.
        plan: A plan whose ``flicking_piece_id`` is set.
        touch_counts: Consecutive touches already used by each piece.

    Returns:
        FlickOutcome: What the planned flick did.

    Raises:
        ValueError: If the plan does not name a flicking piece.
    """
    if plan.flicking_piece_id is None:
        raise ValueError("The plan must name a flicking piece.")
    return simulate_flick(
        world,
        plan.flicking_piece_id,
        plan.piece_target,
        plan.strength,
        touch_counts,
        is_shot=plan.action == "shot",
    )


def goal_speed(
    world: PhysicsWorld,
    piece_id: str,
    piece_target: Vector2,
    strength: float,
) -> float:
    """Return how fast a flick would send the ball into the opponent's goal.

    Agrees with ``simulate_flick`` on whether the flick scores, but works out nothing
    else, so it suits checks that only need goals.

    Args:
        world: The board; it is not modified.
        piece_id: The flicking piece.
        piece_target: Normalized point the piece is flicked toward.
        strength: Flick strength from 0.0 to 1.0.

    Returns:
        float: The ball's speed over the goal line in mm/s, or 0.0 for no goal.
    """
    trial = world.clone()
    team = next(body.team for body in trial.pieces if body.body_id == piece_id)
    if not flick_toward_target(trial, piece_id, piece_target, strength):
        return 0.0
    trial.run_until_settled()
    goal = trial.last_goal
    return goal.speed_mm_s if goal is not None and goal.scoring_team == team else 0.0


def _simulate_candidate(
    world: PhysicsWorld,
    plan: FlickPlan,
    touch_counts: dict[str, int] | None,
    checker: "_ShotChecker",
) -> FlickOutcome:
    """Simulate a candidate flick and hand its settled board to the checker.

    The same as ``simulate_plan``, but the board the simulation ends on is
    kept by ``checker`` (``_ShotChecker.remember``), so a later shot or
    defender check of the same flick can start from it instead of
    simulating the flick again. Simulation is deterministic, so the result
    is the same either way (candidate 5).

    Args:
        world: The current world; it is not modified.
        plan: A plan whose ``flicking_piece_id`` is set.
        touch_counts: Consecutive touches already used by each piece.
        checker: The decision's checker.

    Returns:
        FlickOutcome: What the planned flick did.

    Raises:
        ValueError: If the plan does not name a flicking piece.
    """
    if plan.flicking_piece_id is None:
        raise ValueError("The plan must name a flicking piece.")
    outcome, trial = _run_flick(
        world,
        plan.flicking_piece_id,
        plan.piece_target,
        plan.strength,
        touch_counts,
        is_shot=plan.action == "shot",
    )
    checker.remember(plan, trial)
    return outcome


def _is_repeat(
    outcome: FlickOutcome,
    visited_ball_positions: Sequence[Vector2],
) -> bool:
    """Return whether a flick leaves the ball where it has already stopped.

    Args:
        outcome: The simulated flick.
        visited_ball_positions: Earlier ball stop positions in this attack,
            including the current one.

    Returns:
        bool: ``True`` if the ball would stop within ``REPEAT_RADIUS_MM`` of
            any earlier stop, which signals a loop. A goal is never a repeat.
    """
    if outcome.goal:
        return False
    return any(
        distance_between_mm(outcome.ball_position, visited) < REPEAT_RADIUS_MM
        for visited in visited_ball_positions
    )


def _rank_key(
    plan: FlickPlan,
    outcome: FlickOutcome,
    visited_ball_positions: Sequence[Vector2] = (),
    limits: FlickLimits = BALANCED_LIMITS,
) -> _RankKey:
    """Order verified flicks: goal, setup, advance or pass, weak shot, step back.

    A flick that moves the ball more than ``STEP_BACK_MM`` toward the team's
    own goal is a deliberate step back, and a flick that returns the ball to
    where it has already stopped in this attack is a repeat. Both rank after
    every other flick, the repeat after the step back. A dead end (see
    ``FlickOutcome.dead_end``) ranks last of all, because the attack would
    stall after one more touch. Within a category the balanced,
    possession-first rule applies: possession safety first (a teammate left
    behind the ball, then a ball that stops within safe reach of a teammate,
    then a position that is not exposed to a block-flick, then at least two
    pieces able to reach the ball, Q71), then a controlled flick (an advance
    whose ball travels no more than ``limits.controlled_mm``, Q106 B; see
    ``_control_rank``), then, with ``PREFER_SHOOTING_ANGLE`` (Q109 B), more
    open goal from where the ball stops inside the shooting area (see
    ``_angle_rank``), then more progress toward the centre of the goal
    mouth (Q106 A; see ``_ball_progress_mm``) in ``PROGRESS_STEP_MM`` steps up
    to ``limits.advance_mm``, then lower flick strength, then shorter ball
    travel. Safe reach is ``limits.safe_reach_mm``.
    """
    if outcome.goal:
        category = 0
    elif outcome.dead_end:
        category = DEAD_END_CATEGORY
    elif _is_repeat(outcome, visited_ball_positions):
        category = REPEAT_CATEGORY
    elif outcome.ball_progress_mm < -STEP_BACK_MM:
        category = STEP_BACK_CATEGORY
    elif plan.action == "setup":
        category = 1
    elif plan.action == "shot":
        category = 3
    else:
        category = 2
    near_teammate = (
        outcome.teammate_gap_mm is not None
        and outcome.teammate_gap_mm <= limits.safe_reach_mm
    )
    return (
        category,
        0 if outcome.forward_contact_available else 1,
        0 if near_teammate else 1,
        1 if outcome.exposed else 0,
        _support_rank(outcome),
        _control_rank(plan, outcome, limits),
        _angle_rank(outcome),
        -progress_steps(outcome.ball_progress_mm, limits.advance_mm),
        plan.strength,
        outcome.ball_travel_mm,
    )


def _control_rank(
    plan: FlickPlan, outcome: FlickOutcome, limits: FlickLimits = BALANCED_LIMITS
) -> int:
    """Return the controlled-flick element of a rank key (Q106 B).

    Args:
        plan: The flick.
        outcome: The flick's simulated outcome.
        limits: How far the team likes to play the ball.

    Returns:
        int: 1 when the preference is on and an advance or exploratory flick
        that does not score or reach a teammate sends the ball more than
        ``limits.controlled_mm``, else 0.
    """
    if (
        not PREFER_CONTROLLED_FLICKS
        or outcome.goal
        or outcome.receiver_id is not None
        or plan.action in ("shot", "pass", "setup")
    ):
        return 0
    return 1 if outcome.ball_travel_mm > limits.controlled_mm else 0


def _angle_rank(outcome: FlickOutcome) -> int:
    """Return the shooting-angle element of a rank key (Q109 B).

    Args:
        outcome: The flick's simulated outcome.

    Returns:
        int: Minus the open goal from where the ball stopped, in
        ``OPEN_GOAL_STEP_DEG`` steps, when ``PREFER_SHOOTING_ANGLE`` is on
        (more open goal ranks first); 0 when it is off or for a goal.
    """
    if not PREFER_SHOOTING_ANGLE or outcome.goal:
        return 0
    return -int(outcome.open_goal_deg // OPEN_GOAL_STEP_DEG)


def _support_rank(outcome: FlickOutcome) -> int:
    """Return the support element of a rank key (Q71).

    Args:
        outcome: The flick's simulated outcome.

    Returns:
        int: 0 when support is preferred and the flick leaves the ball in
            reach of enough pieces (or the preference is off), else 1.
    """
    if not PREFER_SUPPORT or outcome.supported:
        return 0
    return 1


def _planned_level(category: int) -> int:
    """Map a planned rank category to the shared quality level.

    Args:
        category: The first element of a ``_rank_key`` result.

    Returns:
        int: One of the ``LEVEL_*`` constants.
    """
    if category == 0:
        return LEVEL_GOAL
    if category == DEAD_END_CATEGORY:
        return LEVEL_DEAD_END
    if category == REPEAT_CATEGORY:
        return LEVEL_REPEAT
    if category == STEP_BACK_CATEGORY:
        return LEVEL_STEP_BACK
    return LEVEL_ADVANCE


def _with_strong_shots(candidates: list[FlickPlan]) -> list[FlickPlan]:
    """Add stronger versions of each shot and order the shots strongest first.

    Used when ``PREFER_STRONG_SHOTS`` is on (Q97 A). A shot is planned to
    stop the ball just behind the goal line; each is also offered at
    ``SHOT_STRENGTH_FACTORS`` times its strength, capped at full strength,
    along the same line. The verifier stops at the first candidate that
    scores, so trying the shots strongest first plays the strongest one
    that scores in simulation.

    Args:
        candidates: Planner candidates, shots first.

    Returns:
        list[FlickPlan]: The shots and their stronger versions, strongest
            first, then the other candidates in their order.
    """
    shots = [plan for plan in candidates if plan.action == "shot"]
    if not shots:
        return candidates
    others = [plan for plan in candidates if plan.action != "shot"]
    strong: list[FlickPlan] = []
    for shot in shots:
        strengths = {shot.strength}
        strengths.update(
            min(1.0, shot.strength * factor) for factor in SHOT_STRENGTH_FACTORS
        )
        strong.extend(replace(shot, strength=strength) for strength in strengths)
    strong.sort(key=lambda plan: -plan.strength)
    return [*strong, *others]


@dataclass(frozen=True)
class _ChanceShot:
    """A shot chosen by chance-based shooting (Q107, Q108).

    Attributes:
        plan: The shot.
        outcome: The shot simulated with perfect aim (it may be a save).
        chance: Share of the varied simulations that scored.
    """

    plan: FlickPlan
    outcome: FlickOutcome
    chance: float


def _chance_shot_rng(world: PhysicsWorld, team: str) -> Random:
    """Return the decision's generator for chance-based shooting.

    Seeded from the team and the ball's position, so the same board always
    gives the same estimate and the match's own flick draws are untouched.
    """
    ball = world.ball.position
    return Random(f"chance-shot:{team}:{ball.x!r}:{ball.y!r}")


def _plan_chance_shot(
    world: PhysicsWorld,
    team: str,
    touch_counts: dict[str, int],
    obstacles: list[Obstacle] | None,
    planned_shots: Sequence[FlickPlan],
    variation: FlickVariation | None = None,
) -> tuple[_ChanceShot | None, int]:
    """Estimate shots' chances of scoring with flick error (Q107 A, Q108 B).

    Shots come from the planner twice: as planned for the decision (with
    the opposing keeper as an obstacle, ``planned_shots``) and planned
    without the keeper as an obstacle, as the last resort plans them, so a
    shot the keeper may save is still offered. With ``PREFER_STRONG_SHOTS``
    each also comes at greater strengths. Shots are grouped by piece and
    aim; at most ``CHANCE_SHOT_AIMS`` groups are tested, strongest first.
    In a group the strongest variant that touches the ball legally with
    perfect aim is tested: it is simulated ``CHANCE_SHOT_SAMPLES`` times,
    each with an error drawn as for a real flick
    (``CHANCE_SHOT_VARIATION``, with the smaller aim error close to the
    ball), and its chance is the share that scored.

    Args:
        world: The current world; it is not modified.
        team: The attacking team.
        touch_counts: Consecutive touches already used by each piece.
        obstacles: Areas the planner should avoid.
        planned_shots: The decision's planned shots (with strong variants).
        variation: The size of the flicking team's error; ``None`` for
            ``CHANCE_SHOT_VARIATION``, an average player's.

    Returns:
        tuple[_ChanceShot | None, int]: The tested shot with the best
            chance (ties to the stronger), whatever its chance, or ``None``
            if no shot touches the ball legally; and the number of flicks
            simulated. The caller applies ``CHANCE_SHOT_MIN_CHANCE``.
    """
    attackers = [
        piece
        for piece in world.pieces
        if piece.team == team
        and piece.movable
        and piece.kind == "piece"
        and touch_counts.get(piece.body_id, 0) < MAX_CONSECUTIVE_TOUCHES
    ]
    if not attackers:
        return None, 0
    keeper_free = [
        plan
        for plan in plan_team_flick_candidates(
            [
                (piece.body_id, piece.position, touch_counts.get(piece.body_id, 0))
                for piece in attackers
            ],
            world.ball.position,
            [
                *(obstacles or []),
                *opposing_piece_circles(world.pieces, team),
            ],
            attack_direction=attack_direction(team),
        )
        if plan.action == "shot"
    ]
    if PREFER_STRONG_SHOTS:
        keeper_free = _with_strong_shots(keeper_free)
    groups: dict[tuple[str, float, float], list[FlickPlan]] = {}
    for plan in [*planned_shots, *keeper_free]:
        if plan.flicking_piece_id is None:
            continue
        key = (plan.flicking_piece_id, plan.piece_target.x, plan.piece_target.y)
        variants = groups.setdefault(key, [])
        if all(variant.strength != plan.strength for variant in variants):
            variants.append(plan)
    ordered = sorted(
        groups.values(), key=lambda variants: -max(p.strength for p in variants)
    )
    pieces = {piece.body_id: piece for piece in attackers}
    rng = _chance_shot_rng(world, team)
    variation = variation or CHANCE_SHOT_VARIATION
    simulated = 0
    tested = 0
    best: _ChanceShot | None = None
    for variants in ordered:
        if tested >= CHANCE_SHOT_AIMS:
            break
        for plan in sorted(variants, key=lambda p: -p.strength):
            piece = pieces.get(plan.flicking_piece_id or "")
            if piece is None:
                break
            outcome, _ = _run_flick(
                world,
                piece.body_id,
                plan.piece_target,
                plan.strength,
                touch_counts,
                is_shot=True,
            )
            simulated += 1
            if not outcome.is_legal_touch:
                continue
            tested += 1
            if outcome.goal:
                return _ChanceShot(plan, outcome, 1.0), simulated
            factor = close_range_aim_factor(
                variation, distance_between_mm(piece.position, world.ball.position)
            )
            goals = 0
            for _ in range(CHANCE_SHOT_SAMPLES):
                error = draw_flick_error(variation, rng)
                if factor < 1.0:
                    error = replace(error, aim_deg=error.aim_deg * factor)
                target, strength = apply_flick_error(
                    piece.position, plan.piece_target, plan.strength, error
                )
                trial_outcome, _ = _run_flick(
                    world,
                    piece.body_id,
                    target,
                    strength,
                    touch_counts,
                    is_shot=True,
                )
                simulated += 1
                if trial_outcome.goal:
                    goals += 1
            chance = goals / CHANCE_SHOT_SAMPLES
            if best is None or (chance, plan.strength) > (
                best.chance,
                best.plan.strength,
            ):
                best = _ChanceShot(plan, outcome, chance)
            break
    return best, simulated


def plan_verified_team_flick(
    world: PhysicsWorld,
    team: str,
    touch_counts: dict[str, int],
    obstacles: list[Obstacle] | None = None,
    *,
    max_candidates: int = MAX_VERIFIED_CANDIDATES,
    allow_sampling: bool = True,
    max_sampled_candidates: int = MAX_SAMPLED_CANDIDATES,
    visited_ball_positions: Sequence[Vector2] = (),
    bank_only_when_no_direct: bool = BANK_ONLY_WHEN_NO_DIRECT,
    anticipate_defender: bool = ANTICIPATE_DEFENDER_ON_FINAL_TOUCH,
    anticipate_single_route: bool = ANTICIPATE_DEFENDER_ON_SINGLE_ROUTE,
    kick_off_piece_id: str | None = None,
    one_two_lookahead: bool | None = None,
    chance_shots: bool | None = None,
    limits: FlickLimits = BALANCED_LIMITS,
) -> VerifiedFlick | None:
    """Choose a flick for a team by simulating candidate flicks.

    The planner's geometric candidates are simulated first. Candidates that
    miss the ball, hit another piece before the ball, touch an opposing piece,
    lose possession, or leave no teammate a clear next contact with the ball
    are rejected, and the search stops at the first candidate that scores.

    Planned and exploratory flicks share five quality levels: a goal; a
    forward or sideways move; a step back, which moves the ball more than
    ``STEP_BACK_MM`` toward the team's own goal; a repeat, which returns
    the ball within ``REPEAT_RADIUS_MM`` of a position where it has already
    stopped in this attack; and a dead end, which leaves the piece on its
    final touch outside the shooting area with no teammate in range. If no
    planned flick survives, or the best one is a step back, a repeat or a
    dead end, exploratory flicks around the ball are simulated
    too, and the one on the better level is used, the planned flick on a tie.

    Bank passes (a pass off one wall, see ``bank_pass_candidates``) join the
    planned flicks only when no planned flick reached the "advance" level,
    that is no direct shot, setup, advance or pass survived simulation
    (``BANK_ONLY_WHEN_NO_DIRECT``, Q7). At most ``MAX_BANK_CANDIDATES`` are
    simulated, weakest first, and they are ranked like any other pass. There
    are no bank shots (Q31). With ``PREFER_STRONG_SHOTS`` on (Q97 A),
    shots are also offered at greater strengths and tried strongest first
    (``_with_strong_shots``).
    The planner sees the opposing team's field pieces as circles
    (``opposing_piece_circles``, step 3.5) and its goalkeeper as a
    rectangle (``opposing_goalkeeper_obstacles``, step 5.5), so it does
    not propose flicks
    through them; simulation still has the final say.
    Exploratory flicks can find forward, sideways or backward moves the
    planner does not propose. If nothing better than a dead end exists, the
    exploratory contacts are tried once more at the stronger
    ``LONG_SAMPLE_STRENGTHS``, which can carry the ball into the shooting
    area. A flick that leaves a lone piece on its final touch inside the
    shooting area is used only if a look one flick ahead finds a scoring
    shot (at most ``MAX_SHOT_CHECKS`` looks per decision); otherwise it
    counts as a dead end. Likewise a flick that uses up its piece's touches
    is played out with the defender's real reply (Q44, at most
    ``MAX_DEFENDER_CHECKS`` per decision), and so is a flick that leaves
    only one attacking piece a route to the ball (Q69); if no teammate can
    then reach the ball, it counts as a dead end (ranked last, never
    forbidden).

    With ``LONG_PASSES_ON_LAST_TOUCH`` on (Q95 D, narrowed to B), when the
    chosen flick would be an exploratory one that sends the ball more than
    ``limits.controlled_mm`` without scoring (an unaimed hoof), a piece on
    its last touch may play an aimed long pass that stops just short of a
    teammate instead (``_best_long_pass``), if one is usable and is no
    worse than a step back. Controlled exploratory flicks are never
    replaced. Not at a kick-off.

    With chance-based shooting on (``CHANCE_BASED_SHOOTING``, Q107 A, Q108
    B), the ball inside the shooting area and no planned flick that scores
    with perfect aim, shots are also judged by their chance of scoring with
    flick error (``_plan_chance_shot``). A shot with a chance of at least
    ``CHANCE_SHOT_SURE_CHANCE`` is played at once. One with at least
    ``CHANCE_SHOT_MIN_CHANCE`` is played unless the best planned flick is a
    forward or sideways move by a piece with more than its last touch left;
    it then also takes the place of exploratory flicks. Not at a kick-off.

    Args:
        world: The current world; it is not modified.
        team: The attacking team.
        touch_counts: Consecutive touches already used by each piece.
        obstacles: Areas the planner should avoid.
        max_candidates: Most planner candidates to simulate.
        allow_sampling: Whether to fall back to exploratory flicks.
        max_sampled_candidates: Most exploratory flicks to simulate.
        visited_ball_positions: Where the ball has stopped earlier in this
            attack, including its current position. Used to detect loops.
        bank_only_when_no_direct: When ``True`` (the rule for equal AI
            players), bank passes are tried only if no direct flick reached
            the advance level; when ``False``, they are always tried.
        anticipate_defender: Whether final touches are checked against the
            defender's reply (``ANTICIPATE_DEFENDER_ON_FINAL_TOUCH``, on for
            equal players; the intelligence trait may drive it later).
        anticipate_single_route: Whether a flick that leaves only one
            attacking piece a route to the ball gets the same check
            (``ANTICIPATE_DEFENDER_ON_SINGLE_ROUTE``, Q69, on for equal
            players).
        kick_off_piece_id: For a kick-off (Q55), the designated taker. Only
            that piece may flick, and only flicks that leave the whole ball
            in the opponent's half (``ball_wholly_in_opponent_half``) are
            accepted, besides the usual checks.
        one_two_lookahead: Whether the best equally safe flicks are
            checked for a good follow-up by a different piece (Q94 C,
            Q98). ``None`` uses ``ONE_TWO_LOOKAHEAD``.
        chance_shots: Whether chance-based shooting is on (Q107, Q108).
            ``None`` uses ``CHANCE_BASED_SHOOTING``.
        limits: How far the team likes to play the ball (its Risk style).

    Returns:
        VerifiedFlick | None: The best verified flick, or ``None`` if every
            candidate was rejected or none exist.
    """
    if one_two_lookahead is None:
        one_two_lookahead = ONE_TWO_LOOKAHEAD
    if chance_shots is None:
        chance_shots = CHANCE_BASED_SHOOTING
    attackers = [
        piece
        for piece in world.pieces
        if piece.team == team and piece.movable and piece.kind == "piece"
        and (kick_off_piece_id is None or piece.body_id == kick_off_piece_id)
    ]

    def accept(outcome: FlickOutcome) -> bool:
        """Return whether a simulated flick may be used at all."""
        return (
            outcome.keeps_possession
            and outcome.next_contact_available
            and (
                kick_off_piece_id is None
                or ball_wholly_in_opponent_half(outcome.ball_position, team)
            )
        )

    planning_obstacles = [
        *(obstacles or []),
        *opposing_piece_circles(world.pieces, team),
        *opposing_goalkeeper_obstacles(world.pieces, team),
    ]
    offered = tuple(
        plan_team_flick_candidates(
            [
                (
                    piece.body_id,
                    piece.position,
                    touch_counts.get(piece.body_id, 0),
                )
                for piece in attackers
            ],
            world.ball.position,
            planning_obstacles,
            attack_direction=attack_direction(team),
            limits=limits,
        )
    )
    candidates = list(offered[:max_candidates])
    if PREFER_STRONG_SHOTS:
        candidates = _with_strong_shots(candidates)

    checker = _ShotChecker(
        world,
        team,
        touch_counts,
        obstacles,
        anticipate_defender=anticipate_defender,
        anticipate_single_route=anticipate_single_route,
        one_two=one_two_lookahead,
    )
    planned: list[_Ranked] = []
    tried = 0
    for plan in candidates:
        outcome = _simulate_candidate(world, plan, touch_counts, checker)
        tried += 1
        if not accept(outcome):
            continue
        planned.append(
            (_rank_key(plan, outcome, visited_ball_positions, limits), plan, outcome)
        )
        if outcome.goal:
            break

    has_direct = any(
        entry[0][0] < STEP_BACK_CATEGORY for entry in planned
    )
    if not bank_only_when_no_direct or not has_direct:
        banks = bank_pass_candidates(
            [
                (
                    piece.body_id,
                    piece.position,
                    touch_counts.get(piece.body_id, 0),
                )
                for piece in attackers
            ],
            world.ball.position,
            planning_obstacles,
            attack_direction=attack_direction(team),
        )[:MAX_BANK_CANDIDATES]
        for plan in banks:
            outcome = _simulate_candidate(world, plan, touch_counts, checker)
            tried += 1
            if not accept(outcome):
                continue
            planned.append(
                (
                    _rank_key(plan, outcome, visited_ball_positions, limits),
                    plan,
                    outcome,
                )
            )

    chance_shot: _ChanceShot | None = None
    if (
        chance_shots
        and kick_off_piece_id is None
        and not any(entry[2].goal for entry in planned)
        and _in_shooting_area(world.ball.position, team)
    ):
        chance_shot, extra_simulations = _plan_chance_shot(
            world,
            team,
            touch_counts,
            obstacles,
            [plan for plan in candidates if plan.action == "shot"],
        )
        tried += extra_simulations
        if (
            chance_shot is not None
            and not chance_shot.outcome.goal
            and chance_shot.chance < CHANCE_SHOT_MIN_CHANCE
        ):
            chance_shot = None
        if chance_shot is not None and (
            chance_shot.outcome.goal
            or chance_shot.chance >= CHANCE_SHOT_SURE_CHANCE
        ):
            return VerifiedFlick(
                chance_shot.plan,
                chance_shot.outcome,
                tried + checker.simulated,
                chance=chance_shot.chance,
                planned=offered,
            )

    best = _select(planned, checker, DEAD_END_CATEGORY)
    if chance_shot is not None:
        if (
            best is not None
            and _planned_level(best[0][0]) <= LEVEL_ADVANCE
            and (
                best[2].goal
                or touch_counts.get(best[1].flicking_piece_id or "", 0)
                < MAX_CONSECUTIVE_TOUCHES - 1
            )
        ):
            return VerifiedFlick(
                best[1], best[2], tried + checker.simulated, planned=offered
            )
        return VerifiedFlick(
            chance_shot.plan,
            chance_shot.outcome,
            tried + checker.simulated,
            chance=chance_shot.chance,
            planned=offered,
        )
    planned_level = LEVEL_DEAD_END + 1
    if best is not None:
        planned_level = _planned_level(best[0][0])
        if not allow_sampling or planned_level <= LEVEL_ADVANCE:
            return VerifiedFlick(
                best[1], best[2], tried + checker.simulated, planned=offered
            )
    if not allow_sampling:
        return None

    sampled = _best_sampled_flick(
        world,
        attackers,
        touch_counts,
        planning_obstacles,
        max_sampled_candidates,
        visited_ball_positions,
        checker,
        accept=accept,
        limits=limits,
    )
    extra = sampled[2] if sampled is not None else 0
    sampled_level = sampled[3] if sampled is not None else LEVEL_DEAD_END + 1
    if min(planned_level, sampled_level) >= LEVEL_DEAD_END:
        long_sampled = _best_sampled_flick(
            world,
            attackers,
            touch_counts,
            planning_obstacles,
            max_sampled_candidates,
            visited_ball_positions,
            checker,
            strengths=LONG_SAMPLE_STRENGTHS,
            accept=accept,
            limits=limits,
        )
        if long_sampled is not None:
            extra += long_sampled[2]
            if long_sampled[3] < sampled_level:
                sampled = long_sampled
                sampled_level = long_sampled[3]
    tried += extra + checker.simulated
    if best is not None and (sampled is None or sampled_level >= planned_level):
        return VerifiedFlick(best[1], best[2], tried, planned=offered)
    if sampled is None:
        return None
    if (
        LONG_PASSES_ON_LAST_TOUCH
        and kick_off_piece_id is None
        and not sampled[1].goal
        and sampled[1].ball_travel_mm > limits.controlled_mm
    ):
        before = checker.simulated
        long_pass, long_tried = _best_long_pass(
            world,
            attackers,
            touch_counts,
            planning_obstacles,
            visited_ball_positions,
            checker,
            accept,
            limits,
        )
        tried += long_tried + checker.simulated - before
        if (
            long_pass is not None
            and _planned_level(long_pass[0][0]) <= LEVEL_STEP_BACK
        ):
            return VerifiedFlick(
                long_pass[1], long_pass[2], tried, planned=offered
            )
    return VerifiedFlick(
        sampled[0], sampled[1], tried, source="sampled", planned=offered
    )


def _best_long_pass(
    world: PhysicsWorld,
    attackers: list[Body],
    touch_counts: dict[str, int],
    planning_obstacles: list,
    visited_ball_positions: Sequence[Vector2],
    checker: "_ShotChecker",
    accept: Callable[[FlickOutcome], bool],
    limits: FlickLimits = BALANCED_LIMITS,
) -> "tuple[_Ranked | None, int]":
    """Choose the best aimed long pass by a piece on its last touch (Q95 D).

    The passes come from ``long_pass_candidates`` (at most
    ``MAX_LONG_PASS_CANDIDATES``, weakest first); each is simulated and
    checked like a planned flick, including the shot and defender
    lookaheads (``_select``).

    Args:
        world: The current world; it is not modified.
        attackers: The attacking team's field pieces.
        touch_counts: Consecutive touches already used by each piece.
        planning_obstacles: Areas the planner avoids, opposing pieces
            included.
        visited_ball_positions: Where the ball has stopped earlier in this
            attack (the loop guard).
        checker: The decision's checker.
        accept: The decision's test for a usable outcome.
        limits: How far the team likes to play the ball.

    Returns:
        tuple: The best usable pass with its rank key and outcome, or
        ``None``; and how many passes were simulated.
    """
    entries: list[_Ranked] = []
    tried = 0
    for plan in long_pass_candidates(
        [
            (piece.body_id, piece.position, touch_counts.get(piece.body_id, 0))
            for piece in attackers
        ],
        world.ball.position,
        planning_obstacles,
        passer_touches_used=MAX_CONSECUTIVE_TOUCHES - 1,
    )[:MAX_LONG_PASS_CANDIDATES]:
        outcome = _simulate_candidate(world, plan, touch_counts, checker)
        tried += 1
        if not accept(outcome):
            continue
        entries.append(
            (_rank_key(plan, outcome, visited_ball_positions, limits), plan, outcome)
        )
    return _select(entries, checker, DEAD_END_CATEGORY), tried


_Ranked = tuple[_RankKey, FlickPlan, FlickOutcome]


def plan_last_resort_flick(
    world: PhysicsWorld,
    team: str,
    touch_counts: dict[str, int],
    obstacles: list[Obstacle] | None = None,
    *,
    kick_off_piece_id: str | None = None,
    max_candidates: int = MAX_LAST_RESORT_CANDIDATES,
) -> VerifiedFlick | None:
    """Choose a flick that touches the ball legally when none keeps it (Q65).

    Used when ``plan_verified_team_flick`` finds nothing: every flick would
    lose the ball. The rules call an attacker stuck only when no flick can
    legally touch the ball, so the attacker plays on and gives the ball away
    in the most useful way instead of making its stuck move. That also
    breaks a deadlock in which the ball rests boxed in by pieces of both
    teams and every flick drives it into an opponent.

    Candidates are the planner's shots, planned **without** the opposing
    goalkeeper as an obstacle (a shot the keeper may save is still a shot,
    Q64 B), then exploratory flicks around the ball at the usual and at the
    long strengths, sampled without the opposing pieces and goalkeeper as
    obstacles (a ball pinned against them would otherwise have no contact
    point at all) and with the wider ``LAST_RESORT_CONTACT_OFFSETS_MM``
    (a ball wedged behind the goalkeeper can only be reached with a
    near-grazing contact), at most ``max_candidates`` in all. A candidate is used
    only if simulation shows it touches the ball with no foul and no own
    goal (``FlickOutcome.is_legal_touch``). Ranking: a goal, then a planned
    shot, then a flick that happens to keep the ball (it was only rejected
    because no teammate could reach the ball next), then the flick that
    leaves the ball nearest the opponent's goal line, then the lower
    strength.

    Args:
        world: The current world; it is not modified.
        team: The attacking team.
        touch_counts: Consecutive touches already used by each piece.
        obstacles: Areas the planner should avoid.
        kick_off_piece_id: For a kick-off, the only piece that may flick.
        max_candidates: Most flicks to simulate.

    Returns:
        VerifiedFlick | None: The chosen flick (source ``"last_resort"``),
            or ``None`` if no flick can touch the ball legally.
    """
    attackers = [
        piece
        for piece in world.pieces
        if piece.team == team
        and piece.movable
        and piece.kind == "piece"
        and touch_counts.get(piece.body_id, 0) < MAX_CONSECUTIVE_TOUCHES
        and (kick_off_piece_id is None or piece.body_id == kick_off_piece_id)
    ]
    if not attackers:
        return None
    circles = opposing_piece_circles(world.pieces, team)
    shots = [
        plan
        for plan in plan_team_flick_candidates(
            [
                (
                    piece.body_id,
                    piece.position,
                    touch_counts.get(piece.body_id, 0),
                )
                for piece in attackers
            ],
            world.ball.position,
            [*(obstacles or []), *circles],
            attack_direction=attack_direction(team),
        )
        if plan.action == "shot"
    ]
    # Exploratory flicks ignore the opposing pieces and goalkeeper as
    # obstacles: in a jam the ball sits right against them, and the
    # planner's clearance would rule out every contact point. Simulation
    # rejects any flick that touches an opponent before the ball.
    explored: list[FlickPlan] = []
    for piece in attackers:
        sampled = sample_flick_candidates(
            piece.body_id,
            piece.position,
            world.ball.position,
            obstacles,
            offsets_mm=LAST_RESORT_CONTACT_OFFSETS_MM,
        )
        explored.extend(sampled)
        if sampled:
            weakest = sampled[0].strength
            explored.extend(
                replace(plan, strength=strength)
                for strength in (
                    same_travel_strength(value, piece.position, world.ball.position)
                    for value in LONG_SAMPLE_STRENGTHS
                )
                if strength > weakest
                for plan in sampled
                if plan.strength == weakest
            )
    explored.sort(key=lambda plan: plan.strength)
    candidates = [*shots, *explored][:max_candidates]

    direction = attack_direction(team)
    best: tuple[tuple[int, int, int, float, float], FlickPlan, FlickOutcome] | None = None
    for plan in candidates:
        outcome = simulate_plan(world, plan, touch_counts)
        if not outcome.is_legal_touch:
            continue
        key = (
            0 if outcome.goal else 1,
            0 if plan.action == "shot" else 1,
            0 if outcome.keeps_possession else 1,
            -direction * outcome.ball_position.x,
            plan.strength,
        )
        if best is None or key < best[0]:
            best = (key, plan, outcome)
        if outcome.goal:
            break
    if best is None:
        return None
    return VerifiedFlick(best[1], best[2], len(candidates), source="last_resort")


class _ShotChecker:
    """Look one flick ahead to see whether a lone piece's final touch scores.

    A flick that leaves the flicking piece alone on its final touch inside
    the shooting area (``FlickOutcome.needs_shot_check``) keeps the attack
    going only if that final touch can score. The checker simulates the flick,
    then plans the next one on the settled result and reports whether it is a
    goal. Each check is a full planning run, so a decision has a small budget
    of checks; once it is spent, unchecked flicks are treated as dead ends.

    The same checker also looks ahead at the defender (Q44): a flick that
    uses up its piece's touches (``FlickOutcome.final_touch``) is played out,
    the defender's real block-flick is played on the result, and the flick is
    "cut off" if no teammate can then reach the ball. That check has its own
    budget, ``MAX_DEFENDER_CHECKS``; once it is spent, flicks are used
    unchecked. A flick that leaves only one attacking piece a route to the
    ball (``FlickOutcome.single_route``, Q69) gets the same check, from the
    same budget.

    With the one-two lookahead on (Q94 C, Q98), ``good_follow_up`` plays a
    flick and the defender's reply, then looks for a good next flick by a
    different piece; ``_select`` uses it among equally safe flicks.

    Attributes:
        simulated: Flicks simulated by all checks so far, for statistics.
        one_two: Whether the one-two lookahead is on for this decision.
    """

    def __init__(
        self,
        world: PhysicsWorld,
        team: str,
        touch_counts: dict[str, int],
        obstacles: list[Obstacle] | None,
        budget: int = MAX_SHOT_CHECKS,
        *,
        anticipate_defender: bool = ANTICIPATE_DEFENDER_ON_FINAL_TOUCH,
        anticipate_single_route: bool = ANTICIPATE_DEFENDER_ON_SINGLE_ROUTE,
        defender_budget: int = MAX_DEFENDER_CHECKS,
        one_two: bool = False,
    ) -> None:
        """Create a checker for one decision.

        Args:
            world: The current world; it is not modified.
            team: The attacking team.
            touch_counts: Consecutive touches already used by each piece.
            obstacles: Areas the planner should avoid.
            budget: Most shot lookahead checks allowed.
            anticipate_defender: Whether final touches are checked against
                the defender's reply (Q44).
            anticipate_single_route: Whether flicks that leave a single
                route to the ball are checked the same way (Q69).
            defender_budget: Most defender checks allowed.
            one_two: Whether the one-two lookahead is on (Q94 C, Q98).
        """
        self._world = world
        self.one_two = one_two
        self._team = team
        self._touch_counts = touch_counts
        self._obstacles = obstacles
        self._budget = budget
        self._anticipate_defender = anticipate_defender
        self._anticipate_single_route = anticipate_single_route
        self._defender_budget = defender_budget
        self.simulated = 0
        self._trials: dict[int, tuple[FlickPlan, PhysicsWorld]] = {}

    def remember(self, plan: FlickPlan, trial: PhysicsWorld) -> None:
        """Keep the board a candidate flick's simulation ended on.

        Args:
            plan: The simulated candidate, on this checker's world and
                touch counts.
            trial: The settled board ``_run_flick`` returned for it.
        """
        self._trials[id(plan)] = (plan, trial)

    def _settled(self, plan: FlickPlan, *, keep: bool) -> PhysicsWorld:
        """Return the board after a flick, reusing its candidate simulation.

        Simulation is deterministic, so a remembered board is exactly what
        simulating the flick again would give. Boards are remembered for the
        plan object itself (the candidate lists keep every plan alive for
        the decision). A check that changes the board takes it
        (``keep=False``), and a later one simulates again.

        Args:
            plan: A flick with ``flicking_piece_id`` set.
            keep: ``True`` if the caller only reads the board, so it stays
                remembered.

        Returns:
            PhysicsWorld: The settled board after the flick.
        """
        entry = (
            self._trials.get(id(plan))
            if keep
            else self._trials.pop(id(plan), None)
        )
        if entry is not None and entry[0] is plan:
            return entry[1]
        _, trial = _run_flick(
            self._world,
            plan.flicking_piece_id or "",
            plan.piece_target,
            plan.strength,
            self._touch_counts,
            is_shot=plan.action == "shot",
        )
        return trial

    def defender_check_due(self, outcome: FlickOutcome) -> bool:
        """Return whether a flick's outcome calls for the defender check.

        Args:
            outcome: The flick's simulated outcome.

        Returns:
            bool: ``True`` for a final touch (Q44) or a flick that leaves a
                single route to the ball (Q69), when that check is on.
        """
        return (outcome.final_touch and self._anticipate_defender) or (
            outcome.single_route and self._anticipate_single_route
        )

    def cut_off(self, plan: FlickPlan) -> bool:
        """Return whether the defender's reply leaves no teammate a route.

        Args:
            plan: A flick whose outcome is a final touch, or leaves a single
                route to the ball.

        Returns:
            bool: ``True`` if, after the flick and the defender's legal
                block-flick (or closing move) and its goalkeeper's slide, no
                attacking piece with touches left has a clear, in-range path
                to the ball.
                ``False`` when the check is off, its budget is spent, the
                defence has no field pieces or no legal move, or its move
                would be illegal (and so undone).
        """
        if (
            not (self._anticipate_defender or self._anticipate_single_route)
            or self._defender_budget <= 0
            or plan.flicking_piece_id is None
        ):
            return False
        defending_team = opposing_team(self._team)
        if not any(
            body.team == defending_team and body.movable and body.kind == "piece"
            for body in self._world.pieces
        ):
            return False
        self._defender_budget -= 1
        piece_id = plan.flicking_piece_id
        trial = self._settled(plan, keep=False)
        self.simulated += 1
        block = plan_defender_block(trial, defending_team, self._team, piece_id)
        if block is None:
            return False
        self.simulated += block.simulations
        if not play_block_flick(trial, block, self._team):
            return False
        keeper_move = plan_goalkeeper_move(trial, defending_team)
        if keeper_move is not None:
            apply_goalkeeper_move(trial, keeper_move)
        next_ids = [
            body.body_id
            for body in trial.pieces
            if body.team == self._team
            and body.movable
            and body.kind == "piece"
            and self._touch_counts.get(body.body_id, 0)
            + (1 if body.body_id == piece_id else 0)
            < MAX_CONSECUTIVE_TOUCHES
        ]
        return not has_next_contact(trial, next_ids)

    def scores_next(self, plan: FlickPlan) -> bool:
        """Return whether the touch after a planned flick can score.

        Args:
            plan: A flick whose outcome needs a shot check.

        Returns:
            bool: ``True`` if the planner finds a verified goal after the
                flick; ``False`` if it does not, or the budget is spent.
        """
        if self._budget <= 0 or plan.flicking_piece_id is None:
            return False
        self._budget -= 1
        piece_id = plan.flicking_piece_id
        trial = self._settled(plan, keep=True)
        self.simulated += 1
        counts = dict(self._touch_counts)
        counts[piece_id] = counts.get(piece_id, 0) + 1
        result = plan_verified_team_flick(
            trial,
            self._team,
            counts,
            self._obstacles,
            one_two_lookahead=False,
            chance_shots=False,
        )
        if result is None:
            return False
        self.simulated += result.candidates_tried
        return result.outcome.goal

    def good_follow_up(self, plan: FlickPlan) -> bool:
        """Return whether a different piece has a good flick after this one.

        The flick is played on a copy of the board, then the defender's
        real reply (block-flick or closing move; an illegal one is undone,
        as in a match) and its goalkeeper's slide. The planner's flicks for
        the team's other pieces with touches left (the receiver of a pass
        counts as fresh) are then simulated, up to
        ``ONE_TWO_FOLLOWUP_CANDIDATES``, with no exploratory flicks and no
        further lookahead (Q94 C, Q98).

        Args:
            plan: A usable, non-scoring flick.

        Returns:
            bool: ``True`` if a follow-up scores, or keeps the ball, leaves a
                next contact and moves the ball at least
                ``ONE_TWO_MIN_PROGRESS_MM`` forward.
        """
        piece_id = plan.flicking_piece_id
        if piece_id is None:
            return False
        outcome, trial = _run_flick(
            self._world,
            piece_id,
            plan.piece_target,
            plan.strength,
            self._touch_counts,
            is_shot=plan.action == "shot",
        )
        self.simulated += 1
        defending_team = opposing_team(self._team)
        if any(
            body.team == defending_team and body.movable and body.kind == "piece"
            for body in trial.pieces
        ):
            block = plan_defender_block(trial, defending_team, self._team, piece_id)
            if block is not None:
                self.simulated += block.simulations
                before = trial.snapshot()
                if play_block_flick(trial, block, self._team):
                    trial.restore(before, include_bodies=False)
                else:
                    trial.restore(before)
            keeper_move = plan_goalkeeper_move(trial, defending_team)
            if keeper_move is not None:
                apply_goalkeeper_move(trial, keeper_move)
        counts = dict(self._touch_counts)
        counts[piece_id] = counts.get(piece_id, 0) + 1
        if outcome.receiver_id is not None:
            counts[outcome.receiver_id] = 0
        followers = [
            (body.body_id, body.position, counts.get(body.body_id, 0))
            for body in trial.pieces
            if body.team == self._team
            and body.movable
            and body.kind == "piece"
            and body.body_id != piece_id
            and counts.get(body.body_id, 0) < MAX_CONSECUTIVE_TOUCHES
        ]
        if not followers:
            return False
        obstacles = [
            *(self._obstacles or []),
            *opposing_piece_circles(trial.pieces, self._team),
            *opposing_goalkeeper_obstacles(trial.pieces, self._team),
        ]
        follow_ups = plan_team_flick_candidates(
            followers,
            trial.ball.position,
            obstacles,
            attack_direction=attack_direction(self._team),
        )[:ONE_TWO_FOLLOWUP_CANDIDATES]
        for follow_up in follow_ups:
            result = simulate_plan(trial, follow_up, counts)
            self.simulated += 1
            if result.goal:
                return True
            if (
                result.keeps_possession
                and result.next_contact_available
                and result.ball_progress_mm >= ONE_TWO_MIN_PROGRESS_MM
            ):
                return True
        return False


def _select(
    entries: list[_Ranked],
    checker: _ShotChecker,
    dead_end_head: int,
) -> _Ranked | None:
    """Return the best ranked flick, after the shot and defender lookaheads.

    Entries are taken in rank order. One that needs a shot check is used only
    if the checker confirms the next touch scores, and a final touch is used
    only if the defender's reply does not cut every teammate off from the
    ball (Q44), and so is a flick that leaves a single route to the ball
    (Q69); otherwise it is kept aside as a dead end.

    With the one-two lookahead on (``checker.one_two``, Q94 C, Q98), the
    best usable flick does not win at once unless it scores: up to
    ``MAX_ONE_TWO_CHECKS`` usable flicks with the same rank up to and
    including the safety keys are collected in rank order, and the first
    whose ``good_follow_up`` holds is used; if none has one, the best is.
    So a good follow-up ranks after the safety keys and before progress.

    Args:
        entries: Verified flicks with their rank keys.
        checker: The decision's shot checker.
        dead_end_head: First key element that marks a dead end for this kind
            of rank key.

    Returns:
        _Ranked | None: The best usable entry; failing that, the best entry
            that failed its shot check, re-keyed as a dead end; or ``None`` if
            there are no entries.
    """
    failed: list[_Ranked] = []
    usable: list[_Ranked] = []
    for entry in sorted(entries, key=lambda item: item[0]):
        if usable and (
            len(usable) >= MAX_ONE_TWO_CHECKS
            or entry[0][:_SAFETY_KEY_LENGTH] != usable[0][0][:_SAFETY_KEY_LENGTH]
        ):
            break
        if entry[2].needs_shot_check and not checker.scores_next(entry[1]):
            failed.append(entry)
            continue
        if checker.defender_check_due(entry[2]) and checker.cut_off(entry[1]):
            failed.append(entry)
            continue
        if not checker.one_two or entry[2].goal:
            return entry
        usable.append(entry)
    if usable:
        for entry in usable:
            if checker.good_follow_up(entry[1]):
                return entry
        return usable[0]
    if not failed:
        return None
    key, plan, outcome = failed[0]
    return (dead_end_head, *key[1:]), plan, outcome


def _sampled_rank_key(
    plan: FlickPlan,
    outcome: FlickOutcome,
    visited_ball_positions: Sequence[Vector2] = (),
    limits: FlickLimits = BALANCED_LIMITS,
) -> _RankKey | None:
    """Rank an exploratory flick, or return ``None`` if it is not worthwhile.

    Forward progress is preferred. A flick that does not advance the ball is
    only worthwhile if it leaves the ball in reach of a teammate or inside the
    shooting area, which covers a deliberate step back or sideways. Among
    flicks on the same tier, one that leaves a teammate behind the ball is
    preferred, so a step back sets up a forward move; then the same
    possession-first order as ``_rank_key`` (near a teammate, not exposed,
    supported, controlled, more open goal inside the shooting area (Q109 B,
    when on), more progress toward the goal mouth up to
    ``limits.advance_mm``, lower strength). A flick that returns the
    ball to a position where it has already stopped ranks next to last, and a
    dead end (see ``FlickOutcome.dead_end``) ranks last.
    """
    near_teammate = (
        outcome.teammate_gap_mm is not None
        and outcome.teammate_gap_mm <= limits.safe_reach_mm
    )
    if outcome.goal:
        tier = 0
    elif outcome.dead_end:
        tier = 4
    elif _is_repeat(outcome, visited_ball_positions):
        tier = 3
    elif outcome.ball_progress_mm >= MIN_SAMPLED_PROGRESS_MM:
        tier = 1
    elif near_teammate or outcome.ball_in_shooting_area:
        tier = 2
    else:
        return None
    return (
        tier,
        0 if outcome.forward_contact_available else 1,
        0 if near_teammate else 1,
        1 if outcome.exposed else 0,
        _support_rank(outcome),
        _control_rank(plan, outcome, limits),
        _angle_rank(outcome),
        -progress_steps(outcome.ball_progress_mm, limits.advance_mm),
        plan.strength,
        outcome.ball_travel_mm,
    )


def _sampled_level(
    key: _RankKey,
    outcome: FlickOutcome,
) -> int:
    """Map an exploratory flick's rank to the shared quality level.

    Args:
        key: The flick's ``_sampled_rank_key`` result.
        outcome: The flick's simulated outcome.

    Returns:
        int: One of the ``LEVEL_*`` constants.
    """
    if key[0] == 0:
        return LEVEL_GOAL
    if key[0] == 4:
        return LEVEL_DEAD_END
    if key[0] == 3:
        return LEVEL_REPEAT
    if outcome.ball_progress_mm < -STEP_BACK_MM:
        return LEVEL_STEP_BACK
    return LEVEL_ADVANCE


def _best_sampled_flick(
    world: PhysicsWorld,
    attackers: list[Body],
    touch_counts: dict[str, int],
    obstacles: list[Obstacle] | None,
    max_candidates: int,
    visited_ball_positions: Sequence[Vector2] = (),
    checker: _ShotChecker | None = None,
    *,
    strengths: Sequence[float] | None = None,
    accept: Callable[[FlickOutcome], bool] | None = None,
    limits: FlickLimits = BALANCED_LIMITS,
) -> tuple[FlickPlan, FlickOutcome, int, int] | None:
    """Simulate exploratory flicks and return the best.

    Args:
        world: The current world; it is not modified.
        attackers: The attacking team's player pieces.
        touch_counts: Consecutive touches already used by each piece.
        obstacles: Areas a piece's path to the ball must avoid.
        max_candidates: Most exploratory flicks to simulate.
        visited_ball_positions: Earlier ball stop positions in this attack.
        checker: The decision's shot checker; a new one is made if omitted.
        strengths: When given, the sampled contact points are flicked at
            these strengths instead of the usual ones, adjusted for the
            ball's friction (``same_travel_strength``). Used for the long
            reach pass that runs only when nothing better than a dead end
            exists.
        accept: Decides whether a simulated flick may be used. By default
            it must keep possession and leave a next contact; the kick-off
            adds its own condition.
        limits: How far the team likes to play the ball.

    Returns:
        tuple | None: The plan, its outcome, the number of flicks simulated
            and the plan's shared quality level, or ``None`` if no exploratory
            flick is worthwhile.
    """
    if checker is None:
        team = attackers[0].team if attackers else None
        checker = _ShotChecker(world, team or "", touch_counts, obstacles)
    candidates: list[FlickPlan] = []
    for piece in attackers:
        if touch_counts.get(piece.body_id, 0) >= MAX_CONSECUTIVE_TOUCHES:
            continue
        sampled = sample_flick_candidates(
            piece.body_id,
            piece.position,
            world.ball.position,
            obstacles,
        )
        if strengths is None:
            candidates.extend(sampled)
            continue
        if not sampled:
            continue
        weakest = sampled[0].strength
        contacts = [plan for plan in sampled if plan.strength == weakest]
        candidates.extend(
            replace(plan, strength=strength)
            for strength in (
                same_travel_strength(value, piece.position, world.ball.position)
                for value in strengths
            )
            if strength > weakest
            for plan in contacts
        )
    candidates.sort(key=lambda plan: plan.strength)
    candidates = candidates[:max_candidates]

    entries: list[_Ranked] = []
    tried = 0
    for plan in candidates:
        outcome = _simulate_candidate(world, plan, touch_counts, checker)
        tried += 1
        usable = (
            accept(outcome)
            if accept is not None
            else outcome.keeps_possession and outcome.next_contact_available
        )
        if not usable:
            continue
        key = _sampled_rank_key(plan, outcome, visited_ball_positions, limits)
        if key is None:
            continue
        entries.append((key, plan, outcome))
        if outcome.goal:
            break
    best = _select(entries, checker, 4)
    if best is None:
        return None
    return best[1], best[2], tried, _sampled_level(best[0], best[2])
