# Module guide

This guide lists every Python module in the project, what it does, and how the
modules depend on each other. For game rules and terminology see
[SUBBUTEO_SIM_RULES.md](SUBBUTEO_SIM_RULES.md).

The version before the new physics engine is kept in `archive/original/`, with its
own copy of this guide. See [The archive](#the-archive).

## Design principles

- **Headless core:** `sim_*` modules never need a window, except the rendering
  helpers listed below. Physics, planning, turn control and scenario runs work
  without Pygame.
- **Normalized coordinates:** Positions are floats in `[0, 1]`. Conversion to
  pixels happens only in rendering code.
- **Mode-neutral names:** Core modules describe a responsibility, not a mode.
  Training, the physics demo and the match all share the same core.
- **Demos are thin:** `demo_*.py` files draw and forward input to `sim_*`
  modules. They do not duplicate core logic.
- **Terminology:** A *player* is the AI decision-maker; a *player piece* is a
  flicked figure on the pitch.

## Dependency overview

```text
                     sim_motion            (no project imports)
                         |
                    sim_physics
                   /     |      \
        sim_ai_flick     |       sim_pitch    sim_scorebug    sim_menu
              |          |         (render)     (render)      (render)
              |          |            |
              |          |      sim_stats_panel (render)
              +-----> sim_ai_brain                  sim_variation
              |            |      \                       |
              +-----> sim_fouls    sim_ai_defence     sim_traits
              |            |      /     |
              +-----> sim_ai_verify <---+
                           |
          +----------------+----------------+
          |                |                |
   sim_ai_play_out   sim_ai_chances   sim_ai_recovery
          |            /        \          |
          |     sim_ai_odds  sim_ai_danger |
          |            \        /          |
          +------------> sim_turns <-------+
                       /       \      sim_stats
             sim_scenarios     sim_match <-+
                                   |
                           sim_match_harness
                                   |
                               sim_replay
```

The lines show which modules build on which; each module imports only
modules above it. `sim_physics` imports `sim_motion`, which imports nothing
from the project. `sim_match` imports `sim_turns`, `sim_stats` and `sim_physics`;
`sim_stats` imports only `sim_physics` (and, for type hints, the events of
`sim_match` and `sim_turns`); `sim_stats_panel` imports `sim_physics` and `sim_pitch`;
`sim_match_harness` imports `sim_match`, `sim_physics`, `sim_traits` and
`sim_variation`; `sim_replay` imports `sim_match`, `sim_match_harness`,
`sim_physics`, `sim_stats`, `sim_traits` and `sim_turns`. `sim_fouls` imports `sim_ai_flick` and `sim_physics`;
`sim_ai_defence` imports `sim_ai_brain`, `sim_ai_flick` and `sim_physics`;
`sim_ai_verify` imports `sim_ai_brain`, `sim_ai_defence` (for the Q44
defender lookahead), `sim_ai_flick`, `sim_fouls`, `sim_physics` and
`sim_variation`;
`sim_ai_play_out` imports `sim_ai_brain`, `sim_ai_defence`, `sim_ai_flick`,
`sim_ai_verify` (for `has_next_contact`), `sim_fouls` and `sim_physics`;
`sim_ai_chances`, `sim_ai_danger` and `sim_ai_recovery` build on
`sim_ai_brain`, `sim_ai_defence`, `sim_ai_flick` and `sim_ai_verify`, and
`sim_ai_odds` and `sim_ai_danger` also on `sim_ai_chances`;
`sim_variation` imports only `sim_physics`, and `sim_traits` those two and, not drawn above,
`sim_ai_brain` (for `FlickLimits`);
`sim_ai_chances`, `sim_ai_odds`, `sim_ai_danger` and `sim_match` import both
`sim_traits` and `sim_variation`; `sim_turns` imports all of
those, and `sim_scenarios` also imports `sim_variation`. Lower layers never import
higher ones. The demos sit above everything:

| Demo | Uses |
|---|---|
| `demo_ai_flick.py` | `sim_ai_flick`, `sim_ai_brain`, `sim_physics`, `sim_pitch`, `sim_turns` |
| `demo_match.py` | `sim_match`, `sim_match_harness`, `sim_replay`, `sim_physics`, `sim_pitch`, `sim_scorebug`, `sim_stats_panel`, `sim_traits` (and `sim_stats` and `sim_variation` through the match) |
| `demo_physics.py` | `sim_physics`, `sim_pitch`, `sim_scorebug`, `sim_menu` |
| `demo_pitch.py` | `sim_pitch`, `sim_scorebug` |
| `demo_scorebug.py` | `sim_pitch`, `sim_scorebug` |

## Core modules

### `sim_motion.py` (headless)

The physics engine. Between contacts a body slides in a straight line and slows
at a steady rate, so its position at any moment is a formula. The engine works
out when the next contact, rebound or stop happens and jumps straight to it. It
works in millimetres and seconds, and knows nothing about teams, possession or
goals.

- `Mover`: one body's shape and its current slide. It keeps the start of the
  slide (its *anchor*), so asking where it is only reads the formula. That is why
  the frame length cannot change a result.
- `Pocket`: an opening in a goal line that a body may pass into: the goal mouth
  and net for the ball (with round posts when `post_radius` is set), or the strip
  behind its own goal line for a dummy goalkeeper.
- `Motion`: runs a board from one event to the next. `next_event()` carries out
  rebounds, contacts and stops, and returns the ones the match rules care about
  (two bodies met, the goal line, a goal, out of the net, or a moment to look at
  the ball again). In a true tie a defender's touch comes first
  (`_first_of_tie`). `drive()` slides a rectangle along its rod, `stop()` and
  `halt()` end a slide, and `_watch_for_jam()` stops bodies that keep meeting
  without any time passing.
- `meeting_time()`, `distance_to_box()`, `distance_to_circle()`,
  `driven_box_time()` and `travel_time()`: the geometry and timing formulas.

Imports: nothing from the project.

### `sim_physics.py` (headless)

The board, its rules and the shared constants. Movement is handed to
`sim_motion`.

- `Vector2`: immutable 2D vector (a frozen dataclass with slots, so the many
  short-lived vectors are cheap to create).
- `Body`: a body (player piece, goalkeeper, ball, dummy) with position,
  velocity, mass, team, kind and friction. Circular by default; with
  `half_length_mm` and `half_width_mm` (half its size along and across the
  pitch) it is an axis-aligned rectangle (`is_rectangle`).
- `PhysicsWorld`: holds the pieces, the ball, possession, scores and the last
  goal, and rules on what the engine reports (`_rule_on`): goal-line handling
  and possession transfers, goals and own goals, and contacts. `flick()` applies
  a drag-and-release impulse. `clone()` returns an independent copy for what-if
  simulation. A flick scores at most once (`_goal_this_flick`): a ball that
  rebounds out of the net and back in is not a second goal. `GoalEvent` records
  who scored, where, and how fast the ball crossed the line.
- Running it: `step(elapsed)` advances the world; how a run is divided into
  steps does not change its result. `run_until_settled()` plays a whole flick in
  one go with exactly the same result, and is what the AI's simulations use.
  `_current_motion()` starts the engine afresh if a body was moved from outside.
  `_separate()` tidies a board handed over with overlapping bodies.
- Weights and slowing: `PIECE_MASS` (2.1 g) and `BALL_MASS` (1.5 g), used by
  every module that builds a body, `BALL_FRICTION_MM_S2` (450) and
  `PIECE_FRICTION_MM_S2` (1,200).
- Goalkeeper: `goalkeeper_body(team, y=0.5)` builds a team's keeper (id
  `<team>-goalkeeper`, kind `goalkeeper`, `movable=False`), a
  `GOALKEEPER_WIDTH_MM` × `GOALKEEPER_DEPTH_MM` (21 × 8 mm) rectangle centred
  `GOALKEEPER_LINE_OFFSET_MM` (22 mm) from its goal line. A corner hit rebounds
  diagonally, and nothing moves the keeper.
- The goalkeeper's reaction (Q114, Q122, Q125): with `GOALKEEPER_REACTS` on, the
  defending keeper slides toward where a shot will pass it (`_goalkeeper_looks`),
  `GOALKEEPER_REACTION_S` (0.25 s) after the ball is struck or changes course, at
  `GOALKEEPER_SPEED_MM_S` (300 mm/s), within `GOALKEEPER_RANGE_MM` and
  `GOALKEEPER_SLIDE_GAP_MM` short of a piece in its way. It is part of the
  physics, so live play and simulations share it. `goalkeeper_reactions` holds each
  team's own time, if it differs, and goes with the board when it is cloned. The attack
  plans on a copy without it, so it expects an average goalkeeper (`sim_turns`).
  `GOALKEEPER_SEES_THE_FLICK` (off) would count from the flick instead.
- Goalposts (Q117, Q120): `ROUND_GOALPOSTS` (on) and `GOALPOST_RADIUS_MM` (2 mm).
- Goalkeeper play-out: `add_dummy_goalkeeper(team, position)` puts the team's
  dummy goalkeeper on the board (kind `DUMMY_GOALKEEPER_KIND`, id
  `dummy_goalkeeper_id(team)`), held behind its own goal line within
  `DUMMY_BEHIND_LINE_HALF_WIDTH_MM`. `remove_body()` and
  `remove_dummy_goalkeepers()` take it off again. `start_goalkeeper_knock()`
  slides the keeper into the ball; the AI no longer uses it (Q104).
- Ordered contacts: `contact_log` lists the last run's contacts in the order they
  happened, as `ContactEvent`s (world time, the two body ids, kind `ball` or
  `piece`, and for a ball contact where the ball was; `involves()` and `other()`
  help read them). `time_s` is the world's running clock. `last_ball_contacts`
  and `last_piece_contacts` give the same run's contacts as sets.
- `snapshot()` / `restore()`: save and put back the board (`WorldSnapshot`:
  every body's position and velocity, possession, the last flicking team, the
  shot start, the net state and the scores). With `include_bodies=False`, only
  possession and the flick state come back. Used to undo an illegal block-flick,
  and after a legal one so that it does not change possession.
- `bodies_overlap()` tests any two bodies.
- Constants for pitch, ball, piece and goal dimensions, restitution and flick
  limits.
- Team helpers: `HOME`, `AWAY`, `opposing_team()` and `attack_direction()`
  (`ATTACK_TOWARD_INCREASING_X` / `ATTACK_TOWARD_DECREASING_X`).

Imports: `sim_motion`.

### `sim_ai_flick.py` (headless)

Low-level flick helpers between the AI and the physics.

- `distance_between_mm()`: physical distance between normalized points.
- `aim_target_position()`: choose a marker or the ball as the aim point.
- `flick_toward_target()`: convert a target and a 0-1 strength into a physics
  flick.

Imports: `sim_physics`.

### `sim_ai_brain.py` (headless)

The attacking AI planner. It decides what to do, but never applies a flick.

- Data types: `Obstacle`, `TargetArea`, `Scenario`, `FlickPlan` (piece target,
  ball target, strength, action `advance` / `pass` / `shot` / `setup`, receiver,
  flicking piece, and `bank` for a pass meant to rebound off a wall).
- Pieces as circles: `CircleObstacle` (centre, radius, piece id) answers
  `contains()` like `Obstacle`, so every path check and the navigation grid
  treat it the same way; `PlanObstacle` is either shape.
  `opposing_piece_circles()` turns the opposing team's field pieces into
  circles (not teammates, whose approach is checked separately and which a
  ball may reach as a pass; not goalkeepers; not dummies).
  `opposing_goalkeeper_obstacles()` gives the opposing goalkeeper as a
  rectangle `Obstacle` of its real size (no padding). `_segment_is_clear()` checks circles exactly by their
  distance from the path, leaving out the first 8 mm where the moving piece
  or ball already stands; rectangles are still checked at points every
  8 mm.
- Navigation: `choose_waypoint()` finds an obstacle-avoiding path and a safe
  stopping point; `waypoint_flick_strength()` converts distance to strength.
  The path comes from `_find_path()`, an A* search on a 49 x 33 grid; it
  works out each grid point's blocked state once per search (candidate 5),
  so a target with no route, which makes the search visit every point, no
  longer costs seconds. The paths found are unchanged.
- Ball planning: `plan_piece_flick()` plans one piece; `plan_team_flick()`
  picks the best piece and action for a team. Priority is shot, then setup
  pass, then advance or pass. `plan_team_flick_candidates()` returns the
  whole ranked list, best first (`plan_team_flick()` returns its first
  entry); advances and passes are listed by forward progress, then lower
  strength, then shorter travel. One internal function,
  `_plan_piece_flick()`, decides shoot, advance or pass, both for the
  flicking piece and when the setup-pass search judges a receiver's next
  move (with short angled advances from `_angled_advance_waypoints()`).
- `FlickLimits` (Q148): how far a team likes to play the ball, its Risk style in figures:
  `advance_mm` (the most ground a flick gets credit for, and its longest advance),
  `safe_reach_mm` (how far the ball may stop from the nearest of its own pieces and still count as
  safe) and `controlled_mm` (how far it may run before the flick counts as overhit).
  `BALANCED_LIMITS` is 100, 100 and 200 mm. The planner and the verifier take a `limits`
  argument, which is `BALANCED_LIMITS` if left out.
- Advances (balanced rule): each piece offers advances of
  `FlickLimits.advance_distances_mm` toward areas near the goal: the
  `ADVANCE_DISTANCES_MM` (30, 60, 100, 150 and 200 mm) below the team's limit, then the limit
  itself (so 30, 60 and 100 mm for a balanced team, `MAX_ADVANCE_MM`), never moving
  the ball backward. `_piece_advance_plans()` lists them and
  `_advances_by_distance()` keeps the weakest one at each distance.
  `progress_steps()` counts progress in `PROGRESS_STEP_MM` (10 mm) steps,
  capped at the limit, for ranking. A single-piece plan
  (`plan_piece_flick()`) still returns the weakest advance.
- `block_flick_cap()`: the block-flick strength cap for a piece's distance
  from the ball, 30% within 100 mm rising linearly to 70% at 400 mm or more
  (Q68; was 20% to 60%).
  The defender planner and the verifier's exposure check use it.
