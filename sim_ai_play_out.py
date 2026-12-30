"""Headless planning for a goalkeeper playing the ball out of its own goal area.

Rules, "Goalkeeper" (Q73, Q75): when the team in possession has no flick
that can legally touch the ball (it would otherwise make a stuck move) and
the ball is at rest inside its own goal area, including a ball resting
across the goal line in the goal mouth or inside the net, its goalkeeper
plays the ball out instead:

- **Sideways knock:** the rectangular goalkeeper slides along its rod into
  the side of the ball, at its normal ``KNOCK_SPEEDS_MM_S[0]`` (300 mm/s)
  first and faster only if that cannot play the ball out. It stays on its
  rod and within the posts (``GOALKEEPER_RANGE_MM``).
- **Dummy goalkeeper flick:** when no knock can keep the ball (Q76 A), the
  team's dummy goalkeeper (a circular figure) is placed directly behind the
  ball, behind the goal line (in the net, or since Q99 in the frame beside
  it, within the goal-area width), and flicks it out toward the pitch, at
  up to full strength (the block-flick cap does not apply).

Since Q99 and Q101 the dummy may also play the ball out when the team does
have a flick: with the ball at rest behind the team's own keeper
(``ball_behind_keeper``) and no planned field flick, a dummy flick that
keeps the ball with a clear next contact (``plan_dummy_play_out``) is
played instead of an exploratory or last-resort flick.

Every candidate is simulated on a copy of the world first. It is legal only
if the ball is touched, the moving keeper or dummy touches nothing but the
ball, no foul is ruled and the ball does not go into the team's own goal.
Legal candidates are ranked: the team keeps the ball with a clear next
contact, then the ball ends outside the goal area, then nearer a teammate.
A play-out that keeps the ball without moving it is never chosen: with the ball
pinned between a post and the goalkeeper, the same one would be played for ever.
"""

from dataclasses import dataclass
from math import cos, hypot, radians, sin
from typing import Literal

from sim_ai_brain import same_travel_strength
from sim_ai_defence import GOALKEEPER_RANGE_MM, goalkeeper_of
from sim_ai_flick import distance_between_mm, flick_toward_target
from sim_ai_verify import has_next_contact
from sim_fouls import FoulTracker
from sim_physics import (
    BALL_RADIUS_MM,
    DUMMY_BEHIND_LINE_HALF_WIDTH_MM,
    GOAL_AREA_WIDTH_MM,
    GOAL_DEPTH_MM,
    GOAL_WIDTH_MM,
    GOALKEEPER_DEPTH_MM,
    GOALKEEPER_LINE_OFFSET_MM,
    PIECE_RADIUS_MM,
    PITCH_LENGTH_MM,
    PITCH_WIDTH_MM,
    Body,
    PhysicsWorld,
    Vector2,
    attack_direction,
    bodies_overlap,
    dummy_goalkeeper_id,
)

GOAL_AREA_DEPTH_MM = 60.0
KNOCK_SPEEDS_MM_S = (300.0, 600.0, 900.0)
DUMMY_AIM_ANGLES_DEG = (0.0, -15.0, 15.0, -30.0, 30.0, -45.0, 45.0, -60.0, 60.0)
DUMMY_STRENGTHS = (0.3, 0.5, 0.7, 1.0)
DUMMY_GAP_MM = 2.0
DUMMY_AIM_DISTANCE_MM = 100.0
MAX_PLAY_OUT_SIMULATIONS = 40
# A play-out that moves the ball less than this has not moved it.
PINNED_MM = 1.0
# Q99, Q101: with the ball at rest behind the team's own keeper, the dummy
# may play it out in place of an exploratory or last-resort field flick.
DUMMY_PLAY_OUT_BEHIND_KEEPER = True
# Q99: the dummy may stand in the frame beside the net, behind the goal
# line within the goal-area width, not only inside the net.
DUMMY_FRAME_SPOTS = True
# Q75 A: the rod keeper may knock the ball out by sliding into it. The
# expert's spec (Q104) calls that a foul; switching this off leaves every
# play-out to the dummy goalkeeper.
KEEPER_KNOCK_PLAY_OUT = False
# The keeper's front face: a ball whose centre is nearer the goal line than
# this is "behind the keeper" (Q99).
KEEPER_FRONT_MM = GOALKEEPER_LINE_OFFSET_MM + GOALKEEPER_DEPTH_MM / 2.0

PlayOutKind = Literal["knock", "dummy"]


