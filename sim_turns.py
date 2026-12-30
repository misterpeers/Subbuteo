"""Headless turn controller for AI-played attacking sequences.

The controller owns everything about a sequence of flicks that is not drawing:
touch counts, the active piece, contact tracking, pass reception, fouls,
possession changes, goals, the defender's block-flick response and the pause
between flicks. A demo or match view only steps it, renders the world, and
reacts to the events it returns.

Turn cycle (rules, "Engine state cycle"): the attacker flicks and play
settles; fouls and possession are ruled; if the attack goes on and the
defending team has field pieces, the defender gets its response window and
makes one block-flick, which is resolved to rest and checked; then the next
attacking flick follows. When no flick keeps the ball but the defence is
active, the attacker plays a last-resort flick that still touches the ball
legally (Q65, ``plan_last_resort_flick``), and loses the ball in the normal
way. Only a stuck attacker (no flick can touch the ball legally) makes a
block-flick style move instead and loses possession.

Goalkeeper (step 5.5): after the defender's response settles (a
block-flick, an undone one, or no move), the defending goalkeeper slides
along its rod (``plan_goalkeeper_move``) at ``GOALKEEPER_SPEED_MM_S``; the
next attacking flick waits for it. A ball touching the opposing goalkeeper
is a save: possession is lost with reason ``save``. When the ball changes
hands, the goalkeeper of the team that lost it slides into place the same way
before the new attacker's first flick (``GOALKEEPER_RESETS_ON_TURNOVER``).

Goalkeeper play-out (Q73, Q75): when the attacker has no flick that can
touch the ball legally and the ball is at rest in its own goal area, its
goalkeeper plays the ball out instead of the stuck move
(``plan_goalkeeper_play_out``): a sideways knock along its rod, or a flick
by the dummy goalkeeper from the net. The dummy slides in from beside the
goal for ``DUMMY_SLIDE_SECONDS`` (on the clock) before its flick, and is
taken off once play stops. The move counts as a goalkeeper touch and the
team keeps the ball, subject to the usual rulings once it settles.

Background planning (step 5.4): with ``background_planning`` set, each
decision (the attacking flick, with the stuck attacker's move if needed, and
the defender's block-flick) is planned on a copy of the settled board in a
worker thread, so a view keeps drawing while the AI thinks. The board does
not move meanwhile, and the planners are deterministic, so the plan is the
one the controller would have made in step; only the time it takes differs.
``reset`` drops a plan that is still being made. Headless runs keep the
default, planning in step, so seeded results stay exact.

Flick variation (step 5.6, Q52, Q61 to Q63): with ``flick_variation`` set,
every real flick the controller applies (attacking flicks including the
kick-off, block-flicks, closing moves and the stuck attacker's move) gets a
small random error drawn from ``flick_rng`` (``sim_variation``); a
block-flick's varied strength stays within its cap. Plans and their
simulated checks stay exact. The error is drawn on the controller's own
thread when the flick is applied, so background planning does not change
the sequence of draws. The default is no variation.
"""

from concurrent.futures import Executor, Future, ThreadPoolExecutor
from dataclasses import dataclass, field, replace
from random import Random
from time import perf_counter
from collections.abc import Mapping
from typing import Callable, Literal

from sim_ai_brain import (
    FlickPlan,
    Obstacle,
    block_flick_cap,
    plan_team_flick,
)
from sim_ai_defence import (
    BlockPlan,
    GoalkeeperMove,
    apply_block_flick,
    plan_defender_block,
    plan_goalkeeper_move,
    plan_stuck_attacker_move,
)
from sim_ai_flick import distance_between_mm, flick_toward_target
from sim_ai_chances import firmest_goal, plan_chance_flick, plan_daring_shot
from sim_ai_danger import plan_danger_block
from sim_ai_odds import plan_odds_flick, plan_rushed_flick
from sim_ai_play_out import (
    PlayOutPlan,
    plan_dummy_play_out,
    plan_goalkeeper_play_out,
)
from sim_ai_recovery import plan_approach_move, plan_get_back, plan_make_way
from sim_ai_verify import (
    ANTICIPATE_DEFENDER_ON_FINAL_TOUCH,
    ANTICIPATE_DEFENDER_ON_SINGLE_ROUTE,
    CONTACT_TOLERANCE_MM,
    ball_wholly_in_opponent_half,
    pass_was_received,
    plan_last_resort_flick,
    plan_verified_team_flick,
)
from sim_fouls import FoulTracker
from sim_physics import (
    AWAY,
    GOALKEEPER_SPEED_MM_S,
    DUMMY_GOALKEEPER_KIND,
    HOME,
    Body,
    PhysicsWorld,
    Vector2,
    WorldSnapshot,
    attack_direction,
    opposing_team,
)
from sim_traits import AVERAGE_TEAM, TeamRatings
from sim_variation import (
    NO_ERROR,
    FlickError,
    FlickVariation,
    apply_flick_error,
    close_range_aim_factor,
    draw_flick_error,
)

DEFAULT_FLICK_DELAY_SECONDS = 1.0
DUMMY_SLIDE_SECONDS = 0.5
RESPONSE_WINDOW_SECONDS = 0.10
MAX_CONSECUTIVE_TOUCHES = 3
# Q126: when the ball changes hands, the goalkeeper of the team that lost it slides
# into place before the new attacker's first flick. Otherwise it stands where it last
# stopped, because it moves only after an opposing flick. Off: as in the original.
# How well it recovers could later follow the goalkeeping trait (T11).
GOALKEEPER_RESETS_ON_TURNOVER = True

TurnEventKind = Literal[
    "flick",
    "pass_received",
    "goal",
    "possession_lost",
    "no_plan",
    "flick_failed",
    "block_flick",
    "block_illegal",
    "block_none",
    "stuck_move",
    "goalkeeper_move",
    "goalkeeper_knock",
    "dummy_flick",
]
PossessionLossReason = Literal[
    "missed_flick",
    "opponent_contact",
    "possession_transfer",
    "illegal_contact",
    "teammate_contact",
    "smashing",
    "stuck",
    "kick_off",
    "save",
]
MISSED_BLOCK = "missed"