- Long passes (Q95 D): `long_pass_candidates()` lists aimed passes into
  space by pieces that have used `passer_touches_used` touches (2: their
  last touch next) to each teammate with touches left, weakest first.
  `_long_pass_targets()` gives the stopping points: `LONG_PASS_STOP_SHORT_MM`
  (60, 100, 150) short of the teammate's centre along the line from the
  ball, and at 100 mm also `LONG_PASS_SIDE_OFFSET_MM` (50) to either side;
  points beyond the teammate or within `LONG_PASS_EDGE_MARGIN_MM` (15) plus
  the ball radius of the pitch edge are left out. Each uses
  `_ball_contact_plan()` (action `pass`, `receiver_piece_id` set); an
  approach through a teammate is left out. No mirroring is needed.
- Bank passes: `bank_pass_candidates()` lists passes that rebound off one
  wall, from every piece with touches left to every teammate, weakest
  first, mirrored for the team's attack direction. The walls
  (`_bank_walls()`) are both touchlines and the attacked goal line, never
  the team's own goal line. `bank_bounce_point()` finds where the ball must
  touch the wall by aiming at the receiver's image beyond it, at the
  receiver's distance from the wall divided by `WALL_RESTITUTION` (the
  physics keeps speed along a wall and scales speed across it). It refuses
  a bounce within `BANK_WALL_MARGIN_MM` (20 mm) of a corner, or on the goal
  line within the goal-area span plus that margin, where a touch would hand
  possession over. The launch speed covers both legs and the speed lost at
  the bounce (`_ball_contact_plan()` accepts `ball_launch_speed_mm_s`), and
  each pass is offered at `BANK_STRENGTH_FACTORS` (0.9, 1.0 and 1.15 times
  that strength). There are no bank shots: shots are always aimed directly.
- Shot aim: `_shot_plans()` aims at `SHOT_AIM_OFFSETS_MM` (0, ±20 and ±38 mm
  across the goal mouth, 24 mm behind the goal line). A single-piece plan
  tries the center first; the team candidate list offers every aim point,
  and the verifier keeps one that scores.
- Sampled flicks: `sample_flick_candidates()` generates exploratory flicks from
  one piece, aimed beside the ball's center at several strengths. It has no
  direction of its own; callers judge the result by simulating it. The
  aim offsets default to `SAMPLE_CONTACT_OFFSETS_MM` (up to 14 mm either
  side); `offsets_mm` lets a caller widen them.
- Strengths and weights: planned flicks allow for how fast a piece sends the ball
  (`PLANNED_LAUNCH_RATIO`, 1.4251, times `launch_share()`, which adjusts it to the
  weights in `sim_physics`). `PLANNED_STRENGTH_MARGIN` (2%) makes sure a far-off
  piece reaches the ball (Q133). Exploratory flicks and the dummy goalkeeper's have
  fixed strengths, chosen at `REFERENCE_BALL_FRICTION_MM_S2`, `REFERENCE_PIECE_MASS`
  and `REFERENCE_BALL_MASS`; `same_travel_strength()` adjusts them so the ball runs
  as far as it did then. Leave the reference values alone when the weights change.
- `plan_team_shots()`: only the shots from the full candidate list, without the cost
  of planning everything else.
- Direction: the planners take `attack_direction`. They plan in the
  increasing-X frame and mirror inputs and outputs for the other team.
- `estimate_contact_strength()`: strength needed for a piece to reach the ball.

Imports: `sim_ai_flick`, `sim_physics`.

### `sim_ai_verify.py` (headless)

What-if simulation of flicks. It never changes the world it is given.

- `simulate_flick()` / `simulate_plan()`: clone the world, apply a flick through
  the normal flick code, run physics until everything stops
  (`run_until_settled()`), and return a
  `FlickOutcome`: whether the flicker touched the ball, whether it hit another
  piece before the ball (a foul, judged from the ordered contact log by
  `sim_fouls.FoulTracker`), whether it was a smashing foul (`smashing`;
  `is_shot` exempts a planned shot), whether the ball touched an opposing piece,
  whether possession was kept, goal, receiving teammate, where the ball
  stopped, progress toward the goal, the gap to the nearest teammate who can
  flick next, whether a next contact is available (see below), whether
  the position is exposed to a block-flick, and whether the ball went into
  the team's own goal (`own_goal`).
  `FlickOutcome.keeps_possession` is the combined legality check (an own
  goal never keeps possession, even though the flicking team still holds
  the ball in the trial world);
  `FlickOutcome.is_legal_touch` is the weaker one used by the last-resort
  flick (the ball touched with no foul and no own goal, possession kept
  or not). Neither accepts a flick whose ball touched the team's own
  goalkeeper (`own_keeper_contact`, property `off_own_keeper`), while
  `NEVER_PLAY_OFF_OWN_KEEPER` is on (Q96, on): a rebound off the own
  keeper becomes an own goal with a small flick error.
- `pass_was_received()`: whether a teammate's touch counts as a pass, judged by
  where the ball was at the touch. The turn controller uses it too, so the two
  always agree. `goal_speed()`: a quick check of whether a flick scores, and how
  fast the ball crosses the line.
- Progress (`ball_progress_mm`): the reduction in distance to the
  goal-mouth center, everywhere on the pitch while
  `PROGRESS_TOWARD_GOAL_EVERYWHERE` is on (Q106 A, kept 2026-12-18), so a
  flick that brings the ball in from the wing counts. With it off, only
  movement along the pitch length counts outside the shooting area.
  With `STOP_THE_SLOW_SIEGE` on (Q109 A, kept 2026-12-20) both distances
  are taken as at least `SLOW_SIEGE_FLOOR_MM` = 150, so moving the ball
  nearer than that to the goal-mouth centre gains nothing.
- Shooting angle (Q109 B, `PREFER_SHOOTING_ANGLE`, on, kept 2026-12-20):
  `open_goal_deg(world, team)` casts `OPEN_GOAL_RAYS` = 25 rays from the
  ball across the span of the goal line its centre can pass through
  (49 mm either side), each blocked if any piece (radius plus ball radius)
  or keeper (rectangle plus ball radius) lies across it, and sums the
  angle of the open slices, in degrees; 0 within `OPEN_GOAL_MIN_DEPTH_MM`
  = 60 of the goal line. `_run_flick` stores it in
  `FlickOutcome.open_goal_deg` when the ball stops inside the shooting
  area without scoring. `_angle_rank` (minus the angle in
  `OPEN_GOAL_STEP_DEG` = 3 steps) sits after `_control_rank` and before
  progress in `_rank_key` and `_sampled_rank_key` (the rank key now has
  ten elements; the safety keys are still the first five).
- Long passes on a last touch (Q95 D, `LONG_PASSES_ON_LAST_TOUCH`, on,
  kept 2026-12-21): at the end of `plan_verified_team_flick`, when the
  chosen flick is exploratory, does not score and sends the ball more
  than `limits.controlled_mm`, `_best_long_pass()` simulates up to
  `MAX_LONG_PASS_CANDIDATES` (20) passes from `long_pass_candidates()`,
  ranks them with `_rank_key` and picks with `_select` (shot and defender
  lookaheads included); a usable one no worse than a step back is played
  instead (source `planned`). Not at a kick-off.
- Chance-based shooting (Q107, Q108, built, off): with
  `CHANCE_BASED_SHOOTING` on, `plan_verified_team_flick(...,
  chance_shots=None)` calls `_plan_chance_shot` when the ball is inside
  the shooting area, no planned flick scores and it is not a kick-off.
  It groups the planner's shots (planned with and without the opposing
  keeper as an obstacle, with strong variants) by piece and aim, tests
  at most `CHANCE_SHOT_AIMS` = 3 strongest first, and simulates each
  `CHANCE_SHOT_SAMPLES` = 8 times with errors from
  `CHANCE_SHOT_VARIATION` (the equal-player variation, with the close
  range factor), drawn from `_chance_shot_rng` (seeded from the team and
  ball position). A chance of at least `CHANCE_SHOT_SURE_CHANCE` = 0.5
  is played at once; one of at least `CHANCE_SHOT_MIN_CHANCE` = 0.25
  beats everything but an advance-level planned flick by a piece with
  more than its last touch left. `VerifiedFlick.chance` records it; the
  nested `scores_next` check passes `chance_shots=False`. A bold team's daring shot
  uses `_plan_chance_shot` too, with its own flick error (`sim_ai_chances`).
- Controlled flicks (Q106 B, `PREFER_CONTROLLED_FLICKS`, on;
  `limits.controlled_mm`, 200 for a balanced team): `_control_rank` sits in `_rank_key` and
  `_sampled_rank_key` after the support rank and before the shooting angle
  and progress (the safety keys are still the first five). An
  advance or exploratory flick that does not score or reach a teammate and
  sends the ball further than that ranks below a controlled one; shots,
  passes and setup passes are exempt. Both rank keys also take the safe reach and the
  most progress that counts from `limits`.
- Next contact: `has_next_contact()` checks that at least one piece that may
  flick next (touches left, the receiver, or the flicker after a pass) has the
  ball within flick range (600 mm at full strength) on a straight path no
  other piece blocks. With `behind_ball_for` set, only pieces behind the ball
  count, so their flick can push it forward. The outcome records both
  (`next_contact_available`, `forward_contact_available`).
- Exposure: `is_exposed()` takes the nearest piece that may flick next and
  stands behind the ball (or the nearest such piece if none is behind it),
  and reports whether any opposing field piece could slide onto the line
  from that piece to the ball with one flick at its `block_flick_cap()`.
  It is a quick estimate and does not check that the block would be legal.
  With no opposing pieces it is always false. The outcome records it as
  `FlickOutcome.exposed`.
- Lone final touch: only one piece can be partway through its consecutive
  touches. When a flick leaves that piece on its final touch, without a pass,
  and no other piece of the team is within flick range of the ball (blocked or
  not), the final touch can only score. `FlickOutcome.dead_end` marks this with
  the ball outside the shooting area; `FlickOutcome.needs_shot_check` marks it
  with the ball inside.
- `plan_verified_team_flick()`: plans with the caller's obstacles plus the
  opposing field pieces as circles (`opposing_piece_circles()`) and the
  opposing goalkeeper as a rectangle (`opposing_goalkeeper_obstacles()`),
  so the planner, the bank stage and the sampled flicks do not propose
  flicks through them. The next-contact path check (`_path_is_blocked`)
  treats a goalkeeper exactly as a rectangle
  (`_segment_box_distance_mm()`, with `_point_segment_distance_mm()`). It simulates the planner's candidates and rejects
  any that lose the ball, foul, or leave no next contact (unless they score).
  It ranks the rest as goal, setup pass, advance or pass, a non-scoring shot,
  then a **step back** (ball moved more than 50 mm back), then a **repeat**
  (ball stops within 8 mm of a position where it already stopped in this
  attack, from `visited_ball_positions`), then a **dead end**. Within a group
  the balanced, possession-first rule applies: a flick that leaves a piece
  behind the ball, then a ball that stops within 100 mm of a teammate, then
  a position that is not exposed, then more progress (in 10 mm steps, up to
  100 mm), then lower strength, then shorter travel.
- Bank stage: when no planned flick reaches the advance level (no direct
  shot, setup, advance or pass survived; only step backs, repeats or dead
  ends, or nothing), up to `MAX_BANK_CANDIDATES` (20) bank passes from
  `bank_pass_candidates()` are simulated and ranked with the planned
  flicks. `BANK_ONLY_WHEN_NO_DIRECT` (default `True`, also the
  `bank_only_when_no_direct` argument) is the trigger; with `False`, bank
  passes are tried every time.
- Shot check: a flick with `needs_shot_check` keeps its rank only if
  `_ShotChecker` finds a verified goal when it simulates the flick and plans
  the next one on the result; otherwise it counts as a dead end. At most
  `MAX_SHOT_CHECKS` (3) checks per decision, each a full planning run.
- Remembered boards (candidate 5): planned, bank and sampled candidates are
  simulated by `_simulate_candidate()`, which hands the settled board to the
  decision's checker (`_ShotChecker.remember()`, kept for the plan object).
  The shot check reads it and the defender check takes it (it changes the
  board) through `_settled()`, instead of simulating the flick again;
  simulation is deterministic, so the answers are the same.
- Defender check (Q44): a flick with `FlickOutcome.final_touch` (it uses
  up its piece's touches without scoring or reaching a teammate) keeps its
  rank only if `_ShotChecker.cut_off()` finds that, after the flick and the
  defender's real reply (`sim_ai_defence.plan_defender_block()`, played
  with `play_block_flick()`, then the goalkeeper's move with
  `plan_goalkeeper_move()` and `apply_goalkeeper_move()`), some attacking
  piece with touches left still
  has a clear, in-range path to the ball; otherwise it counts as a dead
  end. Skipped with no defending field pieces, when the defender has no
  legal move, or when its move would be illegal. At most
  `MAX_DEFENDER_CHECKS` (4) per decision, in rank order; once spent, final
  touches are used unchecked. Switched by `ANTICIPATE_DEFENDER_ON_FINAL_TOUCH`
  (default `True`; also the `anticipate_defender` argument), the setting
  the intelligence trait may drive later.
- Single-route check (Q69): the same check, from the same budget, for a
  flick with `FlickOutcome.single_route` (no goal, and exactly one piece
  that may flick next has a clear, in-range path to the ball), so a
  forward does not advance ahead of its support into one lane the
  defender can cut. `_ShotChecker.defender_check_due(outcome)` decides
  which flicks are checked; `cut_off()` counts the flicking piece as a
  route while it has touches left. Switched by
  `ANTICIPATE_DEFENDER_ON_SINGLE_ROUTE` (default `True`; also the
  `anticipate_single_route` argument of `plan_verified_team_flick()` and
  `_ShotChecker`).
- Support preference (Q71, switched off by Q72): `FlickOutcome.next_routes`
  (how many pieces that may flick next have a clear, in-range path to the
  ball, the count the single-route check uses) and `supported` (a goal, or
  at least `SUPPORT_MIN_ROUTES` = 2 routes). `_support_rank` sits in
  `_rank_key` and `_sampled_rank_key` after "exposed" and before progress,
  so a supported flick beats a lone one. `PREFER_SUPPORT` is `False`:
  measured in matches it did not reduce stuck attacks; it is kept for a
  later passing-style trait (groups of three, or a long-ball style).
- Strong shots (Q97): the planner aims each shot to stop the ball just
  behind the goal line. With `PREFER_STRONG_SHOTS` on (kept 2026-12-16),
  `_with_strong_shots` also offers each shot at `SHOT_STRENGTH_FACTORS`
  (1.5, 2, 3) times its strength, capped at 1.0, and puts the shots
  strongest first; the verifier stops at the first candidate that
  scores, so the hardest scoring shot is played.