@dataclass(frozen=True)
class PlayOutPlan:
    """A goalkeeper's play-out of a ball in its own goal area.

    Attributes:
        kind: ``"knock"`` (the keeper slides into the ball) or ``"dummy"``
            (the dummy goalkeeper flicks it).
        team: The team playing the ball out.
        keeper_id: The team's goalkeeper (its touch count goes up).
        piece_id: The moving body: the keeper for a knock, the dummy for a
            dummy flick.
        start: Where the moving body starts (normalized): the keeper's
            position, or the dummy's spot in the net.
        target: For a knock, where the keeper stops; for a dummy flick, the
            point it is flicked toward.
        speed_mm_s: The knock's speed across the pitch (signed).
        strength: The dummy flick's strength, 0.0 to 1.0.
    """

    kind: PlayOutKind
    team: str
    keeper_id: str
    piece_id: str
    start: Vector2
    target: Vector2
    speed_mm_s: float = 0.0
    strength: float = 0.0


@dataclass(frozen=True)
class PlayOutOutcome:
    """What a simulated play-out did.

    Attributes:
        legal: The ball was touched, the mover touched nothing else, no
            foul was ruled, no own goal, and play settled.
        keeps_possession: Legal, no opposing piece touched the ball, and the
            team still has possession.
        next_contact: A field piece of the team has a clear, in-range path
            to the ball afterwards.
        ball_out_of_area: The ball ended outside the team's goal area.
        teammate_gap_mm: Gap from the nearest field piece of the team to the
            ball afterwards (``inf`` if it has none).
        ball_position: Where the ball stopped.
    """

    legal: bool
    keeps_possession: bool
    next_contact: bool
    ball_out_of_area: bool
    teammate_gap_mm: float
    ball_position: Vector2

    @property
    def rank_key(self) -> tuple[bool, bool, float]:
        """Return the sort key: lower is better.

        Returns:
            tuple[bool, bool, float]: Not keeping the ball with a next
            contact, the ball left in the goal area, the teammate gap.
        """
        return (
            not (self.keeps_possession and self.next_contact),
            not self.ball_out_of_area,
            self.teammate_gap_mm,
        )


def _to_mm(position: Vector2) -> tuple[float, float]:
    """Convert a normalized position to millimetres."""
    return position.x * PITCH_LENGTH_MM, position.y * PITCH_WIDTH_MM


def _from_mm(x_mm: float, y_mm: float) -> Vector2:
    """Convert millimetres to a normalized position."""
    return Vector2(x_mm / PITCH_LENGTH_MM, y_mm / PITCH_WIDTH_MM)


def _depth_mm(position: Vector2, team: str) -> float:
    """Return how far a point is in front of a team's own goal line.

    Args:
        position: A normalized position.
        team: The team whose goal line counts.

    Returns:
        float: Millimetres from the goal line toward the pitch; negative
        inside the net.
    """
    x_mm = position.x * PITCH_LENGTH_MM
    return x_mm if attack_direction(team) > 0 else PITCH_LENGTH_MM - x_mm


def ball_in_own_goal_area(world: PhysicsWorld, team: str) -> bool:
    """Return whether the ball's centre is inside a team's own goal area.

    The goal area is 240 x 60 mm in front of the goal line. A ball across
    the goal line in the goal mouth, or inside the net, counts too.

    Args:
        world: The world.
        team: The team whose goal area is tested.

    Returns:
        bool: ``True`` if the ball's centre is in the area.
    """
    depth = _depth_mm(world.ball.position, team)
    offset = abs(world.ball.position.y * PITCH_WIDTH_MM - PITCH_WIDTH_MM / 2.0)
    if depth < 0.0:
        return depth >= -GOAL_DEPTH_MM and offset <= GOAL_WIDTH_MM / 2.0
    return depth <= GOAL_AREA_DEPTH_MM and offset <= GOAL_AREA_WIDTH_MM / 2.0


def play_out_due(world: PhysicsWorld, team: str) -> bool:
    """Return whether a team's goalkeeper may play the ball out now.

    Args:
        world: The settled world.
        team: The team in possession, which has no legal flick.

    Returns:
        bool: ``True`` if the ball is at rest in the team's own goal area
        and the team has a goalkeeper.
    """
    ball = world.ball
    return (
        ball.velocity.x == 0.0
        and ball.velocity.y == 0.0
        and goalkeeper_of(world, team) is not None
        and ball_in_own_goal_area(world, team)
    )