@dataclass(frozen=True)
class TurnEvent:
    """Describe something that happened during one controller update.

    Attributes:
        kind: The type of event. ``block_flick`` (a defending piece was
            block-flicked), ``block_illegal`` (it touched the ball or an
            attacking piece and was undone), ``block_none`` (no legal block
            existed, or the defender missed its chance, so it did not move)
            and ``stuck_move`` (a
            stuck attacker's block-flick style move) concern the response
            window and the stuck attacker.
        team: The team the event concerns. For ``possession_lost`` this is the
            team that lost the ball; for ``goal`` it is the scoring team; for
            block events it is the defending team; for ``stuck_move`` the
            stuck attacking team.
        piece_id: The player piece involved, if any.
        plan: The flick plan that was launched, for ``flick`` events.
        reason: Why possession was lost, for ``possession_lost`` events.
            ``kick_off`` means the kick-off flick did not leave the whole
            ball in the opponent's half (rules, "Kick-off and restarts").
            For ``block_none``, ``missed`` means a weak defence missed its
            chance to block (Q138), rather than having no legal block.
        block: The block-flick, for ``block_flick`` and ``stuck_move``
            events.
        goalkeeper: The goalkeeper's slide, for ``goalkeeper_move`` events
            (team: the defending team).
        play_out: The goalkeeper's play-out, for ``goalkeeper_knock`` and
            ``dummy_flick`` events (team: the team playing the ball out;
            piece: the keeper or the dummy).
        error: The flick error applied, for ``flick``, ``block_flick`` and
            ``stuck_move`` events when flick variation is on; ``None``
            otherwise.

    ``possession_lost`` with reason ``save`` means the ball touched the
    opposing goalkeeper first among the opponents.
    """

    kind: TurnEventKind
    team: str
    piece_id: str | None = None
    plan: FlickPlan | None = None
    reason: PossessionLossReason | Literal["missed"] | None = None
    block: BlockPlan | None = None
    goalkeeper: GoalkeeperMove | None = None
    error: FlickError | None = None
    play_out: PlayOutPlan | None = None


@dataclass(frozen=True)
class DummySlide:
    """Where a dummy goalkeeper is sliding, for a view to draw (Q75).

    Attributes:
        team: The dummy's team.
        spot: Its spot in the net (sliding in) or where it stopped (sliding
            back out).
        phase: ``"in"`` (from its resting place beside the goal to
            ``spot``) or ``"out"`` (from ``spot`` back to rest).
        fraction: How far through the slide, 0.0 to 1.0.
    """

    team: str
    spot: Vector2
    phase: Literal["in", "out"]
    fraction: float


@dataclass
class _BlockInProgress:
    """A block-flick (or stuck move) that is moving and not yet judged.

    Attributes:
        plan: The block-flick that was applied.
        snapshot: The board before it, for undoing an illegal block.
        protected_ids: The ball and the pieces it must not touch.
        stuck_move: Whether this is a stuck attacker's move rather than a
            defender's block.
        illegal: Whether a protected body has been touched so far.
    """

    plan: BlockPlan
    snapshot: WorldSnapshot
    protected_ids: set[str]
    stuck_move: bool = False
    illegal: bool = False


@dataclass(frozen=True)
class _AttackDecision:
    """The result of planning an attacking flick.

    Attributes:
        plan: The flick to play, or ``None`` if no usable flick exists.
        source: ``"planned"``, ``"sampled"``, ``"last_resort"`` or
            ``"none"``, for the stats.
        stuck_move: When no flick exists and the defence is active, the stuck
            attacker's block-flick style move (``None`` if it has none).
        stuck_planned: Whether ``stuck_move`` was planned with the decision
            (background planning); otherwise the controller plans it itself.
        play_out: When no flick exists, the defence is active and the ball
            rests in the team's own goal area, the goalkeeper's play-out
            (Q75); it replaces the stuck move.
    """

    plan: FlickPlan | None
    source: str
    stuck_move: BlockPlan | None = None
    stuck_planned: bool = False
    play_out: PlayOutPlan | None = None


def _decide_attack(
    world: PhysicsWorld,
    team: str,
    touch_counts: dict[str, int],
    obstacles: list[Obstacle],
    ball_stops: list[Vector2],
    kick_off_piece_id: str | None,
    verify_flicks: bool,
    plan_stuck_move: bool,
    last_resort: bool = False,
    ratings: TeamRatings = AVERAGE_TEAM,
) -> _AttackDecision:
    """Plan an attacking flick on a settled board.

    Runs in step or on the background worker; it reads ``world`` and its
    arguments and changes nothing the controller owns. The attack expects an average
    goalkeeper, however quick the real one is: a player finds out by shooting. So a quick
    goalkeeper makes saves, instead of the attack holding back its shots.

    Args:
        world: The settled board (a copy when planning in the background).
        team: The attacking team.
        touch_counts: Touches used by each piece.
        obstacles: Areas the planner should avoid.
        ball_stops: Where the ball stood before each flick of the attack,
            including now (the loop guard).
        kick_off_piece_id: The kick-off taker if this is the kick-off.
        verify_flicks: Whether to simulate candidates first.
        plan_stuck_move: Whether to plan the stuck attacker's move too when
            no flick exists.
        last_resort: Whether, when no verified flick keeps the ball, to look
            for a last-resort flick that still touches it legally (Q65; on
            when the defence is active). With it on, when no flick at all
            exists, the goalkeeper's play-out is looked for too (Q75); and
            with the ball at rest behind the team's own keeper and no
            planned field flick, a dummy goalkeeper flick that keeps the
            ball is played instead of an exploratory or last-resort flick
            (Q99, Q101). With no field flick at all, the play-out keeps its
            own order (the keeper's knock first).
        ratings: The attacking team's ratings, and its Risk style, which sets how
            far it likes to play the ball.

    Returns:
        _AttackDecision: The flick, its source, and the stuck move if planned.
    """
    source = "planned"
    world = world.clone()
    world.goalkeeper_reactions = {}
    if verify_flicks:
        foresees = _foresees_reply(world, team, ratings)
        verified = plan_verified_team_flick(
            world,
            team,
            touch_counts,
            obstacles,
            visited_ball_positions=ball_stops,
            kick_off_piece_id=kick_off_piece_id,
            limits=ratings.flick_limits,
            anticipate_defender=ANTICIPATE_DEFENDER_ON_FINAL_TOUCH and foresees,
            anticipate_single_route=ANTICIPATE_DEFENDER_ON_SINGLE_ROUTE and foresees,
        )
        if verified is not None and kick_off_piece_id is None:
            # Phase 5: near goal, a flick that sets up a better next shot; otherwise
            # one that is more likely to work with real flick error, or, from a player
            # with a weak judgement, now and then any flick that looks playable (Q143).
            # A bold team may shoot first, though the goalkeeper might save it (Q148).
            situation = (world, team, touch_counts, obstacles, ball_stops, verified)
            shot = plan_daring_shot(*situation, ratings)
            setup = plan_chance_flick(*situation, ratings)
            if shot is not None:
                # A bold team shoots now, unless waiting a turn gives a better chance.
                verified = setup if setup and setup.chance > shot.chance else shot
            else:
                verified = (
                    setup
                    or plan_rushed_flick(*situation, ratings)
                    or plan_odds_flick(*situation, ratings)
                    or verified
                )
        if verified is None and last_resort:
            verified = plan_last_resort_flick(
                world,
                team,
                touch_counts,
                obstacles,
                kick_off_piece_id=kick_off_piece_id,
            )
        if verified is not None and kick_off_piece_id is None:
            verified = (
                firmest_goal(world, team, touch_counts, obstacles, verified) or verified
            )
        if (
            last_resort
            and kick_off_piece_id is None
            and verified is not None
            and verified.source != "planned"
        ):
            dummy = plan_dummy_play_out(world, team)
            if dummy is not None:
                return _AttackDecision(None, "goalkeeper", play_out=dummy)
        plan = verified.plan if verified is not None else None
        if verified is not None:
            source = verified.source
    else:
        plan = plan_team_flick(
            [
                (
                    piece.body_id,
                    piece.position,
                    touch_counts.get(piece.body_id, 0),
                )
                for piece in world.pieces
                if piece.team == team
                and piece.movable
                and piece.kind == "piece"
                and (kick_off_piece_id is None or piece.body_id == kick_off_piece_id)
            ],
            world.ball.position,
            obstacles,
            attack_direction=attack_direction(team),
        )
    if plan is not None and plan.flicking_piece_id is not None:
        return _AttackDecision(plan, source)
    if last_resort:
        play_out = plan_goalkeeper_play_out(world, team)
        if play_out is not None:
            return _AttackDecision(plan, "goalkeeper", play_out=play_out)
    if not plan_stuck_move:
        return _AttackDecision(plan, source)
    move = _plan_stuck_move(world, team)
    return _AttackDecision(plan, source, move, stuck_planned=True)