- One-two lookahead (Q98, built, off): with `ONE_TWO_LOOKAHEAD` on,
  `_select` collects up to `MAX_ONE_TWO_CHECKS` = 3 usable flicks that
  share the best rank up to the safety keys (`_SAFETY_KEY_LENGTH`) and
  plays the first for which `_ShotChecker.good_follow_up` holds: the
  flick, the defender's reply and the keeper's slide are played on a
  copy, then up to `ONE_TWO_FOLLOWUP_CANDIDATES` = 6 planner flicks by
  other pieces with touches left are simulated; a goal, or a kept ball
  with a next contact and at least `ONE_TWO_MIN_PROGRESS_MM` = 10 mm of
  progress, is a good follow-up. `plan_verified_team_flick(...,
  one_two_lookahead=None)` reads the setting at call time; the nested
  shot check turns it off. Measured, it made no difference and decisions
  took about 60% longer, so it is off, for a later intelligence trait.
- Sampled fallback: if no planner candidate survives, or the best one is a step
  back, a repeat or a dead end, it simulates sampled flicks too, which may go
  forward, sideways or backward; a non-forward move is only accepted if it
  leaves the ball near a teammate or inside the shooting area. Planned and
  sampled flicks are compared on shared levels (goal, advance, step back,
  repeat, dead end) and the better level wins, the planned flick on a tie. If
  nothing better than a dead end exists, the sampled contact points are tried
  again at `LONG_SAMPLE_STRENGTHS` (0.5, 0.7, 0.9), which can carry the ball
  into the shooting area. The result is a `VerifiedFlick` whose `source` is
  `planned` or `sampled`.
- Kick-off (Q55): with `kick_off_piece_id`, only that piece's flicks are
  planned, banked or sampled, and a flick is accepted only if it also
  leaves the whole ball in the opponent's half
  (`ball_wholly_in_opponent_half(ball, team)`: the ball's centre at least
  one ball radius past the halfway line). One shared `accept` check
  applies this to planned, bank and sampled flicks (`_best_sampled_flick`
  takes it as `accept`).
- Last-resort flick (Q65): `plan_last_resort_flick()` is used by the turn
  controller when `plan_verified_team_flick()` finds nothing and the
  defence is active. Every flick would lose the ball, but the rules call
  an attacker stuck only when no flick can legally touch it. Candidates:
  the planner's shots, planned without the opposing goalkeeper as an
  obstacle (a shot it may save is still a shot, Q64 B), then the sampled
  flicks at the usual and long strengths, sampled without the opposing
  pieces and goalkeeper as obstacles (a ball pinned against them would
  otherwise have no contact point; simulation rejects any flick that
  touches an opponent first) and with the wider
  `LAST_RESORT_CONTACT_OFFSETS_MM` (up to 18 mm either side, a
  near-grazing contact, which is the only way to reach a ball wedged
  between the goalkeeper and the goal line), at most
  `MAX_LAST_RESORT_CANDIDATES` (48). Each is simulated and kept only if
  `is_legal_touch`. Ranking: a goal, a planned shot, a flick that happens
  to keep the ball, then the ball ending nearest the opponent's goal
  line, then lower strength. It returns a `VerifiedFlick` with `source`
  `last_resort`, or `None` (then the attacker is truly stuck). It breaks
  the deadlock in which a ball boxed in by pieces of both teams made each
  side alternate stuck moves.
- Limits: 12 planner candidates, up to 20 bank passes and 40 sampled
  candidates per decision (plus up to 40 for the long-reach pass, and 48
  for a last-resort flick), each simulated for at most
  `sim_physics.MAX_SETTLE_SECONDS` (10 s).

Imports: `sim_ai_brain`, `sim_ai_defence`, `sim_ai_flick`, `sim_fouls`,
`sim_physics`, `sim_variation`.

### `sim_fouls.py` (headless)

The attacking-foul rulings, shared by the controller and the verifier so the
AI rejects exactly the flicks the controller would penalise.

- `FoulTracker(world, piece_id, is_shot, ball_already_touched)`: created when
  a flick is applied. `observe(world)` after every step reads the ordered
  contact log: if the flicking piece's first contact is not the ball, it is
  `illegal_contact` (an opposing piece) or `teammate_contact`.
  `ruling(world, goal=)` once play has settled returns that foul, or
  `smashing` when two or more defending field pieces that started in their
  own half end `SMASH_DISPLACEMENT_MM` (5 mm) or more from where they stood
  (`SMASH_MIN_PIECES` = 2), unless the flick was a planned shot or scored.
  `displaced_defenders()` lists them.

Imports: `sim_ai_flick`, `sim_physics`.

### `sim_ai_defence.py` (headless)

The defending player's block-flick planner, also used for a stuck attacker's
move. Direction-aware; it never changes the world it is given.

- Routes (`BlockRoute`, kind `shot` or `pass`): `defender_routes()` lists the
  shot line from the ball to the defended goal-mouth centre and the pass
  lanes from the ball to every attacking field piece except the last to
  touch the ball, nearest first; with `PASS_LANES_IN_REACH_ONLY` on (Q90),
  only attacking pieces within `PASS_LANE_REACH_MM` (700 mm) of the ball
  count. That is a choice of which passes to guard: a full-strength flick
  can carry the ball more than 1,080 mm. The shot line comes first
  when the ball is within the shooting depth plus `SHOT_LINE_MARGIN_MM` (100 mm) of the
  defended goal line, otherwise last. `approach_routes()` lists the lanes
  from the ball to each opposing piece, for a stuck attacker.
- `piece_blocks_route()`: a piece blocks a route when its centre is within
  the piece and ball radii of the segment, away from its ends. With
  `SHOT_BLOCK_OUTSIDE_GOAL_AREA` on (Q92 A, kept), a piece on the shot
  line counts only if its centre is at least `SHOT_BLOCK_MIN_DEPTH_MM`
  (60 mm, the goal-area depth) from the defended goal line
  (`_deep_enough_for_shot_block`), and `_route_spots()` offers no
  shot-line spot nearer than that; so a piece beside its own keeper does
  not hold the shot line. Two measured, unkept settings stay off for a
  later defensive trait: `SHOT_BLOCK_IN_GOAL_AREA_WHEN_BALL_IS` (lift
  that limit when the ball itself is inside the depth) and
  `SHOT_SPOTS_NEAR_BALL_FIRST` (try full shot-line spots nearest the
  ball first, not the cheapest).
- `plan_block_flick()`: a route a defending piece already blocks is skipped
  and that piece stays put; the movers are taken closest to the ball first;
  for each route, spots every `BLOCK_SPOT_SPACING_MM` (25 mm) are tried, the
  `MAX_SPOTS_PER_PIECE` (4) cheapest within the piece's `block_flick_cap()`
  and with a clear straight path. Each is simulated
  (`simulate_block_flick()`): it is legal only if nothing touches the ball
  or a protected piece, and it is used only if the piece ends across the
  route. At most `MAX_BLOCK_SIMULATIONS` (40) per decision. Returns a
  `BlockPlan`, or `None` when no legal block exists.
- `plan_closing_move()` (Q42, Q43): when no route can be reached, the
  open routes are tried with the shot line first, then the pass lanes;
  every piece not already blocking aims at its `CLOSING_SPOTS_PER_PIECE`
  (3) nearest blocking spots, going as far as its cap allows
  (`_capped_step()`, by bisection). Each candidate is simulated; it must
  be legal and end at least `MIN_CLOSING_GAIN_MM` (10 mm) nearer the
  route. The one ending nearest the route wins (ties: nearer the ball),
  on the first route that has one. At most `MAX_CLOSING_SIMULATIONS`
  (16). The plan has `BlockPlan.closing = True`.
- `plan_defender_block()` tries `plan_block_flick()`, then
  `plan_closing_move()`. Near goal (`ball_near_shooting_area`), with
  `SHOT_LINE_FIRST_NEAR_GOAL` on (Q81), it calls `_shot_line_first()`
  instead: block the shot line, else close in on it, else block a pass
  lane, else close in on one; pieces already blocking a route stay put,
  except that with `FREE_LANE_BLOCKER_FOR_SHOT` on (Q90), when no free
  piece can block the shot line, a piece holding a pass lane (nearest the
  ball first) may leave it for a full shot-line block, before closing in.
  A closing move on the shot line whose piece would still end more than
  `NEARER_BLOCK_BEYOND_MM` (300 mm, Q139) from the ball gives way to a full
  pass-lane block by a free piece nearer the ball, if there is one
  (`_nearer_than()`); `None` switches that off, and 0.0 always prefers the
  nearer block (measured, not kept).
  Shot-line moves there get `SHOT_LINE_CAP_BONUS` (0.10, Q82) added to
  the cap (at most 1.0); pass-lane moves keep the usual cap. The search
  loops are `_blocks_over()` and `_closing_over()`, which take a shared
  `_Budget` (so the four steps keep one block budget and one closing
  budget, as a single search would) and a `cap_bonus`. The attacker's
  lookahead (`sim_ai_verify`) uses the same planner, so it predicts this
  order. The controller lets a varied block-flick reach its planned
  strength when that is above the usual cap. `plan_stuck_attacker_move()` uses
  `plan_block_flick()` only (no closing move), against the opponents within `FLICK_REACH_MM`
  (600 mm) of the ball (`STUCK_BLOCKS_IN_REACH_ONLY`, Q144). `apply_block_flick()`
  applies a plan to the real world; `play_block_flick()` applies one to a
  copy and steps it to rest (the attacker's Q44 lookahead). `_open_routes()` and
  `_protected_ids()` are shared by both planners.
- Goalkeeper (Q57, Q58, Q60): `goalkeeper_of(world, team)` finds a
  team's keeper. `goalkeeper_target_y(ball, team)` gives where it should
  stand across the pitch: when the ball is within the shot-line distance
  (380 mm) of its goal line, on the bisector of the angle between the
  ball's lines to the two posts (taken `GOALKEEPER_POST_HALF_MM`, 49 mm,
  either side of the goal centre), at the keeper's depth; a ball no
  deeper than the keeper is matched across; otherwise the middle. Kept
  within `GOALKEEPER_RANGE_MM` (49.5 mm) of the goal centre, so its
  outer edge stops at the post (Q66 A).
  `plan_goalkeeper_move()` checks the sideways path in
  `GOALKEEPER_PATH_STEP_MM` (1 mm) steps with `GOALKEEPER_CLEARANCE_MM`
  (0.5 mm) to spare (`_goalkeeper_clear`), stops short of anything in the
  way, and returns a `GoalkeeperMove` (start, end, distance;
  `position_after(seconds)` at `GOALKEEPER_SPEED_MM_S`, 300 mm/s), or
  `None` for a move under 0.5 mm. `apply_goalkeeper_move()` puts the
  keeper at the end at once (for the lookahead).

Imports: `sim_ai_brain`, `sim_ai_flick`, `sim_physics`.

### `sim_ai_play_out.py` (headless)

The goalkeeper playing the ball out of its own goal area (Q73, Q75,
Q76), and the dummy playing out a ball behind the keeper (Q99, Q101,
Q102). A separate module because `sim_ai_verify` imports
`sim_ai_defence`, and this planner needs `has_next_contact` from the
verifier.

- `ball_in_own_goal_area(world, team)`: the ball's centre inside the
  team's 240 × 60 mm goal area, the goal mouth or the net.
  `play_out_due(world, team)`: the ball also at rest and the team has a
  goalkeeper.
- `PlayOutPlan` (kind `knock` or `dummy`, team, keeper, the moving
  piece, start, target, knock speed or dummy strength) and
  `apply_play_out(world, plan)`, which starts the knock or adds the
  dummy and flicks it.
- `knock_plans()`: the keeper slides toward the ball's side, as far as
  the post limit (`GOALKEEPER_RANGE_MM`), at `KNOCK_SPEEDS_MM_S` (300,
  600 and 900 mm/s), only where its sweep can meet the ball. Not used
  by the planner while `KEEPER_KNOCK_PLAY_OUT` is off (Q104: the rod
  keeper into the ball is a foul); kept for tests and the later full
  dummy swap.
- `dummy_plans()`: aims from straight out to 60 degrees either side
  every 15 degrees (`DUMMY_AIM_ANGLES_DEG`) at `DUMMY_STRENGTHS` (30%,
  50%, 70% and full strength), the dummy `DUMMY_GAP_MM` (2 mm) behind
  the ball on the aim line, its whole base behind the goal line, within
  the net's depth and inside the net (or, with `DUMMY_FRAME_SPOTS`, on,
  within the goal-area width beside the net), and clear of every body
  (`_dummy_spot_clear`).
- `simulate_play_out()` runs a plan on a clone with a `FoulTracker` and
  returns a `PlayOutOutcome`: legal (touches the ball, the mover touches
  nothing else first, no own goal), keeps possession, a next contact for
  a field piece, the ball out of the goal area, and the gap to the
  nearest teammate; `rank_key` orders them.
- `plan_goalkeeper_play_out(world, team, touch_counts)`: with
  `KEEPER_KNOCK_PLAY_OUT` off (the default since Q104), the best dummy
  flick that keeps the ball, else the best legal dummy flick, else
  `None`. With it on, knocks come first: the first knock that keeps the
  ball and leaves the goal area; else the best knock that keeps it; else
  the best dummy flick that keeps it (Q76); else the best legal knock;
  else the best legal dummy flick. At most `MAX_PLAY_OUT_SIMULATIONS`
  (40) simulations.