def ball_behind_keeper(world: PhysicsWorld, team: str) -> bool:
    """Return whether the ball rests behind a team's own keeper (Q99).

    The ball is at rest, the team has a goalkeeper, and the ball's centre
    is nearer the team's own goal line than the keeper's front face
    (``KEEPER_FRONT_MM``), within the goal-area width, or across the goal
    line in the goal mouth or the net.

    Args:
        world: The settled world.
        team: The team whose own goal counts.

    Returns:
        bool: ``True`` if the dummy may be considered (Q99, Q101).
    """
    if not play_out_due(world, team):
        return False
    depth = _depth_mm(world.ball.position, team)
    offset = abs(world.ball.position.y * PITCH_WIDTH_MM - PITCH_WIDTH_MM / 2.0)
    if depth < 0.0:
        return True
    return depth < KEEPER_FRONT_MM and offset <= GOAL_AREA_WIDTH_MM / 2.0


def apply_play_out(world: PhysicsWorld, plan: PlayOutPlan) -> None:
    """Start a play-out on a world: the knock, or the dummy and its flick.

    Args:
        world: The world to change.
        plan: The play-out (with any flick error already applied).
    """
    if plan.kind == "knock":
        world.start_goalkeeper_knock(plan.keeper_id, plan.speed_mm_s, plan.target.y)
        return
    world.add_dummy_goalkeeper(plan.team, plan.start)
    flick_toward_target(world, plan.piece_id, plan.target, plan.strength)


def simulate_play_out(world: PhysicsWorld, plan: PlayOutPlan) -> PlayOutOutcome:
    """Simulate a play-out on a copy of the world and report the result.

    The dummy goalkeeper is taken off the copy once play has stopped, as in
    a match, before the next contact is judged.

    Args:
        world: The current world; it is not modified.
        plan: The play-out to try.

    Returns:
        PlayOutOutcome: What it did.
    """
    trial = world.clone()
    team = plan.team
    apply_play_out(trial, plan)
    mover_id = plan.piece_id
    ball_id = trial.ball.body_id
    teams = {body.body_id: body.team for body in trial.pieces}
    fouls = FoulTracker(trial, mover_id, is_shot=False, ball_already_touched=False)
    touched = False
    mover_hit_other = False
    opponent = False
    own_goal = False
    settled = False
    running = True
    while running:
        # One run lasts until everything stops, or a goal.
        settled = trial.run_until_settled()
        running = trial.last_goal is not None
        fouls.observe(trial)
        for contact in trial.contact_log:
            if contact.involves(mover_id):
                if contact.other(mover_id) == ball_id:
                    touched = True
                else:
                    mover_hit_other = True
            elif contact.kind == "ball":
                other_team = teams.get(contact.first_id)
                if other_team is not None and other_team != team:
                    opponent = True
        goal = trial.last_goal
        if goal is not None and goal.scoring_team != team:
            own_goal = True
            break
    foul = fouls.ruling(trial)
    if plan.kind == "dummy":
        trial.remove_body(mover_id)
    legal = touched and not mover_hit_other and foul is None and not own_goal and settled
    field_ids = [
        body.body_id
        for body in trial.pieces
        if body.team == team and body.movable and body.kind == "piece"
    ]
    ball = trial.ball
    gaps = [
        hypot(*(a - b for a, b in zip(_to_mm(body.position), _to_mm(ball.position))))
        - body.radius_mm
        - ball.radius_mm
        for body in trial.pieces
        if body.body_id in field_ids
    ]
    return PlayOutOutcome(
        legal=legal,
        keeps_possession=legal and not opponent and trial.possession == team,
        next_contact=legal and has_next_contact(trial, field_ids),
        ball_out_of_area=not ball_in_own_goal_area(trial, team),
        teammate_gap_mm=max(0.0, min(gaps)) if gaps else float("inf"),
        ball_position=ball.position,
    )


