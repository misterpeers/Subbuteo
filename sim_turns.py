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
attacking flick follows. A stuck attacker (no flick survives) makes a
block-flick style move instead and loses possession.
"""

from dataclasses import dataclass, field
from time import perf_counter
from typing import Literal

from sim_ai_brain import FlickPlan, Obstacle, plan_team_flick
from sim_ai_defence import (
    BlockPlan,
    apply_block_flick,
    plan_defender_block,
    plan_stuck_attacker_move,
)
from sim_ai_flick import distance_between_mm, flick_toward_target
from sim_ai_verify import (
    CONTACT_TOLERANCE_MM,
    PASS_MOVEMENT_THRESHOLD_MM,
    ball_wholly_in_opponent_half,
    plan_verified_team_flick,
)
from sim_fouls import FoulTracker
from sim_physics import (
    HOME,
    Body,
    PhysicsWorld,
    Vector2,
    WorldSnapshot,
    attack_direction,
    opposing_team,
)

DEFAULT_FLICK_DELAY_SECONDS = 1.0
RESPONSE_WINDOW_SECONDS = 0.10
MAX_CONSECUTIVE_TOUCHES = 3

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
]


@dataclass(frozen=True)
class TurnEvent:
    """Describe something that happened during one controller update.

    Attributes:
        kind: The type of event. ``block_flick`` (a defending piece was
            block-flicked), ``block_illegal`` (it touched the ball or an
            attacking piece and was undone), ``block_none`` (no legal block
            existed, so the defender did not move) and ``stuck_move`` (a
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
        block: The block-flick, for ``block_flick`` and ``stuck_move``
            events.
    """

    kind: TurnEventKind
    team: str
    piece_id: str | None = None
    plan: FlickPlan | None = None
    reason: PossessionLossReason | None = None
    block: BlockPlan | None = None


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


@dataclass
class DecisionStats:
    """Record how each flick decision was made and how long it took.

    Attributes:
        durations_seconds: Time taken by each decision, in order.
        planned: Decisions that used a geometric planner candidate.
        sampled: Decisions that fell back to a sampled flick.
        none: Decisions that found no usable flick.
    """

    durations_seconds: list[float] = field(default_factory=list)
    planned: int = 0
    sampled: int = 0
    none: int = 0

    @property
    def decisions(self) -> int:
        """Return the number of decisions recorded."""
        return len(self.durations_seconds)

    def record(self, duration_seconds: float, source: str) -> None:
        """Add one decision.

        Args:
            duration_seconds: How long the decision took.
            source: ``"planned"``, ``"sampled"`` or ``"none"``.

        Raises:
            ValueError: If the source is not recognised.
        """
        if source == "planned":
            self.planned += 1
        elif source == "sampled":
            self.sampled += 1
        elif source == "none":
            self.none += 1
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

        Raises:
            ValueError: If a delay is negative or the team is unknown.
        """
        if flick_delay_seconds < 0.0 or response_window_seconds < 0.0:
            raise ValueError("Delays must not be negative.")
        attack_direction(attacking_team)
        self.world = world
        self.flick_delay_seconds = flick_delay_seconds
        self.response_window_seconds = response_window_seconds
        self.hand_over_on_loss = hand_over_on_loss
        self.verify_flicks = verify_flicks
        self.defender_responds = defender_responds
        self.decision_stats = DecisionStats()
        self.block_stats = DecisionStats()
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

        Piece and ball positions are left as they are.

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
        self._pending_touch_reset_piece_id: str | None = None
        self._opponent_contact = False
        self._fouls: FoulTracker | None = None
        self._block: _BlockInProgress | None = None
        self._block_due = False
        self.ball_stops: list[Vector2] = []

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

        if self._delay_remaining > 0.0:
            self._delay_remaining = max(
                0.0,
                self._delay_remaining - elapsed_seconds,
            )
            if self._delay_remaining > 0.0:
                return events

        if self._block_due:
            self._block_due = False
            self._launch_block(events)
            return events

        self._launch_next_flick(obstacles or [], events)
        return events

    def _launch_block(self, events: list[TurnEvent]) -> None:
        """Plan and apply the defender's block-flick for the response window.

        If no legal block exists the defender does not move (Q28) and a
        ``block_none`` event is reported.

        Args:
            events: The update's event list, extended in place.
        """
        defending_team = opposing_team(self.attacking_team)
        started = perf_counter()
        plan = plan_defender_block(
            self.world,
            defending_team,
            self.attacking_team,
            self.active_piece_id,
        )
        self.block_stats.record(
            perf_counter() - started,
            "planned" if plan is not None else "none",
        )
        if plan is None:
            self._delay_remaining = self.flick_delay_seconds
            events.append(TurnEvent("block_none", defending_team))
            return
        self._start_block(plan, defending_team, self.attacking_team, events)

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
        apply_block_flick(self.world, plan)
        events.append(
            TurnEvent(
                "stuck_move" if stuck_move else "block_flick",
                moving_team,
                piece_id=plan.piece_id,
                block=plan,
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
        attacker"). Having missed the ball, it loses possession once the move
        settles. If no legal move exists, possession changes at once.

        Args:
            events: The update's event list, extended in place.
        """
        opponent = opposing_team(self.attacking_team)
        move = plan_stuck_attacker_move(
            self.world, self.attacking_team, opponent
        )
        if move is None:
            self._delay_remaining = self.flick_delay_seconds
            self._lose_possession("stuck", events)
            return
        self._start_block(
            move, self.attacking_team, opponent, events, stuck_move=True
        )

    def _track_contacts(self) -> None:
        """Record this frame's ball contacts against the pending flick."""
        contacts = self.world.last_ball_contacts
        pending_id = self._pending_piece_id
        if pending_id is None:
            return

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

        if (
            self._pending_ball_start is not None
            and self._pending_pass_received_by is None
            and distance_between_mm(
                self.world.ball.position,
                self._pending_ball_start,
            )
            > PASS_MOVEMENT_THRESHOLD_MM
        ):
            for piece in self.attacking_pieces():
                if piece.body_id != pending_id and piece.body_id in contacts:
                    self._pending_pass_received_by = piece.body_id
                    break

    def _world_is_settled(self) -> bool:
        """Return whether every movable piece and the ball have stopped."""
        return self.world.ball.velocity.length == 0.0 and all(
            piece.velocity.length == 0.0
            for piece in self.world.pieces
            if piece.movable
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
        """End the sequence, or hand the attack over, after a lost ball."""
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
        self.reset(opposing_team(self.attacking_team))
        self.flicks_taken = flicks_taken
        self._delay_remaining = self.flick_delay_seconds

    def _launch_next_flick(
        self,
        obstacles: list[Obstacle],
        events: list[TurnEvent],
    ) -> None:
        """Plan and apply the next flick, or end the sequence if none exists."""
        kick_off_piece_id = self.kick_off_piece_id
        self.kick_off_piece_id = None
        attackers = [
            piece
            for piece in self.attacking_pieces()
            if kick_off_piece_id is None or piece.body_id == kick_off_piece_id
        ]
        started = perf_counter()
        source = "planned"
        self.ball_stops.append(self.world.ball.position)
        if self.verify_flicks:
            verified = plan_verified_team_flick(
                self.world,
                self.attacking_team,
                self.touch_counts,
                obstacles,
                visited_ball_positions=self.ball_stops,
                kick_off_piece_id=kick_off_piece_id,
            )
            plan = verified.plan if verified is not None else None
            if verified is not None:
                source = verified.source
        else:
            plan = plan_team_flick(
                [
                    (
                        piece.body_id,
                        piece.position,
                        self.touch_counts.get(piece.body_id, 0),
                    )
                    for piece in attackers
                ],
                self.world.ball.position,
                obstacles,
                attack_direction=attack_direction(self.attacking_team),
            )
        usable = plan is not None and plan.flicking_piece_id is not None
        self.decision_stats.record(
            perf_counter() - started,
            source if usable else "none",
        )
        if plan is None or plan.flicking_piece_id is None:
            if self._defence_active():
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

        if not flick_toward_target(
            self.world,
            piece.body_id,
            plan.piece_target,
            plan.strength,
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
            )
        )