- Behind the keeper (Q99): `ball_behind_keeper(world, team)` is true
  when a play-out is due and the ball's centre is in the net, or less
  than `KEEPER_FRONT_MM` (26 mm, the keeper's front face) from the goal
  line and within the goal-area half width of the goal centre.
  `plan_dummy_play_out(world, team)` (with
  `DUMMY_PLAY_OUT_BEHIND_KEEPER`, on) simulates the dummy's flicks only
  and returns the best that keeps the ball with a next contact, or
  `None`.
- A pinned ball: both planners leave out a play-out that keeps the ball but moves it less than
  `PINNED_MM` (1 mm; `_goes_nowhere()`). With the ball pinned between a post and the
  goalkeeper, the same flick would otherwise be played for ever.

Imports: `sim_ai_brain`, `sim_ai_defence`, `sim_ai_flick`, `sim_ai_verify`,
`sim_fouls`, `sim_physics`.

### `sim_ai_chances.py` (headless)

Creating chances (Q127 to Q129): near goal, the attacker looks for the flick that
sets up the best next shot. Also keeps goals from trickling in.

- `plan_chance_flick()`: with the ball within `CHANCE_REACH_MM` (480 mm) of the goal
  line and a chosen flick that does not score, plays each candidate
  (`_candidates()`), then the defender's reply and the goalkeeper's move
  (`_play_reply()`), and tries the shot that would follow `CHANCE_SHOT_TRIES` (8)
  times with real flick error (`next_shot_chance()`, `shot_chance()`,
  `scoring_share()`). The best `CHANCE_FINALISTS` (3) are tried again with error on
  the flick itself. It returns the best if its chance is at least `CHANCE_LEAST`
  (25%) and beats the usual choice.
- `CREATE_CHANCES` switches it on. The team's `ratings` argument sets how often it
  looks (`chance_spotting`) and the flick error it allows for. The random draws are
  seeded from the board, so matches still repeat exactly.
- `plan_daring_shot()` (Q148): a shot that may be saved, for a bold team. It returns one, as often as
  `TeamRatings.shot_daring` says (never up to 50; seeded from the board), if the ball is in the shooting area,
  the chosen flick does not score, and the best shot scores at least `DARING_SHOT_LEAST` (25%) of the time.
- `firmest_goal()` (`FIRM_GOALS`): swaps a flick that would score, other than a
  planned shot, for the one that sends the ball over the line fastest.

Imports: `sim_ai_brain`, `sim_ai_defence`, `sim_ai_flick`, `sim_ai_verify`,
`sim_physics`, `sim_traits`, `sim_variation`.

### `sim_ai_odds.py` (headless)

Playing the odds (Q130): `plan_odds_flick()` tries the chosen flick `ODDS_TRIES` (12)
times with real flick error (`flick_odds()`). If it works less than `ODDS_HAPPY` (90%)
of the time, it tries up to `ODDS_ALTERNATIVES` (8) others and returns one that is
clearly better (`ODDS_GAIN`), with progress counting a little
(`ODDS_PROGRESS_VALUE`), up to the team's own limit. Scoring shots are left alone. `PLAY_THE_ODDS` switches it on.
The team's `ratings` argument sets how often it weighs the odds (`odds_judging`) and the
flick error it allows for.

Rushing (Q143): `plan_rushed_flick()` returns, as often as `TeamRatings.rushing` says (never from
50 upwards; seeded from the board), a random flick from those that keep the attack going with
perfect aim (`_playable()`, shared with the alternatives above), without comparing them. It
never replaces a flick that scores.

Imports: `sim_ai_brain`, `sim_ai_chances`, `sim_ai_verify`, `sim_physics`,
`sim_traits`, `sim_variation`.

### `sim_ai_danger.py` (headless)

Reading the danger (Q131): near its own goal, the defender looks for the block that
leaves the attack the worst next shot.

- `plan_danger_block()` rates the usual block by `danger()`, how often the attack's
  next flick would then score with real error. With no danger the usual block stands.
  Otherwise it rates other legal blocks (`block_candidates()`: across lines to several
  points in the goal, and across each attacker's way to the ball), tries the best
  `DANGER_FINALISTS` (3) again with error on the block itself, and returns one that
  leaves at least `DANGER_GAIN` less danger. The strength limits are unchanged.
- `READ_DANGER` switches it on. The team's `ratings` argument sets how often it looks
  (`danger_reading`) and the error it allows for on its own block. It expects the
  attack's flicks to have an average error. The attacker's own lookahead still expects
  the usual block.

Imports: `sim_ai_brain`, `sim_ai_chances`, `sim_ai_defence`, `sim_ai_flick`,
`sim_ai_verify`, `sim_physics`, `sim_traits`, `sim_variation`.

### `sim_ai_recovery.py` (headless)

Moves that bring a stranded piece back into play.

- `plan_approach_move()` (Q131 to Q133): a stuck team with no block to make brings a
  piece round to the nearest open spot, one with a clear way to the ball
  (`_spots_round_the_ball()`, `_open_spots()`), as far as its cap allows. It also fetches a
  loose ball, since nobody near enough to play it means no block to make (Q144). Without it, a
  ball that neither team can reach could stay put until half time.
- `plan_make_way()`: the last thing a stuck team tries, for a ball boxed in so tightly
  that no piece has anywhere to go. A piece within `MAKE_WAY_WITHIN_MM` (100 mm) of the
  ball moves off: the gentlest move that gives a piece of either team a clear way to
  the ball, or else the one that ends furthest from it.
- `plan_get_back()` (Q132, switched off: `GETTING_BACK` = 0.0): brings a passed
  defender back in front of its goal (`cover_spot()`). It did not lower the number of
  goals; kept for a later defensive trait.

Imports: `sim_ai_brain`, `sim_ai_defence`, `sim_ai_flick`, `sim_ai_verify`,
`sim_physics`.

### `sim_turns.py` (headless)

The turn controller. It runs one team's attack flick by flick, with the
defender's response after each flick.

- `TurnController.update(elapsed, obstacles)`: steps the world, tracks contacts
  and fouls, detects goals and lost possession, runs the defender's response
  window, waits out the pause between flicks, asks
  `plan_verified_team_flick` for the next flick (or `plan_team_flick` when
  `verify_flicks=False`) and applies it.
- Choosing the attacking flick: `_decide_attack()` takes the verifier's flick, then
  asks `sim_ai_chances` for one that sets up a better shot or, failing that,
  `sim_ai_odds` for a rushed one (a weak judgement only) or one that works more often. A bold
  team first looks for a daring shot, and takes it unless setting up gives a better chance. The
  team's Risk style also sets the verifier's `limits`, and `_foresees_reply()` draws whether a bold
  team asks about the defender's reply this time (seeded from the board; Q148). A
  flick that would score is made a firm one. It plans on a copy of the board with
  `goalkeeper_reactions` cleared, so the attack expects an average goalkeeper.
- Choosing the block: `_decide_block()` takes `plan_defender_block()`'s choice, then
  `plan_danger_block()`'s if it leaves less danger (and `plan_get_back()`'s, which is
  switched off).
- Missed blocks (Q138): before planning a block, `_misses_block()` draws whether a weak
  defence misses its chance (`TeamRatings.block_missing`; seeded from the board). It is
  reported as `block_none` with the reason `missed` (`MISSED_BLOCK`), and the goalkeeper
  still moves.
- Fouls: a `FoulTracker` follows every attacking flick; once play settles a
  foul loses possession (reason `illegal_contact`, `teammate_contact` or
  `smashing`) before the other checks.
- Response window: after every attacking flick that keeps possession, if
  `defender_responds` (default `True`) and the defending team has field
  pieces, the controller waits `response_window_seconds` (0.10 s; decision
  time, not enforced on planning), plans with `plan_defender_block()` and
  applies the block-flick, saving a snapshot first. While it moves, any
  contact with the ball or an attacking piece marks it illegal. Once settled,
  a legal block leaves its piece in place and play returns to the attacker;
  an illegal one is undone and every attacking touch count reset to 0.
  Goals do not count while a block moves. `block_stats` records each
  response's decision time and whether a block was found. For views, the
  read-only `response_window_open` is true while the window counts down
  (`delay_remaining` gives the time left), and `blocking_piece_id` names
  the piece whose block-flick or stuck move is still moving.
- Goalkeeper: after each defender response (block, closing move or no
  move), the defending keeper's move is planned
  (`plan_goalkeeper_move()`) and the keeper slides there at 300 mm/s
  (`_start_keeper_move`, `_advance_keeper`; event `goalkeeper_move` with
  `TurnEvent.goalkeeper`; property `goalkeeper_moving`). The next
  attacking flick waits until it stops. The first opposing body the ball
  touches is read from the contact log: if it is the goalkeeper,
  possession is lost with reason `save` and `saves[keeper_id]` counts it
  (a record only; the keeper never flicks, Q59). When the ball changes
  hands, the keeper of the team that lost it also slides into place before
  the new attackers' first flick (`GOALKEEPER_RESETS_ON_TURNOVER`, Q126).
- Last resort and stuck attacker: when no flick survives and the defence
  is active, `_decide_attack()` (argument `last_resort`) asks
  `plan_last_resort_flick()` for a flick that still touches the ball
  legally (Q65); it is played like any flick and usually loses the ball
  in the normal way (to an opponent, a save or the goal line). Only if
  none exists does the attacker make a stuck move (`_plan_stuck_move()`: a
  block from `plan_stuck_attacker_move()`, or else a piece brought round by
  `plan_approach_move()`, or else one moved out of the way by
  `plan_make_way()`) and then lose possession (reason
  `stuck`); with no legal move it loses possession at once. Without
  opponents (or with `defender_responds=False`) there is no last resort
  and a stuck attack still ends with `no_plan`.
- Goalkeeper play-out: before the stuck move, `_decide_attack()` asks
  `plan_goalkeeper_play_out()` when the ball rests in the team's own
  goal area (decision source `goalkeeper`). With a field flick found
  that is not a planned one (sampled or last resort) and no kick-off,
  it asks `plan_dummy_play_out()` and plays the dummy's flick instead
  if there is one (Q99, Q101 A). `_start_play_out` starts a
  knock (if the knock is switched on) at once; for a dummy flick the dummy first slides in for
  `DUMMY_SLIDE_SECONDS` (0.5 s on the match clock), then
  `_launch_play_out` flicks it with the flick error (a knock stays
  exact). Events `goalkeeper_knock` and `dummy_flick` carry
  `TurnEvent.play_out`. The keeper's touch count goes up and it becomes
  the active piece; once play settles the move is ruled like a flick,
  and `_take_off_dummy` removes the dummy and starts its slide out. The
  `dummy_slide` property (`DummySlide`: team, spot, phase `in` or `out`,
  fraction) tells a view where to draw it. `reset()` removes any dummy;
  settling waits for every piece, a sliding keeper included. At time up
  the match calls `abandon_play_out()`: a dummy flick that has not
  started is dropped and a slide in turns into a slide out from the same
  point; `advance_dummy_slide()` (also called by `update`) lets the match
  finish the slide while play runs out.
- Team ratings (Q136): `ratings` gives each team's `sim_traits.TeamRatings`; a team
  left out is average. `_decide_attack()` gets the attacking team's and
  `_decide_block()` the defending team's, `_vary()` scales the flick error by the
  flicking team's accuracy, and the goalkeepers' reaction times are set on the world.
  `_goalkeeper_falls_short()` cuts a weak goalkeeper's slide into place by up to
  `TeamRatings.goalkeeper_short`, seeded from the board.
- Flick variation (step 5.6, Q52, Q61 to Q63): with `flick_variation` (a
  `sim_variation.FlickVariation`) and `flick_rng` (a seeded `Random`;
  `Random(0)` if omitted), `_vary()` draws one error per real flick and
  applies it with `apply_flick_error()`: the attacking flick (kick-off
  included) and every block-flick, closing move and stuck move in
  `_start_block`, whose varied strength is capped at `block_flick_cap()`
  of the piece's distance from the ball (or the planned strength, if
  higher). The error is drawn on the controller's own thread when the
  flick is applied, so background planning does not change the sequence
  of draws. `TurnEvent.error` records it on `flick`, `block_flick` and
  `stuck_move` events. The goalkeeper's slide and every simulated check
  stay exact. The default, `None`, plays every flick as planned. A flick
  meant to strike the ball (the attacking flick and the dummy
  goalkeeper's flick: `_vary(..., at_ball=True)`) has its aim error
  scaled by `close_range_aim_factor()` of the piece's centre distance
  from the ball (Q88 C); block-flicks keep the full error.
- State: attacking team, active piece, per-piece touch counts, flick count,
  outcome, and `ball_stops` (where the ball stood before each flick of the
  current attack, cleared on `reset()`), which it passes to the verifier as
  `visited_ball_positions` to avoid loops.
- `decision_stats` (`DecisionStats`): the duration of every flick decision and
  how many came from a planner candidate, a sampled flick, a last-resort
  flick (`last_resort`), a goalkeeper play-out (`goalkeeper`), or found
  no move.
- Kick-off (Q55): `reset(team, kick_off_piece_id=taker)` makes the next
  flick a kick-off. The taker becomes the active piece; the controller
  plans only for it (passing `kick_off_piece_id` to
  `plan_verified_team_flick`) and clears the public `kick_off_piece_id`
  when it launches the flick. Once that flick settles, after the other
  loss checks, a ball not wholly in the opponent's half
  (`ball_wholly_in_opponent_half`) loses possession with reason
  `kick_off`.
- `hand_over_on_loss`: when `False` a lost ball ends the sequence (training);
  when `True` the attack passes to the other team and play continues (match).
- Background planning (step 5.4): with `background_planning=True` each
  decision is handed to a worker thread (`planning_executor`, or the
  controller's own single-thread pool) on a `world.clone()`: the
  attacking flick through `_decide_attack()`, which also plans the stuck
  attacker's move when no flick exists, and the defender's
  `plan_defender_block()`. `update()` returns while `planning` is true
  (the board is at rest), then records the decision (time from hand-over
  to ready) and launches it exactly as in step. `reset()` and `close()`
  drop a plan still being made, so it is never played; `close()` also
  shuts down the controller's own pool. The default, `False`, plans in
  step, as the harness and the AI tester do, so seeded results are
  unchanged.
- `TurnEvent` kinds: `flick`, `pass_received`, `goal`, `possession_lost`
  (reason `missed_flick`, `opponent_contact`, `possession_transfer`,
  `illegal_contact`, `teammate_contact`, `smashing`, `stuck`,
  `kick_off` or `save`), `no_plan`,
  `flick_failed`, `block_flick`, `block_illegal`, `block_none`,
  `stuck_move`, `goalkeeper_move`, `goalkeeper_knock` and
  `dummy_flick`. `TurnEvent.play_out` carries the `PlayOutPlan` for the
  last two; `block_none` has the reason `missed` when a weak defence missed its
  chance; `TurnEvent.block` carries the `BlockPlan` for block events,
  and `TurnEvent.error` the flick error when variation is on.

Imports: `sim_ai_brain`, `sim_ai_chances`, `sim_ai_danger`, `sim_ai_defence`,
`sim_ai_flick`, `sim_ai_odds`, `sim_ai_play_out`, `sim_ai_recovery`,
`sim_ai_verify`, `sim_fouls`, `sim_physics`, `sim_traits`, `sim_variation`.

### `sim_traits.py` (headless)

Team ratings and styles (Q136): how good each AI player is and how it likes to play, from 0 to
100, and what that means in figures. Both scales are set here, so this is the one file to change when tuning.

- `TeamRatings(accuracy, attack, judgement, defence, goalkeeping, risk)`: 50 each by default,
  the average player with a balanced style, which gives the usual figures exactly. Anything outside 0 to 100
  is refused. `TeamRatings.level(80)` is 80 in all five ratings with a balanced style, and `overall` is the average
  of the five. `items()` lists the ratings and `styles()` the styles (`STYLES`, so far only `risk`).
- Its figures: `flick_variation(average)` scales the flick error (up to
  `ACCURACY_ERROR_RANGE`, 0.15, either way); `chance_spotting`, `odds_judging` and
  `danger_reading` are how often each thinking skill is used, 0.0 to 1.0 (for Defence,
  `DANGER_READ_AT_ZERO`, 0.3, to `DANGER_READ_AT_BEST`, 0.85; Q147);
  `block_missing` is how often a defence below 50 misses its block (up to
  `BLOCKS_MISSED_AT_ZERO`, 0.05); `rushing` is how often a judgement below 50 rushes a flick
  (up to `FLICKS_RUSHED_AT_ZERO`, 0.05); `goalkeeper_reaction_s` is the reaction time (up to
  `GOALKEEPER_SOONER_AT_BEST_S`, 0.05 s, sooner or `GOALKEEPER_LATER_AT_ZERO_S`, 0.10 s, later);
  and `goalkeeper_short` is the most of its slide into place that a goalkeeper below 50
  leaves out (up to `GOALKEEPER_SHORT_AT_ZERO`, 0.5). What was measured is noted beside each.
- What Risk sets (Q148): `flick_limits`, a `FlickLimits` between `CAUTIOUS_*` (60, 60 and 120 mm), `BALANCED_LIMITS`
  and `BOLD_*` (200, 250 and 300 mm); `shot_daring`, how often it takes a shot that may be saved (up to
  `SHOT_DARING_AT_BOLD`, 1.0); `reply_forgetting`, how often it ignores the defender's reply (up to
  `REPLY_FORGOTTEN_AT_BOLD`, 0.3); and, in `odds_judging`, `SECOND_THOUGHTS_AT_CAUTIOUS` (0.5), how many of the flicks its
  judgement would let pass a cautious team weighs up after all. The last two keep a style from making a team better.
- `AVERAGE_TEAM`: 50 in everything.
- `parse_ratings(text)`: reads `80`, `attack=80,risk=100` or `60,attack=80` from the
  command line. `describe()` gives the ratings and styles back in words.

Imports: `sim_ai_brain`, `sim_physics`, `sim_variation`.

### `sim_variation.py` (headless)

Seeded variation in how real flicks are carried out (step 5.6, Q52, Q61
to Q63). The AI plans as if its flicks were perfect; only the real flick
on the pitch varies.

- `FlickVariation(aim_limit_deg=1.5, strength_limit=0.045, spread=0.5)`:
  the largest aim error in degrees, the largest strength error as a
  fraction of the planned strength, and the standard deviation as a
  fraction of each limit. `EQUAL_PLAYER_VARIATION` is an average
  player's error, which `sim_traits` scales by a team's accuracy. The limits were 1 degree and 3% until Q77
  (2026-12-10). `close_range_mm` (default 100; 0 turns it off; Q88 C,
  2026-12-11) is the distance from the ball within which a flick at the
  ball has a smaller aim error.
- `close_range_aim_factor(variation, ball_distance_mm)`: the factor for
  the aim error of a flick at the ball, the distance divided by
  `close_range_mm`, between 0 and 1 (1 when the setting is off), so a
  piece right next to the ball rarely misses.
- `draw_flick_error(variation, rng)`: draws a `FlickError(aim_deg,
  strength_factor)` from a normal distribution, redrawing any value
  beyond its limit (at most `MAX_REDRAWS` times, then clamping), so the
  error is bell-shaped and never past the limit (Q61). `NO_ERROR` is the
  zero error.
- `apply_flick_error(origin, target, strength, error, max_strength=1.0)`:
  turns the target about the flicking piece by the aim error, in
  millimetres and keeping its distance, and scales the strength, capped
  at `max_strength` (a block-flick's cap) and 1.0.

Imports: `sim_physics`.

### `sim_scenarios.py` (headless)

The scenario harness for measuring the AI without a window.

- `ScenarioSetup`, `build_world()`, `run_scenario()`: build and play one
  attack to its outcome.
- `random_setup()`: seeded random start, mirrored for the away team. With
  `blocker_count`, it also places static opposing pieces
  (`ScenarioSetup.blocker_positions`) ahead of the ball, up to
  `BLOCKER_MAX_X` (0.92), at least `BLOCKER_MIN_BALL_GAP_MM` (60 mm) from it
  and clear of every other body. They come from a separate seeded
  generator, so the pieces and ball for a seed do not change with the
  blocker count. `build_world()` adds them as opposing pieces; the ball
  touching one loses possession as usual. Blockers are for testing only; a
  full match does not use them.
- Defenders: with `defender_count` (0 to 4), `random_setup()` places
  defending pieces (`ScenarioSetup.defender_positions`, ids
  `{team}-d{n}`) on the 2-2 formation spots in `DEFENDER_SPOTS` (the
  defensive line at X 0.80, then the forward line at 0.55, in the
  attacking frame), each moved by up to `DEFENDER_JITTER_MM` (20 mm) along
  each axis from a separate seeded generator, widened if a spot is taken.
  `run_scenario()` turns the defender's response on only when defenders
  are present, so blockers alone stay static; with defenders present,
  blockers respond too.
- Goalkeeper: with `ScenarioSetup.goalkeeper` (`run_batch(goalkeeper=True)`,
  `--goalkeeper`; off by default, so the baselines are unchanged),
  `build_world()` adds the defending team's goalkeeper. Without defenders
  there is no response window, so it stays in the middle of its goal.
- `run_batch()` and `format_summary()`: aggregate many seeds into goal rate,
  mean flicks per goal, outcome counts, failing seeds, and decision statistics
  (how many decisions used a planner candidate, a sampled fallback, a
  last-resort flick, or found no move, and the mean, median, 95th
  percentile and maximum decision time).
  With defenders, the report adds the defender's responses (blocks across
  a route, closing moves, illegal blocks, no move) and its decision
  times. `ScenarioResult.blocks` excludes closing moves, which are
  counted in `closing_moves`.
- Command line: `python sim_scenarios.py --count 100 --seed 0 --team home`.
  Add `--pieces 4` for four attacking pieces (the 5-a-side reference; the
  default is 3), `--blockers N` for N static opposing pieces,
  `--defenders N` for N defending pieces that block-flick,
  `--goalkeeper` for the defending goalkeeper,
  `--variation` for the equal players' seeded flick error (off by
  default, so the baselines keep exact flicks; each scenario draws from
  `Random(f"flicks:{seed}")`, also `run_batch(flick_variation=...)` and
  `run_scenario(flick_variation=..., flick_rng=...)`),
  `--max-flicks` to change the 30-flick test stop, and
  `--no-verify` to use the planner's first choice without simulating it, for
  comparison.