def knock_plans(world: PhysicsWorld, team: str) -> list[PlayOutPlan]:
    """List the keeper's sideways knocks that could reach the ball.

    The keeper slides toward the ball's side, to the post on that side
    (``GOALKEEPER_RANGE_MM`` from the goal centre), at each of
    ``KNOCK_SPEEDS_MM_S``. None are listed if its sweep cannot meet the
    ball: the ball is out of its depth, beyond its reach across, or dead
    level with its centre.

    Args:
        world: The settled world.
        team: The team playing the ball out.

    Returns:
        list[PlayOutPlan]: The knocks, slowest first.
    """
    keeper = goalkeeper_of(world, team)
    if keeper is None or keeper.half_length_mm is None or keeper.half_width_mm is None:
        return []
    keeper_x, keeper_y = _to_mm(keeper.position)
    ball_x, ball_y = _to_mm(world.ball.position)
    radius = world.ball.radius_mm
    if abs(ball_x - keeper_x) >= keeper.half_length_mm + radius:
        return []
    offset = ball_y - keeper_y
    if offset == 0.0:
        return []
    direction = 1.0 if offset > 0.0 else -1.0
    stop_y = PITCH_WIDTH_MM / 2.0 + direction * GOALKEEPER_RANGE_MM
    travel = direction * (stop_y - keeper_y)
    if travel <= 0.0:
        return []
    if abs(offset) - keeper.half_width_mm - radius >= travel:
        return []
    target = _from_mm(keeper_x, stop_y)
    return [
        PlayOutPlan(
            "knock",
            team,
            keeper.body_id,
            keeper.body_id,
            keeper.position,
            target,
            speed_mm_s=direction * speed,
        )
        for speed in KNOCK_SPEEDS_MM_S
    ]


def _dummy_spot_clear(world: PhysicsWorld, spot: Vector2, team: str) -> bool:
    """Return whether the dummy may stand at a spot.

    Args:
        world: The world.
        spot: The dummy's normalized centre.
        team: Its team.

    Returns:
        bool: ``True`` if its centre is beyond its own goal line, its whole
        base is within the net's depth and inside the net (or, with
        ``DUMMY_FRAME_SPOTS``, within the goal-area width, in the frame
        beside the net), and it overlaps nothing.
    """
    depth = _depth_mm(spot, team)
    offset = abs(spot.y * PITCH_WIDTH_MM - PITCH_WIDTH_MM / 2.0)
    if depth > 0.0 or depth < -(GOAL_DEPTH_MM - PIECE_RADIUS_MM):
        return False
    half_width = (
        DUMMY_BEHIND_LINE_HALF_WIDTH_MM if DUMMY_FRAME_SPOTS else GOAL_WIDTH_MM / 2.0
    )
    if offset > half_width - PIECE_RADIUS_MM:
        return False
    probe = Body("probe", spot, PIECE_RADIUS_MM, 1.0)
    return not any(
        bodies_overlap(probe, body) for body in (*world.pieces, world.ball)
    )


def dummy_plans(world: PhysicsWorld, team: str) -> list[PlayOutPlan]:
    """List the dummy goalkeeper's flicks out of the goal.

    For each aim in ``DUMMY_AIM_ANGLES_DEG`` (from straight out of the
    goal), the dummy stands behind its goal line directly behind the ball
    on that line, ``DUMMY_GAP_MM`` from it, and flicks at each of
    ``DUMMY_STRENGTHS``, adjusted for the ball's friction
    (``same_travel_strength``). Aims whose spot is not allowed
    (``_dummy_spot_clear``) are left out.

    Args:
        world: The settled world.
        team: The team playing the ball out.

    Returns:
        list[PlayOutPlan]: The flicks, straightest aim and weakest first.
    """
    keeper = goalkeeper_of(world, team)
    if keeper is None:
        return []
    out = float(attack_direction(team))
    ball_x, ball_y = _to_mm(world.ball.position)
    reach = BALL_RADIUS_MM + PIECE_RADIUS_MM + DUMMY_GAP_MM
    plans: list[PlayOutPlan] = []
    for angle in DUMMY_AIM_ANGLES_DEG:
        aim_x = out * cos(radians(angle))
        aim_y = sin(radians(angle))
        spot = _from_mm(ball_x - aim_x * reach, ball_y - aim_y * reach)
        if not _dummy_spot_clear(world, spot, team):
            continue
        target = _from_mm(
            ball_x + aim_x * DUMMY_AIM_DISTANCE_MM,
            ball_y + aim_y * DUMMY_AIM_DISTANCE_MM,
        )
        plans.extend(
            PlayOutPlan(
                "dummy",
                team,
                keeper.body_id,
                dummy_goalkeeper_id(team),
                spot,
                target,
                strength=same_travel_strength(strength, spot, world.ball.position),
            )
            for strength in DUMMY_STRENGTHS
        )
    return plans