def _foresees_reply(world: PhysicsWorld, team: str, ratings: TeamRatings) -> bool:
    """Return whether a team asks if the defender's reply could cut it off (Q148).

    Every team does, except that a bold one often forgets. Seeded from the board, so
    matches still repeat exactly.

    Args:
        world: The settled board.
        team: The attacking team.
        ratings: Its ratings and style.

    Returns:
        bool: ``True`` unless it forgets this time.
    """
    if ratings.reply_forgetting <= 0.0:
        return True
    ball = world.ball.position
    draw = Random(f"forget-reply:{team}:{ball.x!r}:{ball.y!r}").random()
    return draw >= ratings.reply_forgetting


def _plan_stuck_move(world: PhysicsWorld, team: str) -> BlockPlan | None:
    """Plan a stuck team's move: a block, a piece nearer the ball, or one out of its way.

    Args:
        world: The settled board; it is not modified.
        team: The stuck team.

    Returns:
        BlockPlan | None: The move, or ``None`` if no legal move exists.
    """
    opponent = opposing_team(team)
    return (
        plan_stuck_attacker_move(world, team, opponent)
        or plan_approach_move(world, team, opponent)
        or plan_make_way(world, team, opponent)
    )


def _misses_block(world: PhysicsWorld, team: str, ratings: TeamRatings) -> bool:
    """Return whether a weak defence misses its chance to block this time (Q138).

    The draw is seeded from the board, as in ``sim_ai_danger``, so a match still
    repeats exactly and the flick errors are untouched.

    Args:
        world: The settled board.
        team: The defending team.
        ratings: Its ratings; from average upwards it never misses.

    Returns:
        bool: Whether it makes no block.
    """
    ball = world.ball.position
    draw = Random(f"miss-block:{team}:{ball.x!r}:{ball.y!r}").random()
    return draw < ratings.block_missing


def _goalkeeper_falls_short(
    world: PhysicsWorld, team: str, move: GoalkeeperMove, ratings: TeamRatings
) -> GoalkeeperMove:
    """Return the slide a goalkeeper really makes into place between flicks (T11).

    A weak one stops part-way. How far is drawn from the board, as in ``_misses_block``,
    so a match still repeats exactly.

    Args:
        world: The settled board.
        team: The goalkeeper's team.
        move: The slide that would take it to the right place.
        ratings: Its team's ratings; from average upwards it always gets there.

    Returns:
        GoalkeeperMove: ``move`` itself, or a shorter slide the same way.
    """
    if ratings.goalkeeper_short <= 0.0:
        return move
    ball = world.ball.position
    draw = Random(f"keeper-short:{team}:{ball.x!r}:{ball.y!r}").random()
    distance = move.distance_mm * (1.0 - draw * ratings.goalkeeper_short)
    return replace(move, end=move.position_after(distance), distance_mm=distance)


def _decide_block(
    world: PhysicsWorld,
    defending_team: str,
    attacking_team: str,
    last_touch_id: str | None,
    touch_counts: dict[str, int],
    obstacles: list[Obstacle],
    ratings: TeamRatings = AVERAGE_TEAM,
) -> BlockPlan | None:
    """Plan the defender's block-flick on a settled board.

    Runs in step or on the background worker; it changes none of its arguments.

    Args:
        world: The settled board (a copy when planning in the background).
        defending_team: The team making the block-flick.
        attacking_team: The team in possession.
        last_touch_id: The attacking piece that last touched the ball.
        touch_counts: Touches used by each piece.
        obstacles: Areas the attack's planner avoids.
        ratings: The defending team's ratings.

    Returns:
        BlockPlan | None: The usual block; or near goal one that leaves the attack a
            worse shot (``sim_ai_danger``); or, if switched on, a move back when too
            few pieces are goal-side of the ball (``sim_ai_recovery``). ``None`` if no
            legal move exists.
    """
    usual = plan_defender_block(world, defending_team, attacking_team, last_touch_id)
    safer = plan_danger_block(
        world, defending_team, attacking_team, touch_counts, obstacles, usual, ratings
    )
    return safer or plan_get_back(world, defending_team, attacking_team, usual) or usual


@dataclass
class _PlanningJob:
    """A decision being planned in the background.

    Attributes:
        future: The worker's result.
        started: ``perf_counter`` time when the job was handed over.
        finish: Called with the result and the time taken, on the
            controller's own thread, once the result is ready.
    """

    future: Future
    started: float
    finish: Callable[[object, float, list["TurnEvent"]], None]


@dataclass
class DecisionStats:
    """Record how each flick decision was made and how long it took.

    Attributes:
        durations_seconds: Time taken by each decision, in order.
        planned: Decisions that used a geometric planner candidate.
        sampled: Decisions that fell back to a sampled flick.
        none: Decisions that found no usable flick.
        last_resort: Decisions that played a last-resort flick (Q65): no
            flick kept the ball, so one that touches it legally was used.
        goalkeeper: Decisions in which the goalkeeper played the ball out
            of its own goal area (Q75).
    """

    durations_seconds: list[float] = field(default_factory=list)
    planned: int = 0
    sampled: int = 0
    none: int = 0
    last_resort: int = 0
    goalkeeper: int = 0

    @property
    def decisions(self) -> int:
        """Return the number of decisions recorded."""
        return len(self.durations_seconds)

    def record(self, duration_seconds: float, source: str) -> None:
        """Add one decision.

        Args:
            duration_seconds: How long the decision took.
            source: ``"planned"``, ``"sampled"``, ``"last_resort"``,
                ``"goalkeeper"`` or ``"none"``.

        Raises:
            ValueError: If the source is not recognised.
        """
        if source == "planned":
            self.planned += 1
        elif source == "sampled":
            self.sampled += 1
        elif source == "none":
            self.none += 1
        elif source == "last_resort":
            self.last_resort += 1
        elif source == "goalkeeper":
            self.goalkeeper += 1
        else:
            raise ValueError(f"Unknown decision source: {source}")
        self.durations_seconds.append(duration_seconds)