Imports: `sim_ai_brain`, `sim_physics`, `sim_turns`, `sim_variation`.

### `sim_match.py` (headless)

Match flow for a full match between two AI players: formations,
kick-offs, the coin toss, halves, the clock and the score. It drives one
`TurnController` with `hand_over_on_loss=True`. Each team has a goalkeeper
(`goalkeepers=True`, the default for `build_match_world()` and `Match`).

- Formations: `FormationLine` (an `X` from the team's own goal line, a
  count, optional explicit `Y` values), `Formation`, `FORMATION_2_2`
  (defenders at 0.20, forwards at 0.45),
  `line_defence(count)` (the flat defensive wall: one line at the
  shooting line, `X = 280 / L`, spread across `Y` 0.15 to 0.85, or 0.10
  to 0.90 for ten pieces) and `FORMATION_LINE_DEFENCE` (its four-piece
  form, the default for `build_match_world()`, `Match` and the demo match, Q54), `line_y_positions()` (even
  spacing, `Y = k / (n + 1)`) and `formation_spots()` (line by line,
  each line in increasing `Y`).
- Kick-off placement: `kick_off_spot()` moves a spot inside the team's
  own shooting area straight up to `KICK_OFF_AREA_MARGIN_MM` (20 mm)
  beyond the shooting line, keeping `Y` (Q49); `to_engine_frame()`
  mirrors away positions along `X`; `piece_id()` gives `home-1` …
  `away-4` in formation order; `kick_off_positions(formation, team,
  kicking=False)`; `build_match_world()` (both teams' field pieces, their
  goalkeepers from `goalkeeper_body()`, and the ball on the centre spot);
  `kick_off_violations()` lists every breach of the kick-off rules (for
  field pieces only) (ball off the spot, a base outside its
  own half or in a shooting area, a base of the team not kicking off
  inside the centre circle, a second kicking piece inside it).
- Kick-off routine (Q55, Q56): `kick_off_taker_number()` (the
  formation piece nearest the centre spot, ties to the lower number:
  piece 2 in the line defence, 3 in the 2-2) and `kick_off_taker_id()`;
  `kick_off_taker_spot()` (directly behind the ball, `KICK_OFF_TAKER_GAP_MM`
  = 2 mm between base and ball); `kicking_spots()` (the taker's line
  spread again with one piece fewer by `_respread`: the line defence
  becomes a line of three at `Y` 0.15, 0.50, 0.85, the 2-2's other
  forward goes to `Y` 0.50; any non-taker that would be inside the
  centre circle is moved straight back to 2 mm outside it by
  `_outside_centre_circle`, about `X` 0.39 for that forward).
  `kick_off_positions(..., kicking=True)` uses them.
- `CoinToss` and `coin_toss(seed)`: the seeded toss (Q48) for the
  first kick-off team and home's end in the first half.