def _goes_nowhere(world: PhysicsWorld, outcome: PlayOutOutcome) -> bool:
    """Return whether a play-out keeps the ball only because it cannot move.

    The same board would then come up again, and the same play-out with it.

    Args:
        world: The board before the play-out.
        outcome: The simulated play-out.

    Returns:
        bool: ``True`` if the team keeps the ball and it moved less than ``PINNED_MM``.
    """
    return (
        outcome.keeps_possession
        and distance_between_mm(outcome.ball_position, world.ball.position) < PINNED_MM
    )


def plan_goalkeeper_play_out(
    world: PhysicsWorld,
    team: str,
    *,
    max_simulations: int = MAX_PLAY_OUT_SIMULATIONS,
) -> PlayOutPlan | None:
    """Choose how a team's goalkeeper plays the ball out, if it can.

    Knocks come first, slowest first: the first legal knock that plays the
    ball out (outside the goal area, the team keeping it) is used, and
    otherwise the best legal knock that keeps the ball. If no knock keeps
    the ball, dummy flicks are tried too (Q76 A) and the best legal one that
    keeps it is used. If nothing keeps the ball, the best legal knock is
    played (the keeper can reach the ball), else the best legal dummy flick.
    The caller has already found that the team has no legal flick. With
    ``KEEPER_KNOCK_PLAY_OUT`` off (Q104), no knock is tried and only dummy
    flicks are considered.

    Args:
        world: The settled world; it is not modified.
        team: The team in possession.
        max_simulations: The most candidates to simulate.

    Returns:
        PlayOutPlan | None: The play-out, or ``None`` if the ball is not at
        rest in the team's goal area or no candidate is legal.
    """
    if not play_out_due(world, team):
        return None
    budget = max_simulations
    knocks: list[tuple[PlayOutOutcome, PlayOutPlan]] = []
    knock_candidates = (
        knock_plans(world, team) if KEEPER_KNOCK_PLAY_OUT else []
    )
    for plan in knock_candidates:
        if budget <= 0:
            break
        budget -= 1
        outcome = simulate_play_out(world, plan)
        if not outcome.legal or _goes_nowhere(world, outcome):
            continue
        if outcome.ball_out_of_area and outcome.keeps_possession:
            return plan
        knocks.append((outcome, plan))
    keeping = [item for item in knocks if item[0].keeps_possession]
    if keeping:
        return _best(keeping)
    dummies: list[tuple[PlayOutOutcome, PlayOutPlan]] = []
    for plan in dummy_plans(world, team):
        if budget <= 0:
            break
        budget -= 1
        outcome = simulate_play_out(world, plan)
        if outcome.legal and not _goes_nowhere(world, outcome):
            dummies.append((outcome, plan))
    keeping = [item for item in dummies if item[0].keeps_possession]
    if keeping:
        return _best(keeping)
    if knocks:
        return _best(knocks)
    return _best(dummies) if dummies else None


def plan_dummy_play_out(
    world: PhysicsWorld,
    team: str,
    *,
    max_simulations: int = MAX_PLAY_OUT_SIMULATIONS,
) -> PlayOutPlan | None:
    """Choose a dummy goalkeeper flick that keeps the ball (Q99, Q101).

    Used when the ball rests behind the team's own keeper and the team has
    no planned field flick: only a dummy flick that keeps the ball and
    leaves a field piece a clear next contact is returned, the best by
    ``PlayOutOutcome.rank_key``. The keeper's knock is not tried here; it
    stays the fallback when the team has no legal flick at all.

    Args:
        world: The settled world; it is not modified.
        team: The team in possession.
        max_simulations: The most dummy flicks to simulate.

    Returns:
        PlayOutPlan | None: The dummy flick, or ``None`` if the setting is
        off, the ball is not behind the keeper, or no flick keeps the ball.
    """
    if not DUMMY_PLAY_OUT_BEHIND_KEEPER or not ball_behind_keeper(world, team):
        return None
    keeping: list[tuple[PlayOutOutcome, PlayOutPlan]] = []
    for plan in dummy_plans(world, team)[:max_simulations]:
        outcome = simulate_play_out(world, plan)
        if (
            outcome.keeps_possession
            and outcome.next_contact
            and not _goes_nowhere(world, outcome)
        ):
            keeping.append((outcome, plan))
    return _best(keeping) if keeping else None


def _best(candidates: list[tuple[PlayOutOutcome, PlayOutPlan]]) -> PlayOutPlan:
    """Return the best-ranked plan, the first listed on a tie.

    Args:
        candidates: Simulated outcomes and their plans, in trial order.

    Returns:
        PlayOutPlan: The plan with the lowest ``rank_key``.
    """
    return min(candidates, key=lambda item: item[0].rank_key)[1]