class TurnController:
    """Drive one team's attack, flick by flick, over a physics world.

    The controller is independent of Pygame and of any scenario editor. It
    plans each flick with the shared AI planner, applies it through the shared
    physics engine, and decides when the attack has ended. It records where
    the ball stood before each flick of the current attack in ``ball_stops``,
    so the planner can avoid returning the ball to the same place in a loop.
    When the defending team has field pieces and ``defender_responds`` is
    set, the defender block-flicks after every attacking flick that keeps
    possession; ``block_stats`` records those decisions.
    """

    def __init__(
        self,
        world: PhysicsWorld,
        attacking_team: str = HOME,
        *,
        flick_delay_seconds: float = DEFAULT_FLICK_DELAY_SECONDS,
        response_window_seconds: float = RESPONSE_WINDOW_SECONDS,
        hand_over_on_loss: bool = False,
        verify_flicks: bool = True,
        defender_responds: bool = True,
        background_planning: bool = False,
        planning_executor: Executor | None = None,
        flick_variation: FlickVariation | None = None,
        flick_rng: Random | None = None,
        ratings: Mapping[str, TeamRatings] | None = None,
    ) -> None:
        """Create a controller and start an attack for the given team.

        Args:
            world: The physics world to play in.
            attacking_team: The team that holds possession initially.
            flick_delay_seconds: Pause between a settled flick and the next.
            response_window_seconds: Pause between a settled attacking flick
                and the defender's block-flick. It is the defender's decision
                time; it is not enforced on the AI's planning time (Q35).
            hand_over_on_loss: When ``True``, a lost possession passes the
                attack to the opposing team and play continues. When
                ``False``, the loss ends the sequence and is recorded in
                ``outcome``.
            verify_flicks: When ``True``, each planned flick is simulated on a
                cloned world first and rejected if it would lose possession.
                When ``False``, the planner's first choice is used unchecked.
            defender_responds: When ``True``, the defending team's field
                pieces block-flick and a stuck attacker makes its move. When
                ``False``, opposing pieces stay where they are (the harness's
                static blockers) and a stuck attack ends with ``no_plan``.
            background_planning: When ``True``, decisions are planned on a
                copy of the board in a worker thread and ``update`` returns
                while they run (step 5.4, for a view). When ``False`` (the
                default, and the harness), they are planned in step.
            planning_executor: The worker to use for background planning.
                ``None`` creates a single-thread pool owned by the
                controller (shut down by ``close``). Tests pass their own.
            flick_variation: An average player's random error on every real
                flick (step 5.6), scaled by each team's accuracy rating;
                ``None`` (the default) plays every flick exactly as planned.
            flick_rng: The seeded generator for the errors; ``None`` with
                variation on uses ``Random(0)``. A match passes its own.
            ratings: Each team's ratings (``sim_traits``); a team left out is
                average. Their goalkeepers' reaction times are set on ``world``.

        Raises:
            ValueError: If a delay is negative or the team is unknown.
        """
        if flick_delay_seconds < 0.0 or response_window_seconds < 0.0:
            raise ValueError("Delays must not be negative.")
        attack_direction(attacking_team)
        self.background_planning = background_planning
        self._owns_executor = background_planning and planning_executor is None
        self._executor: Executor | None = (
            ThreadPoolExecutor(max_workers=1, thread_name_prefix="planner")
            if self._owns_executor
            else planning_executor
        )
        self._planning: _PlanningJob | None = None
        self.world = world
        self.flick_delay_seconds = flick_delay_seconds
        self.response_window_seconds = response_window_seconds
        self.hand_over_on_loss = hand_over_on_loss
        self.verify_flicks = verify_flicks
        self.defender_responds = defender_responds
        self.flick_variation = flick_variation
        self.flick_rng = (
            flick_rng
            if flick_rng is not None or flick_variation is None
            else Random(0)
        )
        self.ratings = {HOME: AVERAGE_TEAM, AWAY: AVERAGE_TEAM, **(ratings or {})}
        if ratings:
            world.goalkeeper_reactions = {
                team: rated.goalkeeper_reaction_s
                for team, rated in self.ratings.items()
            }
        self.decision_stats = DecisionStats()
        self.block_stats = DecisionStats()
        self.saves: dict[str, int] = {}
        self.attacking_team = attacking_team
        self.reset(attacking_team)

    @property
    def delay_remaining(self) -> float:
        """Return the seconds left before the next flick may be planned."""
        return self._delay_remaining

    @property
    def finished(self) -> bool:
        """Return whether the sequence has ended with a recorded outcome."""
        return self.outcome is not None

    @property
    def response_window_open(self) -> bool:
        """Return whether the defender's response window is counting down.

        It opens when an attacking flick settles with possession kept and the
        defence is active, and closes when the defender's block-flick (or its
        ``block_none``) is launched. ``delay_remaining`` gives the time left.

        Returns:
            bool: ``True`` while the window is open.
        """
        return self._block_due

    @property
    def blocking_piece_id(self) -> str | None:
        """Return the piece whose block-flick or stuck move is still moving.

        Returns:
            str | None: The moving piece's id, from the move being applied
            until it settles and is judged; otherwise ``None``.
        """
        return self._block.plan.piece_id if self._block is not None else None

    @property
    def goalkeeper_moving(self) -> bool:
        """Return whether the defending goalkeeper is sliding on its rod."""
        return self._keeper_slide is not None

    @property
    def dummy_slide(self) -> DummySlide | None:
        """Return the dummy goalkeeper's slide in or out, if one is under way.

        Drawing only: while it slides in the dummy is not yet on the board,
        and while it slides out it has been taken off.

        Returns:
            DummySlide | None: The slide, or ``None``.
        """
        slide = self._dummy_slide
        if slide is None:
            return None
        team, spot, phase, remaining = slide
        fraction = 1.0 - remaining / DUMMY_SLIDE_SECONDS
        return DummySlide(team, spot, phase, min(1.0, max(0.0, fraction)))

    @property
    def planning(self) -> bool:
        """Return whether a decision is being planned in the background.

        Returns:
            bool: ``True`` from handing a decision to the worker until its
            result has been used (or dropped by ``reset``).
        """
        return self._planning is not None

    def close(self) -> None:
        """Drop any background plan and shut down a worker this controller owns.

        Safe to call more than once. A plan already running finishes in its
        thread and is ignored.

        Side effects:
            Shuts down the controller's own thread pool without waiting.
        """
        self._drop_planning()
        if self._owns_executor and self._executor is not None:
            self._executor.shutdown(wait=False, cancel_futures=True)
            self._executor = None

    def _drop_planning(self) -> None:
        """Forget a background plan; cancel it if it has not started."""
        if self._planning is not None:
            self._planning.future.cancel()
            self._planning = None

    def attacking_pieces(self) -> list[Body]:
        """Return the flickable field pieces of the attacking team."""
        return [
            piece
            for piece in self.world.pieces
            if piece.team == self.attacking_team
            and piece.movable
            and piece.kind == "piece"
        ]

    def defending_pieces(self) -> list[Body]:
        """Return the flickable field pieces of the defending team."""
        defending_team = opposing_team(self.attacking_team)
        return [
            piece
            for piece in self.world.pieces
            if piece.team == defending_team
            and piece.movable
            and piece.kind == "piece"
        ]

    def _defence_active(self) -> bool:
        """Return whether the defending team responds in this sequence."""
        return self.defender_responds and bool(self.defending_pieces())

    def reset(
        self,
        attacking_team: str | None = None,
        *,
        kick_off_piece_id: str | None = None,
    ) -> None:
        """Clear all sequence state and give possession to a team.

        Piece and ball positions are left as they are. A decision still
        being planned in the background is dropped and never played.

        Args:
            attacking_team: The team to attack; defaults to the current one.
            kick_off_piece_id: For a kick-off (Q55), the designated taker.
                The next flick is then the kick-off: only this piece may take
                it, it must leave the whole ball in the opponent's half, and
                if the real flick does not, possession is lost with reason
                ``kick_off``. ``None`` for ordinary play.

        Raises:
            ValueError: If the team is unknown.
        """
        if attacking_team is not None:
            attack_direction(attacking_team)
            self.attacking_team = attacking_team
        self._drop_planning()
        self.world.remove_dummy_goalkeepers()
        self.outcome: TurnEvent | None = None
        self.flicks_taken = 0
        self.touch_counts: dict[str, int] = {
            piece.body_id: 0 for piece in self.world.pieces
        }
        attackers = self.attacking_pieces()
        self.active_piece_id: str | None = (
            attackers[0].body_id if attackers else None
        )
        self.kick_off_piece_id = kick_off_piece_id
        if kick_off_piece_id is not None:
            self.active_piece_id = kick_off_piece_id
        self._kick_off_in_flight = False
        self.world.possession = self.attacking_team
        self._delay_remaining = 0.0
        self._pending_piece_id: str | None = None
        self._pending_contacted = False
        self._pending_ball_start: Vector2 | None = None
        self._pending_pass_received_by: str | None = None
        self._pending_ball_at_receiver: Vector2 | None = None
        self._pending_touch_reset_piece_id: str | None = None
        self._opponent_contact = False
        self._fouls: FoulTracker | None = None
        self._block: _BlockInProgress | None = None
        self._block_due = False
        self._keeper_due = False
        self._keeper_slide: tuple[GoalkeeperMove, float] | None = None
        self._first_opponent_id: str | None = None
        self.ball_stops: list[Vector2] = []
        self._dummy_due: PlayOutPlan | None = None
        self._dummy_slide: (
            tuple[str, Vector2, Literal["in", "out"], float] | None
        ) = None

    def update(
        self,
        elapsed_seconds: float,
        obstacles: list[Obstacle] | None = None,
    ) -> list[TurnEvent]:
        """Advance the world and, when appropriate, launch the next flick.

        Args:
            elapsed_seconds: Time to simulate.
            obstacles: Areas the AI should avoid when planning the next flick.

        Returns:
            list[TurnEvent]: Events produced by this update, in order.
        """
        events: list[TurnEvent] = []
        if self.finished:
            return events

        self.world.step(elapsed_seconds)
        self._advance_keeper(elapsed_seconds)
        self.advance_dummy_slide(elapsed_seconds)
        if self._fouls is not None:
            self._fouls.observe(self.world)
        block = self._block
        if block is not None and not block.illegal:
            block.illegal = any(
                contact.first_id in block.protected_ids
                or contact.second_id in block.protected_ids
                for contact in self.world.contact_log
            )
        self._track_contacts()

        goal = self.world.last_goal
        if goal is not None and self._block is None:
            event = TurnEvent("goal", goal.scoring_team)
            self.outcome = event
            events.append(event)
            return events

        if not self._world_is_settled():
            return events

        if self._block is not None:
            self._finish_block(events)
            return events

        completed_piece_id = self._pending_piece_id
        if completed_piece_id is not None:
            self._pending_piece_id = None
            self._take_off_dummy(completed_piece_id)
            self._delay_remaining = self.flick_delay_seconds
            foul = (
                self._fouls.ruling(self.world)
                if self._fouls is not None
                else None
            )
            self._fouls = None
            if foul is not None:
                self._lose_possession(foul, events)
            elif not self._pending_contacted:
                self._lose_possession("missed_flick", events)
            elif self._opponent_contact:
                saver = self._first_opponent_id
                if saver is not None and self._body(saver).kind == "goalkeeper":
                    self.saves[saver] = self.saves.get(saver, 0) + 1
                    self._lose_possession("save", events)
                else:
                    self._lose_possession("opponent_contact", events)
            elif self.world.possession != self.attacking_team:
                self._lose_possession("possession_transfer", events)
            elif self._kick_off_in_flight and not ball_wholly_in_opponent_half(
                self.world.ball.position, self.attacking_team
            ):
                self._lose_possession("kick_off", events)
            self._kick_off_in_flight = False
            if self.finished:
                return events
            if events:
                return events

            receiver_id = self._pending_pass_received_by
            if receiver_id is not None and not pass_was_received(
                self._pending_ball_start or self.world.ball.position,
                self._pending_ball_at_receiver or self.world.ball.position,
                self.world.ball.position,
            ):
                receiver_id = None
            if receiver_id is not None:
                self.touch_counts[completed_piece_id] = 0
                self.active_piece_id = receiver_id
                events.append(
                    TurnEvent(
                        "pass_received",
                        self.attacking_team,
                        piece_id=receiver_id,
                    )
                )
            self._pending_ball_start = None
            self._pending_pass_received_by = None
            if self._defence_active():
                self._block_due = True
                self._delay_remaining = self.response_window_seconds
            return events

        if self._keeper_due:
            self._keeper_due = False
            self._start_keeper_move(events)

        job = self._planning
        if job is not None:
            if not job.future.done():
                return events
            self._planning = None
            job.finish(job.future.result(), perf_counter() - job.started, events)
            return events

        if self._dummy_due is not None:
            if self._dummy_slide is not None:
                return events
            plan = self._dummy_due
            self._dummy_due = None
            self._launch_play_out(plan, events)
            return events

        if self._delay_remaining > 0.0:
            self._delay_remaining = max(
                0.0,
                self._delay_remaining - elapsed_seconds,
            )
            if self._delay_remaining > 0.0:
                return events

        if self._keeper_slide is not None:
            return events

        if self._block_due:
            self._block_due = False
            self._launch_block(obstacles or [], events)
            return events

        self._launch_next_flick(obstacles or [], events)
        return events

    def _launch_block(
        self, obstacles: list[Obstacle], events: list[TurnEvent]
    ) -> None:
        """Plan and apply the defender's block-flick for the response window.

        If no legal block exists the defender does not move (Q28) and a
        ``block_none`` event is reported. A weak defence sometimes misses its
        chance to block, reported the same way with the reason ``missed``.

        Args:
            obstacles: Areas the attack's planner avoids.
            events: The update's event list, extended in place.
        """
        defending_team = opposing_team(self.attacking_team)
        ratings = self.ratings[defending_team]
        if _misses_block(self.world, defending_team, ratings):
            self._leave_block_out(0.0, events, MISSED_BLOCK)
            return
        situation = (
            defending_team,
            self.attacking_team,
            self.active_piece_id,
            dict(self.touch_counts),
            list(obstacles),
            ratings,
        )
        if self._start_planning(
            self._finish_block_planning, _decide_block, *situation
        ):
            return
        started = perf_counter()
        plan = _decide_block(self.world, *situation)
        self._finish_block_planning(plan, perf_counter() - started, events)

    def _start_planning(
        self,
        finish: Callable[[object, float, list[TurnEvent]], None],
        planner: Callable[..., object],
        *args: object,
    ) -> bool:
        """Hand a decision to the background worker, if planning there.

        Args:
            finish: Called with the result, the time taken and the update's
                event list once the result is ready.
            planner: The planning function; it gets a copy of the board
                first, then ``args``.
            *args: The planner's other arguments (copied by the caller where
                they could change).

        Returns:
            bool: ``True`` if the job was handed over; ``False`` if the
            caller should plan in step.
        """
        if not self.background_planning or self._executor is None:
            return False
        future = self._executor.submit(planner, self.world.clone(), *args)
        self._planning = _PlanningJob(future, perf_counter(), finish)
        return True

    def _finish_block_planning(
        self,
        result: object,
        duration_seconds: float,
        events: list[TurnEvent],
    ) -> None:
        """Record the defender's decision and apply its block-flick.

        Args:
            result: The ``BlockPlan``, or ``None`` if no legal move exists.
            duration_seconds: How long the decision took.
            events: The update's event list, extended in place.
        """
        if not isinstance(result, BlockPlan):
            self._leave_block_out(duration_seconds, events)
            return
        self.block_stats.record(duration_seconds, "planned")
        self._start_block(
            result, opposing_team(self.attacking_team), self.attacking_team, events
        )

    def _leave_block_out(
        self,
        duration_seconds: float,
        events: list[TurnEvent],
        reason: Literal["missed"] | None = None,
    ) -> None:
        """Let play go on without a block-flick; the goalkeeper still moves.

        Args:
            duration_seconds: How long the decision took.
            events: The update's event list, extended in place.
            reason: ``MISSED_BLOCK`` if the defender missed its chance; ``None`` if
                no legal block exists.
        """
        self.block_stats.record(duration_seconds, "none")
        self._delay_remaining = self.flick_delay_seconds
        self._keeper_due = True
        events.append(
            TurnEvent("block_none", opposing_team(self.attacking_team), reason=reason)
        )

    def _start_block(
        self,
        plan: BlockPlan,
        moving_team: str,
        protected_team: str,
        events: list[TurnEvent],
        *,
        stuck_move: bool = False,
    ) -> None:
        """Apply a block-flick and track it until it settles.

        Args:
            plan: The block-flick.
            moving_team: The team whose piece moves.
            protected_team: The team whose pieces, with the ball, must not be
                touched.
            events: The update's event list, extended in place.
            stuck_move: Whether this is a stuck attacker's move.
        """
        snapshot = self.world.snapshot()
        protected_ids = {self.world.ball.body_id} | {
            body.body_id
            for body in self.world.pieces
            if body.team == protected_team
        }
        self._block = _BlockInProgress(
            plan, snapshot, protected_ids, stuck_move=stuck_move
        )
        piece = self._body(plan.piece_id)
        cap = block_flick_cap(
            distance_between_mm(piece.position, self.world.ball.position)
        )
        spot, strength, error = self._vary(
            piece.team,
            piece.position,
            plan.spot,
            plan.strength,
            max(cap, plan.strength),
        )
        apply_block_flick(
            self.world, replace(plan, spot=spot, strength=strength)
        )
        events.append(
            TurnEvent(
                "stuck_move" if stuck_move else "block_flick",
                moving_team,
                piece_id=plan.piece_id,
                block=plan,
                error=error,
            )
        )

    def _finish_block(self, events: list[TurnEvent]) -> None:
        """Judge a settled block-flick or stuck move.

        A legal block-flick leaves its piece where it stopped, and play goes
        back to the attacker with possession unchanged. An illegal one is
        undone: every body and the possession state are put back, every
        attacking field piece's touch count is reset to 0 and play returns
        to the attacker (Q36). A stuck attacker's move always ends in a
        possession change.

        Args:
            events: The update's event list, extended in place.
        """
        block = self._block
        assert block is not None
        self._block = None
        self._delay_remaining = self.flick_delay_seconds
        if block.stuck_move:
            self.world.restore(block.snapshot, include_bodies=False)
            self._lose_possession("stuck", events)
            return
        self._keeper_due = True
        if block.illegal:
            self.world.restore(block.snapshot)
            for piece in self.attacking_pieces():
                self.touch_counts[piece.body_id] = 0
            events.append(
                TurnEvent(
                    "block_illegal",
                    opposing_team(self.attacking_team),
                    piece_id=block.plan.piece_id,
                    block=block.plan,
                )
            )
            return
        self.world.restore(block.snapshot, include_bodies=False)

    def _make_stuck_move(self, events: list[TurnEvent]) -> None:
        """Make a stuck attacker's block-flick style move, then lose the ball.

        No flick can legally touch the ball, so the attacker moves one piece
        across the opponent's nearest route to the ball (rules, "Stuck
        attacker") or, with no block to make, closer to the ball. Having missed
        the ball, it loses possession once the move settles. If no legal move
        exists, possession changes at once.

        Args:
            events: The update's event list, extended in place.
        """
        move = _plan_stuck_move(self.world, self.attacking_team)
        self._apply_stuck_move(move, events)

    def _apply_stuck_move(
        self,
        move: BlockPlan | None,
        events: list[TurnEvent],
    ) -> None:
        """Start a stuck attacker's planned move, or lose the ball at once.

        Args:
            move: The planned move, or ``None`` if no legal move exists.
            events: The update's event list, extended in place.
        """
        opponent = opposing_team(self.attacking_team)
        if move is None:
            self._delay_remaining = self.flick_delay_seconds
            self._lose_possession("stuck", events)
            return
        self._start_block(
            move, self.attacking_team, opponent, events, stuck_move=True
        )

    def _start_keeper_move(self, events: list[TurnEvent]) -> None:
        """Plan the defending goalkeeper's slide and start it (Q57, Q58).

        A weak goalkeeper may stop short of its place (T11).

        Args:
            events: The update's event list, extended in place.
        """
        defending_team = opposing_team(self.attacking_team)
        move = plan_goalkeeper_move(self.world, defending_team)
        if move is None:
            return
        move = _goalkeeper_falls_short(
            self.world, defending_team, move, self.ratings[defending_team]
        )
        self._keeper_slide = (move, 0.0)
        events.append(
            TurnEvent(
                "goalkeeper_move",
                defending_team,
                piece_id=move.piece_id,
                goalkeeper=move,
            )
        )

    def _advance_keeper(self, elapsed_seconds: float) -> None:
        """Slide the goalkeeper along its planned path for one update.

        The path was checked clear when planned and nothing else moves
        meanwhile, so it is placed directly, not stepped by the physics.

        Args:
            elapsed_seconds: Time passed in this update.
        """
        slide = self._keeper_slide
        if slide is None:
            return
        move, travelled = slide
        travelled += GOALKEEPER_SPEED_MM_S * elapsed_seconds
        self._body(move.piece_id).position = move.position_after(travelled)
        self._keeper_slide = (
            None if travelled >= move.distance_mm else (move, travelled)
        )

    def _start_play_out(self, plan: PlayOutPlan, events: list[TurnEvent]) -> None:
        """Start the goalkeeper's play-out (Q75).

        A knock starts at once. The dummy first slides in from its resting
        place beside the goal (``DUMMY_SLIDE_SECONDS``); its flick follows.

        Args:
            plan: The play-out.
            events: The update's event list, extended in place.
        """
        if plan.kind == "dummy":
            self._dummy_due = plan
            self._dummy_slide = (plan.team, plan.start, "in", DUMMY_SLIDE_SECONDS)
            return
        self._launch_play_out(plan, events)

    def _launch_play_out(self, plan: PlayOutPlan, events: list[TurnEvent]) -> None:
        """Apply the knock or the dummy's flick and track it as a flick.

        The move is ruled like an attacking flick once it settles (missed
        ball, fouls, opponent contact, goal-line transfer). It counts as a
        touch by the goalkeeper (Q4), resets the previous piece's count on
        contact, and the keeper becomes the active piece. The dummy flick
        gets the flick error; the knock is exact (it is on a rod).

        Args:
            plan: The play-out.
            events: The update's event list, extended in place.
        """
        error = None
        if plan.kind == "knock":
            self.world.start_goalkeeper_knock(
                plan.keeper_id, plan.speed_mm_s, plan.target.y
            )
            kind: TurnEventKind = "goalkeeper_knock"
        else:
            self.world.add_dummy_goalkeeper(plan.team, plan.start)
            target, strength, error = self._vary(
                plan.team,
                plan.start,
                plan.target,
                plan.strength,
                at_ball=True,
            )
            flick_toward_target(self.world, plan.piece_id, target, strength)
            kind = "dummy_flick"
        previous_piece_id = self.active_piece_id
        self._pending_touch_reset_piece_id = (
            previous_piece_id
            if previous_piece_id is not None
            and previous_piece_id != plan.keeper_id
            else None
        )
        self.active_piece_id = plan.keeper_id
        self.flicks_taken += 1
        self.touch_counts[plan.keeper_id] = (
            self.touch_counts.get(plan.keeper_id, 0) + 1
        )
        self._opponent_contact = False
        self._first_opponent_id = None
        self._pending_piece_id = plan.piece_id
        self._pending_contacted = False
        self._pending_ball_start = self.world.ball.position
        self._pending_pass_received_by = None
        self._fouls = FoulTracker(self.world, plan.piece_id)
        events.append(
            TurnEvent(
                kind,
                self.attacking_team,
                piece_id=plan.piece_id,
                error=error,
                play_out=plan,
            )
        )

    def _take_off_dummy(self, piece_id: str) -> None:
        """Take the dummy goalkeeper off once its flick has settled.

        It slides back to its resting place beside the goal (drawing only).

        Args:
            piece_id: The piece whose move has just settled.
        """
        dummy = next(
            (
                body
                for body in self.world.pieces
                if body.body_id == piece_id and body.kind == DUMMY_GOALKEEPER_KIND
            ),
            None,
        )
        if dummy is None or dummy.team is None:
            return
        self.world.remove_body(piece_id)
        self._dummy_slide = (dummy.team, dummy.position, "out", DUMMY_SLIDE_SECONDS)

    def abandon_play_out(self) -> None:
        """Drop a dummy goalkeeper flick that has not started (time up).

        Called by the match when the clock reaches the end of a half (Q50:
        no new flick starts). A dummy still sliding in to make its flick
        turns round and slides back to its resting place from where it is,
        so the drawing does not jump; a slide out carries on. A dummy
        already on the board is left to the match, which takes it off once
        play has run out.
        """
        self._dummy_due = None
        slide = self._dummy_slide
        if slide is not None and slide[2] == "in":
            team, spot, _, remaining = slide
            self._dummy_slide = (team, spot, "out", DUMMY_SLIDE_SECONDS - remaining)

    def advance_dummy_slide(self, elapsed_seconds: float) -> None:
        """Count down the dummy goalkeeper's slide in or out.

        Called by ``update``, and by the match while play runs out after
        time is up (when ``update`` is no longer called).

        Args:
            elapsed_seconds: Time passed in this update.
        """
        slide = self._dummy_slide
        if slide is None:
            return
        team, spot, phase, remaining = slide
        remaining -= elapsed_seconds
        self._dummy_slide = (
            None if remaining <= 0.0 else (team, spot, phase, remaining)
        )

    def _vary(
        self,
        team: str | None,
        origin: Vector2,
        target: Vector2,
        strength: float,
        max_strength: float = 1.0,
        *,
        at_ball: bool = False,
    ) -> tuple[Vector2, float, FlickError | None]:
        """Apply the flick variation to a real flick, if it is on.

        One error is drawn for every real flick, on this thread, so the
        sequence of draws follows the sequence of flicks. The flicking team's
        accuracy rating sets the size of the error.

        Args:
            team: The flicking team.
            origin: The flicking piece's position.
            target: The planned target.
            strength: The planned strength.
            max_strength: The highest strength allowed (a block-flick's
                cap, Q62).
            at_ball: Whether the flick is meant to strike the ball (an
                attacking flick or the dummy goalkeeper's flick). If so,
                the aim error shrinks when the piece is close to the ball
                (Q88 C, ``close_range_aim_factor``).

        Returns:
            tuple[Vector2, float, FlickError | None]: The target and
            strength to play, and the error drawn (``None`` when variation
            is off).
        """
        if self.flick_variation is None or self.flick_rng is None:
            return target, strength, None
        rated = self.ratings.get(team or "", AVERAGE_TEAM)
        variation = rated.flick_variation(self.flick_variation)
        error = draw_flick_error(variation, self.flick_rng)
        if at_ball:
            factor = close_range_aim_factor(
                variation,
                distance_between_mm(origin, self.world.ball.position),
            )
            if factor < 1.0:
                error = replace(error, aim_deg=error.aim_deg * factor)
        if error == NO_ERROR:
            return target, strength, error
        varied_target, varied_strength = apply_flick_error(
            origin, target, strength, error, max_strength
        )
        return varied_target, varied_strength, error

    def _track_contacts(self) -> None:
        """Record this frame's ball contacts against the pending flick."""
        contacts = self.world.last_ball_contacts
        pending_id = self._pending_piece_id
        if pending_id is None:
            return
        if self._first_opponent_id is None:
            for contact in self.world.contact_log:
                if contact.kind != "ball":
                    continue
                body = self._body(contact.first_id)
                if body.team is not None and body.team != self.attacking_team:
                    self._first_opponent_id = body.body_id
                    break

        if pending_id in contacts:
            self._pending_contacted = True
            reset_id = self._pending_touch_reset_piece_id
            if reset_id is not None:
                self.touch_counts[reset_id] = 0
                self._pending_touch_reset_piece_id = None

        for body_id in contacts:
            body = self._body(body_id)
            if body.team is not None and body.team != self.attacking_team:
                self._opponent_contact = True

        if self._pending_pass_received_by is None:
            teammates = {piece.body_id for piece in self.attacking_pieces()}
            for contact in self.world.contact_log:
                if (
                    contact.kind == "ball"
                    and contact.first_id != pending_id
                    and contact.first_id in teammates
                ):
                    self._pending_pass_received_by = contact.first_id
                    self._pending_ball_at_receiver = contact.ball_position
                    break

    def _world_is_settled(self) -> bool:
        """Return whether the ball and every piece have stopped.

        A goalkeeper making a knock (Q75) moves too; other goalkeepers never
        have a velocity.
        """
        return self.world.ball.velocity.length == 0.0 and all(
            piece.velocity.length == 0.0 for piece in self.world.pieces
        )

    def _body(self, body_id: str) -> Body:
        """Look up a world body by identifier."""
        return next(
            body for body in self.world.pieces if body.body_id == body_id
        )

    def _lose_possession(
        self,
        reason: PossessionLossReason,
        events: list[TurnEvent],
    ) -> None:
        """End the sequence, or hand the attack over, after a lost ball.

        On a hand-over the goalkeeper of the team that lost the ball is due a
        slide into place (Q126), which the new attacker's first flick waits
        for. It runs during the usual pause, so it takes no extra time.

        Args:
            reason: Why the ball was lost.
            events: The update's event list, extended in place.
        """
        event = TurnEvent(
            "possession_lost",
            self.attacking_team,
            reason=reason,
        )
        events.append(event)
        if not self.hand_over_on_loss:
            self.outcome = event
            return
        flicks_taken = self.flicks_taken
        dummy_slide = self._dummy_slide
        self.reset(opposing_team(self.attacking_team))
        self.flicks_taken = flicks_taken
        self._dummy_slide = dummy_slide
        self._delay_remaining = self.flick_delay_seconds
        self._keeper_due = GOALKEEPER_RESETS_ON_TURNOVER

    def _launch_next_flick(
        self,
        obstacles: list[Obstacle],
        events: list[TurnEvent],
    ) -> None:
        """Plan and apply the next flick, or end the sequence if none exists.

        In background planning the decision (with the stuck attacker's move,
        if it needs one) is handed to the worker and applied by
        ``_finish_attack_planning`` once ready.
        """
        kick_off_piece_id = self.kick_off_piece_id
        self.kick_off_piece_id = None
        self.ball_stops.append(self.world.ball.position)
        args = (
            self.attacking_team,
            dict(self.touch_counts),
            list(obstacles),
            list(self.ball_stops),
            kick_off_piece_id,
            self.verify_flicks,
        )

        def finish(
            result: object,
            duration_seconds: float,
            finish_events: list[TurnEvent],
        ) -> None:
            assert isinstance(result, _AttackDecision)
            self._finish_attack_planning(
                result, duration_seconds, kick_off_piece_id, finish_events
            )

        defence_active = self._defence_active()
        ratings = self.ratings[self.attacking_team]
        if self._start_planning(
            finish, _decide_attack, *args, defence_active, defence_active, ratings
        ):
            return
        started = perf_counter()
        decision = _decide_attack(self.world, *args, False, defence_active, ratings)
        self._finish_attack_planning(
            decision, perf_counter() - started, kick_off_piece_id, events
        )

    def _finish_attack_planning(
        self,
        decision: _AttackDecision,
        duration_seconds: float,
        kick_off_piece_id: str | None,
        events: list[TurnEvent],
    ) -> None:
        """Record the attacking decision and launch its flick.

        Args:
            decision: The planned flick, or none (with the stuck move when it
                was planned in the background).
            duration_seconds: How long the decision took.
            kick_off_piece_id: The kick-off taker if this is the kick-off.
            events: The update's event list, extended in place.
        """
        plan = decision.plan
        usable = plan is not None and plan.flicking_piece_id is not None
        play_out = None if usable else decision.play_out
        self.decision_stats.record(
            duration_seconds,
            decision.source if usable or play_out is not None else "none",
        )
        if play_out is not None:
            self._start_play_out(play_out, events)
            return
        if plan is None or plan.flicking_piece_id is None:
            if self._defence_active():
                if decision.stuck_planned:
                    self._apply_stuck_move(decision.stuck_move, events)
                else:
                    self._make_stuck_move(events)
                return
            self.outcome = TurnEvent("no_plan", self.attacking_team)
            events.append(self.outcome)
            return

        piece = self._body(plan.flicking_piece_id)
        previous_piece_id = self.active_piece_id
        self._pending_touch_reset_piece_id = (
            previous_piece_id
            if previous_piece_id is not None
            and previous_piece_id != piece.body_id
            else None
        )
        self.active_piece_id = piece.body_id

        target, strength, error = self._vary(
            piece.team, piece.position, plan.piece_target, plan.strength, at_ball=True
        )
        if not flick_toward_target(
            self.world,
            piece.body_id,
            target,
            strength,
        ):
            self._pending_touch_reset_piece_id = None
            self.outcome = TurnEvent(
                "flick_failed",
                self.attacking_team,
                piece_id=piece.body_id,
                plan=plan,
            )
            events.append(self.outcome)
            return

        self.flicks_taken += 1
        self._kick_off_in_flight = kick_off_piece_id is not None
        self.touch_counts[piece.body_id] = (
            self.touch_counts.get(piece.body_id, 0) + 1
        )
        self._opponent_contact = False
        self._first_opponent_id = None
        self._pending_piece_id = piece.body_id
        self._pending_contacted = (
            distance_between_mm(piece.position, self.world.ball.position)
            <= piece.radius_mm
            + self.world.ball.radius_mm
            + CONTACT_TOLERANCE_MM
        )
        self._pending_ball_start = self.world.ball.position
        self._pending_pass_received_by = None
        self._fouls = FoulTracker(
            self.world,
            piece.body_id,
            is_shot=plan.action == "shot",
            ball_already_touched=self._pending_contacted,
        )
        events.append(
            TurnEvent(
                "flick",
                self.attacking_team,
                piece_id=piece.body_id,
                plan=plan,
                error=error,
            )
        )