- `Match`: `update(elapsed, wall_seconds=None)` steps the world through
  the controller and returns `MatchEvent`s: `kick_off`, `goal`,
  `time_up`, `half_time`, `full_time`, `hand_over` (the controller
  stopped with `no_plan` or `flick_failed`; the other team takes the
  ball where it is) and `turn` (wrapping each `TurnEvent`).
  - Kick-off: `_kick_off(team)` places the kicking team with
    `kicking=True` and the other team in formation (`formations` holds
    both teams' formations), puts each goalkeeper back in the middle of
    its goal, puts the ball on the centre spot and calls
    `controller.reset(team, kick_off_piece_id=taker)`.
  - Goals: recorded in `goals` (`MatchGoal`: team, half, clock, own
    goal); once the ball and every piece have stopped,
    `GOAL_RESTART_SECONDS` (5 s, Q86) pass (`_advance_goal_restart`;
    `resetting` is true once the pause has started), then the conceding
    team kicks off. `goal_banner_alpha` (Q93 B) gives the view's GOAL!
    banner opacity: 0 except in the goal phase, fading in over
    `GOAL_BANNER_FADE_IN_SECONDS` (0.3 s) from the goal and out over the
    last `GOAL_BANNER_FADE_OUT_SECONDS` (1 s) of the pause; drawing
    timing only. With `goal_reset_slide=True` (default
    `GOAL_RESET_SLIDE`, off: parked until tuning is finished) every
    field piece, both keepers and the ball slide in a straight line to
    their kick-off spots (`_kick_off_targets`, shared with `_kick_off`)
    over the pause, placed rather than simulated; time up stops it.
  - Flick delay: `flick_delay_seconds` (default
    `MATCH_FLICK_DELAY_SECONDS`, 2 s, Q84; the controller's own default
    is 1 s, still used by the AI tester) is the pause after each
    settled flick; it sets the pace only.
  - Clock: with `wall_seconds` it follows real time (Q18); headless it
    counts the simulated step plus `ATTACK_DECISION_SECONDS` (0.2) per
    attacking decision and `DEFENCE_DECISION_SECONDS` (0.05) per
    defender response, taken from the controller's `DecisionStats`
    (Q46), and never steps past the end of the half.
  - Time up (Q50): at `half_seconds` (default 900) the clock holds, no
    new flick starts, the world steps until everything stops, and the
    scores are put back after each step so nothing counts; a dummy
    goalkeeper flick still waiting for its slide in is dropped
    (`controller.abandon_play_out()`) and the half ends only when
    everything has stopped and no dummy is sliding
    (`_run_out_finished()`); then half time (ends change; the team that
    did not kick off the first half kicks off) or full time.
  - Ends: the engine always has home attacking toward increasing `X`;
    `home_attacks_right` and `attacks_right(team)` tell a view which way
    to draw the current half. Changing ends changes nothing else.
  - `match_clock_seconds`: the time for a match timer, counting up
    through both halves (Q51): `(half - 1) * half_seconds +
    clock_seconds`.
  - Half-time break: with `half_time_break=True` (the match view) the
    match holds in phase `half_time` (`at_half_time`) once the first
    half has run out, clock and board unchanged, until
    `start_second_half()` changes ends and kicks off. Without it
    (headless) the second half starts at once.
  - Background planning: `background_planning=True` (the match view)
    passes on to the controller; `close()` releases its worker.
  - Flick variation (step 5.6, Q63): `flick_variation` (default
    `EQUAL_PLAYER_VARIATION`; `None` for exact flicks) passes to the
    controller with the match's own generator, `Random(f"flicks:{seed}")`,
    so a seed replays the same match headless.
  - Team ratings (Q136): `home_ratings` and `away_ratings` (average by default) pass
    to the controller; `Match.ratings` holds both.
  - Settings: `seed` (the coin toss and the flick variation),
    `use_coin_toss` (off only for the unseeded match: home kicks off attacking
    right), formations, half length, flick delay, goal restart pause,
    the two decision allowances, the half-time break, background
    planning, the goalkeepers, the flick variation and both teams' ratings.
  - Play-outs: settling waits for every piece, so a keeper still
    sliding after a knock counts as moving; any dummy goalkeeper is
    taken off at the end of a half.
- `play_match(match, step_seconds)`: runs a match headless to full time
  and returns every event.

Imports: `sim_physics`, `sim_traits`, `sim_turns`, `sim_variation`.

### `sim_match_harness.py` (headless)

The match harness (step 5.6 part 2, Q67): many seeded headless matches
between two AI players, reported per match and in total. It only
drives `Match` and `play_match`; the rules stay in `sim_match`.

- `MatchSettings`: shared by every match of a run: half length
  (default 2 minutes), formation (`"line"` or `"2-2"`, from
  `FORMATIONS`), flick variation (on), coin toss (on), goalkeepers (on),
  whether to keep event lines, and `home_ratings` and `away_ratings` (average;
  `pairing` puts them in words). These are the full-match settings,
  with the fixed per-decision clock allowance of Q46, so a seed replays
  the same match on any machine.
- `build_match(seed, settings)`: creates the headless `Match` the
  harness plays for a seed (coin toss, formation, goalkeepers, flick
  variation from the seed, planning in step). `run_match` uses it, and so
  does `sim_replay`, so a replay is exactly the harness match.
- `run_match(seed, settings)`: plays one match and counts its events
  into a `MatchResult`: the coin-toss kick-off team, the score, own
  goals, attacks and how each ended (`attack_ends`, keyed as in
  `ATTACK_END_ORDER`: goal, own goal, save, blocked by a defender
  (`opponent_contact`), missed flick, each foul, stuck, failed
  kick-off, goal-line transfer, `no_plan`, `flick_failed`, time up),
  flicks, attacking decisions by source and their times, defender
  responses (blocks, closing moves, illegal, no move) and their times,
  saves by team, goalkeeper play-outs (`goalkeeper_decisions`,
  `knocks`, `dummy_flicks`), and run time. An attack is one team's spell in
  possession: from a kick-off or a change of possession to a goal, a
  loss (by reason), a hand-over, or time up. `goals_per_30_minutes`
  scales goals to a 30-minute match (a rough guide: restarts take a
  larger share of a short match).
- `run_matches(seeds, settings, jobs=1)`: every match in seed order;
  with `jobs` above 1 the matches run on a `ProcessPoolExecutor`, with
  the same seeded results (only the times differ). `HarnessSummary`
  totals the run.
- `format_summary()`: one line per match, then goals (per match, range,
  per 30 minutes), attacks and their ends with shares, saves, decisions,
  defender responses, goalkeeper play-outs (knocks and dummy flicks),
  decision times and run time, with a line naming the ratings if a team is
  not average; with event lines, a
  trace per match (`format_event()`, clock counting up as in the view).
- Command line: `python sim_match_harness.py --count 10 --seed 0
  --half-minutes 2` (match `k` uses seed `seed + k`); `--seeds 3,7` runs
  only those matches; `--events` prints each match's events;
  `--formation 2-2`, `--no-variation`, `--no-coin-toss`,
  `--no-goalkeepers`; `--home 80` and `--away attack=80,defence=30` (team
  ratings); `--jobs N`.

Imports: `sim_match`, `sim_physics`, `sim_traits`, `sim_variation`.

### `sim_stats.py` (headless)

Counts what each team has done, for the match view (Q140). `Match` holds one
`MatchStats` in `stats` and brings it up to date at the end of each `update()`; it
reads the match's events and changes nothing.

- `TeamStats`: one team's counts: `shots`, `saves`, `passes`, `flicks`,
  `missed_flicks`, `blocks` and `fouls`. It is frozen, and replaced when a count
  changes, so an old one stays a true record.
- `MatchStats`: both teams' counts (`teams`) and time on the ball
  (`possession_seconds`), and that time as last shown (`shown_seconds`). `observe(events)` counts one update's `MatchEvent`s,
  `add_possession(team, seconds)` credits match clock time (only while the ball
  is in play, not in the pause after a goal), `show_possession(clock, now=False)` brings the
  figure on show up to date once every `POSSESSION_SHOWN_EVERY_S` (60 s), or at once at the end
  of a half, `possession(team)` gives that figure as a whole per
  cent (`None` in the first minute; the two add up to 100), and `rows()` the label
  and both figures of each statistic, top to bottom.
- A **shot** is a flick planned as one, or any other that ends in a goal or a
  save, so shots are never fewer than the goals and saves they led to. A **pass** is a
  flick by a different piece from the one that made the team's previous flick in the same
  attack. A kick-off, a goal, time up or a lost ball starts a new attack.

Imports: `sim_physics`.

### `sim_replay.py` (headless)

Records the harness match for a seed, frame by frame, for the replay
viewer (Q79). It plays the match itself and the viewer only draws the
frames, so what is shown is exactly the harness match whatever the
playback speed or jumps.

- `MatchRecording(seed, settings=MatchSettings(), step_seconds)`: builds
  the match with `sim_match_harness.build_match` and records each
  `Match.update` as a frame: every body's position (kept compactly in
  arrays; the ball, field pieces, keepers and both dummies, a dummy only
  while on the board), the clock, half, score, which way the picture
  faces, the piece to play, its touches used, the team in possession,
  the goal count, full time, each team's possession time and any dummy
  goalkeeper slide. The other statistics are kept with the frame from which they
  hold. `events` holds `(frame, event)` pairs. `step()`
  records one update, `record_all()` the whole match; `start()` records
  on a background (daemon) thread while a viewer plays the frames
  already recorded, and `stop()` ends it. `frame_count` and `done` tell
  how far it has got. A recording repeats `run_match` event for event.
- Playback time: each frame's `replay_seconds` grows by the update step
  (1/60 s), or by the clock's own advance when that is larger (the fixed
  0.2 s decision allowance), so decisions show as short pauses and play
  running out after time up still moves on. `frame_at_time()` finds the
  frame for a playback time.
- `frame(index)` returns a `ReplayFrame`, shaped like the parts of a
  `Match` the view reads (`world.pieces`, `world.ball`,
  `controller.active_piece_id`, `controller.dummy_slide`,
  `controller.attacking_team`, `controller.touch_counts` (the piece to
  play's only, for the score bug's touch indicator),
  `home_attacks_right`, `match_clock_seconds`, `half`, the scores,
  `goals`, `finished`, `seed`, `ratings`, `at_half_time`, `goal_banner_alpha`,
  `stats`), so
  `demo_match.draw_match`
  and `event_message` take it unchanged; its bodies are copies
  (`ReplayBody.at`).
- Jumps: `is_flick_event()` (an attacking flick launched) and
  `is_key_event()` (kick-off, goal, time up, half and full time,
  hand-over, every change of possession, an undone block-flick, a
  goalkeeper play-out; `KEY_MATCH_KINDS`, `KEY_TURN_KINDS`);
  `next_flick_frame()`, `next_key_frame()` and
  `last_flick_frame_before()`.

Imports: `sim_match`, `sim_match_harness`, `sim_physics`, `sim_stats`, `sim_traits`, `sim_turns`.

## Rendering modules (Pygame)

These draw only. They hold no match rules or state.

| Module | Purpose |
|---|---|
| `sim_pitch.py` | Draws the board, frame, turf bands, markings, goals and penalty and goal areas; returns the playing-area rectangle. Holds the render dimensions and colors. |
| `sim_scorebug.py` | Draws the score pill, team badges and names, and the match-timer pill using the bundled Barlow fonts. `draw_scorebug(..., possession=None, touches_left=3)` also draws the **touch indicator** (Q89) when `possession` is `"home"` or `"away"` (home is the bug's left-hand side; anything else raises `ValueError`): `draw_touch_indicator()` draws a dark-green tab, with no outline, centred `TOUCH_TAB_GAP` (3 px) under the score pill, the yellow possession triangle at the end nearest the team in possession pointing toward it, and three pips (the middle one always on `center_x`, the halfway line; the tab is the same for both teams, so only the triangle moves on a change of possession) lit for each touch left (`touch_indicator_pips()`: all lit before the piece's first touch, the one farthest from the triangle emptying first; clamped to 0 to `MAX_TOUCHES`, 3). Without `possession` the score bug is drawn exactly as before. |
| `sim_stats_panel.py` | Draws the match statistics (Q140) from `MatchStats.rows()`. `side_panel_rects()` places a panel each side of the board, 160 to 230 pixels wide with 16 clear on both sides (`MIN_PANEL_WIDTH`, `MAX_PANEL_WIDTH`, `PANEL_GAP`), or returns `None` if either margin is too narrow. `draw_side_panels()` draws them, with the team's name and, under it, its player's (`demo_match.PLAYER_NAMES`, "Player name" for now); each panel is kept as a picture (`_side_panel()`, cached) and drawn again only when a figure, name, colour or size changes, because drawing the text took almost as long as the rest of the screen. `draw_stats_table()` fills a rectangle with the table for the break panels, shrinking the text to suit. |
| `sim_menu.py` | Draws the start menu and exposes the start button rectangle. |

## Demos

| File | Purpose |
|---|---|
| `demo_ai_flick.py` | Interactive AI tester with three menu modes. Every mode has a MENU button at the top left (ESC also returns to the menu). **SANDBOX** flicks a piece with a chosen strength; its top frame has MENU, "Distance to" and the status message. **MOVEMENT** (formerly training) has a BALL switch: without the ball it navigates a piece to a target around rectangles and moving dummies; with the ball it plays an attack toward the right-hand goal through `TurnController`. The lower frame shows MAX TOUCHES with "-" and "+" steppers without the ball, and only the active figure's touch count (FIGURE n/3) with the ball on, in MOVEMENT and ATTACK VS DEFENCE. **ATTACK VS DEFENCE** plays the three attackers and the ball against two defenders, D1 and D2, in away colours (starting on the 2-2 defensive line, draggable), who block-flick after each attacking flick; it has only the MENU, START and RESET buttons. Below them, `DefenceCounters` tallies (goals, blocked, missed, fouls, stuck, other; block-flicks, closing in, no move, illegal), counted only from `TurnController` events, kept across STARTs and cleared on RESET; the hint shows the response window while it is open; and the piece that block-flicked has a white ring until the next attacking flick (a stuck attacker's moving piece too). The scenario editor and drawing live here; game logic does not. Simulated time per frame is capped at `MAX_FRAME_SECONDS` (1/30 s), so a slow AI decision pauses the picture instead of making pieces jump. |
| `demo_match.py` | Match view (step 5.3): watch two AI players play a `sim_match.Match`. A setup screen chooses the formation for both teams (`FORMATION_CHOICES`: LINE DEFENCE, the default, or 2-2; `formation_for()`), the half length (1, 2, 5 or 15 minutes, default 2; Q53) and each team's ratings (see "Team ratings" below), and starts a match (the seed's coin toss decides the kick-off and the ends, as in a replay of the same seed; Q146). The match screen draws the pitch, the pieces as two-colour discs in the team colours with a yellow ring on the piece to play, the goalkeepers as rectangles in the same colours with a 2.5 mm border (`_draw_goalkeeper`), each team's dummy goalkeeper (a disc in its team colours with a thin ring) resting in the frame beside its own goal (`dummy_rest_position()`: 30 mm behind the goal line and 85 mm from the goal centre, home toward +Y and away toward -Y) and sliding to its spot in the net and back when it plays the ball out (`dummy_view_positions()`), the goalposts, to scale at the front corners of each goal (`_draw_goalposts`, `goalpost_circles()`), the ball, after a goal the GOAL! banner (Q93 B; `_draw_goal_banner`: a translucent dark-green band across the middle of the pitch, a quarter of its height, with yellow edges, a yellow "GOAL!" in Barlow Black and the scorer and score below, `goal_banner_text()`, "(OWN GOAL)" added for an own goal; its opacity is `goal_banner_alpha`, so it also shows in replays), the timer counting up through the match (`Match.match_clock_seconds`, Q51), the score bug with its touch indicator (Q89; `touch_indicator()` gives the team in possession and the touches its ringed piece has left from `controller.attacking_team`, `touch_counts` and `active_piece_id`, or `None` at half time and full time; replay frames carry the same fields), the period (1ST HALF, HALF TIME, 2ND HALF, FULL TIME), both overall ratings beside it if a team is not average and balanced (`ratings_label()`, "RATED 80 v 40"; a style is added, as in "RATED 50 BOLD v 50", if it fits beside the score bug), each team's statistics beside the board if the window is wide enough (Q140, `sim_stats_panel`; replay frames carry the figures of their moment), MENU, PAUSE / RESUME and RESTART buttons, and a message line (`event_message`: kick-offs, goals, time up, half time, full time, possession changes including saves, fouls, a weak defence missing its block, and the goalkeeper playing the ball out, `PLAY_OUT_MESSAGE`). At half time the match holds with a HALF TIME panel over the pitch (`half_time_rects`: the score, the statistics table and CONTINUE; SPACE or ENTER also continue; PAUSE does nothing then). At full time a FULL TIME panel in the same style (`full_time_rects`: the score, the table, REMATCH and MENU side by side) offers a rematch with the same settings (also ENTER) or a return to setup; both panels are drawn by `_draw_break_panel` (`_panel_rect`, `_panel_buttons`, `PANEL_BUTTON_LABELS`), and `draw_match` returns their buttons (`continue`, or `rematch` and `full_time_menu`). In the second half the picture is turned half a turn (`view_position` reverses X and Y), so the teams swap sides on screen. The clock follows real time (`wall_seconds`). `_new_match` turns on the half-time break and background planning, so the picture keeps going while the AI decides (step 5.4); `main()` shortens Python's thread switch interval to `THREAD_SWITCH_INTERVAL_SECONDS` (1 ms, restored on exit) so drawing gets its turn sooner, and closes the match on MENU, ESC, START, RESTART and quit. Every new match (START, RESTART, REMATCH) gets a new seed from `new_match_seed()` (1 to `MAX_MATCH_SEED`, 99 999, from the operating system's random source; `_new_match(..., seed=None)`), which seeds the flick variation (on, the match default, Q63); `seed_label()` ("Seed 48213") is drawn at the right of the lower frame and the message line ends before it. With the real-time clock the same seed gives the same toss and flick errors but not exactly the same match. The simulated step per frame is still capped at `MAX_FRAME_SECONDS` (1/30 s). SPACE pauses; ESC returns to setup and quits from there. **Replay viewer (Q79):** the setup screen also has a REPLAY SEED box (digits typed anywhere on the setup screen go into it, BACKSPACE removes one, DELETE clears it; `seed_text_after_key()`, `MAX_SEED_DIGITS` 6) and a REPLAY button (dimmed while the box is empty; ENTER also starts it), drawn by `_draw_replay_row`; it replays that seed's harness match with the formation, half length and ratings chosen above (`new_replay()`, which starts a `sim_replay.MatchRecording` on its thread). `python demo_match.py --replay SEED [--half-minutes 2] [--formation line\|2-2]` opens straight on it (`parse_arguments()`, `main(argv)`). **UNSEEDED** (a button to the right of REPLAY, or `--unseeded`, with `--exact` kept as an alias; Q93) replays the exact match instead: `exact_settings()` turns off the flick error and the coin toss (home kicks off attacking left to right), so every seed plays the same match and there is one exact match per formation, half length and pairing; `new_replay(..., exact=True)` uses `EXACT_SEED` (0), `is_exact()` tells such settings apart, and the side text reads "Unseeded match, no randomness". The replay screen draws each `ReplayFrame` with `draw_match(..., buttons=, side_text=)` (`match_button_rects(field, keys)`): MENU, PAUSE, BACK 10S, NEXT EVENT, SPEED (0.5X, 1X, 2X, 4X, wrapping round) and FROM START (`REPLAY_BUTTONS`, `replay_button_labels()`), the message for the frame shown (`replay_message()`, with "(recording...)" while playback has caught up with the recording) and "Replay seed N" at the right (`replay_side_text()`, with "(recording)" until full time). `ReplayPlayer` holds the playhead (frame and playback time), pause and speed; BACK 10S (`back()`, `REPLAY_BACK_SECONDS`; Q145) goes ten seconds back, staying paused if it was, and lets NEXT EVENT find the events gone back over; `next_flick()`, which has a key but no button, plays on and pauses one frame before the next attacking flick; NEXT EVENT jumps to just before the flick that leads to the next key event (only flicks after the previous key event count, so a second press moves on) and plays from there, waiting for the recording if the event is not recorded yet; FROM START (and the full-time panel's REMATCH, or ENTER) plays again from frame 0. Keys (`REPLAY_KEYS`, `replay_key()`): SPACE, LEFT (back), RIGHT (next flick), N, UP or + faster, DOWN or - slower, R or HOME; clicks: `replay_click()`; ESC or MENU returns to setup (the recording is stopped) with the seed still in the box. The setup layout (`setup_button_rects()`) is centred to fit 640 x 480 (`SETUP_CONTENT_HEIGHT`, `SETUP_CONTENT_WIDTH`, `SETUP_TITLE_OFFSET`): the formations and half lengths side by side, the two rows of rating bars, START, then the replay row. Draws only; all rules stay in `sim_match.py`. **Team ratings (Q136):** the setup screen has a bar for each of `BAR_COLUMNS` in a row for each team (`_draw_ratings`): `OVERALL`, which shows the average and sets all five, then each rating (`RATING_COLUMNS`), then, a little apart, each style (`STYLE_COLUMNS`, so far RISK), whose bar fills from the middle and which OVERALL leaves alone. A press or drag sets a bar to the nearest `RATING_STEP` (5), even past its ends, and the mouse wheel moves it by 1 (`_rating_change()`, using `rating_bar_at()`, `rating_from_bar()` and `with_rating()`). Every match and replay started from there uses those ratings, including RESTART and REMATCH, and they are kept on returning to setup. A RANDOM button at the end of each row (`random_team()`) picks the ratings and the style at random, and HIDE RATINGS (`hidden` in `main()`, `hide_ratings` in `draw_match`) keeps both teams' secret: bars with a question mark that cannot be moved, `HIDDEN_RATINGS_LABEL` in the upper frame and nothing in the title, until full time or SHOW RATINGS. `--home` and `--away` (read by `sim_traits.parse_ratings()`) set what it opens with. Two trial options: `--ball MM_S2` (`use_ball_friction()`: how quickly the ball slows) and `--skill weak`, `average` or `expert` (`skill_ratings()`, `SKILL_LEVELS`: 20, 50 or 100 for both teams' attack, judgement and defence; not together with `--home` or `--away`). The window title names the trial ball, and the ratings and style if a team is not average and balanced (`window_title()`), and follows the bars. |
| `demo_physics.py` | Untimed physics sandbox with an 11-a-side layout, score bug and a start menu. |
| `demo_pitch.py` | Previews the empty pitch and the match-setup piece rendering. |
| `demo_scorebug.py` | Standalone preview of the score bug and timer, with the touch indicator (home in possession, two touches left). |

## Tests

Run all tests with `python -m unittest discover -p "test_*.py"`, or four files at a
time with `bash prototype/run_suite.sh .` (about 40 seconds on LAPTOP).

| File | Covers |
|---|---|
| `test_sim_motion.py` | The physics engine: the distance and time formulas (a goalkeeper and grazing contacts included), what one contact does (the ball leaving along the line between the centres, a ball pinned against a wall coming to rest), the goal mouth, the round goalposts (in off a post, out off a post, a ball placed on or squeezed against one), a goalkeeper sliding while everything moves, and crowded boards: the frame length never changes the result, nothing overlaps, escapes or gains energy, and a clone plays out identically. |
| `test_sim_physics.py` | Boundaries, goals, possession transfers, net damping, collisions, flick strength, how far a firm flick sends the ball, the ball nudging a resting piece, the piece-contact record and world cloning; overlapping, touching and just-missing bodies; the snapshot and restore; the ordered contact log (order, the defending-touch tie-break, clearing each step, cloning); a scored ball that comes back out of the net and in again counting once; and the goal line holding a ball outside the mouth (Q103). |
| `test_sim_fouls.py` | Illegal contact, teammate contact, the ball first, a defender and the ball at the same moment, smashing and its exemptions (planned shot, goal), one displaced defender, nudges under 5 mm, defenders outside their half, and an away attack. |
| `test_sim_ai_flick.py` | Aiming and strength limits, plus the training UI's coordinate panel and rulers. |
| `test_sim_ai_brain.py` | Waypoints, contact planning, passes, setup passes, touch limits, attack direction, candidate ordering, shot aim points across the goal mouth, advance distances and the 100 mm limit, a cautious and a bold team's own limits (Q148), the block-flick cap, progress steps, bank-pass geometry (restitution, goal-area span, no own goal line, mirroring), no banked shots, long passes into space (Q95 D, `LongPassTests`: stopping short of the teammate, weakest first, only a piece on its last touch, the same at both ends), sampled flicks, and pieces as circles (millimetre clearance, exact path check, a piece beside the start, which pieces become circles, a blocked shot aim, mirroring), and the route search (candidate 5, `FindPathSpeedTests`: random boards and walled-in targets give the same paths as a copy of the old search). |
| `test_sim_variation.py` | Seeded flick variation (step 5.6): the default figures, bad settings refused (a negative close range included), the close-range aim factor (Q88 C: scaled within 100 mm, full beyond, off at 0; the controller scaling an attacking flick's aim but not its strength), errors within the limits and bell-shaped, the same seed giving the same errors, zero limits giving no error; the aim turned about the piece in millimetres and the strength scaled and capped; the controller (zero variation matching exact flicks, a seed replaying an attack, events carrying the error, varied block-flicks within their cap (the cap plus the shot-line bonus for a shot-line move near goal), a weakened kick-off falling short); the match (on by default, a seed replaying the match, another seed or none differing); and the harness (off by default, seeded with the option). |
| `test_sim_traits.py` | Team ratings: 50 giving the usual figures exactly, the ends of the scale, higher always better, the overall rating, Risk from cautious to bold (its limits, only a bold team daring or forgetting the reply, only a cautious one thinking twice, no part in the overall rating), reading them from the command line, bad ratings refused; in a match, each team's attack, block, flick error and goalkeeper using its own ratings, only a weak defence missing blocks, only a weak judgement rushing, only a weak goalkeeper stopping short, the attack taking the same shot at any goalkeeper, exact flicks staying exact, a player allowing for its own accuracy; and the harness passing them on and naming the pairing. |
| `test_sim_ai_verify.py` | Simulated outcomes, foul-before-ball detection, smashing, verified selection, the sampled fallback, the next-contact check, step-back, repeat and dead-end ranking, the shot check, the lone forward reaching the shooting area, an angled shot beating a piece on the centre line, progress measurement inside and outside the shooting area, the balanced ranking (longer safe advance first, possession safety before progress, the 100 mm limit) the exposure check with a static opposing piece, bank passes (a blocked lane kept by a setup or bank pass, bank passes reaching the receiver, not used when the lane is open, always tried with the trigger off), long passes on a last touch (Q95 D, `LongPassVerifyTests`: a forward or backward aimed pass replacing a hoof, a controlled exploratory flick kept with no pass tried, the hoof kept with the setting off, none at a kick-off, on for equal players), the planner no longer proposing flicks into an opposing piece it can see, and the defender lookahead (final-touch flag, a final touch cut off by the defender's reply, both settings off and no defenders, ranking as a dead end, the check budget), and the single-route check (Q69: the flag set only when one piece can reach the ball, the chooser checking such a flick only with the setting on, the flicker with touches left counting as a route); and the kick-off (the whole ball past the halfway line for each direction, only the taker flicking although a teammate is closer, an away kick-off toward decreasing X); and the last-resort flick (Q65: the deadlocked ball from a seed 10 match, where neither team can keep the ball but each can still play it; a ball pinned beside the keeper on the goal line, and one wedged between the keeper's back face and the goal line that only a near-grazing contact reaches (seed 5); spent pieces and the kick-off taker limiting the choice; an own goal flagged and never a legal touch; a shot ranked first past a keeper that may save it); and own goals (the seed 15 match board, ball 6.6 mm from the team's own goal line, where no chosen flick may be a simulated own goal); and the own keeper (Q96: the seed 6 board with the 2-2, where a flick rebounding off home's own keeper is refused, the chooser plays a short nudge instead, and the rebound comes back with the setting off); and the support preference (Q71: routes counted after the flick, a supported advance beating a longer lone one with the setting on, progress deciding with it off, a goal counting as supported); the one-two lookahead (Q98, `OneTwoTests`: a shorter advance with a good follow-up beating a longer one, the best kept when none has one, never preferred over a safer flick, a goal used unchecked, at most three checks, a follow-up needing a different piece on a real board, more simulations when on, off by default); and strong shots (Q97, `StrongShotTests`: stronger versions added and tried first, capped at full strength, no change without shots, a harder scoring shot chosen on a real board, on for equal players); and a remembered candidate board (candidate 5) answering the defender check exactly as a fresh simulation does, a second check simulating again. Q106: progress toward the goal-mouth centre outside the shooting area (an inward flick beats one up the wing) and a long advance ranking below a controlled one (passes exempt). Q109: the slow-siege floor (no progress nearer than 150 mm, both directions; on for equal players), the open-goal angle (an empty goal fully open, the keeper and a blocker cutting it, mirrored for away, nothing within 60 mm of the goal line, less from wide) and more open goal ranking before progress. Q107/Q108 chance-based shooting (`ChanceShotTests`: the estimate repeats and leaves the board alone, a chance of a half or more shot where today it is not, a safe move on touch 1 kept over a 25-50% shot, the last touch taking it, no estimate outside the shooting area, off by default). Q148: a long flick away from support ranking first for a bold team only, and a cautious team calling a shorter flick overhit. |
| `test_sim_ai_defence.py` | Route order (far from and near goal, the home goal for a home defender), the blocking test, lanes for a stuck attacker, a legal block within the cap that ends across its route, planning leaving the world unchanged, the closest piece moving, a blocking piece staying put, no block when out of reach, never using a route through an attacker, an illegal simulated block, the closing move (legal, within the cap, at least 10 mm nearer; aimed at the shot line even when pass lanes come first; none when every route is already blocked), near goal closing in on the shot line before a pass-lane block (and the old order with the setting off), a reachable shot line still blocked, the shot-line cap bonus turning a closing move into a block above the usual cap, pass lanes to pieces beyond 700 mm left out, a lane guard leaving its lane to block the shot line (and the old behaviour with the Q90 settings off), seed 1's 01:43 board where a piece beside the ball blocks a pass instead of one being fetched from the far end (Q139), and seed 0's 12:42 board where a piece that ends right by the ball still comes, seed 15's 01:10 board where a piece beside its keeper no longer counts as blocking the shot line and steps up outside the goal area (Q92 A, and the old pass-lane move with it off), the goal-area limit lifted for a ball inside it when that setting is on, the stuck attacker's move, and its never closing in. |
| `test_sim_ai_chances.py` | Creating chances: on two boards from real matches the flick it finds really leads to a better shot (measured again with fresh errors), the same board always gives the same choice, no change when it is off, far out or already scoring, how often a player looks, and the match decision using it; the firmest goal; `plan_team_shots()` giving the full planner's shots; and the daring shot (only a bold team, never at long odds, instead of a goal or from outside, and the match decision using it unless setting up is better). |
| `test_sim_ai_odds.py` | Playing the odds: a flick that seldom works replaced, ground counting up to the team's own limit, the same board giving the same choice, no change when it is off, good enough or a shot, and the match decision using it. Rushing: another playable flick, no odds weighed, never from average upwards, never instead of a goal, and the match decision using it. |
| `test_sim_ai_danger.py` | Reading the danger: a shot stopped that the usual block leaves on, blocks within the strength cap, the board unchanged, the usual block kept when off, unseen or harmless, the match decision using it; and `goal_speed()` agreeing with the full simulation. |
| `test_sim_ai_recovery.py` | The stuck team's move round to the ball (legal, within its cap), each team's nearest piece sent after a loose ball, a piece making way for a boxed-in ball, three real jams ending within a few turns, and getting back, which is switched off. |
| `test_sim_turns.py` | Controller outcomes, hand-over, direction, the three-touch limit, decision statistics, the recorded ball stops, fouls in play (illegal contact, teammate contact, smashing, a planned shot exempt), the defender's block-flick, an illegal block undone with touch counts reset, no legal block, the response window and moving blocker reported to views, the response switched off, and the stuck attacker with and without a move; the last-resort flick played instead of the stuck move when no flick keeps the ball, and none without a responding defence (`no_plan`); the kick-off (the taker plays the first flick once, a kick-off left in the own half losing possession with reason `kick_off`, no kick-off after an ordinary reset); and background planning (`BackgroundPlanningTests`, with a `ManualExecutor` that runs jobs only when told: the same events, board and decision counts as planning in step, including both kinds of stuck attacker; the board waiting while a plan is made; a plan dropped by a reset, and one finishing after it, never used; a real worker thread then `close()`; planning in step by default). |
| `test_demo_ai_flick.py` | The ATTACK VS DEFENCE tallies: each attack outcome and possession-loss reason in its own tally, the defender's responses (closing moves counted apart from block-flicks), and events that change nothing; and the control layout: the touch steppers only without the ball, and SANDBOX's MENU button to the left of "Distance to". |
| `test_sim_match.py` | Even line spacing, formation spots and explicit `Y` values, the line defence (one line at the shooting line, even spread, ten pieces, a legal kick-off at 300 mm and a kick-off flick from it), the kick-off spot leaving the shooting area, the away mirror, a legal kick-off for either team and each kind of violation, the coin toss (repeatable, both outcomes, used by the match, switched off), the first kick-off event, a goal followed by the conceding team's kick-off (`EARLY_GOAL_SEED`, which the goal reset and banner tests use too), half time (ends and kicker change), full time, the goal reset (`GoalResetTests`: with the slide on, pieces halfway to their spots at half the pause and exactly on them at the kick-off; by default the board left as it stopped for the 5-second pause; time up during the slide), the headless clock allowances and the wall clock, time up (no step past the half, play running out with the clock held, a ball going in afterwards not counting, a dummy flick caught by time up dropped with the dummy sliding back before half time; `TimeUpPlayOutTests`), the hand-over when the controller stops, seeded matches repeating, the match timer counting up through both halves, the half-time break (held with clock and board unchanged until `start_second_half()`, refused when not at half time; no break by default), background planning passed to the controller and `close()` repeatable, and bad settings refused; and the kick-off routine (the line defence's taker and line of three, the 2 mm gap, the 2-2 forward moved back out of the circle, the away kick-off mirrored, legal kick-offs in both formations and a second kicker in the circle reported, the first flick by the taker ending wholly in the opponent's half), and the GOAL! banner's timing (off before the goal, fading in, full until the last second of the goal pause, fading out, off at the kick-off). |
| `test_demo_match.py` | The match view's helpers: drawing each end (as is, and turned half a turn), the message line (kick-offs, goals with the score and own goals, time up, half time, full time, possession changes, fouls, illegal blocks, hand-overs, routine events kept quiet), the period label (with HALF TIME), the half-time panel and CONTINUE inside the pitch, the full-time panel with REMATCH and MENU side by side inside it, each panel's buttons drawn only at its break, the match seed (new seeds in range and varying, a given seed used and shown), the coin toss agreeing with a replay of the same seed, the match's half-time break and background planning, the formation choices (line defence first and default, 2-2, an unknown key refused), the button layout on the setup (formations beside half lengths, both rows of rating bars, START, the replay row) and match screens, the rating bars (0 to 100 in steps of 5, dragging past an end, finding the bar under the cursor, OVERALL setting all five and leaving the style, each rating drawn on its own bar, the RISK bar filling from the middle, the window title, random teams using the whole scale, hidden ratings giving nothing away until full time, the RANDOM and HIDE RATINGS buttons, and the real window loop given a click, a drag, a turn of the wheel, START and REPLAY, starting both with the ratings chosen), the seed box (digits, BACKSPACE, DELETE, other keys ignored, at most six digits), and the replay viewer on a recorded match (seed 42, 20-second halves): playback at each speed, the speed wrapping round, pause holding the frame, back ten seconds (playing or paused, to the first frame at most, and the events passed coming up again), the next-flick key stopping one frame before each flick, NEXT EVENT jumping before the play that leads to the event and a second press moving on, FROM START, the message for the frame shown, keys and buttons, drawing with the replay buttons and the full-time panel, waiting at the end of a recording still being made and making the jump once the event is recorded, the `--replay` and `--exact` (and `--unseeded`) command line, the unseeded match (its settings, seeds 0 and 5 giving byte-identical frames with home kicking off, `new_replay` ignoring the seed and labelling it), the UNSEEDED button to the right of REPLAY, the touch indicator from replay frames (3 touches left for the kick-off taker, 2 after its flick, none at full time), and the GOAL! banner in replay frames (none at the kick-off, "AWAY  0 - 1" after away's goal, drawn at 640 x 480). The failed kick-off message is among the possession changes. |
| `test_sim_scorebug.py` | The score bug's touch indicator (Q89): the pips counting down from three, clamped, an unknown side refused; without `possession` the score bug drawn byte for byte as before; the tab hanging under the score row; the triangle and lit pips at the home end on the left and mirrored for away. |
| `test_sim_stats.py` | The match statistics (Q140): what counts as a pass, a shot (planned, scored or saved, once each), a block and a foul, own goals being nobody's shot, a kick-off starting a new attack, possession shares adding up to 100 and changing on show once a minute; a whole match's figures against its own events, saves and goals; replay frames carrying the figures of their moment; the side panels clear of the board in a wide window and left out of a narrow one; every label fitting the narrowest panel; the player name; and the panels and table changing with the figures. |
| `test_sim_replay.py` | The replay recording (Q79), on seed 6 with 20-second halves: its events match `run_match` line for line with the same score and goals; frame 0 is the kick-off board (ball on the centre spot, eight pieces and two keepers, no dummies); playback time always grows and finds its frames; a frame is a copy; an unrecorded frame raises; the next-flick, next-key-event and last-flick lookups agree with the events; the goal and full time are key events and flicks are not; and a background recording stopped part way keeps its frames. |
| `test_sim_match_harness.py` | The match harness (step 5.6 part 2): the nearest-rank percentile, the clock counting up through both halves, the seed list, runs refused without seeds or jobs; a short seeded match repeating, its counts agreeing with the match and controller (goals and attack ends, saves, responses, decisions and goalkeeper play-outs), goals scaled to 30 minutes, event lines only when asked; two processes giving the same results; the report; and the command line with `--seeds` and `--events`. |
| `test_sim_goalkeeper.py` | The goalkeeper (step 5.5): the body (21 × 8 mm, 22 mm out, immovable), overlap by the rectangle rather than a circle, a straight rebound off the face and a diagonal one off a corner, the contact logged as a ball contact, a field piece stopped by it; where it goes (the middle when the ball is far, the angle bisector of the posts, central straight on, the near post covered close in, stopping at the posts) and its slide (sideways to the target, stopping short of a piece, no move without a keeper or when in place); its reaction to a shot (the wait, then the slide at its speed, never past the post, short of a piece in its way, stopping when the ball is deflected, still for a ball that is not a shot, and the AI planning with the same goalkeeper); the controller (the slide after the response with the next flick waiting, a ball into the keeper ruled a save and counted, back in place when the ball changes hands, only a weak one stopping short of its place); the planner (the keeper as a rectangle obstacle, the segment-to-box distance, a keeper blocking the next contact, an attack scoring round it); the match (keepers placed and reset at each kick-off), the harness option and the save message. |
| `test_sim_ai_play_out.py` | The goalkeeper play-out (Q73, Q75, Q76): the knock (the keeper sliding to its stop and never pushed, the ball taking its speed, refused for a body that is not a goalkeeper), the dummy (staying in its own net, kept out of the other net, removed again), the goal area (its bounds; not due while the ball moves or outside it), the planner (the seed 15 deadlock played out by the dummy with no own goal, dummy spots inside the net, a ball level with the keeper knocked with the knock switched on and played out by the dummy with it off (Q104), an own-goal knock refused, the dummy tried when every knock loses the ball, the world left unchanged), the ball behind the keeper (`BehindKeeperTests`: the zone, a fallback flick giving way to the dummy, a planned flick still first, a spot in the frame beside the net, the dummy held behind the line within the goal area), the controller (a legal flick preferred with the behind-keeper setting off, a dummy flick and a knock in play), a ball pinned between a post and the goalkeeper (`PinnedBallTests`: no flick that leaves it there is played, so it changes hands), and the match view (the dummy's resting spot in the frame, its view positions and the message). |
| `test_sim_scenarios.py` | Seed reproducibility, home and away symmetry over a short horizon, blocker placement (unchanged pieces and ball, clear of the ball, mirrored for the away team), defender placement (formation spots, unchanged pieces and ball, mirrored, the count limit), the defender report, and report content. |

## How a flick flows through the modules

1. `TurnController.update()` calls `PhysicsWorld.step()`.
2. When everything has settled, it records the ball position in `ball_stops`
   and calls `plan_verified_team_flick()` with the world, the attacking team,
   touch counts, obstacles and those earlier ball positions.
3. That asks `plan_team_flick_candidates()` for ranked `FlickPlan`s, using the
   team's `attack_direction()`. The planner returns normalized coordinates and
   does not touch the world.
4. Each candidate is simulated on a `PhysicsWorld.clone()`. Candidates that
   miss the ball, foul, hit an opposing piece, lose possession or leave no
   next contact are rejected. If no direct flick reaches the advance level,
   bank passes from `bank_pass_candidates()` are simulated and ranked with
   them. A flick that leaves a lone piece on its final
   touch inside the shooting area is kept only if a look one flick ahead finds
   a goal. If none survive, or the best is only a step back, a repeat or a dead
   end, `sample_flick_candidates()` supplies exploratory flicks, which are
   simulated and ranked the same way, with a stronger second pass when only a
   dead end remains. If the chosen flick is then an exploratory one that
   sends the ball over 200 mm, an aimed long pass from
   `long_pass_candidates()` replaces it when one is usable (Q95 D).
   `sim_ai_chances` then looks for a flick that sets up a better shot or, failing
   that, `sim_ai_odds` for one that works more often with real error, as often as the
   team's attack and judgement ratings say (half the time at 50). A weak judgement now and then
   rushes instead (`plan_rushed_flick()`). A flick that would score is swapped for the firmest one.
   If nothing survives at all and the defending team is on the pitch,
   `plan_last_resort_flick()` looks for a flick that still touches the
   ball legally (a shot first), which loses the ball in the normal way
   (Q65); only if none exists does the controller try the goalkeeper
   play-out (`plan_goalkeeper_play_out()`, when the ball rests in the
   team's own goal area: a dummy goalkeeper flick (the keeper's knock is
   off since Q104), the team
   keeping the ball if it can), and only then make the stuck attacker's
   move (a block, a piece brought round to reach the ball, or one moved out of its
   way), after which
   possession changes.
5. The controller applies the chosen plan to the real world with
   `flick_toward_target()`, which calls `PhysicsWorld.flick()`, and starts a
   `FoulTracker`. With flick variation on (the match), the target and
   strength first get the flick's seeded error, sized by the team's accuracy
   rating (`sim_variation.apply_flick_error()`).
6. Physics runs, and the defending goalkeeper slides toward a shot. The controller reads `last_ball_contacts`, the contact log,
   `last_goal` and `possession` to detect a pass, a foul, a goal or a lost
   ball, and updates touch counts.
7. If the attack goes on and the defending team has field pieces, the
   response window follows. A weak defence sometimes misses it. Otherwise
   `plan_defender_block()` chooses a block-flick
   (or a closing move when no route can be reached), which `sim_ai_danger` may
   swap near goal for one that leaves less danger, the controller
   applies it, lets it settle and keeps or undoes it. Then the defending
   goalkeeper slides to its position (`plan_goalkeeper_move()`), or short of it if it is weak,
   before the next attacking flick.
8. The controller returns `TurnEvent`s. A demo turns them into messages; the
   scenario harness turns them into results and decision statistics.
   In the match view, `demo_match.event_message()` turns the match's
   events into its message line.
9. In a match, `Match.update()` wraps those events, hands the attack over
   as possession changes, and adds the match level: each kick-off places
   the taker behind the ball and tells the controller, so step 2 plans
   only the taker's flicks that carry the whole ball into the opponent's
   half and step 6 rules a kick-off that falls short; after a goal the
   board is reset for the conceding team's kick-off, and the clock ends
   each half with time up, play running out, then half time or full
   time. `sim_match_harness` plays many seeded matches this way and
   counts their events, and `sim_replay` records one of them frame by
   frame for the match view's replay viewer.

## Check scripts

In [prototype/](prototype/), each with its usage at the top. They are not part of the
simulator.

| Script | What it does |
|---|---|
| `run_suite.sh` | Runs a whole test suite, four test files at a time |
| `pairing.py` | Plays one set of ratings and styles against another (such as `risk=100` against `50`), both ways round: the share of the points, the winning margin, how attacks ended, how fast goals crossed the line and the longest run of stuck attacks. It can also change a setting for the run |
| `seed_catalogue.py` | Lists what happens in each seed, for `AI_SEEDS.md` |
| `compare_ball.py` | Plays many short matches with a setting changed, and shows the totals side by side |
| `full_matches.py` | Plays full 30-minute matches. Confirm changes to play here, because short matches understate scoring |
| `compare_versions.py` | Plays full matches in this version and the archived one, measured the same way |
| `goal_speeds.py` | How fast the ball crosses the line for each goal, so that none trickle in |
| `goals_from.py` | Where goals begin, and which go in off a post |
| `odds.py` | Replays the AI's own choices with real flick error, to show how often they work |
| `ball_pushes.py` | How far the ball pushes the resting pieces it hits |
| `check_live_vs_plan.py` | Checks that live flicks end where the AI simulated them |
| `check_reference.py`, `check_engine.py` | Compare the engine with a very fine run of the archived one |
| `check_posts.py` | Compares the round goalposts with a separate simulation |
| `try_set.py`, `sum_runs.py` | Try a setting over many matches, and total the results |
| `video_track.py`, `video_roll.py` | Measure the ball in a video (these need OpenCV) |

## The archive

`archive/original/` is the simulator as it was before the new physics engine, with its
tests, rules, module guide and seed list. It still runs, and shares only the fonts in
`assets/` with the main version:

- Watch a seed: `python archive/original/demo_match.py --replay 18`. The window title
  says "(archived)".
- Run its tests: `bash prototype/run_suite.sh archive/original`.

`archive/OFFSHOOT.md` records how the new version differed and how it was measured, and
`archive/prototype/` holds the engine's first prototypes. Leave the archive as it is.

## Planned work

See the implementation status in the rules file and the plan in `AI_NOTES.md`.

Other files: `CLAUDE.md` (instructions for Claude Code), `AI_NOTES.md`
(handover and plan), `AI_QUERIES.md` (design questions and answers),
`NOTES.md` (drill ideas), `USER_NOTES.md` (the user's own notes),
`SCENARIO_TEMPLATE.md` (recording failing scenarios), `AI_SEEDS.md` (what
happens in each seed), `IMPROVEMENT_PLAN.md` (the plan for the new engine, now
done), `TRAITS_PLAN.md` (the current plan, for the player traits), and the
`*.bat` helpers for git.
