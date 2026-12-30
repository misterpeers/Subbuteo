# AI and simulation questions

This file collects decisions that are not settled by the current rules. Answer
questions in any order, one at a time or several at once. Refer to each item by
its ID.

## How to respond

Replace `Your response` under a question with your decision. You can choose an
option, provide a different rule, or write `TBD` to leave it open for now.
Where a question asks for measurements or conditions, include the units or
trigger when known. For example:

```text
Q1: Use surface-to-surface contact; the pieces collide when their bases overlap.
Q2: TBD
```

## Needs your input

Status as of the latest session. "Answered" means your decision is recorded and
no action is needed from you. "Open" means the work cannot settle it without
you. The last column says what is waiting on each one.

| ID | Topic | Status | Waiting on it |
|---|---|---|---|
| Q1 | Contact geometry, goalkeeper rectangle | Answered; your follow-up question is answered below | Goalkeeper work |
| Q2 | Ball motion, spin and curl | Answered | Nothing |
| Q3 | Simultaneous events | Answered in principle; tie-break is Q12 | Time-of-contact ordering |
| Q4 | Goalkeeper saves | Answered | Nothing (placeholder) |
| Q5 | Teammate contact and fouls | Answered | Nothing |
| Q6 | Clear shooting and passing lanes | Answered: simulate and see, for now | Nothing |
| Q7 | Bank passes (originally "bank shots") | Answered: only when no direct pass works; more with higher intelligence (traits stage, T1); no bank shots (Q31); bank passes built in step 3.4 | Traits stage (T1) |
| Q8 | Setup-pass validity | Answered; optional numeric rule is Q20 | Nothing |
| Q9 | Block-flick timing | Answered; strength cap is Q15 and skipping is Q14 | Defenders |
| Q10 | Formation Y-coordinates | Answered: even spacing, for now | Nothing |
| Q11 | Goalkeeper collision thickness | Answered: 8 mm, matching the drawing | Nothing (used in step 5.5) |
| Q12 | Same-time-of-contact tie-break | Answered: defending piece wins | Nothing |
| Q13 | Defenders near the goal and shooting area | Answered: outside scoring areas at kick-off, anywhere during play; follow-up Q24 | Nothing |
| Q14 | Defender skipping a move on purpose | Answered: an intelligence trait, 0 to 1; skipping is a smart choice; follow-up Q25 | Nothing |
| Q15 | Strength cap for a block-flick | Answered: context-based, option A in Q22 | Nothing |
| Q16 | What counts as "displacing" defenders (smashing) | Answered: 5 mm, for now | Nothing |
| Q17 | No-move fallback, repositioning and runaway attacks | Answered (part 2 settled by Q21) | Nothing |
| Q18 | How match time advances | Answered: real time | Nothing |
| Q19 | Squad size and formation for the first full match | Answered: 5-a-side, 2-2 (Q23) | Nothing |
| Q20 | Numeric rule for a setup pass | Closed: no numeric rule (2026-12-03) | Nothing |
| Q21 | What a stuck attacker may do in a match | Answered: a block-flick move, then possession changes | Nothing |
| Q22 | How a context-based block-flick cap works | Answered: option A; prefer the piece closest to the ball | Nothing |
| Q23 | Which 5-a-side formation for the first match | Answered: 2-2 for both teams, for now | Nothing |
| Q24 | Defender placement in drills and at the goal | Answered: anywhere in the editor; pieces never enter the net | Nothing |
| Q25 | How intelligence decides whether to move | Answered for the traits stage; point 2 continues in Q27 | Traits stage |
| Q26 | A risk trait for the step 3 longer-move setting | Answered: yes, at the traits stage (T2); step 3 uses one fixed rule | Nothing |
| Q27 | Step 4 defenders without traits: when to skip | Answered: never skip until traits exist | Nothing |
| Q28 | A defender that always moves: edge cases | Answered: block the next route with another piece; no move only if no legal block | Nothing |
| Q29 | When should an advance move the ball further? | Answered: a standard balanced style; styles later; guard against defenders getting between (Q30) | Nothing |
| Q30 | The balanced advance rule | Answered: as proposed, possession first, progress up to 100 mm | Nothing |
| Q31 | Bank shots and bank passes (revises Q7) | Answered in session: no bank shots; bank passes allowed; accidental rebounds allowed | Nothing |
| Q32 | Build step 3.5 (pieces as circles in the planner) now or after the defenders | Answered: B; re-measured with defenders, then built (Q41) | Nothing |
| Q33 | Step 3.6 measured: build it, replace it with a physics speed-up, or skip | Answered: B, physics speed-up in place of 3.6, then step 4 | Nothing |
| Q34 | Demo mode names; where the ball attack drill goes | Answered: SANDBOX, MOVEMENT (keeps the BALL switch), ATTACK VS DEFENCE (defender drill only) | Nothing |
| Q35 | Is the 0.10 s window enforced on AI decision time? | Answered: not enforced while players are equal; measured and reported | Nothing |
| Q36 | What is put back after an illegal block-flick | Answered: every piece and the ball | Nothing |
| Q37 | Which flicks count as a shot for the smashing foul | Answered: planned shots and flicks that score | Nothing |
| Q38 | Margin for "near the shooting area" | Answered: 100 mm (380 mm from the goal line), to tune | Nothing |
| Q39 | Which attacking piece is "uncontrolled" | Answered: all but the last toucher, nearest first | Nothing |
| Q40 | Block-flick cap: keep 20% to 60% or raise it | Answered: keep 20% to 60%; compared again after 3.5, same picture | Nothing |
| Q41 | Build step 3.5 now (planner sees pieces) | Answered: yes, now | Nothing |
| Q42 | Defender that cannot reach a route: move part of the way? | Answered: B, close in; measure and report before keeping | Step 4.8 |
| Q43 | Keep the closing move (Q42 B)? | Answered: A, keep as built | Nothing |
| Q44 | Stuck attackers: anticipate the defender's block-flick? | Answered: A, linked to intelligence (T1); built and kept | Traits stage (T1) |
| Q45 | Target scoring rate for a full match | Answered: realistic; 2 to 8 goals per 30-minute match is a guide, not a requirement (2026-12-05) | Step 5 tuning |
| Q46 | How the match harness counts thinking time | Answered: A, fixed allowance per decision | Nothing |
| Q47 | Keep the demo modes once a match exists | Answered: keep all three | Nothing |
| Q48 | Kick-off conventions (who kicks off, changing ends) | Answered: coin toss in the full match, home first in the demo match; conceding team restarts; ends change at half time | Nothing |
| Q49 | Kick-off positions inside the shooting area | Answered: A, moved out to 20 mm beyond the shooting line | Nothing |
| Q50 | Time running out mid-flick | Answered: C, play out to rest, clock held, nothing counts | Nothing |
| Q51 | How the match timer counts | Answered: A, count up 00:00 to 30:00 | Nothing (used in 5.3) |
| Q52 | Seeded variation in how flicks are carried out | Answered: A, first part of 5.6, both equal players | Step 5.6 |
| Q53 | Demo match length | Answered: default (1, 2, 5 or 15 min halves, default 2) | Nothing |
| Q54 | Full match formation: line defence or 2-2 | Answered: A and C, line defence default now, team choice later | Nothing |
| Q55 | The kick-off routine (designated taker, ball into the opponent's half) | Answered: all six defaults (official FISTF rules); built 2026-12-03 | Nothing |
| Q56 | The 2-2's other forward at the kick-off (would be inside the circle) | Answered: A, moved straight back to just outside the circle | Nothing |
| Q57 | When the goalkeeper moves | Answered: A, with every response, as well as the field block-flick; to review | Nothing (used in step 5.5) |
| Q58 | How the goalkeeper moves, and how far | Answered: defaults (sideways at 22 mm, ±109.5 mm, slides about 300 mm/s touching nothing); range now ±49.5 mm (Q66) | Nothing (used in step 5.5) |
| Q59 | Does the goalkeeper ever play the ball on? | Answered: defaults (never flicks; saves counted, no fourth-save rule); dummy keeper noted for later | Nothing (used in step 5.5) |
| Q60 | Goalkeeper position: goal centre line or angle bisector | Answered: A, angle bisector; built 2026-12-04 | Nothing |
| Q61 | Shape and size of the flick error | Answered: A, bell-shaped, ±1° and ±3% as limits | Step 5.6 part 1 |
| Q62 | Which flicks vary (block-flicks, stuck moves, kick-off, goalkeeper) | Answered: defaults (all real flicks, capped; keeper slide and AI checks exact) | Step 5.6 part 1 |
| Q63 | Where variation is on, and the match view's seed | Answered: defaults (on in the match and view; off in harness and AI tester; new seed shown per match) | Step 5.6 part 1 |
| Q64 | Should the attacker shoot when simulation predicts a save? | Answered: A now; count saveable shots when stuck; B in tuning if many; C at traits | Step 5.6 tuning (part 3); traits stage |
| Q65 | A deadlocked ball: every flick gives it away, so both sides keep making stuck moves | Answered: A, last-resort flick; built 2026-12-05 | Nothing |
| Q66 | Goalkeeper goes past the posts: how far may it slide? | Answered: A, outer edge stops at the post; built 2026-12-07 | Nothing |
| Q67 | The match harness: command, defaults and report | Answered: all four defaults | Step 5.6 part 2 |
| Q68 | Block-flick cap: raise it to stop the defence being bypassed? | Answered: B, 30% to 70%; built 2026-12-07 | Nothing |
| Q69 | Stuck attacks: widen the attacker's lookahead for the defender's block? | Answered: A; built and kept 2026-12-07 | Traits stage (T1) |
| Q70 | League season: how many matches make one event between two teams? | Open | Later season/league work (not scheduled) |
| Q71 | Stuck attacks: keep a second piece in support? | Answered: A; built and measured, see Q72 | Step 5.6 tuning (part 3); traits (T9 long ball) |
| Q72 | The support preference did not help: keep it on? | Answered: A, switched off, code kept | Traits (T9) |
| Q73 | Ball resting on the goal line in the goal mouth: both teams stuck | Answered: A, with the real goalkeeper; details in Q75 | Q75 |
| Q74 | Move tuning to 11-a-side (10 outfield pieces)? | Answered: A, 5-a-side now, 11-a-side later | Later 11-a-side step |
| Q75 | How the goalkeeper plays a ball stuck at its goal line | Answered: C with A; dummy rests beside the goal (look A); built 2026-12-09 | Nothing |
| Q76 | Play-out: try the dummy when no knock keeps the ball? | Answered: A; built 2026-12-09 | Nothing |
| Q77 | Flick error size for equal players (tuning candidate 1) | Answered: A, 1.5 deg and 4.5%, on condition attacks are not nerfed; built 2026-12-10 | Traits T3, T4 |
| Q78 | Shot-line blocking near goal: which change to measure (tuning candidate 2) | Answered: measure A, B and D; C only if needed | Step 5.6 tuning, candidate 2 |
| Q79 | A seeded match replay viewer (from your note) | Answered: B, build after candidate 2 | After candidate 2 |
| Q80 | Session start and end checks: keep all twelve runs? | Answered: A; `CLAUDE.md` updated | Nothing |
| Q81 | Q78 measured: keep shot line first near goal (A)? | Answered: B; A built 2026-12-10, C being measured | Candidate 2 |
| Q82 | Shot-line cap bonus near goal (C): keep +10, +20 or none? | Answered: A, +10 built 2026-12-10 | Nothing |
| Q83 | Closing-move gain (tuning candidate 3): keep 10 mm or raise it? | Answered: C (traced), then D, keep 10 mm | Nothing |
| Q84 | The flick delay (tuning candidate 4, pace only): keep 1 s or slow the game? | Answered: B, 2 s; built 2026-12-11; goal pause in Q86 | Nothing |
| Q85 | Missed flicks from a piece right next to the ball (razor-thin cuts) | Answered: A, measured (see Q87); distance idea at traits (T3) | Q87 |
| Q86 | How long a pause after a goal (and slide the pieces back in the view?) | Answered: 5 s now; 10 s with the slide parked until fully tuned | Later (the slide) |
| Q87 | Razor-thin cuts: the 16 mm limit cost goals; try a distance-based margin instead? | Answered: A, measured: not kept (cost a quarter of the goals) | Q88 |
| Q88 | What to do about the misses now: traits, a narrow mark, or a smaller error close in | Answered (session): C; measured, built and kept 2026-12-11 | Nothing (traits T3 later) |
| Q89 | Touch count on the score bug: what to show and where | Answered (session): D reversed, pips show touches left; built 2026-12-12 | Nothing |
| Q90 | A defender held on a pass lane while the shot line is open (exact match, 01:00) | Answered: C; measured on 120 seeds and kept 2026-12-12 | Nothing |
| Q91 | Team logos: a logo studio and a logo spec others can recreate | Answered: deferred until the simulator is built and teams are developed | Later team development |
| Q92 | Shot-line blocks parked in front of the goalkeeper (seed 15, EXACT) | Answered: A alone, measured on 120 seeds and kept 2026-12-13 | Nothing |
| Q93 | Rename EXACT to UNSEEDED, and a GOAL! overlay (your notes) | Answered: (1) agreed, (2) B banner; both built 2026-12-13 | Nothing |
| Q94 | "Lone wolf" attacks: attack in pairs, one flick each (your notes, 2026-12-15) | Answered: A, B, D not kept; C measured 2026-12-16 (Q98), not kept | Nothing |
| Q95 | Flicks that look too hard (your notes, seeds 1, 2, 5) | Answered: D, narrowed to replace only hoofs; kept 2026-12-21 | Nothing |
| Q96 | A flick played off the team's own goalkeeper (seed 6, 2-2, own goal at 01:50) | Answered: never; built and kept 2026-12-15 | Nothing |
| Q97 | Shots trickle into the net: review shot speed (your request) | Answered: A, confirmed on 120 seeds and kept 2026-12-16 | Nothing |
| Q98 | The one-two lookahead (Q94 C): design to agree before building | Answered: A; measured 2026-12-16, not kept (code kept, switched off) | Traits stage (T1) |
| Q99 | Let the dummy goalkeeper play out any ball resting behind the rod keeper? (your note on seed 8) | Answered: suggested default (1 yes, 2 yes, 3 as written), reviewed after tracing seed 8 | Candidate 6 |
| Q100 | Decision time: stop at the exact speed-ups, or try ones that change play? (candidate 5) | Answered: A, stop; revisit at 11-a-side | 11-a-side step |
| Q101 | Q99 build: when the dummy's play-out beats the team's field flick | Answered: A (in session) | Candidate 6 (Q99 build) |
| Q102 | The dummy play-out behind the keeper, measured: keep it? | Answered: A, kept 2026-12-17 (confirmed on 120 seeds) | Nothing |
| Q103 | Candidate 6 traced: illegal block-flicks and the ball squeezed past the goal line | Answered: B; wall fix kept 2026-12-18 (confirmed on 120 seeds) | Nothing |
| Q104 | The expert's goalkeeper spec: what to adopt (knock, dummy swap, walls) | Answered: C, walls kept; knock removed 2026-12-18 | Full swap later |
| Q105 | Stuck attacks after lone runs: what to do (candidate 6, last item) | Answered: C, confirmed 2026-12-21 | Nothing |
| Q106 | Your replay notes: hard flicks, play drifting to the corners, a "miss" in the shooting area | Answered: C; A + B kept 2026-12-18 | Q95, Q105 |
| Q107 | Shoot more: take shots the keeper may save (Q64 C brought forward?) | Answered: A; built and measured 2026-12-20, not kept (Q108) | Nothing |
| Q108 | Chance-based shooting (Q107 A): where a likely-save shot ranks, and the figures to measure | Answered: B built and measured; not kept (C), code stays off | Traits (T1, T2, T8) |
| Q109 | Goals from around the 6-yard box (dull to watch) | Answered: A + refined B kept 2026-12-20 | Nothing (tap-ins after a mistake left for later) |
| Q110 | Quick goals after a team loses the ball at its own goal (tap-ins after a mistake) | Answered: A, leave it | Nothing |
| Q111 | Which stage comes next (the 5-a-side tuning list is finished) | Answered: parked while the offshoot was built; now part of Q135 | Q135 |
| Q112 | A defending centre forward inside the centre circle at kick-off (4-3-3, W-M, other lone forwards) | Answered: A, moved straight back as in Q56; not built yet | First use of those formations |
| Q113 | Approve the improvement plan (`IMPROVEMENT_PLAN.md`) and its order | Answered (session): take it forward as an offshoot, original kept | Nothing |
| Q114 | May the goalkeeper move while a shot is in flight? | Answered: A, along its rod after a 0.10 s reaction | Offshoot phase 4 |
| Q115 | A support flick: may an attacker move a piece off the ball? | Answered: E, left out for now 2026-12-24 | Perhaps 11-a-side |
| Q116 | Measure how your real ball and pieces slow down | Answered: A and B; ball measured from your video, about 270 mm/s² | Offshoot phase 3 |
| Q117 | Round goalposts in the offshoot | Answered: A; built, measured and kept (Q120) | Nothing |
| Q118 | Phase 3, ball feel: go ahead as planned? | Answered: A, both suggestions; built and measured, see Q119 | Nothing |
| Q119 | Which ball figure? (900, 600, 450 or 270) | Answered: 450; built 2026-12-22 | Nothing |
| Q120 | Keep the round goalposts? | Answered: A, kept, and drawn in the match view | Nothing |
| Q121 | How the goalkeeper reacts to a shot (phase 4 plan) | Answered: C; built and measured, see Q122 | Nothing |
| Q122 | Which reacting goalkeeper? (phase 4 measured) | Answered: A, 0.15 seconds from the strike; built 2026-12-22 | Nothing |
| Q123 | How to build phase 5, the AI that plays the odds | Answered: A, step by step, after the lighter pieces | Offshoot phase 5 |
| Q124 | Lighter pieces, so the ball nudges them (your note) | Answered: A, first; about 2.1 g; measured, see Q125 | Nothing |
| Q125 | Which piece weight, and how quick a goalkeeper? (phase 4b measured) | Answered: A, 2.1 g and 0.25 seconds; built 2026-12-22 | Nothing |
| Q126 | A goalkeeper left out of place when the ball changes hands (your note on seed 9674) | Answered: A, fixed in the offshoot 2026-12-23 | Nothing |
| Q127 | Phase 5: create chances first, or play the odds first? | Answered: A, create chances first | Offshoot phase 5 |
| Q128 | Create chances measured: keep it? (phase 5) | Answered: A, kept 2026-12-23; the quicker goalkeeper is Q129 | Nothing |
| Q129 | The quicker goalkeeper measured, and how sharp an average player is | Answered: goalkeeper stays at 0.25 seconds; an average player spots half the chances | Nothing |
| Q130 | Play the odds measured: keep half, and what next? | Answered: A, kept at half; smarter defending next | Nothing |
| Q131 | Smarter defending measured: keep half, and what next? | Answered: A, kept at half; getting back next | Offshoot phase 5 |
| Q132 | The jam and getting back measured: what to keep? | Answered: A, the jam cure kept; getting back switched off | Nothing |
| Q133 | The pass strength, and a better jam cure: keep both? | Answered: A, both kept 2026-12-24 | Nothing |
| Q134 | Phase 7: which version carries on? | Answered: A, the offshoot; the original archived 2026-12-24 | Nothing |
| Q135 | What comes next, now that the new version is in place? | Answered: C, fine-tune the traits first; seasons are long term | Nothing |
| Q136 | Which traits to build (`TRAITS_PLAN.md`) | Answered: A, five ratings and three styles | Traits, step 2 |
| Q137 | How often should the better team win? | Answered: B, 70% of the points for a 75 against a 50 | Traits, step 4 |
| Q138 | A weak defence still defends well: should it sometimes miss its block? | Answered: A; built 2026-12-27, one block in ten missed at 0 | Nothing |
| Q139 | Near goal, a defender sometimes fetches a piece from far away (your note on seed 1) | Answered: A, the narrow version; built 2026-12-29 | Nothing |
| Q140 | Match statistics: side panels and a table at the breaks (your note) | Answered: A, as drafted; built 2026-12-29 | Nothing |
| Q141 | Should the statistics count defensive flicks? (your note) | Answered: B, an Attacks stopped row; built 2026-12-29 | Nothing |
| Q142 | Attack measured: keep it as it is? | Answered: A, kept 2026-12-29 | Nothing |
| Q143 | Judgement measured: should a weak one play worse? | Answered: A, a weak one sometimes rushes; built 2026-12-29 | Nothing |
| Q144 | A loose ball nobody goes to fetch | Answered: A, each team's nearest piece goes; built 2026-12-30 | Nothing |
| Q145 | Rewinding a match (your note) | Answered: A, BACK 10S in the replay viewer; built 2026-12-30 | Nothing |
| Q146 | Should START toss a coin for the kick-off? (your question) | Answered: A; built 2026-12-30 | Nothing |
| Q147 | Balancing: how strong should the ratings be, now whole teams are measured? | Answered: A, with about 95% of the points for a 100 | Traits, step 4 |
| Q148 | The Risk style: should every team break faster, or only bold ones? | Answered: A, only bold teams; built 2026-12-30 | Nothing |
| T1 to T15, G1 to G4 | Player traits log | Settled by Q136; kept for the details | Traits |

Open: Q70, for later league work.

## Questions

### Q1 — Contact and collision geometry

What counts as contact between the ball and a player piece, or between two
pieces? Should collision checks use their physical shapes and radii (the ball
radius is 11 mm and the player-piece base radius is 9.25 mm), or another
definition?

**Your response: Q1: Radii is fine, no adjustment is required. Rectangle is correct for the goalkeeper,
what impact does this have on collisions/physics?**

> **AI note (answering your follow-up):** The ball and player pieces are
> circles, so they use a simple distance check. A rectangular goalkeeper needs
> a circle-against-rectangle check instead: find the nearest point on the
> rectangle to the circle's center and rebound along that direction. A hit on
> the front face rebounds straight back, and a hit near a corner rebounds
> diagonally. The goalkeeper is not flicked, so it would not need spin or
> rotation. It slides along its rod across the pitch width and stays inside
> the goal area. Today the goalkeeper is still a circle that does not move.
> The one open choice is the rectangle's thickness, see Q11.

### Q2 — Ball motion and settling

What should slow the ball and determine when it has stopped (for example,
rolling friction and a velocity threshold)? Should spin or curve be simulated
now, or treated as a later enhancement?

**Your response: Q2: No adjustment is required. Spin and curls will be implemented later.** 

### Q3 — Simultaneous events

If a single physics step could count as more than one event—for example, a goal
and a figure collision, or contact with multiple figures—which event takes
precedence? If there is no special precedence, should the simulator resolve
events in their actual time-of-contact order?

**Your response: Q3: Yes, time-of-contact. Add a placeholder to the rules to be 
implemented later.** 

> **AI note:** Not implemented yet. Contacts are still recorded per step as
> sets, so which one happened first is unknown within a step. Q12 asks for the
> tie-break.

### Q4 — Goalkeeper saves

What makes a ball contact a goalkeeper save: any collision with the goalkeeper,
or only contact while the ball is in a specified area or direction? Does a save
count as one of the goalkeeper's three consecutive touches, and what event
resets that count?

**Your response: Q4: Any collision with the goalkeeper. A save does count as a touch, the goalkeepers 
touch count resets the same way as other player pieces; contact with any other player piece. 
Goalkeeper behaviour is not currently incorporated.
Add as a placeholder for now.** 

### Q5 — Flicking-piece movement and teammate contact

Can a flicking piece collide with or move a teammate while approaching the
ball? If so, is that legal, and can the teammate's movement affect possession
or touch counts?

**Your response: Q5: No, an attacking player piece can not collide with anything before making contact with
the ball, after contact with the ball collisions with other pieces is allowed. The sanction for an attacker hitting a teammate before reaching the ball is a change of possession to the opposing team. 
A defender must not touch the ball or an opposing
player's player piece at all. Once the moving ball (hit by the attacker) hits a stationary or moving defending figure (or the goalkeeper), the defender immediately becomes the new attacker and takes over play.** 

### Q6 — Clear shooting and passing lanes

How should the AI decide that a shot or pass has a clear path? Should it test
the ball's full path against the physical footprints of figures and the
goalkeeper, including any expected wall rebounds, or use another rule?

**Your response: Let's go with the below proposal for now and see how it works.** 

> **Current state:** The attacker no longer relies on a geometric lane test
> alone. Each candidate flick is simulated on a copy of the world with the real
> physics, so it already accounts for the footprints of every piece and for
> wall rebounds, and it rejects any flick that hits another piece before the
> ball or loses possession. The geometric planner still assumes straight
> paths when it proposes flicks. **Decision needed:** is "simulate it and see"
> acceptable as the rule, or do you want an explicit lane rule written down
> (for example, a minimum clearance in millimetres from other pieces)? The same
> choice applies to the defender, which will use the same check.

### Q7 — Bank shots

When should the attacker consider a bank shot, and how should it choose one?
For example, should it compare predicted rebound paths against direct shots and
passes, or only use a bank shot when a direct route is blocked?

**Your response: I agree with the suggested default.** 

> **AI note:** Recorded: the planner proposes bank shots and bank passes only
> when no direct shot or pass survives simulation.

> **AI note (answering your question):** Yes. A bank shot is a shot or pass
> that deliberately rebounds off a boundary wall (a touchline or a goal line
> outside the goal mouth) on its way to the goal or to a teammate, like a
> cushion shot in snooker. **Still to decide:** should the planner propose them
> on purpose, and if so only when the direct route is blocked, or compared with
> direct shots and passes every time? Suggested default: only when no direct
> shot or pass survives simulation.

> **Current state:** The planner does not propose bank shots on purpose. The
> exploratory flicks can produce a rebound by accident, and simulation would
> accept it if the result is good. **Decision needed:** should bank shots be a
> deliberate option, and if so, only when the direct route is blocked, or
> compared with direct shots whenever both are available?

**Additional response: In line with incorporating an intelligence trait to the AI player I would expect a player with high intelligence to try bank shots more over a player with lower intelligence.**

> **AI note (2026-11-27):** Revised by Q31: deliberate bank **shots** on
> goal are not allowed; bank **passes** are, under the rule above.

> **AI note:** Recorded for the player traits stage (see T1 under "Player
> traits (later stage)"). No code needs changing now: bank shots are not built
> yet. Step 3 builds them for equal AI players under the rule above (only when
> no direct shot or pass survives simulation), with that trigger kept as one
> named setting so a trait can widen it later.

### Q8 — Setup-pass validity

What makes a setup pass distinct from an ordinary short pass? Must it travel a
minimum distance or create a clear next contact for a different friendly piece,
or are those tactical goals rather than strict validity conditions?

**Your response: Q8: A setup pass is typically used on a player piece's last flick and is
primarily used to touch the ball and ensure they move out of the way of the ball to allow
the next player piece a clear route. Last flick doesn't always mean third flick, a player may decide to change 
player pieces before reaching the three flick cap. An ordinary pass is used to move up the pitch, whereas 
as setup pass is used to set up play with another player piece, it is used when either a player piece is on their final touch
or they are in a position where they cannot make an ordinary pass. ** 

> **Current state:** Implemented as a short third-touch nudge (15 or 30 mm of
> ball movement) that leaves another piece a clear next contact. No numeric
> rule is enforced beyond that. See Q20 if you want one.

### Q9 — Defensive block-flick timing

At what point after an attacking flick does the defender make the block-flick:
after the ball has fully stopped, or at another point in the turn? Does the
block-flicked piece remain where it ends for subsequent play?

**Your response: Q9: Retain current set up, block-flick happening after the attack settles. There is no set wait time in
official Subbuteo but for the purposes of the simulation I am incorporating a 0.10 second period between attacking plays. The 
defender should use this time to make their move.
To clarify the 0.10 seconds is a pause between attacking plays, but the defender is able to move one player piece during this time.
If they don't make a move the play countines as normal, though I wouldn't expect to see it in a simulator unless its a forced trait of
a lower skilled team for example.** 

> **Current state:** Not implemented yet. The agreed design is that the
> block-flick is a real flick, resolved until everything stops, and then
> checked for legality. Because 0.10 seconds is too short for a flick to
> finish, I treat it as the time the defender has to decide, not the time the
> movement takes. The block-flicked piece stays where it ends. Q14 asks how a
> weaker team skips a move, and Q15 how hard a block-flick may be.

### Q10 — Formation Y-coordinates

How should the unspecified Y-coordinates and spacing in the formation
templates be chosen? Should unspecified lines use even spacing across the pitch,
or do you want to specify positions for each squad and formation?

**Your response: Lets go with even spacing for now and see how it works.** 

### Q11 — Goalkeeper collision thickness

The goalkeeper is a rectangle. Its width across the pitch is 21 mm. Its
thickness along the pitch length is undecided: the reference is 6 mm, and the
drawing uses 8 mm as a visual compromise. Which should the collision shape use?

**Your response: Please elaborate on what you're asking as I'm not quite sure.** 

> **AI note (2026-12-03, answering your question):** The goalkeeper will
> collide as a rectangle (Q1). Its width across the pitch is settled at
> 21 mm. The open choice is how **deep** that rectangle is, measured
> along the pitch from its front face to its back face:
>
> - **6 mm**: the reference thickness of a real goalkeeper figure.
> - **8 mm**: the thickness it is **drawn** at today (chosen so it shows
>   up clearly on screen).
>
> In play the difference is small: centred 22 mm from the goal line, an
> 8 mm keeper's front face is 1 mm further out than a 6 mm one, and its
> sides are 2 mm longer, so a ball skimming past a corner touches it
> slightly more often. The visible point is that with 6 mm, a ball can
> look as if it touched the drawn keeper's edge but pass by, because the
> drawing is 1 mm bigger on each face than the collision shape.
>
> Suggested default: **8 mm**, so what you see is exactly what the ball
> hits. Reply with 6 mm, 8 mm, or "default".

**Your response: Use 8mm default.** 

> **AI note (2026-12-03):** Recorded: the goalkeeper's collision
> rectangle is 21 mm across the pitch and 8 mm deep along it, the same
> as its drawing. Used when the goalkeeper is built (step 5.5). The
> rules were updated for it at your request on 2026-12-03.

### Q12 — Same-time-of-contact tie-break

You chose time-of-contact order for simultaneous events (Q3). If two events
happen at exactly the same moment, which wins? For example, the ball reaches
the goal line at the same instant a defender touches it. Options: a goal always
wins; a defender touch always wins; or the order they appear in the list of
pieces.

**Your response: Lets try prioritising a defending player piece, that seems most fair.** 

> **AI note:** Recorded. When the ball touches a defending piece in the same
> instant as another event (for example reaching the goal line), the defending
> touch wins. Applies once the ordered contact log exists (step 4).

### Q13 — Defenders near the goal and in the shooting area

There is no goalkeeper in training yet. In the first defender drill, may a
defender stand inside the shooting area or in front of the goal mouth? If so,
may it fully block the mouth? The suggested default is yes, anywhere on the
pitch except overlapping another piece, so the drill shows whether the attacker
can still find a lane.

**Your response: If by this you mean from "kick off" then no, all pieces must be outside their respective scoring areas, in linw with their formations. However, during play a defending player piece can go wherever on the pitch it needs to.** 

> **AI note:** Recorded. At kick-off every field piece stays outside the
> scoring areas, in its formation (this already matches the rules). During
> play a defending piece may go anywhere, including the shooting area and in
> front of the goal mouth. Two small follow-ups are in Q24.

### Q14 — A defender skipping a move on purpose

You mentioned that a lower-skilled team might not use its block-flick. How
should this be set? For example, a skill value per team from 0 to 1 giving the
chance of skipping each response, or a fixed list of settings such as
"always responds", "sometimes responds" and "rarely responds". Should the
choice be random (with a fixed seed so runs repeat) or follow a rule?

**Your response: Long term I think the skill value will be 0 to 1 (or 0 to 100), think how the old FIFA computer games would rank their players/teams. Something along those lines. Long term strategy is the AI player will have several traits, one of which will impact on decisions like this. Call it intelligence or something akin. I would want the AI player to make this decision based on intelligent strategy (do I need to move, or am I already in a good position?) A higher intelligence skill would favour this kind of decision making over a lower intelligence skill that is more likely to always move.** 

> **AI note:** Recorded. Each AI player will have traits; the first is
> **intelligence**, from 0 to 1 (0 to 100 when shown). Skipping the
> block-flick is a smart choice, not a weakness: a player with high
> intelligence asks "am I already in a good position?" and skips when it is,
> while a player with low intelligence tends to move anyway. The details
> needed to build this are in Q25, and how the step 3 risk setting fits
> alongside it is in Q26.

### Q15 — Strength cap for a block-flick

A block-flick is a capped-strength flick. What cap should it have, as a
percentage of a full flick? A low cap keeps it a positioning move, while a high
cap lets a defender cross much more of the pitch. The suggested starting point
is 50%.

**Your response: It needs to be context based, i.e. player piece relative position to the ball.** 

> **AI note:** Recorded as a principle. The detail is asked in Q22.

### Q16 — What counts as "displacing" defenders

The smashing foul applies when an attacking flick displaces two or more
defending figures in their half, unless it is a shot. How far must a defender
move to count as displaced: any movement, or a minimum distance such as 5 mm?
Does a piece that is nudged and then comes back count? The suggested default is
a minimum of 5 mm from its start position when everything has stopped.

**Your response: Go with the proposed amount for now and we'll see how it works in testing.** 

### Q17 — No-move fallback, repositioning and runaway attacks

This is the next piece of work. Out of 100 test attacks, 18 end because no safe
flick exists, and 8 run to the 30-flick limit without scoring. Please decide:

1. **Order of fallbacks** when no safe flick exists. The suggested order is: a
   deliberate step back that leaves the ball near another piece, then a riskier
   flick that may lose possession, then ending the attack.
2. **Repositioning:** may a piece move without touching the ball when the
   attacker is stuck? The rules do not describe this, so the answer is no unless
   you say otherwise.
3. **Runaway attacks:** should there be a maximum number of flicks in one
   attack before possession passes to the other team? If so, how many? Real
   Subbuteo has no such limit, but the simulator needs a safety stop. The
   suggested default is 30 flicks.

**Your response: 1. Deliberate step back is the standard, though we might introduce riskier styles of play that favour riskier flicks. 2. If an attacker is stuck then can they at least sabotage the defending teams attempt to take possession, by making a block flick for example. For the purposes of the training mode where there are no defenders this may be a moot point, in a real match it will be more relevant. 3. There is no limit. ** 

> **AI note:** Recorded as: (1) a deliberate step back is the standard
> fallback; riskier flicks become a later per-team play-style setting, not the
> default; (3) no flick limit in the rules. The harness keeps its 30-flick cut-off
> only as a test stop, not as a rule. Part 2 is followed up in Q21; in training
> a stuck attack still ends with `no_plan`.

### Q18 — How match time advances

For the 15-minute halves, does the clock run while the ball and pieces are
moving, during the 0.10-second response window, and during the pauses between
flicks? Or does each flick cost a fixed amount of match time? Is the clock
based on real time or on simulated time?

**Your response: Its all real time.** 

> **AI note:** Recorded: the match clock runs in real time throughout,
> including movement, decision time, the 0.10 s window and pauses. Planning
> time therefore uses match time (currently up to about 0.4 s a flick).

### Q19 — Squad size and formation for the first full match

Which squad size and formation should the first full match use: 5-a-side,
6-a-side or 11-a-side? The suggested start is 5-a-side, because it has the
fewest pieces and the fastest decisions. It needs a decision on which template
to use, for example 2-2 (square), and the Y-coordinates in Q10.

**Your response: Yes, for testing go for 5 a side.** 

> **AI note:** Recorded: 5-a-side (one goalkeeper and four field pieces). The
> formation is asked in Q23.

### Q20 — Numeric rule for a setup pass (optional)

You described a setup pass in words (Q8). Do you want a numeric rule as well,
for example the ball must move at least 10 mm and no more than 60 mm, or must
end within a stated distance of another piece? Skipping this is fine; the
current behaviour is described under Q8.

**Your response: Is an answer still required here?** 

> **AI note (2026-12-03, answering your question):** No. Nothing waits
> on it: setup passes work as described under Q8, and the harness shows
> no problems from them. It stays listed as optional only in case you
> later want a number written into the rules; otherwise it can be
> treated as closed.

**Your response: Please elaborate on why I would want numeric rules.** 

> **AI note (2026-12-03, answering your question):** A numeric rule is
> only worth having if something has to decide whether a flick **was**
> a setup pass. For example:
>
> - **A rule that treats setup passes differently.** If a setup pass
>   carried a different penalty or touch count from other flicks, the
>   simulator would need to tell them apart, and a number (such as "the
>   ball moves 10 to 60 mm") would make that decision clear.
> - **Statistics.** Counting setup passes in match reports needs a
>   definition. The planner already labels its own flicks, so that
>   label could be used instead.
> - **Play style later.** A trait such as passing style (T9) might
>   change how short or long a setup pass is. That is a setting for the
>   AI, not a rule.
>
> None of these applies today. A setup pass counts as a touch like any
> other flick, and no rule depends on whether a flick was one. The AI
> picks short nudges (15 or 30 mm) on its own and checks by simulation
> that the next piece has a clear contact, which is all Q8 asks for.
> So there is no reason to add a number now.
>
> Suggested: **close Q20** with no numeric rule; it can be reopened if
> a rule ever needs to tell a setup pass apart. Reply "close" or give a
> rule.

**Your response: Please close.**

> **AI note (2026-12-03):** Closed: no numeric rule for a setup pass.
> Setup passes stay as described under Q8. Reopen only if a rule ever
> needs to tell a setup pass apart from other flicks.

### Q21 — What a stuck attacker may do in a match

In Q17 you asked whether a stuck attacker could "at least sabotage the
defending team's attempt to take possession, by making a block flick". In a
match, when the attacker has no legal flick that touches the ball:

1. Does possession pass to the other team straight away?
2. Before or instead of that, may the stuck attacker make one block-flick style
   move (one piece, capped strength, must not touch the ball or an opposing
   piece) to get in the way of the new attacker? If it does, does possession
   still change afterwards?

Suggested default: possession passes to the other team, and the stuck team
then gets the normal 0.10-second response window as the new defender, so it
can make its block-flick then. No extra move beyond that. Training mode has no
defenders, so a stuck attack there simply ends.

**Your response: If I'm the player and I can't make a flick that will touch the ball, I would attempt to make a block flick. Because I haven't made contact with the ball the normal rules of a change of possesion apply. A player should make some form of move, there isn't a sort of 'give up' option.**

> **AI note:** Recorded: there is no "give up" option. A stuck attacker makes a
> block-flick style move with one piece (a capped flick that does not touch
> the ball), placed to obstruct the opponent's next move. It did not touch the
> ball, so possession passes to the other team as for any missed flick. It
> reuses the defender's block-flick planner, so it is built with the defenders
> (step 4). Until then, training and the harness still report `no_plan`.

### Q22 — How a context-based block-flick cap works

You answered Q15 that the cap should depend on the piece's position relative to
the ball. Which of these do you mean?

- **A.** The cap grows with the piece's distance from the ball, so a distant
  piece may flick harder to get back into play, and a piece near the ball may
  only shuffle (for example 20% within 100 mm of the ball, rising to 60% at
  400 mm or more).
- **B.** The cap shrinks with distance, so only pieces near the ball can make a
  meaningful block.
- **C.** No fixed cap: the strength is whatever is needed to reach the chosen
  blocking spot, and the legality check (no touching the ball or an attacker)
  is the only limit.

Suggested default: A, with the figures above as a starting point to tune.

**Your response: Yes, go with A. Though realistically I'd want to pick the player piece closest to the ball.**

> **AI note:** Recorded: option A (the cap grows with the piece's distance from
> the ball; starting figures 20% within 100 mm rising to 60% at 400 mm or more,
> to tune). The defender picks the piece closest to the ball among those that
> can reach a legal blocking spot, rather than the one needing the least
> strength.

### Q23 — Which 5-a-side formation for the first match

5-a-side is chosen (Q19) with even spacing (Q10). The rules list three 5-a-side
templates: 1-2-1 (diamond), 2-2 (square/box) and 3-0-1 (park the bus). Which
should both teams use first? Suggested default: 2-2 for both teams, because it
is symmetrical and easiest to check.

**Your response: Go with your suggestion, we can review again in testing.**

> **AI note:** Recorded: 2-2 (square/box) for both teams, with even Y spacing,
> to review in testing.

### Q24 — Defender placement in drills and at the goal (follow-up to Q13)

1. **Training drill start:** a training drill begins in the middle of play,
   not at kick-off. May you place (drag) a defender anywhere in the editor,
   including inside the shooting area and right in front of the goal mouth?
   Suggested default: yes, anywhere that does not overlap another piece.
2. **Field pieces and the net:** today a player piece treats the whole goal
   line as a wall, including the goal mouth, so only the ball can enter the
   net. A defender can therefore stand on the goal line in front of the mouth
   but not inside the goal. One piece (18.5 mm) cannot close the 120 mm
   mouth on its own, but several could, until the goalkeeper exists. Keep
   this? Suggested default: yes, field pieces never enter the net.

**Your response: 1) Yes, allow user movement anywhere. 2) Yes, player pieces should not enter the net, only the ball.**

> **AI note:** Recorded: (1) in the training editor, defenders may be placed
> anywhere that does not overlap another piece; (2) player pieces never enter
> the net (the physics already works this way), only the ball.

### Q25 — How intelligence decides whether to move (follow-up to Q14)

To build the "do I need to move?" decision:

1. **Scale:** store intelligence as 0.0 to 1.0 in code and show it as 0 to
   100 in any display. Suggested default: yes.
2. **"Already in a good position":** suggested default: a defending piece
   already sits across the route that the block would protect, that is the
   straight line from the ball to the goal-mouth center when the ball is in
   or near the shooting area, otherwise the line from the ball to the nearest
   uncontrolled attacking piece. "Across" means the piece's base overlaps the
   ball's path (centre within 20.25 mm of the line, the piece and ball radii
   added). This is a quick geometric test. The alternative is to simulate the
   attacker's best shot or pass and see whether it is stopped, which is more
   accurate but slower.
3. **How intelligence turns into a choice:** suggested default: when already
   in a good position, the player skips with a probability equal to its
   intelligence (1.0 always skips, 0.0 always moves), drawn from a seeded
   random generator so harness runs repeat exactly. When not in a good
   position, every player moves. The alternative is a fixed rule with no
   randomness (for example, skip only when intelligence is at least 0.5).
4. **Other effects of low intelligence:** should low intelligence also make
   worse choices for now (less accurate block positions, a poorer choice of
   piece)? Suggested default: no; for now it affects only the skip decision,
   and other effects come with later traits.
5. **Starting value:** suggested default: both teams at 1.0 in training and
   the harness, so the first defender results show the best defending; other
   values are compared later.

**Your response: 1) Yes, 0.0 to 1.0 in the code is good, 0 to 100 for display is better for visual pleasing. 2) My gut says the default as having the AI player simulate an attackers best shot might cause lower scoring games, however this may be counteracted by the introduction of player traits which would de-level the playing field if that makes sense. 3) your default sounds logical for now, testing will confirm. 4) Agreed, I think for now lets concentrate on AI players being equal. 5) As per 5, make all players the same intelligence, at this point we're not introducing any traits, that will follow later. **

> **AI note:** Recorded: (1) 0.0 to 1.0 in code, 0 to 100 on screen;
> (3) skip with probability equal to intelligence, seeded, for the traits
> stage; (4) and (5) all AI players equal until then, with no traits. Point
> (2) needs one clarification, asked in Q27: the "good position" test only
> decides whether the defender skips its move; it does not change how well a
> moving defender blocks, so on its own it should not lower scoring much.
> Until traits exist, equal players behave as if intelligence were 1.0.

### Q26 — Traits for the attacker and the step 3 risk setting

Step 3 adds a setting that allows longer moves when the lane is clear, and
Q17 mentioned riskier styles of play as a later per-team option. Should this
be a second trait next to intelligence, for example **risk** (0 to 1:
cautious to bold), kept together with intelligence in one per-team trait
profile so later traits fit in the same place? Suggested default: yes, a
`risk` trait with a middle default of 0.5. In step 3 it would decide how far
an advance may move the ball when no opposing piece is near; how it affects
riskier flicks that may lose possession is left for later.

**Your response: Yes, this is good. Perhaps compile a list of other similar traits and how they correlate to the simulator. When we reach this stage we can run through and keep/remove each trait accordingly.**

> **AI note:** Recorded. You later decided that traits are a stage of their
> own, after a full match works with equal AI players. So step 3 adds no
> `risk` trait: longer moves use one fixed rule for both teams, kept as a
> named setting that a `risk` trait can drive later (T2). The list of
> possible traits is under "Player traits (later stage)" below.

### Q27 — Step 4 defenders without traits: when to skip

Traits come later, so in step 4 both AI players are equal and behave like
intelligence 1.0. That means a defender skips its block-flick whenever it is
already in a good position, with no randomness, and moves otherwise.

On Q25 point 2: the "good position" test only decides **whether** to skip.
When the defender moves, it picks its blocking spot the same way under either
test. So the test choice mostly affects how often defenders sit still, not
how many goals are scored.

1. Is "skip whenever already in a good position" right for equal players in
   step 4? Suggested default: yes.
2. Which test? Suggested default: the quick geometric test (a defending piece
   already sits across the line from the ball to the goal mouth, or to the
   nearest unmarked attacker). The slower simulation test is kept in the
   traits log as something a high-intelligence player might use (T1).

**Your response: I think in the absence of a trait system a defender should never choose to skip. For the demo I'm not looking to test intelligence yet. That comes once we have a fully working full match.**

> **AI note:** Recorded: until traits exist, a defender never chooses to
> skip; it always makes a block-flick. The "good position" test is therefore
> not needed in step 4 and moves to the traits stage (T1). Two edge cases
> follow in Q28.

### Q28 — A defender that always moves: edge cases (follow-up to Q27)

1. **Already blocking:** a defending piece already sits across the shot line
   (or the pass lane). It must still move. Suggested default: it blocks the
   next most useful route with a different piece, for example the pass lane
   to the nearest unmarked attacker, rather than nudging the piece that is
   already in place.
2. **No legal block exists:** no defending piece can reach a blocking spot
   within its strength cap without touching the ball or an attacking piece.
   Any move would then risk an illegal block-flick, which resets the
   attacker's touch counts. Suggested default: in that case only, the
   defender does not move. This is forced, not a choice, so it still fits
   "never chooses to skip".

**Your response: 1) Yes, agreed, good logic. I'm now wondering if this should be the standard, rather than not moving at all. Note the exception listed under (2). 2) Yes, agreed. **

> **AI note:** Recorded: (1) when a piece already blocks, the defender blocks
> the next most useful route with a different piece; (2) it does not move
> only when no legal block exists. For equal AI players this is already the
> standard. Your thought that it should stay the standard even with traits
> (moving a second piece instead of skipping) is noted in T1, to settle at
> the traits stage: intelligence would then decide which extra route is worth
> blocking rather than whether to move at all.

### Q29 — When should an advance move the ball further? (step 3)

Today every planned advance moves the ball about 30 mm, so an attack from
midfield takes many flicks (12.2 per goal on average, and two test attacks
are still short of goal after 30 flicks). The rules also say that among safe
flicks the AI prefers **lower strength, then shorter ball travel**, and "do
not use power merely to maximize distance". So simply offering longer
advances changes nothing: the 30 mm nudge always wins on strength. Which rule
should equal AI players follow?

- **A. Keep the rule as written.** Longer advances are offered but used only
  when no shorter one is safe. Little change in play.
- **B. Prefer progress when it is safe.** Among safe advances, choose the
  one that moves the ball furthest forward while still leaving a piece behind
  the ball for the next touch, as long as no opposing piece is within, for
  example, 150 mm of the ball's path. Strength is then only the tie-break.
  The rules text would need updating.
- **C. A fixed, longer standard step.** Replace the 30 mm step with a longer
  one (for example 80 mm), keeping "lower strength first" among the options.
  Simple, but still one size for every position.

Suggested default: **B**, with a maximum advance of 150 mm per flick and the
150 mm opposing-piece clearance, both to tune in testing. With no defenders
in training yet the clearance never applies, so step 4 is where it starts to
matter. A future `risk` trait (T2) would set these distances per team.

**Your response: This may eventually be linked to style of play. For example, possession based players will prefer shorter passes over counter attacking style players who want to advance as quickly as possible. I guess we need a standard 'balanced' style of play that incorporates elements of both. My only issue is advancing the ball can lead to a defender getting between the attacker and the ball.**

> **AI note:** Recorded: equal AI players use one standard **balanced**
> style; possession and counter-attack styles come later with traits (noted
> under T2, T9 and G4). Your concern is right: after a long advance a
> defender's block-flick could put a piece between the next attacking piece
> and the ball. A concrete balanced rule that guards against this is proposed
> in Q30.

### Q30 — The balanced advance rule (follow-up to Q29)

Proposed rule for equal AI players:

1. **Prefer progress, up to a balanced limit.** Among safe advances, choose
   the one that moves the ball furthest forward, up to **100 mm** per flick
   (between today's 30 mm and the 150 mm a counter-attacking style might
   use). Lower strength is the tie-break. A piece must still be left with a
   clear next contact behind the ball (already checked by simulation).
2. **Guard the gap.** An advance is **exposed** if any defending piece could
   reach the route between the next attacking piece and the ball with one
   block-flick within its strength cap (Q22). An exposed advance ranks below
   every advance that is not exposed, but is not forbidden. In practice short
   advances stay unexposed and long ones are used when defenders are far
   away.
3. With no defenders in training today, rule 2 has no effect until step 4;
   it is written now and tested properly with the defenders.
4. The rules text ("prefer lower strength, then shorter travel") would change
   to describe this balanced rule.

Is this the balanced standard you want? You can change the 100 mm limit, or
choose a simpler version of rule 2 (for example, "exposed" if any defending
piece is within 150 mm of the gap).

**Your response: Initially I used a more guarded approach simply to test the AI players ability to move the ball, originally the demo was applying too much force to the flick, so I requested it be dampened. But for the purposes of a standard balanced rule I will trust your judgement; progress but not at the expense of losing possession. Remember possession is key.**

> **AI note:** Recorded: the balanced rule above, with possession first.
> Flicks are ranked by possession safety before progress: a flick that keeps
> a piece behind the ball, keeps the ball near a teammate and (from step 4)
> is not exposed always beats one that only goes further. Among equally safe
> advances, the one with more progress wins, up to 100 mm, then lower
> strength. The 100 mm limit is a named setting, to tune in testing.

### Q31 — Bank shots and bank passes (revises Q7)

Step 3.4 was planned to build both bank shots (a shot on goal that rebounds
off a wall first) and bank passes (a pass to a teammate that rebounds off a
wall first). You said bank shots should not be allowed. Does that cover
passes too, and may an exploratory flick still rebound off a wall by
accident?

**Your response (given in the session on 2026-11-27):** No bank shots;
bank passes are allowed. Accidental rebounds are still allowed.

> **AI note:** Recorded. The attacker never aims a shot off a wall. It may
> aim a pass off a wall only when no direct pass works (Q7). A flick found
> by exploration that happens to rebound is still accepted if simulation
> shows a legal, good result, because the walls are part of the pitch. The
> rules were updated at the user's request: the term is now **bank pass**
> throughout ("Clear lanes and bank passes", the dictionary, attacker
> priority 2 and the implementation status), with an explicit "no bank
> shots" rule.

### Q32 — Build step 3.5 (pieces as circles in the planner) now, or after the defenders?

The planner suggests flicks from geometry, and simulation then checks each
one. The planner cannot see other pieces (only the training rectangles, and
in a match only the goalkeeper), so it can suggest a flick straight through
a piece; simulation then rejects it. Step 3.5 would let the planner see every
outfield piece as a circle, so it stops suggesting those flicks.

Measured with static opposing pieces placed at random ahead of the ball
(100 test attacks, four attacking pieces):

- 2 opposing pieces: 3% of suggestions rejected for hitting a piece; 7% of
  decisions affected; in 1.6% of decisions the AI fell back to a worse
  choice. Still 100% goals, 5.7 flicks per goal (5.4 with no opposing
  pieces).
- 4 opposing pieces: 6% of suggestions rejected; 13% of decisions affected;
  2.5% fell back. Still 100% goals, 5.9 flicks per goal.

Real defenders (step 4) will stand in lanes on purpose and move, so these
figures are a lower bound. Options:

- **A.** Build 3.5 now, before the defenders.
- **B.** Defer it: go on to 3.6, build the defenders in step 4, then measure
  again with real defenders and build 3.5 if the cost is clearly higher
  (for example more than 10% of suggestions rejected, or more than 5% of
  decisions falling back).
- **C.** Drop it and rely on simulation alone.

Suggested default: **B**.

**Your response: B**

> **AI note (2026-11-30):** Recorded: 3.5 is deferred. Step 3 continues
> with 3.6, then step 4 builds the defenders. Once real defenders exist,
> the planner's piece rejections are measured again, and 3.5 is built if
> more than about 10% of suggestions are rejected or more than about 5% of
> decisions fall back.

### Q33 — Step 3.6 measured: the setup-pass search is not where the time goes

Step 3.6 was meant to cut decision time by making the setup-pass search
faster. Measured on LAPTOP (100 test attacks, four attacking pieces, runs
made one at a time; decision time mean 70 ms, median 47 ms, p95 287 ms, max
529 ms):

- The setup-pass search ran in 69 decisions, about 11 ms each: **2%** of all
  decision time. Making it faster saves at most about 1.5 ms per decision.
- All of the planner's geometry together is about 13%.
- About **85%** is simulating candidate flicks on a copy of the world
  (about 20 ms per simulated flick). The physics checks every pair of
  pieces for a collision on every step, whether or not they are close.
  This grows with the number of pieces: 7 bodies with two defenders in
  training, 11 in a 5-a-side match.
- The few decisions that fall back to sampled flicks (8 in 30 attacks)
  take about 0.75 s each, a quarter of all decision time. They make the
  p95 and max figures.

Options:

- **A.** Build 3.6 as planned anyway. It gives the same choices, and is
  small and safe, but saves almost no time now. It would matter more with
  more pieces (11-a-side has 10 possible receivers instead of 3).
- **B.** Replace 3.6 with a physics speed-up: skip the full collision
  check for pairs that are clearly too far apart to touch, and avoid
  repeated millimetre conversions in the step. This is exact (seeded
  results stay identical) and helps every simulation, including the
  demo and defenders. It changes `sim_physics.py`.
- **C.** Skip 3.6 and go straight to step 4 (defenders). Speed work waits
  for step 5 (option C under "Remove the planning pause").

Suggested default: **B**, because simulation is where the time goes and
defenders will add more pieces. Then go to step 4.

**Your response: B**

> **AI note (2026-11-30):** Recorded: 3.6 is replaced by an exact physics
> speed-up in `sim_physics.py` (seeded results must stay identical), then
> step 4. The exact setup-search improvements found while measuring are
> kept in `AI_NOTES.md` in case more receivers (11-a-side) make them worth
> building later.

### Q34 — Demo mode names and the new defender mode (step 4)

The demo menu has two modes today: **FREE PLAY SANDBOX** and **TRAINING
MODE**. Training mode has a BALL ON / OFF switch: with the ball off, a piece
finds its way to a target around rectangles and moving dummies; with the ball
on, three pieces play an attack on goal. You suggested renaming training to
"movement" and adding a third mode with defenders.

1. **Names.** Suggested: **SANDBOX**, **MOVEMENT** and **ATTACK VS
   DEFENCE**. Other ideas for the third mode: "DEFENCE DRILL", "SCRIMMAGE",
   "PRACTICE MATCH".
2. **Where the ball attack goes.** Suggested: MOVEMENT becomes the ball-off
   drill only (pieces, rectangles, dummies, target); the ball attack moves
   to the new mode, which starts with two defenders (D1, D2) that you can
   drag, and can be run with none to get today's attack drill. The BALL
   switch is then no longer needed. The alternative is to keep the BALL
   switch in MOVEMENT and make the new mode only the defender drill.

**Your response: 1) SANDBOX, MOVEMENT and ATTACK VS DEFENCE. 2) New mode is defender only. Movement should include with and without the ball.**

> **AI note (2026-11-30):** Recorded: the menu modes become **SANDBOX**,
> **MOVEMENT** and **ATTACK VS DEFENCE**. Part 2: MOVEMENT is today's
> training mode renamed and keeps its BALL ON / OFF switch (movement
> without the ball, and the attack with it); ATTACK VS DEFENCE is only the
> defender drill: three attackers and the ball against two draggable
> defenders, D1 and D2.

### Q35 — Must the defender decide within the 0.10-second window? (step 4)

The rules give the defender a 0.10 s response window, which is decision
time (Q9). Planning a block-flick means simulating a few flicks, perhaps 20
to 100 ms, sometimes more. If the AI takes longer than 0.10 s, does it lose
its block-flick? Suggested default: not enforced while AI players are equal;
the time is measured and reported, and enforcing it becomes part of the
decision-speed trait (T5). The match clock still runs in real time (Q18).

**Your response: Default acceptable.**

### Q36 — What is put back after an illegal block-flick? (step 4)

An illegal block-flick (the defending piece touches the ball or an attacking
piece) is invalidated. If it knocked the ball or an attacking piece, those
moved too. Suggested default: put **every** piece and the ball back where
they were before the block-flick, then reset all attacking touch counts to
0 and return play to the attacker.

**Your response: Default acceptable.**

### Q37 — Which flicks count as a "shot on goal" for smashing? (step 4)

Smashing (two or more defending pieces displaced 5 mm or more in their half)
is not a foul if the flick is a shot on goal. Suggested default: a flick is a
shot if the AI planned it as a shot, or if it scores. A sampled flick that
happens to send the ball toward goal without scoring does not count.

**Your response: Default acceptable.**

### Q38 — How near is "near the shooting area"? (step 4)

When the ball is in or near the shooting area, the defender blocks the
shot line; otherwise it blocks a pass lane. You decided "the 280 mm shooting
depth plus a margin". Suggested margin: **100 mm**, so the shot line is
blocked when the ball is within 380 mm of the goal line, to tune in testing.

**Your response: Default acceptable.**

### Q39 — Which attacking piece is "uncontrolled"? (step 4)

Away from goal, the defender places a piece between the ball and the
"nearest uncontrolled attacking piece". Suggested default: every attacking
piece except the one that last touched the ball (the one that would pass),
taken in order of distance from the ball. If the nearest lane is already
blocked, the next nearest is used (Q28).

**Your response: Default acceptable.**

### Q40 — Block-flick strength cap: keep 20% to 60%, or raise it? (step 4)

With the cap you chose (Q22: 20% of a full flick within 100 mm of the
ball, rising to 60% at 400 mm), a defending piece near the ball can move
only about 24 mm, and one 400 mm away about 216 mm. From the 2-2
defensive spots the routes to block are often further than that, so the
defender often has no legal block and does not move. Measured with
defenders that block-flick (100 test attacks each, cap changed only for
the test):

| Cap | 3 attackers v 2 defenders | 4 attackers v 4 defenders |
|---|---|---|
| 20% to 60% (now) | 92% goals, 5.8 flicks per goal; 27% of responses block | 91% goals, 6.0; 64% block |
| 30% to 70% | 73% goals, 7.6; 48% block | 67% goals, 7.4; 79% block |
| 40% to 80% | 61% goals, 8.9; 67% block | 63% goals, 8.1; 87% block |

Every attack that fails ends with the attacker stuck (no legal flick that
keeps the ball), which then loses possession. No block-flick was illegal.
In the demo's default drill (D1 and D2 on the 2-2 line), the defenders
found no legal block in a whole attack with today's cap.

Options: **A.** keep 20% to 60% (defenders rarely move from deep
positions; the attack keeps a clear advantage, as you wanted for
training); **B.** 30% to 70%; **C.** 40% to 80%; **D.** other figures.

Suggested default: **A for now**, and run this comparison again after
step 3.5 (Q41), because 3.5 should help the attacker find routes around
pieces and may change how much defending the attack can cope with.

**Your response: Default acceptable.**

> **AI note (2026-11-30):** Recorded: the cap stays at 20% to 60%; the
> comparison is run again after step 3.5.

### Q41 — Build step 3.5 now? (follow-up to Q32)

You chose to defer 3.5 (the planner seeing every piece as a circle) and
measure again with real defenders. Measured: the planner's suggestions
rejected for hitting a piece are 11.7% (3 v 2), 12.4% (4 v 2) and 24.6%
(4 v 4), above the 10% mark; decisions falling back to a worse choice are
4.7%, 3.6% and 8.2%, above the 5% mark with four defenders. By the test
agreed in Q32, 3.5 is now due. It may also reduce the stuck attacks
above.

Suggested default: build 3.5 now, before finishing the demo (4.7) and
tuning (4.8): every outfield piece of both teams as a circle in the
planner's path checks (the goalkeeper later, after Q11), then rerun the
defender figures and the Q40 comparison.

**Your response: Agreed.**

> **AI note (2026-11-30):** Recorded: 3.5 is built now, before 4.7 and
> 4.8, then the defender figures and the Q40 comparison are rerun.
> Built the same day. Suggestions rejected for hitting a piece fell to
> 2.1%, 2.5% and 3.2%, and fall-backs to 0.2% to 0.5%; attacker decisions
> are about a third faster. Goals with defenders: 95% (3 v 2), 97% (4 v
> 2), 88% (4 v 4). The cap comparison gives the same picture as before
> (30% to 70%: 67%; 40% to 80%: 53% to 58%), so the cap stays at 20% to
> 60% (Q40).

### Q42 — A defender that cannot reach any route: move part of the way? (step 4.8)

Today a defender block-flicks only if a piece can reach a spot **across**
a route (the shot line or a pass lane) in one capped flick. If none can,
it does not move. In the demo's default drill (D1 and D2 on the 2-2 line
at Y 0.33 and 0.67) it never moved in a whole attack. Measured
(details in `USER_NOTES.md`):

- Each defender is 136 mm to the side of the shot line. Early in the
  attack it can slide about 121 mm (cap 45% at 287 mm from the ball),
  just short. As the ball comes closer the cap shrinks, so its reach
  falls to 57 mm and then 24 mm: the nearer the shot, the less it can
  do.
- Pass lanes run back from the ball to attackers behind it, so their
  nearest point is the ball itself, which a defender may not touch.

Options:

- **A.** Keep it: block only when a route can be reached in one flick.
- **B. Close in.** When no route can be reached, the defender still
  moves: the piece that can get closest to the most useful route
  (normally the shot line) flicks toward it within its cap, still never
  touching the ball or an attacker, so it can block on a later turn.
  "No move" then happens only when no legal move improves anything.
  This fits "a player always makes a move" for equal players (Q27).
- **C. Change the cap** so a piece near the ball is not so restricted,
  for example a higher floor near the ball. Measured earlier (Q40):
  30% to 70% drops goals to about 67%, so it strongly favours the
  defence.
- **D. Different starting spots** in the drill, for example D1 and D2
  nearer the middle (Y 0.42 and 0.58), leaving the logic alone.

Suggested default: **B**, keeping the 20% to 60% cap. Measure it in the
harness first (3 v 2 and 4 v 4, goal rate and blocks), report, and only
then decide whether it stays. It will probably lower the goal rate, so
I would report the figures before adopting it.

**Your response: Agreed, go with B**

> **AI note (2026-12-01):** Recorded: B. When no piece can reach any
> route, the defender still makes a legal block-flick that brings a piece
> closer to the most useful route, keeping the 20% to 60% cap. It is
> measured in the harness (3 v 2, 4 v 2, 4 v 4: goals, blocks, closing
> moves) and the figures reported before it is kept. Built as part of
> step 4.8, after a plan is agreed.

### Q43 — Keep the closing move (Q42 B)? (step 4.8)

The closing move is built. When no defender can reach across a route,
the one that can get closest to it (the shot line first, otherwise a
pass lane) makes a legal capped block-flick toward it. Measured over
100 test attacks each (before → after):

| Attackers v defenders | Goals | Flicks per goal | Defender stood still | Full blocks | Closing moves |
|---|---|---|---|---|---|
| 3 v 2 | 95% → 90% | 5.8 → 6.1 | 355 → 41 times | 125 → 172 | 307 |
| 4 v 2 | 97% → 95% | 5.7 → 6.0 | 340 → 72 | 130 → 164 | 274 |
| 4 v 4 | 88% → 83% | 5.7 → 5.9 | 179 → 3 | 291 → 296 | 184 |

- The defenders now almost always move, as you expected of "a player
  always makes a move".
- Goals drop by 2 to 5 points. Every failed attack is still the
  attacker getting stuck (no legal flick that keeps the ball).
- **Shots are still rarely blocked.** Full shot-line blocks hardly
  change (4 v 2: 85 → 89). Roughly half the closing moves head for the
  shot line and half for a pass lane (when no move gets at least 10 mm
  nearer the shot line). The extra full blocks are mostly pass lanes.
  The likely reason: by the time a defender has closed in, the ball is
  near goal and the cap near the ball is small, and attacks score in
  about six flicks.
- No illegal block-flicks; the defender's planning still takes a few
  milliseconds.

Options:

- **A.** Keep it as built.
- **B.** Keep it, but close in on the shot line only (never toward a
  pass lane, which means moving toward the ball). Needs measuring.
- **C.** Remove it (back to standing still when no full block exists).

Suggested default: **A**. It matches the "always move" principle, the
cost to the attack is modest, and the stuck-attacker tracing (the rest
of 4.8) should be done with the defending a full match will have. Shot
blocking near goal then belongs with the cap tuning, which is also part
of 4.8. If A is kept, the rules need updating (the defender "does not
move only when no legal block-flick exists" would become "only when no
legal block-flick or closing move exists").

**Your response: Agree option A.**

> **AI note (2026-12-01):** Recorded: the closing move stays as built.
> The stuck-attacker tracing (rest of 4.8) runs with it in place. The
> rules and `MODULES.md` should be updated for it when you ask.

### Q44 — Stuck attackers: should the attacker anticipate the block-flick? (step 4.8)

Every failed attack with defenders ends with the attacker stuck: no
flick can legally reach the ball. I traced all 27 stuck positions (10 in
3 v 2, 17 in 4 v 4, with the closing move in place). Findings:

- **There is no planner gap.** In 25 of 27 the planner and the sampled
  flicks had **no candidate at all**: every piece with touches left was
  either out of flick range (more than 600 mm) or had a defender (or a
  teammate) directly in its straight path to the ball. Pieces cannot curl
  round another piece (no spin yet), so these positions really are
  stuck. In the other 2 the only flicks would hand the ball over (ball
  pinned on the goal line inside the goal-area span) or hit a defender.
- **The usual sequence (21 of 27):** the piece on the ball uses its
  **third touch** (an advance, or a setup pass in 7 cases), leaving one
  or two teammates within range. The defender then block-flicks across
  exactly that lane, as its rules tell it to, and nobody can reach the
  ball. The closing move contributed in 6 of the 27.
- The attacker already ranks an "exposed" flick lower, but only as a
  preference, and it only checks the nearest next piece. On a final
  touch that leaves one route, it does not see that the defender will
  cut it.

This is partly the defence doing its job: in real Subbuteo a piece
behind a defender cannot reach the ball either, and in a match the
defending side simply takes over. The question is whether the attacker
should be smarter about it.

Options:

- **A. Anticipate the block on the final touch.** When a flick would
  leave the flicking piece spent, simulate the defender's actual reply
  (the same `plan_defender_block`) on the result and check that a
  teammate can still reach the ball afterwards. Flicks that fail rank
  with the dead ends (last, never forbidden). Cost: one defender plan
  (a few milliseconds) per checked candidate, capped per decision.
  The rules' "the planner does not anticipate defenders" would change.
- **B. Treat "exposed" as more serious on a final touch:** rank it with
  the dead ends rather than just below unexposed flicks. Cheaper, but
  geometric only, and still blind to which lane the defender picks.
- **C. Leave it:** stuck attacks are the defence winning the ball;
  tune only the cap.

Suggested default: **A**, measured on the same runs and reported before
it is kept, like Q42. It targets the cause directly, and the same
lookahead is what a stronger AI player would use later (T1,
intelligence).

**Your response: Agreed, go with option A. This needs to link in to the intelligence trait as you have alluded to.**

> **AI note (2026-12-01):** Recorded: A. On a final touch the attacker
> simulates the defender's real reply and ranks flicks that leave no
> teammate a route with the dead ends. It is built as one named setting
> (on for equal players) so the intelligence trait can later decide how
> often, or how deeply, a player looks ahead; noted under T1. Measured
> and reported before it is kept.
>
> **AI note (2026-12-01, built):** Stuck attacks fell from 10 to 5 (3 v
> 2), 5 to 2 (4 v 2) and 17 to 10 (4 v 4); goals per attack 95%, 98% and
> 90%; decision times unchanged. Kept as part of closing step 4; the
> setting is `ANTICIPATE_DEFENDER_ON_FINAL_TOUCH` if you want it off.
> Confirmed by you in the session on 2026-12-01: keep it.

### Q45 — What scoring rate should a full match aim for? (step 5)

The goal rates so far (100% unopposed, 83% to 95% against two or four
defenders) are per **attack**, from random starting positions, with no
goalkeeper. They are test measures, not match targets. In a full match,
an attack of about six flicks with a 1 s pause between flicks takes
roughly 15 to 20 seconds, so a 30-minute match has on the order of 100
attacks. Today's rates would give dozens of goals per match.

To tune the balance (block-flick cap, Q44 lookahead, goalkeeper), a
target is needed. Suggested: equal AI players should produce a
realistic Subbuteo scoreline, roughly **2 to 8 goals in total per
30-minute match**, to review in testing. The per-attack rate then falls
out of it (about 2% to 8%), and the goalkeeper (Q11) will do much of the
work. Is that the right target, or do you want another (for example a
higher-scoring, more entertaining simulation)?

**Your response: My aim is for a realistic simulator, 2 to 8 goals is more in line with my expectations.**

> **AI note (2026-12-01):** Recorded: a realistic simulator; equal AI
> players should give about 2 to 8 goals in total per 30-minute match.
> This is the tuning target at match level (step 5 onward); per-attack
> goal rates in the drill and harness are diagnostics only.

> **AI note (2026-12-05, your clarification in the session):** The 2 to
> 8 goals is a **guide** to what a realistic match looks like, not a
> standard requirement. Do not restrict the game to reach it: no rule,
> cap or artificial handicap is added to hold scores in that range, and
> a match outside it is not wrong in itself. Tuning aims at realistic
> play (sensible defending, saves, possession), and scorelines are one
> sign of how realistic it is.

### Q46 — How should the match harness count thinking time? (step 5.2)

You decided the match clock is real time, including the AI's thinking
time (Q18). In the match view that is simple: the clock follows the
wall clock. In the headless harness, measured thinking time differs
from run to run and machine to machine, so the same seed would give a
different match each time (a goal might fall just before or after full
time), and results could no longer be checked exactly.

- **A.** In the harness, count simulated movement time plus a **fixed
  allowance per decision** (for example 0.2 s per attacking decision
  and 0.05 s per defender response, close to today's typical times).
  Seeded matches repeat exactly. The match view still uses real time.
- **B.** Count the measured thinking time in the harness too. Truest to
  Q18, but results vary between runs.
- **C.** Count simulated movement time only in the harness.

Suggested default: **A**.

**Your response: Agree with the default, option A.**

> **AI note (2026-12-03):** Recorded: in the headless match harness the
> clock counts simulated movement time plus a fixed allowance per
> decision (starting at 0.2 s per attacking decision and 0.05 s per
> defender response), so seeded matches repeat exactly. The match view
> uses real time (Q18).

### Q47 — Keep the demo modes once a match exists? (step 5)

Earlier notes planned to retire the training mode once a full match
exists. Since then the demo has become a test bench: SANDBOX, MOVEMENT
and ATTACK VS DEFENCE let you set up one situation and watch it, which a
match cannot do. Suggested default: **keep all three modes** and add
the match as a separate view (`demo_match.py`), so nothing is lost.

**Your response: Agreed, keep the demo.**

> **AI note (2026-12-03):** Recorded: SANDBOX, MOVEMENT and ATTACK VS
> DEFENCE stay; the match is a separate view (`demo_match.py`).

### Q48 — Kick-off conventions for the match (step 5.1)

The rules say kick-off is at the start of each half and after every
goal, from the centre spot, in formation. They do not say who kicks
off or whether teams change ends. Suggested defaults, as in football:

1. Home kicks off the first half, away the second.
2. After a goal, the team that conceded kicks off.
3. Teams change ends at half time.

**Your response: For the final match: 1) Simulate a coin toss to decide who kicks off first, and which end they "attack". 2) Agreed. 3) Agreed. For the demo match feel free to keep things simpler; home team kicks off attacking left to right as seen in the training demo. 2 & 3 are the same as they specific rules of football/Subbuteo.**

> **AI note (2026-12-03):** Recorded. Full match: a seeded coin toss
> decides which team kicks off the first half and which end it attacks;
> the other team kicks off the second half; after a goal the team that
> conceded kicks off; teams change ends at half time. Demo match: no
> toss, home kicks off attacking left to right (as in the training
> demo); after a goal and at half time as above. Both are one setting in
> `sim_match.py` (toss on or off), so the same code runs both.

### Q49 — Kick-off positions that fall inside the shooting area (step 5.1)

The rules say every field piece starts a kick-off **outside both
shooting areas**. But the 2-2 formation puts the defenders at
`X = 0.20`, which on the 1,200 mm pitch is 240 mm from their own goal
line, **inside** their own 280 mm shooting area. The same is true of
most templates' back lines (0.15 to 0.20).

Options:

- **A. Move them out at kick-off.** Any formation spot inside the
  shooting area is moved straight up the pitch until the piece's centre
  is 20 mm beyond the shooting line (300 mm from the goal line,
  `X = 0.25`), keeping its Y. The whole base is then about 11 mm clear.
  The formation tables stay as they are. **(Built this way for now.)**
- **B. Change the formation tables** so no back line is inside 280 mm
  (for example 2-2 defenders at `X = 0.25`).
- **C. Let the defending team's own pieces start inside their own
  shooting area**, and keep only the opponent's area clear.

Suggested default: **A**. It keeps the tables, follows the rule, and is
one named setting (`KICK_OFF_AREA_MARGIN_MM`). The rules would say how
a spot inside the area is moved.

**Your response: Agreed, use default option A.**

> **AI note (2026-12-03):** Recorded: A, as built. A formation spot
> inside a team's own shooting area moves straight up the pitch to 20 mm
> beyond the shooting line at kick-off, keeping its Y. The rules should
> say this under "Kick-off and restarts" when you ask.

### Q50 — What happens when time runs out mid-flick? (step 5.1)

When the clock reaches 15:00, the ball or pieces may still be moving,
for example a shot on its way to goal.

- **A. Stop at once** (like a referee's whistle): a ball still moving
  does not count, even if it would have gone in. **(Built this way for
  now.)**
- **B. Play out the flick in motion**, then stop: a shot already
  struck counts if it goes in. The clock may show slightly more than
  15:00 for a moment.

Suggested default: **A** for simplicity; **B** is fairer to a shot
already on its way. Either is one setting.

**Your response: What about a third option C; play out the flick, the clock stops at 15:00 or 30:00and whatever the result of the flick doesn't count. So it sort of acts out a natural finish.**

> **AI note (2026-12-03):** Recorded and built as option C. When the
> clock reaches the end of a half it stops there; no new flick or
> block-flick starts; anything still moving plays out to rest; nothing
> that happens meanwhile counts (a ball that goes in is not a goal).
> Then it is half time or full time. The rules should say this (for
> example under "Match at a glance") when you ask. Your wording "15:00
> or 30:00" suggests a match clock that counts up through both halves;
> that is asked in Q51.

### Q51 — How should the match timer count? (step 5.3)

The score bug's timer shows `MM:SS`. Inside the simulator each half has
its own 15-minute clock. What should the match view show?

- **A. Count up through the match**, as on football broadcasts: 00:00 to
  15:00 in the first half, 15:00 to 30:00 in the second.
- **B. Count down each half** from 15:00 to 00:00 (the design preview
  shows a static 15:00).
- **C. Count up each half** from 00:00 to 15:00.

Suggested default: **A**, which matches your "15:00 or 30:00" under
Q50. It only affects drawing.

**Your response: Go with A.**

> **AI note (2026-12-03):** Recorded: the match view's timer counts up
> through the match, 00:00 to 15:00 in the first half and 15:00 to
> 30:00 in the second. Built in 5.3.

### Q52 — Seeded variation in how flicks are carried out (step 5)

Today the simulator is fully deterministic: the same board always gives
the same flick, and the same flick always gives the same result. Every
kick-off is the same board, so every kick-off plays the same attack, and
two matches differ only by the coin toss. Adding pieces (6- or
11-a-side) would change *which* attack repeats, not stop it repeating.

A real player's flick is never perfect. A small random error in each
real flick would make play vary and look natural: a pass runs slightly
long, a shot drifts, sometimes a flick clips a piece. Suggested form:

- Both equal players get the same small error on every real flick:
  aim up to about ±1° and strength up to about ±3% (figures to tune).
- The AI still **plans** as if its flick were perfect, and its
  simulated checks stay exact; only the real flick on the pitch
  varies. This is how traits T3 (accuracy) and T4 (touch) would later
  set the size per team.
- **Seeded:** each match has its own random generator from its seed.
  The same seed replays the same match exactly; different seeds give
  different matches. That keeps the harness exact and makes it useful:
  it runs many seeds and reports the spread.
- The existing attack harness (`sim_scenarios.py`) and its baselines
  keep variation **off** by default, so its figures stay comparable.

When to build it:

- **A.** After the goalkeeper (5.5), as the first part of 5.6, before
  the match harness, which needs it to compare matches.
- **B.** Now, before the match view (5.3), so matches you watch vary
  from the start.
- **C.** Not yet; leave it to the traits stage (T3, T4).

Suggested default: **A**. The figures need tuning with a goalkeeper in
place, and the view (5.3) does not need variation to be checked.

**Your response: Agreed, go with option A. I understand now that currently we're trying to develop using identical player skills, and individual traits will introduce some chaos!**

> **AI note (2026-12-03):** Recorded: A. Seeded flick variation is built
> after the goalkeeper, as the first part of 5.6, before the match
> harness. One clarification: the variation is for **equal** players
> too. Both teams get the same small error, so matches vary while
> neither side is better. Traits later make the error different per
> team (T3 accuracy, T4 touch), which is where the uneven "chaos" comes
> in.

### Q53 — How long should the demo match be? (step 5.3)

A real match is two 15-minute halves (30 minutes), which is long for a
test view. With no goalkeeper, each kick-off attack takes about 10 to
11 seconds including the restart pause.

Suggested default:

- The demo match has a **half-length setting**, chosen before the
  match starts: **1, 2, 5 or 15 minutes per half**, defaulting to
  **2 minutes** (a 4-minute match). That is enough to see kick-offs,
  goals, time up, half time with the change of ends, and full time.
  15 minutes gives the real match.
- The clock stays **real time** (Q18) and counts up to the chosen
  length (Q51), for example 00:00 to 02:00 then 02:00 to 04:00. No
  speeded-up clock showing 30:00.
- The rules keep the 15-minute halves for the full match; the shorter
  halves are a demo setting only, like the demo's simpler kick-off
  (Q48).

Alternatives: one fixed short length with no choice, or a
speeded-up clock that shows 00:00 to 30:00 over a shorter real time
(this would break Q18's real-time clock).

**Your response: Agree the default, I like the option of being able to choose lengths.**

### Q54 — Should the full match also use the line defence? (step 5)

From your match demo notes (`USER_NOTES.md`), the demo match now offers
the **4-0 line defence** (the default) and the 2-2, for both teams. The
rules were updated with the line defence as a named 5-a-side lineup.
The **first full match** is still set to 2-2 for both teams (Q23), and
the headless match and its tests use 2-2 by default.

- **A.** Make the line defence the full match's formation too (2-2
  stays available as an option).
- **B.** Keep 2-2 for the full match (Q23); the line defence is a demo
  choice only.
- **C.** Let each team choose its formation later (a style or trait
  setting, T10).

Suggested default: **A**, matching your note that the line defence
should be the default, with C later at the traits stage. Your guidance
also mentions that modern rules let players place figures anywhere in
their own half; the simulator keeps formation templates, so that is not
included unless you ask.

**Your response: Combine A and C. Initially line defence is the default but later development will allow players to pick their formations.**

> **AI note (2026-12-03):** Recorded: the 4-0 line defence is the
> default for the full match as well as the demo (`Match` and
> `build_match_world` now default to it); 2-2 stays available. Choosing
> a formation per team comes later (noted under T10). The rules' "First
> full match" (still 2-2, from Q23) needs updating when you ask.
> (Updated at your request on 2026-12-03.) Free
> placement anywhere in a team's own half is **not** adopted: teams use
> the established formation list (your instruction in the session).

### Q55 — The kick-off routine (from your match demo notes)

Your note: the player picks a designated piece, which flicks the
stationary ball from the centre spot **completely over the halfway line
into the opponent's half**; that piece is outside the formation, so the
others are adjusted to avoid large gaps. Today's rule says the opposite
for the first flick (the ball may go backward into the attacker's own
half), so the rules would change. Details to settle, with suggested
defaults:

1. **Which piece takes it, and where it stands.** The kicking team's
   formation piece nearest the ball (a middle piece of the line, a
   forward in the 2-2) is placed directly behind the ball, on the
   pitch's centre line along its length, with a 2 mm gap, inside the
   centre circle. Only the kicking team may be inside the circle.
2. **Closing the gap.** The rest of the taker's line is spread out again
   with one piece fewer: the line defence becomes a line of three at
   `Y = 0.15, 0.50, 0.85`; in the 2-2 the remaining forward moves to
   `Y = 0.50`. The defending team keeps its full formation.
3. **"Completely over the halfway line".** Once the kick-off flick has
   come to rest, the **whole ball** must be in the opponent's half (its
   centre at least one ball radius, 11 mm, past the halfway line). The
   alternative is that the whole ball crosses the line at some moment,
   wherever it ends.
4. **If it does not.** Possession passes to the other team from the
   board as it is, like a missed flick. The alternative is a retake.
5. **Afterwards.** The kick-off flick counts as the taker's first touch;
   play then goes on as normal (the taker or a teammate may play the
   next flick, and the defender gets its block-flick response window).
6. **The AI.** For the kick-off the AI only considers flicks by the
   taker that end with the ball wholly in the opponent's half and keep
   possession, checked by simulation like any other flick.

Suggested default: all six as written.

**Your response: Agreed.**

> **AI note (2026-12-03):** Recorded: all six as written. You confirmed
> in the session that this matches the official FISTF Subbuteo rules
> and that the earlier kick-off rule (ball allowed backward) was a
> misreading. The rules' "Kick-off and restarts" now states the new
> routine, and "Implementation status" lists it as decided but not yet
> built. Building it is the next code change, before 5.4, once you
> approve.

### Q56 — The 2-2's other forward at the kick-off (follow-up to Q55)

Two of the agreed Q55 details clash in the 2-2. Detail 2 moves the
forward that is not taking the kick-off to `Y = 0.50`. But its line is
at `X = 0.45`, only 60 mm from the centre spot, so it would stand inside
the centre circle, and detail 1 says only the taker may be inside the
circle. (The line defence is not affected: its line is at `X = 0.25`.)

Built for now: that forward goes to `Y = 0.50` and is then moved
straight back toward its own goal until it is just outside the circle,
2 mm clear: about `X = 0.39`, 131 mm from the centre spot, directly
behind the taker. Any other piece of the kicking team that would land
in the circle is treated the same way.

- **A.** Keep this.
- **B.** Leave that forward where it was (`Y = 0.33` or `0.67`, at
  `X = 0.45`, outside the circle), so only the line defence closes its
  gap.
- **C.** Something else.

Suggested default: **A**.

**Your response: Agree default option A.**

> **AI note (2026-12-03):** Recorded: A, as built. A kicking piece other
> than the taker that would stand inside the centre circle moves
> straight back toward its own goal to 2 mm outside it. Written into the
> rules' "Kick-off and restarts" at your request the same day.

### Q57 — When does the goalkeeper move? (step 5.5)

Already decided: the goalkeeper is a 21 × 8 mm rectangle on a rod
(Q1, Q11), any ball contact is a save and gives the defending team the
ball (Q4, Q5), and it must not go past the goal-area line. Not decided:
**when** the defending player moves it. Today it stands still in the
middle of its goal, 22 mm out from the goal line.

- **A. With every response.** In each 0.10 s response window the
  defending player positions the goalkeeper **as well as** making its
  one field block-flick. When the ball is in or near the shooting area
  (within 380 mm of the goal line, the same test as for blocking the
  shot line, Q38), the keeper moves onto the line from the ball to the
  centre of the goal; otherwise it goes back to the middle.
- **B. Instead of a field piece.** One move per response window: either
  a field block-flick or the goalkeeper, whichever the defender judges
  more useful.
- **C. Tracking the ball.** The keeper follows the ball's position all
  the time, even while a shot is moving, like a quick reaction.

Suggested default: **A**. It keeps the field block-flick rules as they
are, gives the keeper a sensible position before every shot, and is
fair because the ball is at rest when it moves. C is the strongest
goalkeeping and least like a turn-based game; B weakens the outfield
defending. How well the keeper reads the play can later become a trait
(T11).

**Your response: Go with 'A' and we can review and adjust as needed.**

> **AI note (2026-12-04):** Recorded: A. In every response window the
> defending player positions its goalkeeper as well as making its field
> block-flick: onto the line from the ball to the goal centre when the
> ball is within 380 mm of the goal line, otherwise back to the middle.
> To review in testing.

### Q58 — How does the goalkeeper move, and how far? (step 5.5)

The keeper is on a rod, so it slides rather than being flicked.

1. **Direction.** Suggested default: **sideways only**, across the goal,
   with its centre kept 22 mm from the goal line (as drawn today). The
   alternative is to let it also come forward, up to the goal-area line
   (its front face at most 60 mm from the goal line), to narrow the
   angle.
2. **Range across the goal.** Suggested default: anywhere with its
   whole 21 mm width inside the goal-area width (240 mm), so its centre
   moves up to 109.5 mm either side of the goal centre. The goal mouth
   is 120 mm wide, so it can cover beyond the posts.
3. **The move itself.** Suggested default: it slides smoothly to its new
   spot at a fixed speed (for example 300 mm/s, so a full move takes
   well under a second), shown in the match view, and it **must not
   touch the ball or any piece** while it slides. If something is in
   the way it stops short. The alternative is to place it instantly.

**Your response: Agree with the defaults.**

> **AI note (2026-12-04):** Recorded: the keeper slides sideways only,
> its centre 22 mm from the goal line, with its whole width inside the
> 240 mm goal-area width (centre up to 109.5 mm either side of the goal
> centre), at a fixed speed of about 300 mm/s, shown in the match view.
> It must not touch the ball or any piece while it slides; if something
> is in the way it stops short.

### Q59 — Does the goalkeeper ever play the ball on? (step 5.5)

In this simulation a ball touching the goalkeeper is a save and the
defending team takes over (Q5). Q4 also gives the keeper a touch count
of up to three saves in a row, which only matters if the keeper can
play the ball itself.

1. **Playing the ball.** Suggested default: **no**. The keeper never
   flicks; after a save the new attacking team plays on with its field
   pieces from where the ball stopped. (Passing the ball out from the
   keeper could be added later.)
2. **The three-touch count.** With the keeper never flicking, the count
   still runs (saves are counted, reset when the ball touches any other
   piece) but has nothing to limit. Suggested default: keep counting it
   for the record and match statistics, with no penalty for a fourth
   save in a row. The alternative is a rule for a fourth consecutive
   save (for example possession goes back to the attacker).

**Your response: Agree with the defaults. Note that in real Subbuteo players have a dummy goalkeeper piece off the pitch to the side of the goal that can be used to flick the ball as the goalkeeper (as a rod cannot flick it). This is usually from goal kicks though I believe. **

> **AI note (2026-12-04):** Recorded: the goalkeeper never flicks the
> ball; after a save the new attacking team plays on with its field
> pieces from where the ball stopped. Saves are counted (reset when the
> ball touches any other piece) with no rule for a fourth save in a
> row. Your note on the dummy goalkeeper (a separate figure used to
> flick the ball as the goalkeeper, usually from goal kicks) is logged
> as a possible later addition. This simulation has no goal kicks
> today: a ball hitting the goal line inside the goal-area span simply
> passes possession over (rules, "Boundaries and ball-out behavior"),
> so it would come with any change to restarts.

### Q60 — Should the goalkeeper cover the near post more? (follow-up to Q57)

From your window check on 2026-12-04: with the ball close in and wide,
the keeper stays near the middle and leaves the near post open. Q57
puts it on the line from the ball to the **centre** of the goal. The
usual goalkeeping rule is the line that **splits the angle** between the
ball-to-near-post and ball-to-far-post lines (the angle bisector), which
pulls the keeper toward the near post when the ball is close and wide.

Measured on the part of the goal a ball can go in through (posts less
the ball radius), keeper 22 mm from the goal line:

| Ball (mm out, mm across) | Centre line: covered, open near / far | Bisector: covered, open near / far |
|---|---|---|
| 63, 61 (your screenshot) | 37 of 49 deg, 11.2 / 1.4 | 43 of 49 deg, 0 / 6.3 |
| 100, 80 | 22 of 35 deg, 9.3 / 3.6 | 24 of 35 deg, 4.4 / 6.6 |
| 250, 150 | 8.8 of 16.5 deg, 4.4 / 3.3 | 8.9 of 16.5 deg, 3.7 / 3.9 |

Straight on, the two rules are the same. Options:

- **A.** Use the angle bisector (everything else in Q57 and Q58 unchanged:
  sideways only, 22 mm out, +-109.5 mm, within 380 mm of the goal line).
- **B.** Keep the goal-centre line.
- **C.** Other (for example a fixed lean toward the near post).

Suggested default: **A**. With perfect aim the attacker still shoots
round the keeper, so this shows mostly once flick variation (5.6) is in.

**Your response (given in the session on 2026-12-04):** A.

> **AI note (2026-12-04):** Recorded and built: near goal the keeper
> stands on the line that splits the angle between the ball's lines to
> the two posts (taken 49 mm either side of the goal centre, the span the
> ball's centre can pass through), at 22 mm from the goal line. The rest
> of Q57 and Q58 is unchanged. The rules' "Goalkeeper" section should say
> this when you ask.

### Q61 — Shape and size of the flick error (step 5.6 part 1)

Q52 decided a small random error on every real flick, the same for both
equal players, starting at about ±1° of aim and ±3% of strength. Two
details are open:

1. **Shape.**
   - **A. Bell-shaped:** most flicks land very close to the plan and
     big errors are rare, as with a real player. Drawn from a normal
     distribution with a standard deviation of half the limit (0.5°,
     1.5%) and cut off at the limit (±1°, ±3%).
   - **B. Even (uniform):** any error up to the limit is equally
     likely, so a flick is as often 1° off as perfectly aimed.
2. **What the figures mean:** in A they are the **limits**, never
   exceeded. For scale: 1° at 300 mm moves the ball about 5 mm
   sideways; the keeper is 21 mm wide and the widest shot aim leaves
   11 mm to the post. So saves may stay rare with these figures, and
   raising them belongs to the tuning (part 3), judged by goals per
   match (Q45).

Suggested default: **A**, with ±1° and ±3% as the limits for now.

**Your response: Agreed, go with 'A'.**

> **AI note (2026-12-05):** Recorded: a bell-shaped error, normal with a
> standard deviation of half the limit (0.5° aim, 1.5% strength), cut off
> at ±1° and ±3%. Larger figures, if needed, come with the tuning (part 3).

### Q62 — Which flicks vary? (step 5.6 part 1)

Suggested defaults:

1. **Attacking flicks:** yes (decided in Q52).
2. **Defensive block-flicks and closing moves:** yes, they are real
   flicks. The varied strength is never allowed above the piece's
   block-flick cap (20% to 60%), since the cap is a rule. An error can
   now make a block-flick touch the ball or an attacker; it is then
   illegal and undone, with the attacking touch counts reset, as the
   rules already say.
3. **The stuck attacker's move:** yes, the same as a block-flick.
4. **The kick-off flick:** yes, so a kick-off can occasionally fall
   short of the halfway line and lose the ball, as the rules allow.
5. **The goalkeeper's slide:** no, it stays exact (it is on a rod, not
   flicked).
6. **The AI's own checks:** stay exact, as decided in Q52. The AI does
   not allow for its own error (that could come with the intelligence
   or accuracy traits, T1 and T3).

**Your response: Agreed.**

> **AI note (2026-12-05):** Recorded: attacking flicks (including the
> kick-off), block-flicks, closing moves and the stuck attacker's move all
> vary; a block-flick's varied strength never exceeds its cap; the
> goalkeeper's slide and the AI's own simulated checks stay exact.

### Q63 — Where variation is on, and the match view's seed (step 5.6 part 1)

Suggested defaults:

1. **On** in the match (headless `Match`) and the match view.
2. **Off** in the attack harness by default (Q52), with a new
   `--variation` option to switch it on for comparison; **off** in the
   AI tester (SANDBOX, MOVEMENT, ATTACK VS DEFENCE), which is for
   reproducing one situation.
3. **Match view seed:** every START and REMATCH picks a new seed, shown
   small in the lower frame (for example "Seed 48213"), so a match you
   liked can be noted. Note: the view's clock is real time (Q18), so
   the same seed gives the same flicks but not exactly the same
   match: thinking time differs, so half time can fall at a different
   moment. Exact replays are for the headless match (Q46). Entering a
   seed in the view is not needed now.

**Your response: Agreed, nice suggestions.**

> **AI note (2026-12-05):** Recorded: on in the headless match and the
> match view; off by default in the attack harness (new `--variation`
> option) and in the AI tester; the match view picks a new seed at every
> START and REMATCH and shows it in the lower frame.

### Q64 — Should the attacker shoot when simulation predicts a save? (step 5.6)

From your question in the session on 2026-12-05. Every candidate flick
is simulated before it is used, and a shot that hits the goalkeeper in
simulation is a save (possession changes), so it is rejected like a
flick into a defender. The attacker therefore only shoots where perfect
simulation shows a goal. Once flick variation is in (Q52), saves come
only when the error pushes the ball into the keeper, so they will be
rare. It also means a stuck attacker, which loses the ball anyway,
never tries a shot the keeper might save (4 v 4 with the keeper: 37 of
100 attacks end stuck).

- **A. Keep it:** shoot only when the exact simulation scores; saves
  come only from flick error.
- **B. Last-resort shot:** inside the shooting area, a shot that
  simulation shows being saved ranks above a dead end and the stuck
  move, below every other flick. Cheap; should turn some stuck attacks
  into shots and saves.
- **C. Chance-based shooting:** simulate each shot several times with
  sampled flick errors, estimate its chance of scoring, and shoot when
  the chance is good enough or beats the alternatives. Most realistic;
  costs more planning time; fits the traits stage (T1 intelligence, T2
  risk, T8 composure: a bold player accepts a lower chance).

Suggested default: **A for 5.6 part 1**. While measuring it, count the
stuck attacks that had a shot on goal that would be saved; if there are
many, build **B** in the 5.6 tuning (part 3), and leave **C** for the
traits stage.

**Your response: Agreed, good plan.**

> **AI note (2026-12-05):** Recorded: A for 5.6 part 1. When measuring
> part 1, count the stuck attacks that had a shot on goal the keeper
> would save; if there are many, build B in the tuning (part 3); C waits
> for the traits stage.

### Q65 — A deadlocked ball: both sides keep making stuck moves (step 5.6)

Found while measuring flick variation (2026-12-05). In 5 of 10 seeded
demo matches (2-minute halves) play locked up for a long stretch: the
ball came to rest boxed in by pieces of both teams, each within a few
millimetres of it (seed 10: ball at 332, 368 mm with home-2, home-3,
away-1 and away-4 all touching distance). Whichever team has the ball,
every flick that touches it drives it into an opponent, so the AI
rejects them all and treats itself as **stuck**. Its stuck move may not
touch the ball or an opponent, so it shuffles a piece somewhere else,
possession changes, and the other team is boxed in the same way. Back
to back stuck attacks: 25 of 29 (seed 3), 15 of 21 (seeds 5 and 6), 56
of 62 (seed 8), 89 of 91 (seed 10, most of the second half). Exact
flicks made it rarer, not impossible.

The rules call an attacker stuck when **no flick can legally touch the
ball**. Here legal flicks do exist; they only lose possession (the ball
hitting an opponent is not a foul). The code treats "no flick keeps the
ball" as stuck, so the rules do not say what the attacker should do.

- **A. Last-resort flick.** When no flick keeps possession, but some
  flick touches the ball legally (no foul, no own goal), play the best
  of those instead of the stuck move: a shot on goal first (even one the
  keeper may save: this is Q64 B), otherwise the flick that leaves the
  ball furthest toward the opponent's goal. Possession then changes as
  normal, but the ball moves, so the jam breaks. The stuck move stays
  for when no flick can touch the ball at all, as the rules say.
- **B. Break only a repeated jam.** Keep today's stuck move, but if the
  previous attack also ended stuck, play the last-resort flick of A.
- **C. Leave it** for the tuning (part 3).

Suggested default: **A**. It follows the rules' wording (stuck only when
no flick can touch the ball), matches the "a player always makes a
move" principle, and covers Q64 B. The harness baselines would change
(stuck attacks become losses of other kinds, perhaps the odd goal), so
the figures would be re-recorded. The rules' "Stuck attacker" and
attacker priorities would need a sentence on the last-resort flick.

**Your response: Agree, option A.**

> **AI note (2026-12-05):** Recorded and built. When no flick keeps the
> ball and the opponent has field pieces to respond, the attacker plays a
> last-resort flick: up to 48 flicks that touch the ball are simulated
> (the planner's shots, planned without the goalkeeper in the way, and
> exploratory flicks round the ball), and the best one with no foul and
> no own goal is played: a goal, then a shot, then a flick that keeps
> the ball, then the ball left nearest the opponent's goal. The stuck
> move remains only for when no flick can touch the ball. This also
> covers Q64 B (a shot the keeper may save). The rules ("Attacking
> flicks", attacker priorities, "Implementation status") and
> `MODULES.md` were updated at your request.

### Q66 — How far may the goalkeeper slide? (from your visual inspection note)

Your note in `USER_NOTES.md`: the goalkeeper sometimes goes beyond a
post; it is on a rod, so its sideways movement should stop at the
posts. Today (Q58) its centre may go up to **109.5 mm** either side of
the goal centre, so that its whole 21 mm width stays inside the 240 mm
goal area. The posts are only **60 mm** from the goal centre, so with
the ball wide the keeper can stand up to about 60 mm outside a post.

- **A. Outer edge at the post:** the keeper's centre at most 49.5 mm
  from the goal centre, so no part of it is ever beyond a post. It can
  still cover the whole span the ball's centre can pass through (49 mm
  either side).
- **B. Centre at the post:** the centre at most 60 mm out, so up to
  half the keeper may overhang the post.
- **C.** Other.

Nothing else changes: it still slides sideways only, 22 mm from the
goal line, at about 300 mm/s, onto the angle bisector near goal (Q60)
and to the middle otherwise. A ball deep beside the goal is followed
only as far as the cap.

Suggested default: **A**. The rules' "Goalkeeper" section (the
109.5 mm figure) would change; only the harness run with defenders and
the keeper, and the match results, would change.

**Your response: Agree default A.**

> **AI note (2026-12-07):** Recorded and built: the keeper's centre stays
> within 49.5 mm of the goal centre, so its outer edge stops at the
> post. This replaces the 109.5 mm range of Q58. The rules'
> "Goalkeeper" section and `MODULES.md` were updated at your request.

### Q67 — The match harness (step 5.6 part 2)

The match harness plays many seeded headless matches and reports the
figures needed for tuning. A 4-minute match (2-minute halves) takes
about 25 to 30 s to compute on LAPTOP, so a real 30-minute match about
3 to 4 minutes.

1. **Command and module.** Suggested: a new `sim_match_harness.py`,
   run as `python sim_match_harness.py --count 10 --seed 0
   --half-minutes 2`, in the style of `sim_scenarios.py`. `sim_match.py`
   keeps only match rules.
2. **Defaults.** Suggested: 10 matches, 2-minute halves, the full-match
   settings (coin toss on, line defence, goalkeepers, flick variation
   on, the fixed decision allowance of Q46). Options for the half
   length, the formation and switching variation off. An optional
   `--jobs N` runs matches on several processor cores at once; results
   are identical either way, it is only faster.
3. **Per-30-minute rates.** Suggested: report goals both as played and
   scaled to 30 minutes, so short runs can be read against your 2 to 8
   guide (Q45). The scaling is only a rough guide: kick-offs and
   restarts take a larger share of a short match.
4. **Replaying a match.** Suggested: `--seeds 3,7` runs only the named
   matches, and `--events` prints one match's events in order (kick-
   offs, goals, saves, fouls, possession changes, with the clock), to
   trace a single match.

Report, per match and in total: score; goals (also per 30 minutes);
attacks; how attacks end (goal, own goal, save, blocked by a defender,
missed flick, each foul, stuck, failed kick-off, goal-line transfer,
time up); last-resort flicks; defender responses (blocks, closing in,
no move, illegal); goalkeeper saves per team; attacker and defender
decision times; run time.

Suggested default: **all four as written.**

**Your response: Agreed.**

> **AI note (2026-12-07):** Recorded: a new `sim_match_harness.py` with
> the four points as written. Built in step 5.6 part 2.

### Q68 — Block-flick cap: raise it so defenders can get back? (step 5.6 part 3)

The first tuning measurement (10 seeded matches, 2-minute halves, the
match harness and scratch scripts) shows the defence is **bypassed**:
only 5 of 58 shots had a defending piece between the ball and the goal.
Near goal the defender tried to close in on the shot line 201 times but
fully blocked it only 32 times. The pieces left behind the ball are
near it, and the cap is smallest near the ball (20%, about 24 mm of
slide within 100 mm), so the pieces that most need to recover can
hardly move. Scoring is about 32 goals per 30 minutes.

Trying higher caps (code unchanged; the figures patched for the test):

| Cap (near / far) | Goals | Per 30 min | Blocked | Saves | Stuck | Attacker decision mean / max |
|---|---|---|---|---|---|---|
| 20% / 60% (now) | 43 | 32 | 12% | 13% | 8% | 159 ms / 2.2 s |
| 30% / 70% | 20 | 15 | 16% | 14% | 21% | 253 ms / 2.9 s |
| 40% / 80% | 18 | 13.5 | 23% | 10% | 26% | 274 ms / 4.1 s |

Goals halve, but more attacks end **stuck** (no flick can legally reach
the ball, so the attacker makes a blocking move and loses the ball),
and the attacker thinks longer. Ten short matches are a small sample.

- **A.** Keep 20% to 60%; look for other levers first.
- **B.** Raise the cap to 30% to 70%, then trace why stuck attacks rise
  before going further.
- **C.** Raise it to 40% to 80%.
- **D.** Other figures, or a different shape (for example a higher cap
  only for pieces behind the ball, that is, not goal-side of it).

Suggested default: **B**. It moves scoring most of the way toward the
guide with the smaller rise in stuck attacks; the stuck attacks are
then the next thing to trace. The rules' "Strength cap" figures (20%
to 60%) would change.

**Your response (given in the session on 2026-12-07):** B.

> **AI note (2026-12-07):** Recorded and built: the block-flick cap is
> now 30% of a full flick within 100 mm of the ball, rising to 70% at
> 400 mm or more (`BLOCK_CAP_NEAR`, `BLOCK_CAP_FAR` in
> `sim_ai_brain.py`). Next: trace why stuck attacks rise. The rules'
> "Strength cap" bullet and the implementation status still say 20%
> to 60%.

### Q69 — Stuck attacks: should the attacker look ahead more often? (step 5.6 part 3)

With the Q68 cap (30% to 70%), 10 seeded matches (2-minute halves) give
20 goals (about 15 per 30 minutes, was 32), but 34 of 165 attacks
(21%, was 8%) end **stuck**: no attacking piece can legally reach the
ball, so the attacker makes a blocking move and loses it. A trace of
all 34:

- 33 came straight after an **advance** (not a pass or setup), and 29
  straight after the defender **block-flicked across a pass lane**; 28
  had the ball within 380 mm of the goal being attacked.
- In none was there a clear straight path to the ball. Most often (12)
  one piece was blocked by that defender, two teammates were more than
  600 mm away (out of flick range) and one had used its touches.

So a forward advances ahead of its support, leaving one teammate able
to reach the ball; the defender, now strong enough, cuts that lane. In
real play that is the defence winning the ball, but the attacker walks
into it. The Q44 lookahead (simulate the defender's reply and check a
teammate can still reach the ball) only runs when a flick uses up the
piece's last touch; these were ordinary advances.

- **A. Widen the lookahead:** run the same check after any flick that
  leaves **only one** attacking piece able to reach the ball, not only
  after a final touch. A flick that fails it ranks with the dead ends
  (last, never forbidden), as in Q44. Fewer stuck attacks expected;
  goals may rise a little; decisions get slower (more checks), so the
  check budget (4 per decision) stays capped.
- **B. Leave it:** a cut-off forward losing the ball is realistic, and
  it is already counted; only the label "stuck" is unusual.
- **C. Prefer support:** rank advances that keep **two** teammates
  within reach above those that keep one (a possession-safety rule,
  Q30), without simulating the defender. Cheaper, less exact.

Suggested default: **A**, measured with the match harness before it is
kept, like Q44. It is the same check a more intelligent player would
use (T1). The rules' "Anticipating the block on a final touch" bullet
would widen.

**Your response: Agre default option A.**

> **AI note (2026-12-07):** Recorded and built behind its own setting,
> `ANTICIPATE_DEFENDER_ON_SINGLE_ROUTE` in `sim_ai_verify.py` (on). Before
> building, the stuck attacks were traced once more: of 34, 20 followed
> a flick that was not a final touch (what A covers), 9 a final touch
> left unchecked because the 4 checks per decision were spent, 3 a
> checked flick that the real (varied) play undid, and 2 a decision
> where every option was cut off. So the check budget is measured too
> (4 and 8) before anything is kept.

> **AI note (2026-12-07, measured and kept):** Over 20 matches (seeds 10
> to 29, 2-minute halves) stuck attacks fell from 73 (23%) to 56 (18%)
> with the same 52 goals; attacker decisions about 20 ms slower on
> average. A budget of 8 checks made no difference, so it stays at 4.
> You chose to keep it in the session. The rules ("Anticipating the
> block", "Defender lookahead") and `MODULES.md` were updated at your
> request.

### Q70 — League season: how many matches make one event? (later)

From your general query in `USER_NOTES.md` (2026-12-08): a league of 10
teams, each with 4 AI players, playing home and away. That is 90 events
a season (each pair of teams meets twice, 18 events per team). In an
event, "each of the 4 players facing off" can mean:

- **A. Paired:** player 1 plays player 1, 2 plays 2, and so on: **4
  matches** per event, **360** per season.
- **B. All against all:** every player of one team plays every player
  of the other: **16 matches** per event, **1,440** per season.

Measured on LAPTOP (2026-12-08): four full 30-minute matches run four
at a time take about 284 s, so about 71 s per match. A season would
take about **7 hours** (A) or **28 hours** (B) on LAPTOP.

Suggested default: **A**, as in team chess or team darts matches.
Nothing waits on this now; it is for the later league work.

**Your response: TBD**

> **AI note (2026-12-17, timings revised at your request):** the same
> four full 30-minute matches (seeds 0 to 3, four at a time on LAPTOP)
> now take **130 s** in all, about **32.5 s per match**, against 248 s
> with this morning's code (284 s on 2026-12-08). The scores are the
> same either way (the speed-ups change no result). A season would take
> about **3.3 hours** (A, 360 matches) or **13 hours** (B, 1,440) on
> LAPTOP, against about 7 and 28 hours before. These four matches
> scored 31 goals (7.8 per 30 minutes; from 6 to 12 a match).

> **AI note (2026-12-23, timed for the offshoot at your request):** the same four full
> matches take **43 s**, about **11 s per match**, three times faster than the original.
> On LAPTOP a season would take about **65 minutes** (A, 360 matches) or **4.3 hours** (B,
> 1,440). They finished 6-4, 5-3, 4-3 and 2-3.
> Later the same day, with the three new thinking skills, a match takes about **21 s**, so a
> season is about **2.2 hours** (A) or **8.6 hours** (B).

### Q71 — Stuck attacks: should the attacker keep a second piece in support? (step 5.6 part 3)

Traced on 2026-12-08: 20 seeded matches (2-minute halves, after the
own-goal fix), 50 stuck attacks. A stuck attack is one where no
attacking piece can legally reach the ball, so the attacker makes a
blocking move and loses it.

- **Where:** 37 of 50 with the ball inside the shooting area, 6 just
  outside it.
- **How it gets there:** 46 of 50 straight after an **advance** by the
  piece on the ball; 23 of 50 in the attack that starts at the kick-off,
  after 3 to 11 flicks.
- **The usual board (23 of 50):** the piece on the ball has used its
  three touches; one teammate, about 300 to 400 mm back, has a defender
  block-flicked across its path; the other two are more than 600 mm away
  (out of flick range), usually still on the line-defence spots near
  their own shooting line. Only 1 of the 50 had any clear straight route
  to the ball.

So one piece carries the ball the length of the pitch on its own. Its
support never comes up, because a piece only moves when it plays the
ball. Deep in the opponent's half it finds no scoring shot and no
teammate in range, the defender cuts the one remaining lane, and the
attack ends stuck. The existing lookaheads (Q44, Q69) do not stop this:
while the carrier is next to the ball the defender cannot cut its own
route, so its first two touches pass the check, and by the third touch
every option is already a dead end.

- **A. Prefer support:** among flicks that keep the ball safely, rank
  one that leaves **at least two** attacking pieces with touches left (the
  flicker included) able to reach the ball above one that leaves only
  one, before progress (a possession-safety rule like Q30). No extra
  simulation, so no slower decisions. Expected: more passes to bring
  teammates into play, fewer lone runs and stuck attacks; attacks may
  take more flicks. One named setting (a later passing-style trait, T9,
  could drive it).
- **B. Look further ahead:** extend the dead-end lookahead to two
  touches, so the carrier sees earlier that it is running out of
  options. More exact, but slower decisions (they are already about
  0.3 s on average).
- **C. Leave it:** a lone forward crowded out and losing the ball is
  realistic; only the "stuck" label and the blocking move are unusual.
  Move on to the other candidates.

Suggested default: **A**, measured with the match harness (20 or more
seeds) before it is kept, as for Q44 and Q69.

**Your response: So this is a tactic used by expert Subbuteo players, working in groups of three to advance up the pitch. I like the idea that this is traits based. Go with option 'A' but keep in mind I'd eventually like the option for some teams to prefer a 'long ball' style of attack.**

> **AI note (2026-12-08):** Recorded: A, built behind two named settings,
> `PREFER_SUPPORT` (on) and `SUPPORT_MIN_ROUTES` (2) in
> `sim_ai_verify.py`, and measured with the match harness before it is
> kept. The expert "groups of three" tactic and a later **long-ball**
> style (some teams preferring to play the ball forward quickly, with
> less support) are noted under T9 (passing style) and T2 (risk), so a
> trait can turn the preference down or off per team.

### Q72 — The support preference did not help: keep it on? (follow-up to Q71)

Measured on 2026-12-08: 20 seeded matches (seeds 0 to 19, 2-minute
halves), the same seeds with the preference off and on:

| | Off | On | On, without seed 15 |
|---|---|---|---|
| Goals | 42 (1 own goal) | 42 (3 own goals) | 40 |
| Stuck attacks | 50 (17%) | 105 (31%) | 57 (against 45 off) |
| Saves | 34 | 30 | |
| Attacks | 290 | 344 | |
| Attacker decision mean | 256 ms | 259 ms | |

48 of the 105 come from one match (seed 15, a deadlock, see Q73). Even
without it, stuck attacks rise (45 to 57) and goals stay the same. The
likely reason: with the line defence the other pieces are usually
600 mm or more from the ball, so most of the time no flick leaves two
pieces in reach, and the preference changes little; where it does
choose, it does not stop the defender cutting the lane.

- **A.** Keep the code but switch it **off** (`PREFER_SUPPORT = False`),
  so a later passing-style trait (T9) can use it; back to the measured
  baseline. Then try another approach to the lone runs (for example
  Q71 B, looking two touches ahead), or move on.
- **B.** Keep it on anyway.
- **C.** Remove the code.

Suggested default: **A**.

**Your response: A**

> **AI note (2026-12-08):** Recorded and done: `PREFER_SUPPORT = False`
> (the code and its tests stay, for a later passing-style trait, T9).
> Results are back to the measured baseline.

### Q73 — A ball resting on the goal line in the goal mouth: both teams stuck (found 2026-12-08)

In seed 15 (support on) the ball came to rest across away's goal line,
inside the goal mouth, beside away's goalkeeper (its centre 1 mm in
front of the line). Then:

- **Away** (whose goal it is) can reach it, but every flick it can make
  pushes the ball into its own net. Since today's fix the AI no longer
  chooses a flick it can see is an own goal, and the last-resort flick
  never allows one either, so away is stuck.
- **Home** cannot reach it: every path is blocked by the keeper or
  defenders.

So the two teams swapped stuck moves 46 times in a row, for about 20
seconds of match time, until the board changed. The same board could
arise with or without the support preference. Before today's fix,
away would simply have scored the own goal.

- **A. Dummy goalkeeper flick:** your note on Q59. When the ball is at
  rest inside a team's own goal area and that team has the ball but no
  legal flick, it plays the ball out with its **dummy goalkeeper**
  piece, as real players do. Simplest form: one flick from behind the
  goal line, aimed out of the goal area away from the goal. The rules
  and the goalkeeper section would need a new item.
- **B. Allow the own goal as a last resort:** if the only legal flicks
  are own goals, play one (the team concedes). Simple, but an AI player
  would never really choose that.
- **C. Break a repeated deadlock:** if two stuck attacks follow each
  other with the ball not moved, the team defending that goal gets a
  restart (for example the ball placed on the goal-area line).

Suggested default: **A**. It matches real Subbuteo and your earlier
note, and it only applies in this rare position.

**Your response: A - but rather than a dummy goalkeeper piece could we use the actual rectangular goalkeeper, with forward shunting movement allowed in these scenarios. **

> **AI note (2026-12-08):** Recorded: use the real goalkeeper, allowed
> to move forward in these positions, instead of a dummy keeper. A
> geometry check shows a forward shunt alone cannot reach the positions
> seen so far; the details are asked in Q75.

### Q75 — How the goalkeeper plays a ball stuck at its goal line (follow-up to Q73)

The keeper's centre is 22 mm from its goal line, so its back face is
18 mm out and its front face 26 mm out. In every stuck position seen so
far near a team's own goal, the ball was **level with or behind** the
keeper, never in front of it:

- Seed 15 (the deadlock): ball centre 0.5 mm from the line, wholly
  between the keeper's back face and the goal line, just beside the
  keeper.
- 4 of the 50 stuck attacks with the support preference off: ball
  centre 8 to 13 mm from the line (its front edge 19 to 24 mm out,
  level with the keeper's depth), to one side of the keeper.

A keeper moving **forward** goes away from such a ball, and one moving
**back** toward the line would knock it into its own net. So the keeper
needs one of these moves:

- **A. Sideways knock:** the keeper slides along its rod into the ball
  from the side, knocking it along and away from the goal mouth. Works
  when the ball is level with the keeper (the 4 cases), not when it is
  wholly behind it (seed 15). For seed 15, fall back to B or C below.
- **B. Rod in and out as well as sideways:** the keeper may also move
  back and forward along the pitch inside the goal area (from the goal
  line out to the goal-area line) when the team is stuck. It positions
  itself beside the ball, then shunts at an angle to push the ball out
  of the goal mouth. Covers more positions, but a ball tight against
  the line in the mouth (seed 15) may still only go in.
- **C. Keep your original A, the dummy goalkeeper flick, for a ball
  the real keeper cannot play out** (behind it), and use A or B where
  the keeper can reach the ball.

Common to all, suggested:

1. It applies only when the team in possession has **no legal flick**
   (it would otherwise be stuck) and the ball is at rest within its own
   goal area.
2. Each move is simulated first: it must not touch any other piece, and
   it must not put the ball into the team's own net. If no such move
   exists, the team makes its usual stuck move.
3. The keeper's touch counts as a touch (Q4) and **the team keeps
   possession**; its field pieces then play on.
4. The keeper's normal positioning (sideways at 22 mm, Q58 and Q66) is
   unchanged; afterwards it returns to its normal line.

Suggested default: **C with A** (sideways knock when the keeper can
reach the ball; the dummy goalkeeper flick when it cannot), plus points
1 to 4. If you would rather not have a dummy keeper at all, **B**, with
seed 15's kind of position left as a stuck move.

**Your response: What about changing the goalkeeper's field position entirely and having them set further back towards the goal line, would that reduce these stuck positions?**

> **AI note (2026-12-08, answering your question):** Measured: 20 seeded
> matches (seeds 0 to 19, 2-minute halves, support preference off), the
> keeper's centre moved from 22 mm to 12 mm and 4 mm from its goal line
> (code unchanged; the distance patched for the test):
>
> | Keeper centre from the line | 22 mm (now) | 12 mm | 4 mm (back face on the line) |
> |---|---|---|---|
> | Goals | 42 | 50 | 56 |
> | Own goals | 1 | 7 | 4 |
> | Saves | 34 | 32 | 26 |
> | Stuck attacks | 50 (17%) | 44 (15%) | 59 (19%) |
>
> So **no**: moving the keeper back does not reduce stuck attacks
> overall (a small drop at 12 mm, a rise at 4 mm), and it costs a lot:
> a keeper nearer the line covers less of the goal, so goals rise by a
> fifth to a third and saves fall, and own goals rise too. Stuck
> positions at a team's own goal line are only a small part of the
> stuck attacks (about 4 or 5 of 50); most come from the lone forward
> (Q71). Suggested: keep the keeper at 22 mm.
>
> For the goal-line positions themselves, the choices above still
> stand, plus one more:
>
> - **D. Leave it for now:** the long goal-mouth deadlock was seen once
>   in 40 matches (with the support preference on); the other goal-line
>   cases end after one stuck move. Watch for it in later runs.
>
> Suggested: **C with A** if you want it fixed now, otherwise **D**.

**Your response: I agree C with A but how would that look visually? By dummy goalkeeper are we saying the rectangular piece free moves behind the ball? Or introducing a temporary circular piece in place of the goalkeeper.**

> **AI note (2026-12-08, answering your question):** Recorded: C with A.
> Proposed look, to confirm:
>
> - **Sideways knock (A):** nothing new on screen. The rectangular
>   keeper slides along its rod, as it does now, into the side of the
>   ball and knocks it away.
> - **Dummy goalkeeper flick (C):** a **temporary circular piece**, as
>   in real Subbuteo, not the rectangular keeper moving freely. The
>   rectangular keeper stays on its rod where it is. The dummy is drawn
>   like a field piece (the same 21 mm two-colour disc in the team's
>   colours, with a thin ring to mark it as the keeper's), appears in
>   the net just behind the ball, flicks the ball out of the goal mouth
>   toward the pitch, and is removed as soon as everything has stopped.
>   The message line says, for example, "Away goalkeeper plays the ball
>   out". In the physics it is a one-off piece allowed inside the net
>   (field pieces never are), and it may touch only the ball.
>
> If that look is right, the build plan is in the session; nothing is
> built until you approve it.

> **AI note (2026-12-08):** You agreed the suggestions given in the
> session (knock at the keeper's normal 300 mm/s first, faster only if
> needed; the dummy flick up to full strength, as the team's own move)
> and asked whether the dummy appears or slides in from off the pitch.
> Options, all drawing only (the physics places the dummy at its spot
> when the flick starts):
>
> - **A. Rest beside the goal and slide in:** the dummy is drawn
>   resting in the frame beside its own goal all match, as on a real
>   table; when needed it slides (about half a second) to its spot in
>   the net behind the ball, flicks, and slides back once play stops.
> - **B. Slide in only when needed:** as A, but hidden the rest of the
>   time; it slides in from the frame beside the goal and back out.
> - **C. Appear and vanish:** it simply appears at its spot, flicks, and
>   disappears.
>
> Suggested: **B**: the move is easy to follow, and the frame stays
> clear the rest of the time. The slide time counts on the match clock,
> as the keeper's slide does.

> **AI note (2026-12-08, your choice in the session):** **A**, as on a
> real Subbuteo table: each team's dummy goalkeeper rests in the frame
> beside its own goal all match, slides to its spot behind the ball
> when needed, and slides back once play stops. The plan is updated in
> `AI_NOTES.md`; not to be built until you say so.

### Q74 — Move tuning to 11-a-side (10 outfield pieces)? (from your question, 2026-12-08)

You asked whether more pieces would help, since Subbuteo usually has 10
outfield pieces. Trial on 2026-12-08: four seeded matches each (seeds 0
to 3, 2-minute halves, support preference off), against 5-a-side on the
same seeds:

| | 5-a-side, line defence | 11-a-side, 4-4-2 | 11-a-side, line defence (10) |
|---|---|---|---|
| Goals | 5 | 9 | 10 |
| Attacks | 46 | 55 | 61 |
| Stuck | 9 (20%) | 7 (13%) | 7 (11%) |
| Saves | 7 | 8 | 8 |
| Attacker decision mean | about 250 ms | 706 ms | 801 ms |
| Compute per match (4 at once) | about 35 s | 77 to 98 s | 93 to 115 s |

- **Stuck attacks fall** (20% to 11 to 13%): with more pieces, a
  teammate is usually within reach of the ball, which is what Q71 tried
  to force.
- **Goals rise**, not fall (5 to 9 or 10 over the same four matches).
- **Decisions take about three times as long**. In the headless harness
  the clock adds a fixed 0.2 s per decision, so this only costs run
  time; in the match view the clock is real time, so thinking takes
  match time. A season on LAPTOP would grow from about 7 hours to about
  20.
- Four matches each is a small sample; the code needs no change to run
  11-a-side, only a formation.

Options:

- **A.** Keep tuning at 5-a-side (fast to measure), and move to
  11-a-side later as a separate step (with formations, speed work and
  the match view).
- **B.** Switch the tuning and the full match to 11-a-side now (4-4-2 or
  the 10-piece line defence), accepting slower runs.
- **C.** Tune both: measure every change at 5-a-side and check it at
  11-a-side too.

Suggested default: **A** for now, but treat 11-a-side as the target the
tuning must work for; Q72 and Q73 apply either way.

**Your response: A**

> **AI note (2026-12-08):** Recorded: tuning stays at 5-a-side;
> 11-a-side is a later step and the target the tuning should work for.

### Q76 — Play-out: try the dummy when no knock keeps the ball? (follow-up to Q75)

The goalkeeper play-out was built on 2026-12-09. As the rules say, the
dummy goalkeeper is used only when the keeper **cannot reach** the ball:
if any sideways knock touches the ball legally, the keeper knocks it,
even when every knock loses the ball.

Seen in the match harness (seed 6, 01:25): the keeper's knock was legal
but sent the ball along the goal line inside the goal-area span, which
passes possession to the other team. A dummy flick out toward the pitch
might have kept it. (Before the play-out the team would have made a stuck
move and lost the ball anyway, so nothing got worse.) Play-outs are rare:
2 in 20 matches.

- **A.** Try the dummy flicks too when no knock keeps the ball, and play
  whichever keeps it (a knock still first if it does). Costs up to about
  36 more simulations in those cases.
- **B.** Keep the rule as built: the dummy only when no knock is legal.

Suggested default: **A**. The rules' "Dummy goalkeeper flick" line would
change to "when no knock can play the ball out and keep it".

**Your response: A**

> **AI note (2026-12-09):** Recorded and built: when no knock keeps the
> ball, the dummy flicks are tried too and the best one that keeps it is
> played; a knock that keeps the ball still comes first, and if nothing
> keeps it the keeper's legal knock is played. The rules' "Dummy
> goalkeeper flick" line ("when the goalkeeper cannot reach the ball")
> should change when you ask.

### Q77 — Flick error size for equal players (tuning candidate 1, 2026-12-10)

Today every real flick has a bell-shaped error of at most 1 degree of aim
and 3% of strength (Q61). Measured on 2026-12-10: 20 seeded matches each
(seeds 0 to 19, 2-minute halves, full-match settings), only the error
limits changed:

| Error limits (aim / strength) | 1 deg / 3% (now) | 1.5 deg / 4.5% | 2 deg / 6% | 3 deg / 9% |
|---|---|---|---|---|
| Goals (own goals) | 42 (1) | 33 (2) | 31 (3) | 25 (4) |
| Goals per 30 minutes | 15.8 | 12.4 | 11.6 | 9.4 |
| Attacks | 292 | 333 | 363 | 508 |
| Saves | 35 (12%) | 33 (10%) | 29 (8%) | 27 (5%) |
| Blocked by a defender | 17% | 22% | 21% | 14% |
| Missed flick | 10% | 13% | 16% | 26% |
| Fouls | 4% | 9% | 11% | 13% |
| Stuck | 17% | 17% | 15% | 22% |
| Illegal block-flicks | 2 | 1 | 1 | 10 |

Attacker decision time is the same at every size (mean about 250 ms).

What it shows:

- A larger error lowers scoring, but mostly by making attacks fail on
  their own (misses and fouls), not by better defending: saves go
  **down**, because fewer shots are on target. Own goals rise a little
  (from flick error, not from the AI's choice).
- The gain shrinks after 1.5 times: 2 times takes only 2 more goals off.
- At 3 times a quarter of all attacks end with the piece missing the
  ball, and stuck attacks and illegal block-flicks rise: it no longer
  looks like controlled play.
- Equal players are the **average** baseline (G2); traits T3 and T4
  will make the error smaller or larger per team, so the average needs
  room both ways.

Options:

- **A.** Raise the limits to **1.5 degrees and 4.5%** (one and a half
  times). About a fifth fewer goals; fouls rise to about 1 attack in 11.
- **B.** Keep 1 degree and 3%, and lower scoring through the defending
  candidates next (shot-line blocking, closing in).
- **C.** Raise to 2 degrees and 6%.

Suggested default: **A**. It is a modest change for an average player,
leaves room for better and worse players at the traits stage, and the
defending candidates still follow. Only the match and the match view
change; the scenario harness keeps exact flicks by default. The rules'
"Flick accuracy" figures (1 degree, 3%) would change.

**Your response: Agree option A only on the basis we're not nerfing attacks, whilst I want a realistic Subbuteo simulator I still want it to be entertaining.**

> **AI note (2026-12-10):** Recorded and built: both equal players'
> flick error limits are now 1.5 degrees of aim and 4.5% of strength
> (`sim_variation.FlickVariation` defaults, used by
> `EQUAL_PLAYER_VARIATION`). Your condition is recorded as a standing
> principle for the tuning: the game should stay entertaining, so the
> attacker's own decision-making is not weakened. This change leaves the
> attacking AI's choices exactly as they were; only the real flick
> varies a little more. The next candidates work on the defending, and
> each is reported with its effect on goals and attacks before it is
> kept. The rules' "Flick accuracy" figures (1 degree, 3%) should change
> when you ask.

### Q78 — Shot-line blocking near goal: which change to measure? (tuning candidate 2, 2026-12-10)

Measured on 2026-12-10 (20 seeded matches, seeds 0 to 19, 2-minute
halves, full-match settings, no code changed):

- **Shots:** 79 (20 goals, 21 saves, 7 over the goal line in the
  goal-area span, 6 missed, 3 hit a defender, 19 played on). At the
  moment of the shot, the goal mouth was on average **58% covered by the
  keeper, 13% by field pieces and 29% open**. Only 15 of 79 shots had any
  field piece in the way.
- **Just before the shot,** the defender had closed in on the shot line
  30 times, fully blocked a **pass lane** 29 times, could not move 11
  times. The shot line could not be reached in 64 of 79 cases.
- **All defender responses with the ball within 380 mm of goal (660):**
  shot line already blocked 165, blocked now 129 (whenever a piece could
  reach it, it did), **out of reach 366 (55%)**.
- **Why out of reach:** almost always the cap. Per piece: 899 times out
  of reach within its cap, 553 times the piece was held still because it
  already blocked a pass lane (Q28), only 12 times for legality or a
  blocked path. The best piece fell short by a median of **88 mm**
  (quarter of cases under 46 mm, three quarters under 124 mm).
- When the shot line is out of reach, the defender takes a full block on
  a pass lane before closing in on the shot line (it closes in only when
  no route at all can be reached).

Options to measure (each changes only the defending, not the attacker;
each would be one named setting):

- **A. Shot line first when near goal:** with the ball within 380 mm,
  closing in on the shot line ranks above a full block on a pass lane.
- **B. Free a pass-lane blocker for the shot line:** near goal, a piece
  held still because it blocks a pass lane may move to the shot line
  when no other piece can reach it.
- **C. A larger cap for shot-line moves near goal only** (for example
  +10 points), since the shortfall is usually the cap.
- **D. A and B together.**

Suggested: measure **A, B and D** first (20 seeds, goals and how attacks
end), and C only if they do little. A and B change the rules' defender
priorities ("Defender" 2 to 4, and Q28's "kept in place"); C changes the
cap rule.

**Your response: Agree your recommendation.**

> **AI note (2026-12-10):** Recorded: measure A, B and D (20 seeds,
> scratch patches only), report goals and how attacks end, and try C only
> if they do little. Nothing is kept until you choose.

### Q79 — A seeded match replay viewer (from your note, 2026-12-10)

You asked for a way to watch the exact plays the headless harness
measures. The match view cannot do it today: its clock is real time, so
the same seed gives the same flicks but not the same match (Q63).

Suggested: a replay mode in the match view that plays a seed with the
harness's fixed clock (exactly the harness match), with pause, step to
the next flick, speed (0.5x, 1x, 2x, 4x), and a jump to the next event
(goal, save, stuck attack). Started as `python demo_match.py --replay
SEED` (and optionally from the setup screen). Planning would run before
each flick as now, so it watches at roughly the harness's pace.

- **A.** Build it now, before the tuning candidates continue.
- **B.** Build it after candidate 2.
- **C.** Later (for example with the traits stage).

Suggested: **B**.

**Your response: Confirm what this replay viewer would give me?**

> **AI note (2026-12-10, answering your question):** It would let you
> watch, in the normal match window, exactly the match the harness
> reports for a seed: the same flicks, the same errors, the same goals,
> saves and stuck attacks, at the same clock times. For example, when I
> report "seed 4, a save at 01:47", you could open seed 4, jump to that
> moment and see it. In practice:
>
> - **Pick a seed** (and half length) and the match plays exactly as in
>   the harness, every time you open it.
> - **Controls:** pause, step one flick at a time, speed 0.5x to 4x,
>   and jump to the next goal, save, foul, stuck attack or change of
>   possession. The message line names each event as today.
> - **Before and after:** after a tuning change, the same seed can be
>   watched again to see how the play differs (the match will usually
>   go a different way from the first changed decision on).
>
> What it would not give: you cannot move pieces or change the board
> (the AI tester is for that), and the AI still needs its thinking time
> before each flick, so jumping ahead takes a few seconds per minute of
> match. It changes no rules and no results; it only draws what the
> headless match already does.
>
> Choose A (now), B (after candidate 2, suggested) or C (later).

**Your response: B.**

> **AI note (2026-12-10):** Recorded: the replay viewer is built after
> candidate 2, once you approve its plan.

### Q80 — Session start and end checks (from your note, 2026-12-10)

Today `CLAUDE.md` asks for all twelve commands (tests, ten scenario
runs, the match harness) at the start of every session, and again at the
end when code changed. They take about 5 minutes of machine time at the
start. Since you use LAPTOP only and the code changes only in sessions,
the start-of-session run rarely finds anything: in the last eight
sessions it always matched.

Suggested: **keep the end-of-session runs** (they set the baselines
after a change); at the start, run only the test suite and the match
harness, in the background while work begins, and the full set only
when the machine changed, a pull brought code from elsewhere, or Python
or pygame changed. `CLAUDE.md` would change; it is not edited until you
say so.

- **A.** As suggested.
- **B.** Keep all twelve at both ends.
- **C.** No start checks at all; end checks only.

**Your response: A**

> **AI note (2026-12-10):** Recorded and done at your request:
> `CLAUDE.md` now starts the test suite and the match harness in the
> background at the start of a session, and runs the full set only when
> the machine changed, a pull brought outside code changes, or Python or
> pygame differ. End-of-session runs are unchanged.

### Q81 — Shot-line blocking measured: which to keep? (follow-up to Q78, 2026-12-10)

Measured as you agreed in Q78: 20 seeded matches each (seeds 0 to 19,
2-minute halves, full-match settings), only the defender's choice near
goal (ball within 380 mm) patched; the attacker is unchanged.

| | Today | A: shot line first | B: free a pass-lane blocker | D: A and B |
|---|---|---|---|---|
| Goals (own goals) | 33 (2) | 33 (0) | 32 (2) | 31 (0) |
| Saves | 33 | 38 | 45 | 40 |
| Stuck | 55 (17%) | **32 (10%)** | 54 (15%) | **32 (10%)** |
| Blocked by a defender | 74 | 82 | 77 | 79 |
| Goal-line transfer | 26 | 37 | 36 | 35 |
| Missed flick | 44 | 36 | 41 | 40 |
| Fouls | 29 | 37 | 34 | 39 |
| Attacks | 333 | 333 | 358 | 334 |
| Attacker decision mean / max | 279 ms / 5.1 s | 262 ms / 4.6 s | 340 ms / 6.0 s | 356 ms / 5.9 s |

What it shows:

- **None changes the number of goals** beyond chance (31 to 33 in 20
  matches). The shortfall is mostly the cap (Q78), and none of these
  changes the cap.
- **A changes how attacks end:** stuck attacks fall from 17% to 10%,
  with more saves, more balls blocked by a defender and more balls sent
  over the goal line in the goal-area span. Closing in on the shot line,
  instead of cutting a pass lane, leaves the attacker a way to the ball,
  so it shoots or loses the ball in play instead of being boxed in. That
  looks more like real play, and the attacker is not weakened.
- **B gives the most saves (45)** but leaves stuck attacks as they are,
  and decisions are slower.
- **D** is close to A, with slower decisions.

Options:

- **A.** Keep A (shot line first near goal), as one named setting. The
  rules' "Defender" priorities would change: near goal, closing in on
  the shot line comes before blocking a pass lane.
- **B.** Keep A and also measure C (a larger cap for shot-line moves
  only, for example +10 points) on top of it, since goals did not fall.
- **C.** Keep D.
- **D.** Keep none; move on to candidate 3 (the closing-move gain).

Suggested: **B**: keep A for the more realistic attack endings, then
see whether a stronger shot-line move lowers scoring through better
defending, not a weaker attack.

**Your response: B.**

> **AI note (2026-12-10):** Recorded and built: near goal the defender
> blocks the shot line, else closes in on it, else blocks a pass lane,
> else closes in on one (`SHOT_LINE_FIRST_NEAR_GOAL` in
> `sim_ai_defence.py`, on). The attacker's lookahead predicts the same
> order, so single matches differ from the trial, but the totals agree
> (seeds 0 to 19: 33 goals, stuck 34, 10%). C (a larger cap for
> shot-line moves only) is being measured on top. The rules' "Defender"
> priorities should change when you ask.

### Q82 — A larger cap for shot-line moves near goal? (option C, 2026-12-10)

Measured on top of A (now built), 20 seeded matches each (seeds 0 to 19,
2-minute halves, full-match settings). Only shot-line moves near goal
(blocks and closing in) get the extra cap; pass-lane moves keep the
normal cap (30% near the ball to 70% at 400 mm). The attacker is
unchanged, and its lookahead sees the same defender.

| | Before A | A (built) | A + 10 points | A + 20 points |
|---|---|---|---|---|
| Goals (own goals) | 33 (2) | 33 (1) | 26 (0) | 17 (2) |
| Goals per 30 minutes | 12.4 | 12.4 | 9.8 | 6.4 |
| Saves | 33 | 37 | 32 | 17 |
| Blocked by a defender | 74 | 87 | 93 | 92 |
| Stuck | 55 (17%) | 34 (10%) | 52 (15%) | 65 (19%) |
| Missed flick | 44 | 39 | 42 | 46 |
| Illegal block-flicks | 1 | 2 | 2 | 6 |
| Attacker decision mean | 279 ms | 307 ms | 327 ms | 314 ms |

What it shows:

- **+10** lowers scoring by about a fifth through better defending:
  more attacks are blocked, saves stay about the same, so shots still
  come. But stuck attacks rise again, most of the way back to before A.
- **+20** halves both goals and saves: the defence now covers the goal
  so well that fewer shots are taken at all. Stuck attacks are the
  highest of all, and illegal block-flicks rise (a stronger flick near
  the ball, with flick error, touches the ball more often). Close to
  your 2 to 8 guide, but play would look more blocked and less
  entertaining.
- Equal players are the average baseline (G2); a stronger defensive
  trait (T6) could later use a bonus like this.

Options:

- **A.** Keep +10 for shot-line moves near goal (one named setting).
- **B.** Keep +20.
- **C.** Keep neither (A alone); move on to candidate 3, the
  closing-move gain, which may cut the stuck attacks that +10 brings.
- **D.** Keep +10 and look at the rise in stuck attacks next.

Suggested: **A**. It lowers scoring through defending, not a weaker
attack, and keeps saves and shots. Stuck attacks are the remaining cost;
candidate 3 is the next lever. The rules' "Strength cap" would gain a
near-goal shot-line exception.

**Your response: A.**

> **AI note (2026-12-10):** Recorded and built: shot-line blocks and
> closing moves near goal get 10 points on top of the usual block-flick
> cap (`SHOT_LINE_CAP_BONUS` = 0.10 in `sim_ai_defence.py`); pass-lane
> moves keep the usual cap. The rules' "Strength cap" and "Defender"
> sections should change when you ask. Next: candidate 3, the
> closing-move gain.

### Q83 — The closing-move gain (tuning candidate 3, 2026-12-10)

When no defending piece can reach across a route, the defender "closes
in": it flicks the piece that can end nearest the route toward it. Today
that move counts only if it brings the piece at least **10 mm** nearer
the route (`MIN_CLOSING_GAIN_MM`); a move that gains less is not made,
and the defender tries another piece, another route, or does not move.

Measured on 2026-12-10 (match harness, 2-minute halves, full-match
settings; only this value changed, for the real defender and for the
attacker's prediction of it):

| Gain | Seeds | Goals (own goals) | Saves | Blocked | Stuck | Defender: closing in / no move |
|---|---|---|---|---|---|---|
| 0 mm (any gain) | 0 to 19 | 26 (0) | 31 | 88 | 49 (14%) | 547 / 222 |
| 5 mm | 0 to 19 | 26 (0) | 32 | 93 | 52 (15%) | 545 / 218 |
| **10 mm (now)** | 0 to 19 | 26 (0) | 32 | 93 | 52 (15%) | 545 / 218 |
| 20 mm | 0 to 19 | 27 (0) | 29 | 93 | 41 (12%) | 554 / 205 |
| 40 mm | 0 to 19 | 30 (3) | 29 | 86 | 35 (11%) | 563 / 212 |
| **10 mm (now)** | 20 to 39 | 38 (3) | 32 | 82 | 40 (12%) | 528 / 165 |
| 40 mm | 20 to 39 | 32 (3) | 31 | 85 | 35 (11%) | 523 / 181 |

What it shows:

- **Lowering it changes nothing:** 5 mm plays exactly the same matches,
  and 0 mm almost the same. When a closing move is possible it nearly
  always gains far more than 10 mm, so the setting rarely decides
  anything. It is a weak lever.
- **Raising it to 40 mm cuts stuck attacks** by about a fifth over 40
  matches (92 to 70), with goals about the same (64 to 62, own goals
  included) and saves the same. Defenders stop making small shuffles
  of 10 to 40 mm; the attacker is boxed in less often.
- The effect is concentrated in a few matches; about half the matches
  are identical. Seed 2 shows it most (9 stuck attacks to 2): watch it
  from 03:30, where Away is stuck seven times in 25 seconds as the ball
  stays hemmed in near the goal. Seed 30 (5 stuck to 0) is the other.
- The reason is not traced yet: the smaller closing moves may be the
  ones that finish boxing the ball in.

Options:

- **A.** Raise it to **40 mm** (one named setting). Defenders make
  fewer, more purposeful closing moves; fewer stuck attacks; scoring
  unchanged. The rules' "Close in" says "10 mm or more, provisional".
- **B.** Raise it to 20 mm (measured on seeds 0 to 19 only: stuck 52 to
  41).
- **C.** Trace seeds 2 and 30 first to see which closing moves boxed the
  attacker in, then decide.
- **D.** Keep 10 mm and move on to candidate 4 (the flick delay, pace
  only).

Suggested: **A**. It improves how attacks end through the defending,
without touching the attacker, and does not raise scoring. If you would
rather know the reason first, C.

**Your response: C. Then decide.**

> **AI note (2026-12-10, traced as you asked):** Every closing move in
> seeds 0 to 39 was traced at today's 10 mm, with the gain measured on
> the move as played and what the 40 mm rule would have done instead on
> the same board.
>
> - Of 1,075 closing moves, only **24 (2%)** gained less than 40 mm
>   (2 gained 10 to 20 mm, 4 gained 20 to 30 mm, 18 gained 30 to 40 mm).
> - **None of those 24 was followed by a stuck attack.** With the 40 mm
>   rule, 22 of them would have become a different closing move and 2
>   no move.
> - Across all closing moves, only 19 (2%) were followed straight away
>   by a stuck attack, all after large moves.
>
> So the small closing moves do not box the attacker in. Why did 40 mm
> show fewer stuck attacks? Changing even one move sends the rest of
> the match a different way (different positions, so every later flick
> error lands differently). In seed 2, the first difference is at
> 02:37, where Away closes in by only 15 mm today and would not move at
> 40 mm. From there the match goes another way, and the run of seven
> stuck attacks from 03:34 does not happen. That is chance, not the
> setting. Twenty or forty short matches are not enough to see a
> difference of this size reliably.
>
> Suggested now: **D**, keep 10 mm and move on to candidate 4 (the
> flick delay). For later candidates, measure on more seeds (60 or
> more) before judging a change of a fifth or less.

**Your response: D**

> **AI note (2026-12-10):** Recorded: the closing-move gain stays at
> 10 mm; no code change. Candidate 3 is closed; next is candidate 4,
> the flick delay, measured on 60 or more seeds.

### Q84 — The flick delay: keep 1 s or slow the game? (tuning candidate 4, 2026-12-11)

After every flick has settled (and after each block-flick and change of
possession) play pauses for **1 second** before the next flick. The
pause counts on the match clock. Today a match averages one attacking
flick every **2.4 seconds** of match clock: about 1 s of pause, about
1 s of pieces moving, and the fixed thinking allowance (0.2 s for the
attacker, 0.05 s for the defender).

**The pause changes pace only, not play.** Checked on seed 3: with 1 s
and 2 s the first half plays exactly the same flicks with the same
errors; with 2 s the half simply ends sooner. (The second half then
differs, because the random flick errors carry on from wherever the
first half stopped.) So a longer pause means fewer flicks in a half,
and each attack is played just as before.

Measured on 2026-12-11: 60 seeded matches (seeds 0 to 59, 2-minute
halves, full-match settings), only the pause changed:

| Pause | 1 s (now) | 2 s | 3 s |
|---|---|---|---|
| Match clock per attacking flick | 2.4 s | 3.4 s | 4.4 s |
| Flicks per 4-minute match | 100 | 71 | 55 |
| Goals (own goals) | 90 (6) | 65 (3) | 42 (1) |
| Goals per 30 minutes | 11.2 | 8.1 | 5.2 |
| Attacks | 992 | 700 | 565 |
| Goal / save / blocked | 8% / 9% / 28% | 9% / 9% / 29% | 7% / 8% / 29% |
| Missed / fouls / stuck | 11% / 8% / 12% | 10% / 8% / 9% | 8% / 9% / 11% |
| Goal-line transfer | 10% | 9% | 6% |
| Time up | 12% | 17% | 21% |

How attacks end hardly moves (within chance); only "time up" grows,
because every half still ends one attack and there are fewer attacks.
Goals per 30 minutes fall about in line with the number of flicks.

In the match view the clock is real time, so the AI's thinking (about
0.3 s on average) is added too: today about one flick every 2.7 s of
real time.

Options:

- **A.** Keep 1 s.
- **B.** 2 s (about 8 goals per 30 minutes, the top of your 2 to 8
  guide).
- **C.** 3 s (about 5 per 30 minutes).
- **D.** Other: a different figure, or pauses that differ (for example
  a longer pause after a change of possession than between flicks of
  the same attack).

Points to weigh: this lowers scoring without touching the attack or the
defence at all, so it fits "not nerfing attacks", but it does so by
making the game slower, not by making defending better. The right figure
is how long a real player takes to line up a flick, which is your call.
A longer pause also makes the match view slower to watch. Only the match
and the match view change (the scenario harness has no pause), and a
few tests that rely on match timing may need new seeds.

Suggested: **B**, if a slower, more deliberate pace looks right to you
in the match view; otherwise **A**, and leave scoring to the remaining
candidates and traits.

**Your response: B and perhaps a longer delay after goals to simulate the player piece resetting their pieces to their formation. **

> **AI note (2026-12-11):** Recorded and built: in a match the pause
> after each settled flick is now 2 seconds
> (`MATCH_FLICK_DELAY_SECONDS` in `sim_match.py`). The AI tester keeps
> its own pause. The longer pause after a goal is asked in Q86. The
> rules' "Match flow (headless)" and harness reference figures will need
> updating when you ask.

### Q85 — Missed flicks from a piece right next to the ball (from your replay of seed 18, 2026-12-11)

You saw away pieces very close to the ball miss it completely in seed 18,
at about 01:27 and 02:27. Traced: every missed flick in that match was
planned as a **razor-thin cut**. To send the ball off at a sharp angle,
the piece was aimed to pass the ball's centre at 17.8 to 20.1 mm; it
touches the ball only if it passes within 20.25 mm (the piece and ball
radii added). With perfect aim, as the AI plans it, each one works (a
re-run without error touches the ball and keeps it every time). With
the normal flick error, 0.4 to 0.9 degrees here, the piece slides past:

- 01:27, away-2: 28 mm from the ball, aimed 19.9 mm off centre (0.35 mm
  to spare); a 0.44 degree error misses.
- 02:27, away-3: 56 mm from the ball, aimed 20.1 mm off centre (0.15 mm
  to spare); a 0.92 degree error misses.

The planner accepts an approach up to about 75 degrees off the line the
ball should take, which can need a contact even thinner than the edge;
simulation then keeps the ones that just touch with perfect aim.

Over 20 matches (seeds 0 to 19), 2,001 attacking flicks:

| Aim passes the ball centre at | Flicks | Missed |
|---|---|---|
| under 14 mm | 1,642 | 13 (0.8%) |
| 14 to 17 mm | 157 | 5 (3%) |
| 17 mm or more | 202 (10%) | 24 (12%) |

So a tenth of flicks are these fine cuts, and they cause more than half
of all missed flicks (24 of 42). (Some others will have sent the ball
the wrong way rather than missing it: a fine cut is also very sensitive
in direction.) A real player would not try to clip the very edge of the
ball from close range.

Options (none weakens the attack; each should make it miss less):

- **A. Limit how fine a cut the AI plans:** the piece's aim must pass
  within, for example, **16 mm** of the ball's centre (a cut of at most
  about 50 degrees). A planned flick finer than that is not offered;
  the AI finds another piece or contact. One named setting, so an
  accuracy or intelligence trait (T1, T3) can change it later. The
  last-resort flick keeps its fine contacts (it exists to reach a ball
  wedged against the goalkeeper), and its use is rare.
- **B. Check for a margin by simulation:** before using a flick, the AI
  re-simulates it with the aim turned by the error limit each way and
  ranks a flick that would then miss lower. Closer to how a player
  judges a risky flick, but it means the AI allows for its own error,
  which Q62 left for the traits stage; slower decisions.
- **C. Leave it** until the traits stage: misses are realistic, about 2
  in 100 flicks.

Suggested: **A** at 16 mm, measured on 60 seeds (goals, misses, how
attacks end, stuck attacks, decision time) before anything is kept.

**Your response: In the two examples I referenced the player piece was very close to the ball, should accuracy be based on a) player skills but also b) player piece position to the ball? Surely if I'm very close to the ball my chances of missing are slimmer.**

> **AI note (2026-12-11, answering your question):** Both make sense,
> and (b) already partly holds:
>
> - **(a) Skill:** yes, that is the accuracy trait (T3) at the traits
>   stage: a better player gets a smaller error.
> - **(b) Distance:** the error is an **angle**, so the closer the piece,
>   the smaller the sideways slip at the ball. A 1 degree error moves the
>   piece's path about 0.5 mm at the ball 28 mm away, but about 10 mm
>   600 mm away. So a close piece already misses much less often than a
>   far one for the same flick.
>
> The two misses you saw happened anyway because the AI left itself
> almost **no margin**: 0.35 mm and 0.15 mm. Even a much smaller error
> close in would still miss some of those, and any margin that thin
> would look implausible to a real player, who would not try to clip
> the very edge of the ball. So the cause is the choice of flick, not
> the size of the error.
>
> Suggested: still **A** (the AI does not plan cuts finer than about
> 16 mm off the ball's centre), measured on 60 seeds first. Making the
> error depend on distance as well (a short, gentle flick from close
> being more precise than its angle alone gives) can be added with the
> accuracy trait (noted under T3); it would not fix these misses on its
> own. Reply A, B or C above, or "A and the distance idea at the traits
> stage".

**Your response: A and the distance idea at the traits stage.**

> **AI note (2026-12-11):** Recorded: A, measured first. The 16 mm limit
> is being measured on 60 seeds (planned flicks only; the last resort
> keeps its fine contacts) against today's code, with the goal pause of
> Q86 in place; nothing is kept until you have seen the figures. The
> distance idea is noted under T3.

### Q86 — How long a pause after a goal? (follow-up to Q84, 2026-12-11)

Today, after a goal, play waits until the ball has stopped and then
pauses **2 seconds** before the kick-off; the pieces jump back to their
formation at the kick-off. You suggested a longer pause, as a real
player would take time to put the pieces back. The pause counts on the
match clock.

- **A. 10 seconds.**
- **B. 15 seconds.**
- **C. Other** (give the seconds).

And in the match view, while the pause runs:

- **D. Slide the pieces back to their formation spots** over the pause
  (drawing only, as the dummy goalkeeper slides), so you can see the
  reset.
- **E. Keep the jump at the kick-off** (no drawing change).

Goals are about one per 4-minute match today, so even 15 s changes the
scoring very little; it mainly takes time out of the match after each
goal, as in a real game.

Suggested: **A with D later once the simulation is built and fully tuned, for now go for 5 seconds.**.

**Your response: A with D. In real Subbuteo a player will slide their pieces, they don't lift them off the pitch. Is 10 seconds sufficient time? Seems fine for 5 a side but will it be enough for 10 players? I guess they don't have to line up exactly how they would at the start of the half, within a similar formation shape would be acceptable, a real player wouldn't fuss over exact placements.**

> **AI note (2026-12-11):** Recorded and built: after a goal, once the
> ball has stopped, every field piece, both goalkeepers and the ball
> slide in a straight line to their kick-off spots over 10 seconds of
> match time (`GOAL_RESTART_SECONDS` in `sim_match.py`), and then the
> kick-off is taken. The match view and the replay viewer show the
> slide. (Before, the 2-second pause started at the goal; now the pause
> starts once the ball has stopped, as the rules already say.) The
> pieces are placed, not simulated, so they may pass over each other on
> the way; nothing is decided during the slide.
>
> On your questions:
>
> - **10 field pieces:** probably not enough. Both players reset at the
>   same time, so the time grows with one team's pieces: about 2.5 s a
>   piece gives 10 s for 4 pieces and about 25 s for 10. Suggested: keep
>   10 s now, and make it scale with the number of pieces at the
>   11-a-side step (noted there).
> - **Exact placement:** the kick-off spots stay exact for now, because
>   the rules place the pieces on their formation spots. A small, seeded
>   untidiness in the reset (pieces near, not on, their spots) could be
>   added later if you want it; it would change the kick-off rule, so it
>   would need your decision then.

> **AI note (2026-12-11, your revised answer: "A with D later once the
> simulation is built and fully tuned, for now go for 5 seconds"; in the
> session: "park the long pause for now, it doesn't add value"):**
> Done. The pause after a goal is now **5 seconds**, counted once the
> ball has stopped (`GOAL_RESTART_SECONDS`), and the pieces jump to their
> kick-off spots at the kick-off, as before. The slide is kept in the code
> but switched off (`GOAL_RESET_SLIDE = False`), parked until the
> simulation is fully tuned, with the longer pause and the 11-a-side
> scaling to settle then.

### Q87 — Razor-thin cuts: the 16 mm limit cost goals (follow-up to Q85, 2026-12-11)

Measured as you chose in Q85: 60 seeded matches (seeds 0 to 59, 2-minute
halves, full-match settings, with the 2-second flick pause and a 10-second
goal pause; both runs on the same code), planned flicks refused if their
aim passes more than 16 mm from the ball's centre, the last resort
exempt:

| | Today | 16 mm limit |
|---|---|---|
| Missed flicks | 71 (11% of attacks) | 39 (6%) |
| Goals (own goals) | 56 (2) | 41 (3) |
| Saves | 63 | 45 |
| Fouls | 45 | 64 |
| Exploratory (sampled) decisions | 1,296 | 1,537 |
| Attacker decision time, mean | 290 ms | 318 ms |

Misses nearly halve, but goals fall by about a quarter, saves fall (fewer
shots), and fouls rise. Refusing every fine cut also refuses the good
ones (some shots, and advances that set up a shot), so the AI falls back
to exploratory flicks more often, and those foul more. That weakens the
attack, against your "not nerfing attacks" principle, so I would not keep
it.

Seed 15 (today's code, 2-minute halves) shows the misses: fine cuts at
01:10 (a piece 137 mm from the ball aimed 18.7 mm off centre) and 03:13 (a
pass aimed 19.6 mm off centre); and exploratory flicks from 250 to 390 mm
away aimed 14 mm off centre at 00:21 and 00:53, which a small error over
that distance also turns into a miss.

A better-aimed version uses your distance idea. The margin a flick needs
is how far its aim can drift at the ball: the error limit (1.5 degrees)
times the distance to the ball. A flick is **risky** if its aim passes
the ball's centre closer to the 20.25 mm edge than that margin. For
example, from 40 mm away the margin is about 1 mm, so a cut up to about
19 mm off centre is fine; from 400 mm away it is about 10 mm, so only
flicks within about 10 mm of centre are safe.

Options:

- **A. Distance-based margin, ranked not refused:** risky flicks (planned
  and exploratory) rank below every safe flick of the same kind, but stay
  available when nothing safe exists, so no shot or move is lost
  outright. One named setting (a later accuracy trait, T3, sets it per
  team). Measure on 60 seeds before keeping.
- **B. Simulation check:** as Q85 B (re-simulate with the aim turned each
  way); more exact, slower.
- **C. Keep today's behaviour** and leave the misses to the traits stage.

Suggested: **A**, measured first.

**Your response: A.**

> **AI note (2026-12-11, measured):** 60 seeded matches (seeds 0 to 59,
> today's code with the 2-second flick pause and 5-second goal pause;
> only the ranking changed). Risky flicks (planned and exploratory) were
> ranked below every safe flick of the same kind, never refused:
>
> | | Today | 1.5 degree margin, ranked lower |
> |---|---|---|
> | Missed flicks | 71 | 64 |
> | Goals (own goals) | 58 (2) | 44 (4) |
> | Saves | 62 | 42 |
> | Stuck attacks | 62 | 85 |
> | Attacker decision time, mean | 288 ms | 286 ms |
>
> It does not work: misses hardly fall, and goals and saves fall by a
> quarter to a third, with more stuck attacks. At shooting distance the
> margin is several millimetres, so many useful shots and advances count
> as risky and give way to weaker choices; the misses that remain come
> from flicks chosen anyway (nothing safe was left) or from other causes
> (long flicks falling short). Not kept. See Q88.

### Q88 — What to do about the misses now (follow-up to Q87, 2026-12-11)

Both fixes tried so far (Q85's 16 mm limit and Q87's distance margin)
lower scoring by about a quarter. The fine, edgy flicks are part of what
makes an attack dangerous, so steering the AI away from them weakens it,
against your "not nerfing attacks" principle.

- **A. Keep today's behaviour** and handle misses at the traits stage:
  the accuracy trait (T3), with your idea of a smaller error for a
  short flick from close, would make the near-ball misses rarer
  without changing what the AI chooses. About 1 attack in 10 ends with
  a miss today.
- **B. A narrow version:** mark only the extreme cases as risky, the
  ones you saw, where the aim leaves under 1 mm to spare at any
  distance. It touches far fewer flicks, so it should cost far less,
  but it may also save few misses. Measure on 60 seeds.
- **C. Bring the distance-dependent error forward now** (equal players,
  before traits): the aim error shrinks for short flicks from close to
  the ball, for example scaled down within 100 mm of the ball. The AI's
  choices stay the same; only the real flick changes, as with Q77. This
  makes close misses rarer and slightly helps the attack. Measure on
  60 seeds.

Suggested: **C** if you want the close misses gone now (it matches your
point that a piece next to the ball should rarely miss), otherwise **A**.

**Your response (given in the session on 2026-12-11):** C.

> **AI note (2026-12-11):** Recorded: for equal players the aim error of
> a flick meant to strike the ball shrinks when the piece is close to the
> ball (within about 100 mm), so a piece right next to the ball rarely
> misses; the AI's choices are unchanged. Measured on 60 seeds and
> reported before it is kept. This brings forward part of the distance
> idea noted under T3.

> **AI note (2026-12-11, measured and built, on):** 60 seeded matches
> (seeds 0 to 59, 2-minute halves, today's code with the 2-second flick
> pause and 5-second goal pause). Only flicks meant to strike the ball
> (attacking flicks, the kick-off, the dummy goalkeeper's flick) are
> scaled: the aim error is multiplied by the piece's distance from the
> ball divided by 100 mm, up to 1. Block-flicks are unchanged.
>
> | | Today | Smaller error within 100 mm |
> |---|---|---|
> | Goals (own goals) | 58 (2) | 61 (5) |
> | Saves | 62 | 50 |
> | Missed flicks | 71 | 62 |
> | Stuck attacks | 62 | 78 |
> | Fouls | 49 | 62 |
> | Attacker decision time, mean | 288 ms | 304 ms |
>
> Misses by distance from the ball (seeds 0 to 19, today and with C):
> under 60 mm 1 of 410 and 0 of 379; 60 to 100 mm 1 of 283 and 1 of
> 310; 100 to 250 mm 3 of 416 and 4 of 408; 250 mm or more 19 of 300
> and 13 of 300. So close misses were already rare (the error is an
> angle) and C removes them; most misses are long flicks, which C
> leaves alone. The match totals move within chance (Q83). It does not
> weaken the attack, so it is in the code (`FlickVariation.close_range_mm`
> = 100 in `sim_variation.py`; 0 switches it off), to keep unless you
> say otherwise. A later accuracy trait (T3) can set it per team. The
> rules' "Flick accuracy" section should change when you ask.

### Q89 — Touch count on the score bug (your idea, 2026-12-12)

You asked whether the score bug could show the touch count, as NFL
score bugs show the down and distance. The match view already rings the
piece to play in yellow, but not which touch it is on. Points to settle:

1. **Whose count.** Suggested: the attacking team's active piece (the
   one that last touched the ball, ringed on the pitch): touches used,
   0 to 3. A pass resets the receiver to 0. The defending team shows
   nothing, since it has no touches to count; a possession marker on
   the attacking side (as NFL bugs mark the team with the ball) makes
   it clear who is attacking.
2. **Form.**
   - **A. Three pips** beside the attacking team's badge, filled for
     each touch used (empty, one, two or three filled), plus the
     possession marker. Compact and readable at a glance.
   - **B. Text**, for example `TOUCH 2/3`, in a small pill on the
     attacking team's side, with fixed-width digits.
   - **C. A strip under the score pill** with the touch count and
     other in-game information (for example "Home: 2nd touch"), closer
     to an NFL lower bar. Needs more height than the 80 mm frame gives
     at small window sizes.
3. **Where it applies.** The match view and the replay viewer. The
   replay frames do not record touch counts yet, so the recording would
   store one small number per frame.

This changes the score bug, whose look is a design standard in the
rules ("Score bug rendering standard"), so the rules would gain a
"touch indicator" item when you decide. `demo_scorebug.py` would show
it too. Suggested: **A**, with the possession marker, in the match view
and the replay viewer.

> **AI note (2026-12-12):** Mock-ups of A, B and C were made (scratch
> renders over the real score bug). A and B collide with the match timer
> on the home side at 640 x 480; C fits but covers a little of the pitch
> top. At your request a fourth option was mocked up:
>
> - **D. A and C combined:** a small tab centred under the score pill
>   holding the yellow possession triangle, at the end nearest the team
>   in possession and pointing toward it, and the three pips, filling
>   from the triangle outward. Fits at both window sizes.

**Your response (given in the session on 2026-12-12):** D, but
reversed: the pips start full and one empties with each touch.

> **AI note (2026-12-12):** Recorded: option D showing **touches left**.
> All three pips are lit when the piece has not yet touched the ball;
> each touch empties one, the pip farthest from the triangle first, so
> the lit pips stay next to the triangle. Mock-up re-rendered. Not
> built yet; building it changes `sim_scorebug.py` (the design
> standard), the match view and the replay viewer (which must record
> touch counts), and the rules' "Score bug rendering standard" needs a
> touch indicator item when you ask.

> **AI note (2026-12-12, built):** At your request it was built in
> `sim_scorebug.py` (`draw_scorebug(..., possession=, touches_left=)`),
> the match view, the replay viewer (frames now record the team in
> possession and the touches used) and the `demo_scorebug.py` preview,
> and the rules' "Score bug rendering standard" gained a "Touch
> indicator" item.

### Q90 — A defender held on a pass lane while the shot line is open (from your exact-match screenshot, 2026-12-12)

In the exact match (line defence, 2-minute halves), at 00:59 Away's
away-1 has advanced the ball to 158 mm from Home's goal line. Home's
response is **no move**, and Away scores from there at 01:02. Traced:

- **The shot line is open:** no Home piece stands between the ball and
  the goal.
- **Every Home field piece counts as already blocking a pass lane**,
  and Q28 keeps such pieces where they are: home-3 (68 mm from the
  ball, the last defender) shields the lane to away-4; home-1, home-2
  and home-4 sit across the lanes to away-2 and away-3. So no piece is
  free to move, and the defender does nothing.
- **home-3 could have blocked the shot:** a 39% flick (its near-goal
  cap is 40%) takes it to 116, 470 mm, across the shot line, legally.
- **The lanes to away-2 and away-3 are not real threats:** both are
  about 740 mm from the ball, beyond the 600 mm a full flick can reach,
  yet they hold three Home pieces.

Options (each one named setting, measured on 60 seeds before keeping):

- **A. Free a lane blocker for the shot line near goal:** with the ball
  within 380 mm of goal and no free piece able to block the shot line,
  a piece that is holding a pass lane may leave it to block the shot.
  This is Q78 B. Measured then (20 seeds, before the +10 shot-line cap
  bonus): the most saves (45 against 33), goals the same, stuck attacks
  the same, decisions slower.
- **B. Only count pass lanes to receivers within flick range** (600 mm
  of the ball, or the receiver's real reach). Pieces near far-off,
  harmless lanes are then free to move. It would not have freed home-3
  here (away-4 is 138 mm from the ball), so it does not fix this case
  alone.
- **C. A and B together.**
- **D. Leave it:** a defender shielding the nearest pass is a fair
  choice, and the attack is not weakened.

Suggested: **C**, measured first. A fixes the case you saw; B stops
pieces being tied up by lanes that cannot be used. It improves the
defending without weakening the attack.

**Your response: Agree C.**

> **AI note (2026-12-12):** Recorded: C, measured before it is kept.
> Built behind two settings in `sim_ai_defence.py`, off until measured:
> `FREE_LANE_BLOCKER_FOR_SHOT` (A) and `PASS_LANES_IN_REACH_ONLY` with
> `PASS_LANE_REACH_MM` = 700 (B; a full-strength flick carries the ball
> about 680 mm at most). On the 00:59 board both together have home-3
> block the shot line (A alone the same; B alone frees home-4, which
> closes in on it). Now measuring 60 seeds against the current code.

> **AI note (2026-12-12, measured):** 60 seeded matches (seeds 0 to 59,
> 2-minute halves, full-match settings), today's code against C:
>
> | | Today | C |
> |---|---|---|
> | Goals (own goals) | 61 (5) | 48 (3) |
> | Goals per 30 minutes | 7.6 | 6.0 |
> | Saves | 50 | 33 |
> | Stuck attacks | 78 (11%) | 62 (10%) |
> | Blocked by a defender | 193 (28%) | 183 (29%) |
> | Missed flick | 62 | 67 |
> | Attacks | 686 | 628 |
> | Defender: no move | 355 | 398 |
> | Attacker decision mean | 304 ms | 278 ms |
>
> Scoring falls by about a fifth through the defending (the attacker is
> unchanged); saves fall because more shots meet a field piece before
> the keeper; stuck attacks fall. A fifth on 60 short matches can still
> be partly chance (Q83). The exact match with C: still 1-1, but the
> first goal comes at 01:31 instead of 01:02 (the 00:59 shot is
> blocked).

> **AI note (2026-12-12, confirmed on 60 more seeds, at your request):**
> seeds 60 to 119: goals 56 (4 own) to 39 (5), saves 50 to 39, stuck
> 49 to 55, blocked 198 to 197, attacks 660 to 624. All 120 seeds: goals
> 117 to 87 (7.3 to 5.4 per 30 minutes), saves 100 to 72, stuck 127 to
> 117. The drop holds in both sets, so it is not chance. The defender
> makes no move more often (311 to 428 in seeds 60 to 119): with far-off
> lanes left out, it sometimes has nothing worth doing.

> **AI note (2026-12-12, your decision in the session: "keep C and
> update the docs"):** Both settings are now on
> (`FREE_LANE_BLOCKER_FOR_SHOT`, `PASS_LANES_IN_REACH_ONLY` in
> `sim_ai_defence.py`), with tests. The rules ("Defensive
> block-flicks", "Intercept passes", "Near goal, the shot line first",
> "Defending") and `MODULES.md` were updated at your request.

### Q91 — Team logos: a design studio and an exportable spec (your idea, 2026-12-12)

Four draft templates were rendered (roundel, shield crest, varsity
letter, hexagon). You suggested a design studio where you design logos
and export the details, so an agent or code can recreate them. Proposed
shape, in phases (each built only when you approve it):

1. **A logo spec and a renderer.** A logo is a small JSON file (format
   version, template or shape, colours, texts, pattern, emblem,
   outlines). A headless `sim_logos.py` turns a spec into a picture,
   always the same picture for the same spec, with tests. The four
   drafts become presets.
2. **The studio** (`demo_logo_studio.py`, pygame): pick a shape,
   pattern, emblem and colours, type the texts, and see it live, large
   and at score-bug size; save and load the JSON; export PNG; a
   randomise button.
3. **Exports for others:** the JSON spec (the source of truth), PNGs at
   set sizes, a short human-readable spec sheet, and perhaps SVG for use
   outside the simulator.
4. **Use in the game:** a team file (name, colours, logo) used by the
   setup screen, the half-time and full-time panels, later the score
   bug (a design standard change) and a league.

Points to decide:

- **A.** Studio in pygame (one renderer, matches the project), or **B.**
  a web page studio (easier colour pickers and SVG, but a second
  renderer that must match the Python one).
- Fixed templates with options, or a layered builder (shape, pattern,
  border rings, text slots, emblem), with templates as presets.
- How far to go now: phase 1 only, 1 and 2, or all four.

Suggested default: **A**, the layered builder with the four drafts as
presets, phases 1 and 2 first. Fictional club names and badges only.

**Your response (given in the session on 2026-12-12):** This is a step
for once the simulator is built and I'm ready to develop teams; add it
as a future idea.

> **AI note (2026-12-12):** Recorded as a future idea in `AI_NOTES.md`
> ("Later ideas"), with the phases and points above to settle when team
> development starts. Nothing is built now; the drafts stay as scratch
> renders.

### Q92 — Shot-line blocks parked in front of the goalkeeper (your notes on seed 15 and EXACT, 2026-12-13)

Traced both goals you watched:

- **Seed 15, Away goal at 01:13:** at 01:06 Home's home-4 block-flicks
  onto the shot line and stops at 40, 378 mm, right in front of its
  own goalkeeper (22, 387). At 01:10 the ball is 190, 298 mm; the
  defender counts the shot line as **already blocked** by home-4, so it
  moves home-3 to a pass lane instead. away-3 shoots past at 01:13.
- **EXACT match, Away goal at 01:31:** the same pattern. home-4 blocks
  the shot line three times running (01:22 to 01:25), ending at 35, 400
  mm, again against the keeper. With the shot line counted as blocked,
  home-3 covers a pass lane, and away-1 pushes the ball in from 50 mm.

The cause: the shot line runs from the ball to the **goal centre**, and
blocking spots are tried every 25 mm along it right up to the goal
line, cheapest flick first. A piece coming in from the side reaches the
line most cheaply near the goal, so it parks beside the keeper. There it
covers only a sliver of the mouth the keeper already covers, yet it
counts as blocking the shot line, so no other piece steps up toward the
ball, where one piece covers far more of the goal.

Options (each one named setting, measured on 60 seeds before keeping):

- **A. Keep shot-line blocks out of the keeper's area:** shot-line spots
  stop at the goal-area line (60 mm out), and a piece inside that zone
  no longer counts as blocking the shot line, so another piece moves up.
- **B. Prefer spots nearer the ball:** rank shot-line spots by how much
  of the goal mouth they cover (more near the ball), then by strength.
- **C. A and B together.**
- **D. Leave it.**

Suggested: measure **A, B and C**, then choose. Each changes only the
defending; the attacker is not weakened.

**Your response: I'm struggling to understand your reponse because I don't know which player piece is which in terms of numbers but your description matches the order of play. From what I can tell you're saying the AI player already classes player piece 4 as being in an acceptable place, is that so? I feel like a human player would want to close down the space to make a scoring opportunity harder.**

> **AI note (2026-12-13, answering your question):** Yes. The pieces are
> not numbered on screen, so a labelled picture of the seed 15 board at
> 01:10 was drawn (scratch `q92_seed15_0110.png` and a zoomed
> `q92_seed15_0110_zoom.png` in
> `C:\Users\peers\AppData\Local\Temp\claude\s\830351335481\scratchpad\mock`).
> Home's piece "H4" is the blue piece right beside Home's goalkeeper.
> The AI counts the shot as blocked because H4 sits on the line from the
> ball to the centre of the goal, so it leaves H4 there and moves another
> piece to a pass lane. But H4 is so close to the goal that it covers
> only a sliver of the goal the keeper already covers (the yellow wedge
> is the goal as the ball sees it). A piece closing down near the ball
> (the white ring in the picture) would cover far more of it, which is
> what you describe a human doing. Option **C** (A and B together) is
> that: no credit for "blocking" from beside the keeper, and blocking
> spots nearer the ball preferred. Suggested: measure A, B and C on 60
> seeds, then choose; or reply "C" to measure C alone.

**Your response (given in the session on 2026-12-13):** Measure all
three.

> **AI note (2026-12-13):** Built behind two settings in
> `sim_ai_defence.py`, both off until you choose:
> `SHOT_BLOCK_OUTSIDE_GOAL_AREA` (A; `SHOT_BLOCK_MIN_DEPTH_MM` = 60) and
> `SHOT_SPOTS_NEAR_BALL_FIRST` (B). Measuring on seeds 0 to 59 against
> the current code.

> **AI note (2026-12-13, measured):** 60 seeded matches each (seeds 0 to
> 59, 2-minute halves, full-match settings); only the defending changed.
>
> | | Today | A: not from the goal area | B: spots near the ball | C: both |
> |---|---|---|---|---|
> | Goals (own goals) | 48 (3) | 37 (5) | 54 (5) | 48 (2) |
> | Goals per 30 minutes | 6.0 | 4.6 | 6.8 | 6.0 |
> | Saves | 33 | 56 | 43 | 65 |
> | Blocked by a defender | 183 | 185 | 201 | 195 |
> | Stuck attacks | 62 (10%) | 83 (12%) | 72 (11%) | 76 (11%) |
> | Goal-line transfer | 52 | 68 | 40 | 60 |
> | Illegal block-flicks | 7 | 5 | 14 | 4 |
> | Attacks | 628 | 679 | 679 | 717 |
> | Attacker decision mean | 278 ms | 309 ms | 297 ms | 339 ms |
>
> - **A works:** about a fifth fewer goals, and saves rise by two thirds.
>   Shots still come, but the field piece now stands off the keeper,
>   covering the part of the goal the keeper does not, so more shots
>   reach the keeper. Stuck attacks rise a little (62 to 83).
> - **B makes it worse:** spots near the ball are harder to reach, so
>   full blocks fall (2,141 to 1,870) and closing moves rise; goals go
>   up, and illegal block-flicks double (a flick ending next to the ball
>   touches it more often with flick error).
> - **C** is between the two: goals as today, most saves, slowest
>   decisions.
> - Seed 15 with A: the 01:13 goal no longer happens; the match goes
>   another way and Away scores at 01:36 with the ball inside Home's
>   goal area (66 mm out). There A leaves the shot line to the keeper,
>   because the whole line is inside the goal area. A small refinement
>   would allow shot-line blocks in the goal area when the ball itself
>   is in it.
> - A change of a fifth on 60 short matches can still be partly chance
>   (Q83).
>
> Options:
>
> - **A.** Keep A.
> - **B.** Confirm A on 60 more seeds (60 to 119) first, then keep it if
>   the drop holds.
> - **C.** As B, with the goal-area refinement measured too.
> - **D.** Keep none.
>
> Suggested: **B**.

**Your response (given in the session on 2026-12-13):** Yes (B, with the
goal-area refinement measured too).

> **AI note (2026-12-13, 120 seeds):** The refinement is built behind
> `SHOT_BLOCK_IN_GOAL_AREA_WHEN_BALL_IS` (off): with the ball itself in
> the goal area, A's limit is lifted. Seeds 0 to 119:
>
> | | Today | A | A + refinement |
> |---|---|---|---|
> | Goals (own goals) | 87 (8) | 80 (9) | 78 (8) |
> | Goals per 30 minutes | 5.4 | 5.0 | 4.9 |
> | Saves | 72 | 122 | 75 |
> | Blocked by a defender | 380 | 356 | 375 |
> | Stuck attacks | 117 (9%) | 156 (11%) | 133 (11%) |
> | Illegal block-flicks | 16 | 12 | 12 |
> | Attacks | 1,252 | 1,363 | 1,259 |
> | Attacker decision mean | 285 ms | 288 ms | 320 ms |
>
> - **Goals hardly move with either.** On seeds 60 to 119, A gave 43
>   goals against 39 today, so the first 60 seeds' drop was chance.
> - **A changes how attacks end:** saves rise by two thirds (72 to
>   122), every 60-seed set agreeing, and stuck attacks rise by a third.
>   The keeper sees more of the shots, as you would expect once the
>   field piece stops standing on top of him.
> - **The refinement undoes most of that:** with the ball in the goal
>   area, pieces again block beside the keeper, and saves fall back to
>   today's level; stuck attacks rise less; decisions are a little
>   slower.
> - Both fix the look you noticed (a piece parked beside its keeper with
>   the ball further out).
>
> Options:
>
> - **A.** Keep A alone: fixes the look, a busier goalkeeper, more stuck
>   attacks, scoring about the same.
> - **B.** Keep A with the refinement: fixes the look, endings close to
>   today, slightly slower decisions.
> - **C.** Keep neither (scoring is unchanged either way).
>
> Suggested: **A**. It does what you asked for (the defender no longer
> doubles up on the keeper) and gives more saves, which shows the keeper
> at work; the extra stuck attacks are the cost, and stuck attacks are
> already on the candidate list.

**Your response (given in the session on 2026-12-13):** Keep A alone and
update the docs.

> **AI note (2026-12-13):** Done: `SHOT_BLOCK_OUTSIDE_GOAL_AREA` is on;
> B and the goal-area refinement stay in the code, switched off, as
> named settings for a later defensive trait (T6). Tests added; the
> rules ("Defender" rule 2, "Near goal, the shot line first",
> "Defending", the match harness reference result, "Match view" and
> "Replay viewer" for Q93), `MODULES.md` and `AI_SEEDS.md` are updated.

### Q93 — Rename EXACT to UNSEEDED, and a GOAL! overlay (your notes, 2026-12-13)

1. **Rename.** The setup-screen button and side text become
   **UNSEEDED** ("Unseeded match, no randomness"). Suggested: also add
   `--unseeded` on the command line, keeping `--exact` working as an
   alias. Note that the match does not ignore the seed so much as have
   nothing random to use it for; "unseeded" reads well for that.
2. **GOAL! overlay.** Suggested look: "GOAL!" in Barlow Black, white
   with a dark-green outline, centred on the pitch, shown for the
   5-second goal pause (fading in quickly and out over the last
   second), in the match view and the replay viewer; the message line
   still names the scorer. Not shown for a ball that goes in after
   time is up (it does not count).

The rules' "Match view" and "Replay viewer" items would need updating
for both when you ask.

**Your response: Agree (1), for (2) can you show some draft ideas like you did with the score bug changes.**

> **AI note (2026-12-13):** (1) Built: the setup button and replay side
> text read UNSEEDED ("Unseeded match, no randomness"); `--unseeded`
> added, `--exact` still works. (2) Drafts rendered over the seed 15
> goal (scratch folder as in Q92, `goal_*_1280.png` and
> `goal_*_640.png`):
>
> - **A. Outlined:** large white "GOAL!" with a dark-green outline,
>   centred on the pitch, nothing else.
> - **B. Banner:** a translucent dark-green band across the middle of
>   the pitch with yellow edges, yellow "GOAL!" and the scorer and score
>   below ("AWAY 0 - 1").
> - **C. Pill:** a white rounded pill like the score bug's, dark-green
>   "GOAL!" with the scoring team's badge and name.
>
> For any of them: shown during the 5-second goal pause, quick fade in
> and out, in the match view and the replay viewer; not for a ball that
> goes in after time is up. A side point: the score bug's touch
> indicator still shows during the goal pause; it could be hidden then.
> Reply with A, B or C (or changes).

**Your response (given in the session on 2026-12-13):** B.

> **AI note (2026-12-13):** Built as drafted: a translucent dark-green
> band across the middle of the pitch with yellow edges, a yellow
> "GOAL!" and the scorer and score below ("AWAY  0 - 1", with "(OWN
> GOAL)" for an own goal). It fades in over 0.3 s from the goal, stays
> through the 5-second goal pause and fades out over its last second; not
> shown for a ball that goes in after time is up. In the match view and
> the replay viewer. The rules' "Match view" and "Replay viewer" items
> should change when you ask.

### Q94 — "Lone wolf" attacks: attack in pairs, one flick each? (your notes, 2026-12-15)

Your notes say that the defence now stops most attacks and that goals
come mainly from mistakes. In your screenshot `Screenshots/S2_0040.png`
(seed 2, 00:40), the piece on the ball carries it alone instead of
bringing in its neighbour. Measured over seeds 0 to 19 (1,398 attacking
flicks, the current code):

- **Runs by one piece:** 241 runs of three flicks in a row, 132 of two
  and 431 of one. Over half of all flicks (723) belong to a three-touch
  run. Only 131 flicks are passes and 122 are setup passes. The rest
  are advances (1,108) and shots (37).
- **Why:** the AI ranks safety first, then progress (up to 100 mm),
  then lower strength. The piece already next to the ball can always
  advance safely and cheaply. A teammate is usually 300 to 600 mm away
  in the line defence, so its flick is longer and riskier. Each piece
  therefore uses up its touches before the AI switches. Pieces move
  only when they play the ball (rules, Q17), so the support never
  comes up.
- The Q71 support preference ("rank flicks that leave two pieces able
  to reach the ball higher") did not help (Q72). With the line defence,
  two pieces are rarely in reach, so it seldom had a choice to make.

Options (each one named setting, measured on 60 seeds before keeping,
judged by goals, stuck attacks and how often a piece makes three in a
row):

- **A. Alternate when it is safe:** among flicks that are equally safe,
  prefer one by a piece that did not make the last touch, so pieces
  take turns whenever a second piece is in reach. Cheap, with no extra
  simulation.
- **B. Bring a partner in:** on a piece's first or second touch, prefer
  a forward pass that stops the ball within easy reach (for example
  150 mm, with a clear path) of a teammate with touches left, over an
  advance of the same progress. The passer follows through, so both
  pieces end up near the ball. This is the start of a one-two.
- **C. Look one flick further (a one-two lookahead):** for the best few
  flicks, simulate a follow-up flick by a different piece, and prefer
  flicks whose follow-up also keeps the ball and advances. This is the
  closest to your numbered sketch, but it costs decision time (each
  decision is already about 0.35 s on average).
- **D. A and B together.**

Suggested: measure **A, B and D** first, and C only if they do little.
Each makes the attack stronger rather than the defence weaker, which
fits your "not nerfing attacks" principle. A team's passing style
(T9) could later set it per team (a long-ball team would turn it
down).

**Your response: TBD**

> **AI note (2026-12-15, your decision in the session: measure A, B and
> D):** Measured on 60 seeded matches (seeds 0 to 59, 2-minute halves,
> full-match settings), with scratch patches only. A "partner" for B is a
> teammate with touches left whose edge is within 150 mm of where the
> ball stops, or a teammate the ball reaches. Both preferences come after
> the safety checks and before progress.
>
> | | Today | A: alternate | B: partner | D: both |
> |---|---|---|---|---|
> | Goals (own goals) | 37 (5) | 44 (6) | 39 (4) | 39 (8) |
> | Goals by the attack (not own goals) | 32 | **38** | 35 | 31 |
> | Shots | 97 | 129 | 108 | 109 |
> | Saves | 56 | 56 | 58 | 59 |
> | Stuck attacks | 83 | 83 | 92 | 73 |
> | Missed flicks | 63 | **94** | 76 | 69 |
> | Fouls | 71 | 52 | 52 | 63 |
> | Third touch in a row (share of flicks) | 725 (17%) | 608 (15%) | 691 (16%) | 613 (15%) |
> | Passes / setup passes | 367 / 367 | 400 / 255 | 374 / 345 | 385 / 289 |
> | Matches with a goal | 22 | 31 | 30 | 28 |
>
> - **None of them changes the lone runs much.** Three-touch runs fall
>   by about a sixth at most. With the line defence the teammates are
>   usually 300 to 600 mm away, so there is rarely a second piece close
>   enough to share the ball with. A preference can only choose between
>   options that exist, and pieces move only when they play the ball.
> - **A gives the most attacking goals** (32 to 38) and a third more
>   shots, with fewer fouls. But missed flicks rise by half (63 to 94):
>   switching to a fresh piece usually means one farther from the ball,
>   and the aim error grows with distance. A change of a fifth on 60
>   short matches can still be chance (Q83).
> - **B** changes little and has more stuck attacks. **D** raises own
>   goals and is otherwise close to today.
>
> Options:
>
> - **A.** Confirm option A on 60 more seeds (60 to 119) before deciding.
> - **B.** Try C, the one-two lookahead, which plans a second piece's
>   flick and so can create the pairing rather than only choose it
>   (slower decisions).
> - **C.** Look at where the support comes from instead: for example
>   measure the same options with the 2-2 formation, whose pieces start
>   in pairs, to see whether pair play works once partners are close.
> - **D.** Keep none for now; leave passing style to the traits stage
>   (T9).
>
> Suggested: **A then C**. A is the only one that helps the attack,
> and C tests the likely cause (partners too far away) without changing
> the game.

**Your response (given in the session on 2026-12-15):** A then C:
confirm A on seeds 60 to 119, then try the 2-2.

> **AI note (2026-12-15, measured):**
>
> **A on seeds 60 to 119 (line defence):** goals by the attack 39
> against 39 today; stuck attacks 73 to 98; saves 66 to 72. Over all
> 120 seeds: 71 to 77 attacking goals, which is within chance, and
> stuck attacks 156 to 181. **The gain from A does not hold.**
>
> **The 2-2 formation (seeds 0 to 59):**
>
> | | Line, today | 2-2, today | 2-2 + A | 2-2 + B | 2-2 + D |
> |---|---|---|---|---|---|
> | Goals by the attack (own goals) | 32 (5) | **46 (4)** | 48 (6) | 46 (5) | 47 (7) |
> | Matches with a goal | 22 | 32 | 34 | 39 | 39 |
> | Shots | 97 | 140 | 141 | 107 | 115 |
> | Saves | 56 | 74 | 86 | 50 | 61 |
> | Stuck attacks | 83 | 61 | 73 | 55 | 54 |
> | Missed flicks | 63 | 86 | 88 | 66 | 86 |
> | Third touch in a row | 17% | 18% | 14% | 17% | 15% |
> | Flicks at 90% strength or more | 18% | 15% | 16% | 16% | 16% |
>
> - **The formation matters far more than the ranking.** With the 2-2,
>   today's AI scores 44% more (32 to 46), shoots 44% more and is stuck
>   a quarter less often. In the 2-2 two pieces start at the halfway
>   line (X 0.45), so support is near the ball from the kick-off; in
>   the line defence all four start 300 mm from their own goal.
> - **On the 2-2, A, B and D add little to the scoring** (46 to 48).
>   B and D cut stuck attacks a little and give more matches with a
>   goal, but also fewer shots and saves.
> - Even with the 2-2, about 18% of flicks are a third touch in a row:
>   the AI still lets one piece run with the ball. Pair play would
>   need the AI to plan two flicks together (Q94 C, the one-two
>   lookahead), not only a preference.
>
> Options:
>
> - **A.** Keep none of A, B or D (nothing is in the code). Note the
>   formation result for T10 (each team choosing its formation). Move
>   on to candidate 5.
> - **B.** Build and measure Q94 C, the one-two lookahead, on the line
>   defence (slower decisions).
> - **C.** Reconsider the default formation for equal players: the 2-2
>   gives livelier attacks. This would change your Q54 decision (the
>   line defence as the default) and the rules.
> - **D.** Keep B or D for their small drop in stuck attacks (measure on
>   60 more seeds first).
>
> Suggested: **A**, with the formation result kept for T10 and the
> traits stage. Of the levers measured, the formation is the one that
> clearly strengthens the attack. Choosing it is a style decision, and
> the line defence is the standard modern setup you chose.

**Your response (given in the session on 2026-12-15):** Did the
analysis confirm a change would have little impact? (Answered in the
session: yes for A, B and D; only the formation had a large effect.)
Then: test the one-two lookahead (C) to see what delay it adds, in the
next session.

> **AI note (2026-12-15):** Recorded: none of A, B or D is kept
> (nothing was built). Next session builds C, the one-two lookahead,
> behind a named setting and measures its effect on goals, stuck
> attacks, three-touch runs and decision time before anything is kept.

### Q95 — Flicks that look too hard (your notes: seed 1 01:35, seed 2 01:05, seed 5 01:15)

Traced (harness settings):

- **Seed 1, 01:34:** away-2 shoots from **378 mm** behind the ball, at
  90% strength. Most of the strength is spent carrying the piece to the
  ball. The shot was simulated as a goal, but with flick error over
  that distance it did not score.
- **Seed 2, 01:03 and 01:07:** both teams play exploratory (sampled)
  flicks at 88% and 100% from 228 and 286 mm away. The second one sends
  the ball 209 mm.
- **Seed 5, 01:14:** away-2, **85 mm** from the ball and on its third
  touch, plays a sampled flick at **100%**, and the ball runs 358 mm.
  At 01:18 a last-resort flick at 100% follows, from 556 mm away.

Over seeds 0 to 19, **30% of flicks are exploratory**. That is the
fallback the AI uses when none of its planned flicks survives
simulation. Their median strength is 0.66, a tenth are at full
strength, and 30 of them sent the ball more than 300 mm. Planned
flicks have a median strength of 0.50 and send the ball a median of
78 mm. So the hard flicks are mostly (1) the fallback and (2) pieces
far from the ball (300 to 550 mm) playing it. A far piece also misses
more often, because the aim error grows with distance (the long shot
in seed 4 is the same thing: see the note below).

Options:

- **A. Trace first:** find why seed 5's 01:14 flick (a piece close to
  the ball, at full strength) was the best on offer, then decide.
- **B. Prefer gentler fallback flicks:** among exploratory flicks that
  are equally safe, rank the weaker one (or the one that moves the
  ball less) first, and offer more low strengths for pieces near the
  ball. Measure on 60 seeds.
- **C. Leave it:** in real Subbuteo a piece far from the ball has to
  be flicked hard too.

Suggested: **A**, then B if the trace shows the fallback picking a hard
flick when a gentle one would do. Q94 may also reduce these flicks: if
pieces stay paired, fewer flicks come from far away or from the
fallback.

> **AI note (your other inspection points, 2026-12-15):** **Seed 4,
> 00:10 (why the angled shot):** the piece just behind the ball (home-1,
> at 848, 396 mm, with the ball at 955, 426) had a defender (away-3, at
> 899, 395) directly between it and the ball, so it could not shoot.
> The only shot that scored in simulation was home-2's, from 344 mm
> away and coming in round away-3. Over that distance the aim error
> (up to 1.5 degrees, about 9 mm at the ball) turned it into a miss.
> **Seed 5, 01:22 to 01:29 (small flicks near goal):** the ball was
> about 200 mm from goal, but no shot scored in the AI's simulation
> (the keeper and defenders covered it), so it worked the ball closer
> with small advances (81 mm, then a 21 mm setup), and the defence got
> back. That comes from "shoot only at simulated goals" (Q64). Taking
> a shot the keeper might save is option C of Q64, left for the traits
> stage. **Seed 3 (the keeper and the post):** flick error, as you
> thought. An accuracy trait (T3) would change those outcomes.

**Your response: TBD**

> **AI note (2026-12-15, seed 5 traced as you asked):** At 01:14 away-2
> is on its third touch. Its only teammate within 600 mm is away-1, 160
> mm behind it; away-3 and away-4 are 500 mm or more back. The planner
> had no pass, setup or shot, so only exploratory flicks were left. On a
> final touch the AI plays Home's reply in its simulation (Q44). That
> showed Home could block every route back to the ball after the gentle
> flick (0.72) and after the first full-strength flick. Only a
> full-strength flick sending the ball about 430 mm left a route, so the
> AI chose it. So the hard flick is a symptom of the lone run (Q94), not
> a preference for power. A gentler flick there would most likely have
> ended in a stuck attack. Suggested: no separate change for now; settle
> Q94 first and see whether these flicks become rarer.

> **AI note (2026-12-21, answering your question in the session: why
> would a player flick its last touch at full power?):** A real player
> would not, and the reason it happens here is that the flick is not
> aimed. On a last touch with no planned pass, setup or shot, the AI
> falls back to exploratory flicks: fixed directions round the ball at
> fixed strengths, not aimed at a teammate or a space. Each is checked
> against the defender's reply (Q44): afterwards some other piece with
> touches left must still have a clear path to the ball. With the line
> defence the teammates are usually 300 to 600 mm back, so a gentle
> flick leaves the ball by the spent piece, where one block cuts the
> only lane. A full-power flick in a lucky direction sends the ball
> far enough that a route survives, so it is the only one that passes.
> It works as a clearance, but it looks like a random hoof.
>
> New options, following on from A to C above (each one named setting,
> measured on 60 seeds first):
>
> - **D. Aimed long passes on a last touch:** add candidates that aim
>   the ball to stop within easy reach (for example 150 mm) of a
>   teammate with touches left, at the strength that distance needs, as
>   a "pass into space", ranked before exploratory flicks. The flick is
>   then purposeful and only as hard as it needs to be.
> - **E. Prefer a controlled loss:** on a last touch, an exploratory
>   flick sending the ball more than 200 mm ranks below a gentle one
>   even if the defender would then cut the attacker off. Calmer to
>   watch, but more stuck attacks (it hands the ball over).
> - **F. Leave it.**
>
> Suggested: **D**. It fixes the look by making the flick a real
> pass, and does not weaken the attack (your Q77 principle).

**Your response (given in the session on 2026-12-21):** A (the aimed
long passes, relabelled D here so the letters do not clash with the
options above).

> **AI note (2026-12-21):** Recorded: D. On a last touch, the AI also
> offers flicks aimed to stop the ball within easy reach of a teammate
> with touches left, at the strength that distance needs, ranked before
> exploratory flicks. Built behind a named setting, off until measured on
> 60 seeds; the plan is agreed with you before building.

> **AI note (2026-12-21, built and measured):** built behind
> `LONG_PASSES_ON_LAST_TOUCH` in `sim_ai_verify.py` (off), with the passes
> from `sim_ai_brain.long_pass_candidates`: aimed to stop 60, 100 or 150 mm
> short of a teammate (and 50 mm to either side at 100 mm), up to 20 per
> decision. A forward or sideways long pass is played before exploratory
> flicks; a backward one beats an exploratory flick that sends the ball
> over 200 mm. Seeds 0 to 59 (harness settings), off and on side by side:
>
> | | Off (today) | Long passes on |
> |---|---|---|
> | Goals (own goals) | 44 (0) | 38 (0) |
> | Saves | 45 | 41 |
> | Stuck attacks | 64 | 66 |
> | Missed flicks | 81 | 78 |
> | Fouls | 67 | 68 |
> | Last-touch decisions | 731 | 731 |
> | Long passes played | 0 | 37 (median strength 0.67, ball travel 231 mm) |
> | Exploratory last touches sending the ball over 300 mm | 43 | 31 |
> | Last touches at 90% strength or more | 83 | 75 |
> | Attacker decision mean / p95 | 166 / 475 ms | 165 / 484 ms |
>
> - The long passes are used in about 1 last touch in 20. Unaimed hoofs
>   on a last touch fall by about a quarter (43 to 31), and full-strength
>   last touches a little (83 to 75). The rest of the hard last touches
>   are planned flicks or cases where no long pass survives the
>   defender's reply.
> - Goals 44 to 38 and saves 45 to 41; 12 of 60 scores changed. A change
>   of this size on 60 short matches has been chance before (Q83).
>   Decision time is unchanged.
> - The planner's pass strengths run 35 to 60 mm long in simulation, so
>   the ball usually stops nearer the teammate than aimed.
>
> Options: **A.** confirm on seeds 60 to 119, then decide; **B.** keep it
> now; **C.** do not keep it. Suggested: **A**, since the fall in goals
> needs a second set before it is judged against your Q77 principle.

**Your response (given in the session on 2026-12-21):** A, confirm on
seeds 60 to 119.

> **AI note (2026-12-21, confirmed on seeds 60 to 119):**
>
> | | Seeds 60 to 119: off | On | All 120: off | On |
> |---|---|---|---|---|
> | Goals (own goals) | 43 (1) | 41 (1) | 87 (1) | 79 (1) |
> | Saves | 49 | 45 | 94 | 86 |
> | Stuck attacks | 67 | 71 | 131 | 137 |
> | Missed flicks | 61 | 57 | 142 | 135 |
> | Long passes played | 0 | 41 | 0 | 78 |
> | Exploratory last touches over 300 mm | 52 | 36 | 95 | 67 |
> | Last touches at 90% strength or more | 86 | 74 | 169 | 149 |
> | Attacker decision mean | 163 ms | 161 ms | | |
>
> - **The look improves:** unaimed hoofs on a last touch fall by about
>   30% over 120 seeds (95 to 67), and full-strength last touches by about
>   12% (169 to 149).
> - **Goals fall a little in both sets** (44 to 38, then 43 to 41; 87 to
>   79 over 120, about 9%), with a few fewer saves and a few more stuck
>   attacks. Each set alone is within chance, but both point the same
>   way, so it may cost the attack slightly. 11 of these 60 scores
>   changed.
> - A likely reason: a forward long pass is played at once, before
>   exploratory flicks are even tried, so it also replaces gentle
>   exploratory flicks that would have kept the attack going.
>
> Options:
>
> - **A.** Keep it as built.
> - **B.** Narrow it and measure once more on 120 seeds: a long pass
>   replaces only an exploratory flick that sends the ball over 200 mm
>   (a hoof), never a controlled one, forward or backward.
> - **C.** Do not keep it (code stays, off, for a passing-style trait,
>   T9).
>
> Suggested: **B**. It targets exactly the flicks you objected to, and
> should leave the attack as it is.

**Your response (given in the session on 2026-12-21):** B.

> **AI note (2026-12-21):** Narrowed as B: the long pass is looked for
> only when the chosen flick would be an exploratory one sending the ball
> over 200 mm without scoring, and replaces only that (forward, sideways
> or a step back; never a repeat or dead end). Being measured on 120
> seeds; still off.

> **AI note (2026-12-21, narrowed version measured on 120 seeds):**
> against the same off runs:
>
> | | Off (today) | As first built | Narrowed (B) |
> |---|---|---|---|
> | Goals (own goals) | 87 (1) | 79 (1) | 84 (1) |
> | Saves | 94 | 86 | 89 |
> | Stuck attacks | 131 | 137 | 134 |
> | Missed flicks | 142 | 135 | 129 |
> | Long passes played | 0 | 78 | 39 |
> | Exploratory last touches over 300 mm | 95 | 67 | 64 |
> | Last touches at 90% strength or more | 169 | 149 | 150 |
> | Scores changed (of 120) | | 23 | 15 |
>
> - **Same improvement in the look, without the cost:** hoofs on a last
>   touch fall by a third (95 to 64), as with the first version, from half
>   as many long passes. Goals 87 to 84 and saves 94 to 89 are within
>   chance (each 60-seed set: 44 to 40, 43 to 44). Decision time unchanged.
> - The long passes that remain are fairly firm (median strength 0.77),
>   since they replace flicks that were hard already; they are aimed at a
>   teammate rather than into nowhere.
>
> Options: **A.** keep it (switch it on; refresh the baselines and
> `AI_SEEDS.md`, so you can watch it in the replay viewer); **B.** do not
> keep it. Suggested: **A**.

**Your response (given in the session on 2026-12-21):** Yes, switch them on
and refresh the baselines and AI_SEEDS; update the docs too.

> **AI note (2026-12-21):** Kept: `LONG_PASSES_ON_LAST_TOUCH = True`. The
> rules ("An aimed pass, not a hoof, on a last touch" and "Aimed long
> passes on a last touch"), `MODULES.md`, `AI_SEEDS.md` and the baselines
> are updated. Q95 is closed.

### Q96 — A flick played off the team's own goalkeeper (your note on seed 6, 2-2, 2026-12-15)

Seed 6 with the 2-2 formation (2-minute halves), Away's goal at 01:50 is
a Home own goal. Traced:

- At 01:50 Home has just won the ball (Away missed a flick). The ball is
  108 mm from Home's own goal line, in front of the goal mouth, and
  home-2 stands on the far side of it (183, 325 mm), facing its own goal.
- No planned flick survived, so the AI used an exploratory flick: 72%
  strength, aimed straight through the ball toward Home's own goal.
- In the AI's simulation, with perfect aim, **the ball hits Home's own
  goalkeeper and rebounds 109 mm up the pitch**, keeping possession.
  The AI rejects any flick it sees going into its own goal, but this
  one did not, so it was accepted as an "advance".
- Replayed with aim errors: up to 0.5 degrees off, it still rebounds
  off the keeper; from 0.75 degrees on, the ball goes past the keeper
  into the net. The real flick was 0.75 degrees off. So the AI chose a
  flick that only works within about half the normal error, with an
  own goal as the cost of missing.

No real player would play the ball hard at their own goal and rely on
their keeper to bounce it back. The checks cover a flick that goes in
with perfect aim, not one that goes in with a small error.

Options (each one named setting, measured on 60 seeds before keeping):

- **A. Never rely on the own keeper:** a flick whose ball touches the
  team's own goalkeeper (in the AI's simulation) ranks with the dead
  ends: last, but not forbidden. Simple and cheap.
- **B. An own-goal margin check:** a flick whose ball touches the own
  goalkeeper or ends near the own goal is simulated twice more, with
  the aim turned by the error limit (1.5 degrees) each way; if either
  goes in, the flick is refused. Only these rare flicks cost extra
  simulations, and the attack is otherwise unchanged.
- **C. Both:** B's check, and A's ranking for any flick that still
  touches the own keeper.

Both apply to attacking flicks, including the last resort.

Suggested: **B**. It targets exactly the danger (a small error turning
a flick into an own goal) and leaves every other flick alone.

**Your response (given in the session on 2026-12-15):** A player should
never try to flick the ball off their own keeper; they should make a
small contact with the ball at a 90 degree angle, so the next flick can
pass it away from goal.

> **AI note (2026-12-15):** Recorded as a firm rule, stricter than A: a
> flick whose ball touches the team's own goalkeeper (in the AI's
> simulation) is refused outright. It neither keeps the ball nor counts
> as a legal last resort (`NEVER_PLAY_OFF_OWN_KEEPER` in
> `sim_ai_verify.py`, on). On the seed 6 board the AI then chooses
> home-1's small nudge (the ball moves 13 mm to the side, possession
> kept), the kind of contact you describe. No separate 90-degree rule
> was needed there. Being measured on 60 seeds before it is kept.

> **AI note (2026-12-15, measured):** seeds 0 to 59 (line defence,
> 2-minute halves): goals 37 (5 own) to 42 (5 own); saves 56 to 62;
> stuck attacks 83 to 74; goal-line transfers 68 to 46; missed flicks
> 63 to 65. 16 of the 60 matches changed. Nothing gets worse, and the
> attack is a little stronger (it no longer hands the ball over near
> its own goal as often). Suggested: keep it.

**Your response (given in the session on 2026-12-15):** Keep the Q96 rule.

> **AI note (2026-12-15):** Kept (`NEVER_PLAY_OFF_OWN_KEEPER` on). The
> rules ("Never off the own goalkeeper", the last-resort flick,
> "Simulation-verified flicks") and `MODULES.md` are updated.

### Q97 — Shots trickle into the net (your request, 2026-12-15)

You noticed that shots tend to trickle into the net, which is
unrealistic: in real Subbuteo shots are usually hit hard ("net
bursters"). Logged as an action to review; not yet measured.

What is already known: when several shots score in the AI's simulation,
it ranks them by **lower strength** (the same tie-break as every other
flick, from the balanced advance rule, which says power is never used
just for distance). So it picks the gentlest shot that still just
reaches the net. Over seeds 0 to 19, planned shots moved the ball a
median of 189 mm.

Options to measure (each one named setting, 60 seeds, judged by goals,
saves, shots that go wide or over the goal line, and how the shots look
in the replay viewer):

- **A. Prefer stronger shots:** among shots that score in simulation,
  rank the stronger one first (the opposite tie-break for shots only).
- **B. A minimum shot strength:** offer shots only at, for example, 80%
  strength or more, falling back to weaker ones only if no strong one
  scores.
- **C. Judge the ball's speed at the goal line:** prefer shots whose
  ball still crosses the line above a set speed.

Points to weigh: a harder shot gives the keeper less time in real play,
but here the keeper moves only between flicks, so speed changes the
look more than the save rate. A harder flick from far away also slips
more with the flick error (the error is an angle), so more shots may go
wide. The rules' "balanced advance rule" covers moves, not shots, so a
shot rule would be a new item in the rules.

Suggested: measure **A** first (cheap), then B if shots still look
weak.

**Your response: Agree suggestion.**

> **AI note (2026-12-16):** Recorded: measure A first, after the one-two
> lookahead (Q98). Found while planning it: every shot is planned to stop
> the ball about 24 mm behind the goal line (the aim point), so the
> scoring shots on offer are all just strong enough. To give A something
> to choose from, each shot aim is also offered at a few stronger
> strengths, and among shots that score the strongest is chosen. One
> named setting, off until measured on 60 seeds.

> **AI note (2026-12-16, measured):** built as `PREFER_STRONG_SHOTS`
> in `sim_ai_verify.py` (off): each shot is also offered at 1.5, 2 and
> 3 times its strength (at most full strength), tried strongest first.
> 60 seeded matches each (seeds 0 to 59, line defence, 2-minute halves):
>
> | | Today | Strong shots |
> |---|---|---|
> | Goals by the attack (own goals) | 37 (5) | 47 (3) |
> | Goals per 30 minutes | 5.2 | 6.2 |
> | Shots | 103 | 124 |
> | Shot strength, median (middle half) | 0.61 (0.52 to 0.80) | 0.91 (0.69 to 1.00) |
> | Shots at 90% strength or more | 12 | 63 |
> | Saves | 62 | 54 |
> | Goal-line transfers | 46 | 62 |
> | Stuck attacks | 74 | 89 |
> | Missed flicks | 65 | 63 |
> | Attacker decision time, mean / p95 | 303 / 881 ms | 322 / 969 ms |
>
> - **Shots are now hit hard:** half of them at 91% strength or more,
>   against 61% today, so the ball reaches the net at pace.
> - **More goals from the attack** (37 to 47) and fewer saves: a harder
>   shot leaves the keeper less margin in the simulation's own check,
>   so more shots pass the "scores" test and are taken. That makes the
>   attack stronger, not the defence weaker. Only 19 of the 60 matches
>   changed score, and a change of a quarter on 60 short matches can
>   still be partly chance (Q83).
> - **More goal-line transfers** (46 to 62): a hard shot that the flick
>   error sends just wide hits the goal line inside the goal-area span
>   and hands the ball over.
> - Decisions are a little slower (about 20 ms on average).
>
> Options:
>
> - **A.** Keep it.
> - **B.** Confirm on 60 more seeds (60 to 119) first, then keep it if
>   the rise holds.
> - **C.** Keep it, but with a smaller top factor (for example 1.5 and
>   2 only), to trade a little pace for fewer wide shots.
> - **D.** Do not keep it.
>
> Suggested: **B**, as for earlier changes of this size. The rules
> would gain a line on shot strength (the balanced advance rule covers
> moves, not shots).

**Your response (given in the session on 2026-12-16):** Agree the
suggestion (B).

> **AI note (2026-12-16):** Recorded: confirming on seeds 60 to 119
> against a fresh baseline before keeping it.

> **AI note (2026-12-16, confirmed):** seeds 60 to 119, today against
> strong shots: goals 41 / 39 (no own goals), saves 75 / 72, goal-line
> transfers 56 / 57, stuck 118 / 118, missed flicks 91 / 93, attacker
> decision mean 317 / 311 ms. Over all 120 seeds: attacking goals 78 /
> 86; shot strength median 0.66 / 0.91; shots at 90% or more 30 of 229
> / 133 of 262.
>
> - The extra goals on seeds 0 to 59 were mostly chance; over 120 seeds
>   scoring is about the same.
> - The rise in goal-line transfers and stuck attacks did not repeat.
> - What holds is what you asked for: shots go in hard, not trickling.
>
> Options:
>
> - **A.** Keep it (`PREFER_STRONG_SHOTS = True`): the look you asked
>   for, at no clear cost. The rules gain a line on shot strength;
>   `AI_SEEDS.md` and the baselines are refreshed.
> - **B.** Do not keep it.
>
> Suggested: **A**.

**Your response (given in the session on 2026-12-16):** Yes, keep
strong shots and update the docs.

> **AI note (2026-12-16):** Done: `PREFER_STRONG_SHOTS = True`; the rules
> ("Score: shoot hard", "Attacking AI", the one-two item), `MODULES.md`
> and `AI_SEEDS.md` are updated. **Bug found while refreshing the seed
> listing:** with hard shots, a ball could rebound off the back of the
> net, out past the goal line and back in (off the keeper), and was
> counted as a second goal (seed 14: 0-2 from one shot). Fixed in
> `sim_physics.py`: a flick scores at most once. In the trial this added
> two goals in each 60-seed block with strong shots on, so over 120
> seeds attacking goals were 78 against **82** (not 86): still about the
> same.

### Q98 — The one-two lookahead (Q94 C): design to agree before building (2026-12-16)

Today the AI ranks each flick by what it leaves behind (safety, then
progress), but never asks "what can a **different** piece do next?".
Proposed one-two lookahead, as one named setting
(`ONE_TWO_LOOKAHEAD`, built off, switched on only for measuring):

1. **Which flicks are checked:** the best few usable flicks (after the
   existing dead-end and defender checks), planned and exploratory,
   excluding goals. Suggested: the top **3** per decision
   (`MAX_ONE_TWO_CHECKS`).
2. **How each is checked:** simulate the flick; then (suggested) play
   the defender's real block-flick and the goalkeeper's slide on the
   result, as the Q44 check does, because that is what happens
   between two flicks in a match; then try the planner's flicks for
   the **other** pieces with touches left (the receiver of a pass
   counts as fresh), up to **6** (`ONE_TWO_FOLLOWUP_CANDIDATES`),
   with no exploratory flicks and no further lookahead.
3. **What counts as a good follow-up:** it scores, or it keeps the
   ball, leaves a next contact and moves the ball forward at least
   10 mm.
4. **Where it ranks:** after the safety keys (piece behind the ball,
   ball near a teammate, not exposed) and before progress, as you
   asked on 2026-12-15. A checked flick with a good follow-up beats an
   equally safe flick without one, even if that one advances further.

Measured on 60 seeds (0 to 59, line defence, 2-minute halves) against
the Q96 baseline before anything is kept: goals, shots, saves, stuck
attacks, missed flicks, three-touch runs, and attacker decision time
(mean, p95, max). Expected cost: up to about 3 x (1 + defender reply +
6) simulations per decision, perhaps 50 to 250 ms more on average.

Choices:

- **A.** As written (defender reply played between the two flicks,
  3 checks, 6 follow-ups).
- **B.** As A but without the defender reply (cheaper, but it may
  pick one-twos the defender simply cuts).
- **C.** Other figures or changes.

Suggested: **A**.

**Your response: Agree suggestion.**

> **AI note (2026-12-16):** Recorded: A. Built behind
> `ONE_TWO_LOOKAHEAD` in `sim_ai_verify.py` (off), with
> `MAX_ONE_TWO_CHECKS` = 3 per selection, `ONE_TWO_FOLLOWUP_CANDIDATES`
> = 6 and `ONE_TWO_MIN_PROGRESS_MM` = 10. Being measured on seeds 0 to
> 59 against the current code.

> **AI note (2026-12-16, measured):** 60 seeded matches each (seeds 0 to
> 59, line defence, 2-minute halves, full-match settings), the current
> code with the lookahead off and on, run side by side:
>
> | | Off (today) | On |
> |---|---|---|
> | Goals by the attack (own goals) | 37 (5) | 37 (1) |
> | Shots | 103 | 94 |
> | Saves | 62 | 43 |
> | Stuck attacks | 74 | 109 (79 without seed 52) |
> | Missed flicks | 65 | 89 |
> | Blocked by a defender | 183 | 186 |
> | Third touch in a row (share of flicks) | 700 (17%) | 699 (17%) |
> | Passes / setup passes | 372 / 369 | 381 / 396 |
> | Attacker decision time, mean / p95 / max | 303 / 881 ms / 4.5 s | 486 / 1,273 ms / 9.7 s |
>
> - **It does not change the play.** Attacking goals are the same,
>   three-touch runs are exactly as common, passes barely rise. The
>   lookahead changed the chosen flick in only 365 of 4,028 checked
>   selections (9%). In 58% none of the checked flicks had a good
>   follow-up at all: as with Q94 A, B and D, the other pieces in the
>   line defence are usually too far from the ball for a second piece to
>   play it next, so a lookahead has no one-two to find.
> - Missed flicks rise by about a third and saves fall, both within the
>   range seen from match-to-match chance (Q83).
> - **Decisions take about 60% longer** (0.2 s more on average, the
>   longest nearly 10 s), which costs real match time in the view.
> - **Seed 52 (on)** ends in a deadlock from 03:01: the ball rests 10 mm
>   from Home's own goal line, just outside the goal mouth, against
>   home-3, home-4 and Home's keeper. Home cannot touch it without the
>   ball going off its own keeper (refused since Q96) or into its own
>   goal, the keeper cannot knock it and the dummy cannot stand behind
>   it; Away cannot reach it. Both sides make stuck moves for a minute
>   (30 stuck attacks). The board is not caused by the lookahead and
>   could arise with today's code; logged as a known issue.
>
> Options:
>
> - **A.** Do not keep it (leave it in the code, switched off, as a
>   named setting for a later intelligence trait, T1).
> - **B.** Remove the code.
> - **C.** Measure it with the 2-2 formation, where partners start near
>   the ball (Q94 showed the formation matters most).
>
> Suggested: **A**. Then Q97 (being measured), then candidate 5
> (decision time). The seed 52 deadlock joins candidate 6.

**Your response (given in the session on 2026-12-16):** Agree the
suggestion (A).

> **AI note (2026-12-16):** Recorded: not kept. The code stays in
> `sim_ai_verify.py` with `ONE_TWO_LOOKAHEAD = False`, a named setting
> for a later intelligence trait (T1).

### Q99 — Let the dummy goalkeeper play out any ball behind the rod keeper? (your note on seed 8, 2026-12-17)

You watched seed 8 and saw several goal-line scrambles. You wondered
whether the dummy goalkeeper should **always** be allowed to play the
ball out when it is behind the rod keeper, and noted that this may also
help with a ball squeezed behind the keeper (candidate 6). Recorded to
settle when candidate 6 starts, after the seed 8 scrambles have been
traced.

What happens today (Q73, Q75, Q76):

- A play-out (the keeper's sideways knock, or the dummy's flick) is
  allowed only when the team in possession has **no legal flick at all**
  and the ball is at rest inside its own goal area. If any field piece
  can touch the ball legally, even with a poor flick, that flick is
  played instead.
- The dummy may stand only **inside its own net**, so it can play only a
  ball level with the goal mouth. A ball behind the keeper but beside
  the mouth (seed 52's deadlock, the squeezed ball of 2026-12-05) cannot
  be reached by the dummy.

Points to decide:

1. **When:** a play-out whenever the ball rests between the keeper's
   front face and its own goal line, within the goal-area width, even if
   a field piece has a legal flick? Or only when the field pieces have no
   flick that keeps the ball?
2. **Where the dummy may stand:** also behind the goal line beside the
   net (in the frame), so it can reach a ball beside the mouth?
3. **Whose ball:** only the team whose goal it is, when it has
   possession? (When the other team has the ball there, the keeper's
   save rule already applies.)

Suggested default, to review after tracing seed 8: **yes to 1** for the
team in possession whose goal it is (the dummy's flick becomes an option
ranked against its field flicks like any other, not forced); **yes to
2**, within the goal-area width; **3 as written**.

**Your response: Agree suggestion.**

> **AI note (2026-12-17):** Recorded: the team in possession whose goal
> it is may choose a dummy goalkeeper play-out whenever the ball rests
> between its keeper's front face and its own goal line, within the
> goal-area width, ranked against its field flicks rather than forced;
> the dummy may also stand behind the goal line beside the net (in the
> frame) within the goal-area width. Candidate 6 starts by tracing the
> seed 8 goal-line scrambles, then the plan is reviewed with you before
> it is built. The rules' "Goalkeeper" section changes once it is built.

### Q100 — Decision time: stop at the exact speed-ups, or try ones that change play? (candidate 5, 2026-12-17)

The exact speed-ups are built (every match plays exactly as before). Over
seeds 0 to 59, attacker decisions went from 235 to 142 ms on average,
from 683 to 417 ms at the 95th percentile, and the longest from 3.6 to
1.5 s. In the headless harness the clock uses a fixed allowance per
decision, so thinking time changes only how long a run takes. In the
match view the clock is real time, so a shorter pause uses less match
time.

What is left of the thinking time: exploratory (sampled) flicks 44%,
planned flick simulations 15%, the last-resort flick 15%, the planner's
geometry 14%, defender checks 5%. Physics is still 75% of the total. No
further large exact saving is in view; the remaining levers change which
flicks are simulated, so they can change the chosen flick and the match.

- **A. Stop here.** Move on to candidate 6. Come back to decision time
  at the 11-a-side step, where decisions took about three times as long
  in the earlier trial (Q74).
- **B. Measure options that change play**, each one named setting,
  measured on 60 seeds (goals, how attacks end, decision time) and kept
  only if the attack is not weakened (your Q77 principle):
  1. fewer exploratory flicks per decision (40 now; for example 24),
     or stop sampling once an advance-level flick is found;
  2. fewer last-resort flicks (48 now; for example 24);
  3. a time budget per decision (for example 0.5 s), after which the
     best flick found so far is played.
- **C.** Other.

Suggested: **A**. The pauses are now short (median under 0.1 s, the
longest about 1.5 s), the harness is unaffected, and options that change
play are better judged at 11-a-side, where the time matters most.

**Your response: Agree suggestion.**

> **AI note (2026-12-17):** Recorded: candidate 5 stops at the exact
> speed-ups; options that change play are left for the 11-a-side step.
> Next is candidate 6.

### Q101 — Q99 build: when does the dummy's play-out beat the team's field flick? (2026-12-17)

You agreed (Q99) that the dummy goalkeeper may play out a ball resting
behind the rod keeper, **ranked against the team's field flicks, not
forced**. What happens there today was traced (seeds 0 to 59, harness
settings, current code):

- **103 decisions** had the ball at rest behind the deciding team's own
  keeper (its centre less than 26 mm from the goal line, within the
  goal-area width), in 27 of 60 matches; most in a few matches (seeds 8
  and 53: 13 each, 17: 10, 49: 8, 55: 8).
- **76 of 103 were beside the goal mouth**, not level with it, where
  today's dummy cannot stand (only inside the net).
- **Today's choice there:** last-resort flick 47, sampled (exploratory)
  26, planned 15, a play-out (no legal flick at all) 15.
- **What followed within 3 s:** possession lost 43 times (goal-line
  transfer 20, opponent contact 10, stuck 8, missed 3, foul 2), 3 own
  goals (seed 51 at 00:45, seed 53 at 01:08 and 02:48: a last-resort or
  sampled flick toward the team's own goal line, sent in by the flick
  error), the dummy played out 14 times.
- **Seed 8** (your note): at 00:17 to 00:29 Away nudged the ball along
  its own goal line beside the post three times (strengths 0.21, 0.11,
  0.11) before the dummy finally played it out at 00:32; at 02:39 to
  02:47 both teams traded last-resort flicks along Home's goal line
  (four changes of possession in 8 s), then Home nudged it along the
  line and missed, until its dummy played it out at 03:02 (a pass).

Options (the dummy's flicks are simulated first, as today; a "keeping"
flick keeps the ball and leaves a field piece a clear next contact):

- **A.** The dummy plays out when it has a keeping flick, **unless** the
  team has a **planned** field flick (a shot, pass, setup pass or
  advance from the planner, not an exploratory or last-resort flick).
  So the fallback nudges and last-resort flicks along the goal line give
  way to the dummy; a proper planned move still comes first.
- **B.** The dummy plays out whenever it has a keeping flick.
- **C.** The dummy plays out only when the field flick would lose the
  ball (a last-resort flick) or none exists: closest to today.

Suggested: **A**. It matches "ranked against the field flicks": the
dummy beats only the fallback flicks, which caused the scrambles and the
own goals above.

**Your response (given in the session on 2026-12-17):** A.

> **AI note (2026-12-17):** Recorded: A. With the ball at rest behind the
> team's own keeper, the dummy plays out when one of its simulated
> flicks keeps the ball with a clear next contact, unless the team has a
> planned field flick. Being built behind named settings and measured on
> 60 seeds before it is kept. Built and measured: see Q102.

### Q102 — The dummy play-out behind the keeper: keep it? (Q99 measured, 2026-12-17)

Built as you chose (Q99, Q101 A) behind two settings in
`sim_ai_play_out.py`, both on in the working copy until you decide:
`DUMMY_PLAY_OUT_BEHIND_KEEPER` (the dummy may play out a ball resting
between the keeper's front face and its own goal line, within the
goal-area width, unless the team has a planned field flick) and
`DUMMY_FRAME_SPOTS` (the dummy may also stand behind the goal line beside
the net, within the goal-area width). Measured on 60 seeded matches
(seeds 0 to 59, line defence, 2-minute halves), today's code against the
new code:

| | Today | Dummy behind the keeper |
|---|---|---|
| Goals (own goals) | 48 (3) | 42 (0) |
| Goals by the attack | 45 | 42 |
| Saves | 54 | 42 |
| Dummy flicks | 14 | 38 |
| Last-resort flicks | 247 | 184 |
| Stuck attacks | 89 | 65 |
| Goal-line transfers | 62 | 35 |
| Missed flicks | 63 | 72 |
| Blocked by a defender | 192 | 170 |
| Attacks | 694 | 607 |
| Attacker decision time, mean | 142 ms | 157 ms |

- **The scrambles go:** goal-line transfers nearly halve, stuck attacks
  fall by a quarter, last-resort flicks by a quarter, and **no own goals**
  (all three in today's run came from flicks along the team's own goal
  line). The dummy plays out 38 times instead of 14.
- **Scoring:** attacking goals 45 to 42 and saves 54 to 42, with fewer
  attacks (play flows instead of handing the ball back and forth). Only
  9 of the 60 scores changed (seeds 0, 8, 12, 24, 48, 50, 51, 53, 58), so
  a change this size may be partly chance (Q83).
- **Seed 8:** the dummy plays out at 00:18 (a pass to away-4); the match
  is now 0-0 with 10 attacks instead of 19.
- **Seed 52's deadlock board** (rebuilt, Known issues): the dummy now
  plays it from the frame beside the net and keeps the ball.
- Decisions are about 15 ms slower on average (the dummy's flicks are
  simulated when the ball is behind the keeper).

Options:

- **A.** Keep it.
- **B.** Confirm on seeds 60 to 119 first (as for Q90, Q92 and Q97),
  mainly to see whether the fall in saves and attacking goals holds.
- **C.** Do not keep it.

Suggested: **B**. The goal-line results are clear, but the fall in
saves (a fifth) is the size that has turned out to be chance before.
If kept, the rules' "Goalkeeper" section, `MODULES.md`, `AI_SEEDS.md`
and the baselines would be updated.

**Your response (given in the session on 2026-12-17):** Confirm it on
seeds 60 to 119.

> **AI note (2026-12-17, confirmed on seeds 60 to 119):** the code from
> before Q99 (the two settings off) against the new code, run side by
> side:
>
> | | Seeds 60 to 119: before | Now | All 120 seeds: before | Now |
> |---|---|---|---|---|
> | Goals (own goals) | 37 (0) | 41 (1) | 85 (3) | 83 (1) |
> | Goals by the attack | 37 | 40 | 82 | 82 |
> | Saves | 72 | 65 | 126 | 107 |
> | Dummy flicks | 3 | 41 | 17 | 79 |
> | Goal-line transfers | 57 | 40 | 119 | 75 |
> | Stuck attacks | 118 | 72 | 207 | 137 |
> | Last-resort flicks | 223 | 204 | 470 | 388 |
> | Missed flicks | 93 | 88 | 156 | 160 |
> | Attacks | 730 | 669 | 1,424 | 1,276 |
> | Attacker decision mean | 174 ms | 172 ms | | |
>
> - **The goal-line results hold:** stuck attacks fall by a third and
>   goal-line transfers by about 40% over 120 seeds, with the dummy
>   playing out 79 times instead of 17.
> - **Scoring is unchanged:** 82 attacking goals either way. The fall in
>   attacking goals on seeds 0 to 59 was chance (on 60 to 119 they rose,
>   37 to 40).
> - **Saves:** 72 to 65 on these seeds, 126 to 107 over all 120 (about
>   15% fewer), mostly from seeds 0 to 59. Fewer attacks end at the
>   keeper because fewer goal-line scrambles hand the ball back and forth.
> - **Own goals** 3 to 1. The one left (seed 79, 02:44) is a Home pass at
>   02:43 that the flick error sent into its own net, not a dummy flick.
> - Decision time the same in this run (the earlier 15 ms rise was run
>   alongside other work).
> - Scores changed in 10 of these 60 matches (63, 64, 68, 77, 85, 95,
>   101, 104, 108, 119).
>
> Options now: **A.** keep it; **C.** do not keep it. Suggested: **A**.
> If kept, the rules' "Goalkeeper" section, `MODULES.md`, `AI_SEEDS.md`
> and the baselines (the match harness row, the quick check) are updated.

**Your response (given in the session on 2026-12-17):** Keep the dummy
play-out and update the docs.

> **AI note (2026-12-17):** Kept: `DUMMY_PLAY_OUT_BEHIND_KEEPER` and
> `DUMMY_FRAME_SPOTS` stay on. The rules ("Goalkeeper", "Stuck
> attacker", the dummy's look, "Physics" and "Goalkeeper playing the
> ball out"), `MODULES.md`, `AI_SEEDS.md` and the baselines are updated.

### Q103 — Candidate 6 traced: illegal block-flicks and the squeezed ball (2026-12-18)

Traced on seeds 0 to 59 (harness settings), with no project code changed.

**Illegal block-flicks: 5 in 60 matches** (seed 3 at 01:04, seed 7 at
03:20, seed 27 at 00:32, seed 41 at 00:15, seed 54 at 03:20).

- **All 5 come from the flick error.** Replayed exactly as planned, every
  one is legal. The real flick was 0.4 to 1.3 degrees off, over 140 to
  370 mm.
- 1 touched the ball (seed 3, a closing move from 371 mm). 3 touched an
  attacking piece directly. In 1 (seed 41), the defender's piece knocked
  its own teammate into an attacker.
- The rules already deal with them: the block is undone, and the attacker
  keeps the ball with its touch counts reset. So an illegal block only
  ever helps the attack.

**The ball squeezed past the goal line:**

- In 60 matches the ball's centre went past the goal-line limit outside
  the goal mouth 29 times. Each time it was by 0.5 to 2.6 mm. Most of
  these happened while it rolled along the line, and it came back out by
  itself. The 4 mm case of 2026-12-05 did not recur.
- Cause: the goal-line wall pushes the ball back only while the ball is
  moving **toward** the line. If a piece's or the keeper's push moves it
  past the line, it is left there until it moves toward the line again.
- Only one case was beside a keeper with the ball at rest: seed 20 at
  01:57, after a save. Since Q99 the dummy goalkeeper played it out at
  01:59, so it no longer jams play.

Options:

- **A. Accept both.** Illegal block-flicks are a fair, rare result of the
  flick error (about 1 match in 12). A defender that leaves itself more
  margin could come with a discipline or defensive trait (T6, T7). The
  overlap is cosmetic.
- **B. As A, and fix the wall:** the goal line always pushes the ball's
  centre back to its limit outside the goal mouth, whichever way the ball
  is moving. The change is small, but it changes matches slightly, so it
  would be measured on 60 seeds first.
- **C. Also make block-flicks allow for their own error:** simulate each
  planned block-flick with the aim turned by the error limit each way,
  and refuse it if either is illegal. Fewer illegal blocks, but fewer
  blocks overall. It also means the AI allows for its own error, which
  Q62 left for the traits stage.

Suggested: **B**. It needs no gameplay decision, and the wall fix removes
a physics oddity. C goes against the Q62 decision for equal players.

**Your response (given in the session on 2026-12-18):** B: build the wall fix and
measure it on 60 seeds.

> **AI note (2026-12-18, measured):** built as `GOAL_LINE_HOLDS_BALL` in
> `sim_physics.py` (off until you decide). Seeds 0 to 59, today's code
> against the fix: the ball past the goal line 29 times to 0; goals 41 to
> 48 (5 of 60 scores changed, seed 40 alone 1-0 to 0-3); saves 42 / 41;
> stuck 65 / 71; goal-line transfers 35 / 32; illegal block-flicks 5 / 6;
> decision time the same. A rise of a sixth on 60 short matches has been
> chance before (Q83, Q97). Suggested: confirm on seeds 60 to 119.

> **AI note (2026-12-18, confirmed on seeds 60 to 119, at your request):**
> today's code against the fix, side by side: goals 42 (1 own) / 43 (0);
> saves 64 / 63; stuck 72 / 70; goal-line transfers 40 / 41; missed 89 /
> 83; illegal block-flicks 6 / 8; decision time the same; 6 of 60 scores
> changed. Over all 120 seeds: goals 83 / 91, saves 106 / 104, stuck 137
> / 141, goal-line transfers 75 / 73. The rise in goals on seeds 0 to 59
> did not repeat, so it was chance. Suggested: keep the fix.

**Your response (given in the session on 2026-12-18):** Keep the wall fix and
update the docs.

> **AI note (2026-12-18):** Kept: `GOAL_LINE_HOLDS_BALL = True`. The illegal
> block-flicks are accepted (flick error, already ruled by the rules). The
> rules ("Goal lines", "Physics"), `MODULES.md`, `AI_SEEDS.md` and the
> baselines are updated.

### Q104 — The expert's goalkeeper spec: what to adopt? (2026-12-18)

You added `subbuteo-goalkeeper-rules-spec.md`, from a Subbuteo expert.
Compared with what is built and decided:

| Point | The spec | The simulator today |
|---|---|---|
| Rod keeper into the ball | **A foul**: shoving or flicking the rod keeper into a stationary ball | The **sideways knock** (Q75 A) does exactly this, as one of the two play-outs |
| Dummy goalkeeper | **Replaces** the rod keeper: the rod keeper is taken out of play, and the dummy plays as a normal figure (3 touches, anywhere on the pitch, block-flicks when the team is defending) | Comes on for **one flick** only (a play-out), then goes off; the rod keeper stays in place throughout |
| When it comes on | Ball at rest and the team in possession (spawned in or behind the goal area) | Ball at rest in its own goal area with no legal flick, or behind its own keeper instead of a fallback flick (Q99) |
| Open goal | While the dummy is on, the goal has no rod keeper; it can't come back until the ball is at rest **and** (the team regains possession after the dummy has touched the ball, a dead-ball restart, or the opponent makes 5 flicks in a row) | Never open |
| Both on at once | A foul (penalty) | The dummy is only on while the rod keeper is also on |
| Walls | None: the ball leaves play over the lines (goal kicks, corners, throw-ins); its option B | Solid walls on purpose (rules: throw-ins, corners and free flicks removed; a goal-line touch in the goal-area span is the "goal kick") |

I have not checked the spec's details (for example the 5-flick limit)
against the FISTF rules text. Please confirm with your expert if any of
them matter to your choice.

Options:

- **A. Remove the sideways knock only.** The dummy plays every play-out,
  and the rest stays as built. Small change; knocks are rare (1 in 20
  matches). Measured on 60 seeds first.
- **B. The full swap, as the spec describes.** The dummy replaces the rod
  keeper and plays as a figure, the goal is open until a return condition
  is met, and the AI decides when the risk is worth it. A large step,
  planned and built in stages (physics and rules, then the AI's swap and
  return decisions, then the view), each measured.
- **C. A now, B planned later** (for example before the 11-a-side step,
  or with traits, where a bold player might use the dummy more).
- **D. Keep everything as built**, and file the spec for later.

On the walls (the spec's option B): suggested **keep the walls**. Out of
play, with goal kicks, corners and throw-ins, would reverse a basic
decision in the rules and change every part of the game.

Suggested: **C**. Removing the knock makes the play-out authentic at
little cost. The full swap is a real change to how the game plays (an
open goal is a big risk to model), so it is better planned as its own
step.

**Your response (given in the session on 2026-12-18):** Keep the walls ("I like
the pinball style we have"); go with C.

> **AI note (2026-12-18):** Recorded: the walls stay. The sideways knock is
> removed now (behind a named setting, measured on 60 seeds before it is
> kept); the full dummy swap is planned as its own step later.

> **AI note (2026-12-18, measured and kept):** seeds 0 to 59: the knock was
> used once (seed 15, 03:21); with it off only seed 15 changed (0-1 to
> 0-0: the dummy plays out instead, and Away's 03:23 goal does not
> happen). You chose to switch it off and update the docs:
> `KEEPER_KNOCK_PLAY_OUT = False` in `sim_ai_play_out.py` (the knock code
> stays for the later full swap). The rules ("Goalkeeper",
> "Implementation status"), `MODULES.md` and `AI_SEEDS.md` are updated.

### Q105 — Stuck attacks after lone runs: what to do? (candidate 6, 2026-12-18)

The last item of candidate 6, and the cause behind your "lone wolf" note.
About 1 attack in 9 still ends **stuck**: no attacking piece can legally
reach the ball, so the attacker makes a blocking move and loses it. Over
120 seeds (harness settings, current code): 141 stuck attacks in about
1,280.

What is known (traced 2026-12-08 on seeds 0 to 19, before Q81, Q90, Q92,
Q96 and Q99 changed the defending and the goal line):

- Most stuck attacks came at the end of a **lone run**. One piece carries
  the ball up the pitch on its three touches. Its teammates stay on their
  line-defence spots, 300 to 600 mm or more back, because a piece only
  moves when it plays the ball. The defender then cuts the one lane left.
- What has been tried, and did not help:
  - preferring flicks that leave two pieces in reach (Q71 A, Q72);
  - alternating pieces, bringing a partner in, or both (Q94 A, B and D);
  - a one-two lookahead (Q98).
  The partners are usually too far away for any choice of flick to bring
  them in.
- What did help was the formation. With the 2-2, two pieces start near
  the halfway line, and the attack scored 44% more with a quarter fewer
  stuck attacks (Q94).
- In real Subbuteo the attacker cannot move a piece without it playing
  the ball (Q17: no repositioning; a flick that misses the ball loses
  it). So a "support run" by a piece off the ball is not allowed, and
  only flicks of the ball can bring support up.

Options:

- **A. Trace the current stuck attacks first** (report only, about 60
  seeds). Much has changed since the 2026-12-08 trace, so check what now
  causes them (lone runs, goal-line play, kick-off attacks) before
  choosing. Cheap.
- **B. Look two touches ahead (Q71 B).** On a piece's first or second
  touch, simulate its next touch after the defender's reply, and rank a
  flick that leads to a dead end two touches later with the dead ends.
  The runner would see sooner that it is getting cut off, and pass or set
  up while a teammate is still in range. Decisions get slower (perhaps
  twice as many simulations on those touches), and the one-two lookahead
  (Q98) found few useful follow-ups. Measure on 60 seeds.
- **C. Accept it for equal players.** Leave lone runs to the formation
  (T10: each team choosing its formation, for example the 2-2) and to
  traits (T1 lookahead depth, T9 passing style). Equal players stay as
  they are.
- **D. Revisit the default formation** for equal players (the 2-2 instead
  of the line defence). This would reverse your Q54 decision and the
  rules. Listed for completeness.

Suggested: **A, then most likely C.** Only build B if the trace shows
stuck attacks still come mostly from lone runs that a two-touch look
could have avoided.

**Your response (given in the session on 2026-12-18):** Trace the current stuck
attacks first (A).

> **AI note (2026-12-18, traced):** seeds 0 to 59, current code: 71 stuck
> attacks.
>
> - **5** came straight after winning the ball, with the ball deep in the
>   team's own goal area and no legal touch or play-out.
> - **66** came after the team's own flicks. 48 of these had the ball in
>   the opponent's shooting area, and 11 elsewhere in the opponent's half.
>   - **55 ended a three-touch run by one piece**, and the last flick was
>     mostly an advance (53 of 66). 25 were in the attack that started at
>     the kick-off.
>   - The usual board (30): the runner has used its touches, one
>     teammate is blocked by a defender, and two are out of flick range.
>     Only 3 had any clear route left. The defender's last move was a
>     block or closing move in 49.
> - **Support when the run began** (another piece with touches left, in
>   flick range, on a clear path):
>   - none in 24 of the 55 runs. The runner was alone from its first
>     touch, so no ranking of flicks could have helped.
>   - one or more in 29. By the last flick, that support had been lost
>     in 26 of them: carried out of range, or cut off by the defender.
>     **These 29 (about 40% of all stuck attacks) are what a two-touch
>     lookahead (B) could reach.**
> - So lone runs are still the main cause, but most are lone from the
>   start, as the earlier preference and lookahead trials found. B could
>   help at most about two stuck attacks in five, at the cost of slower
>   decisions.
> - Seeds to watch (harness settings): 26 at about 02:14 (home-1 runs
>   away from two supporting pieces); 23 at 00:18 (the kick-off attack);
>   20 at 00:41; 15 at 00:58.
>
> Options now: **B**, build the two-touch lookahead behind a setting and
> measure it on 60 seeds; or **C**, accept it for equal players and
> leave it to formations (T10) and traits (T1, T9). Suggested: **C**. The
> part B can reach is under half, and the earlier lookahead (Q98) gave
> no gain for 60% slower decisions.

**Your response (given in the session on 2026-12-18):** Agreed: C (accept for
equal players), settled after Q106 and Q107 are measured.

**Your response (given in the session on 2026-12-21):** Agree C.

> **AI note (2026-12-21):** Closed: stuck attacks after lone runs (131
> over 120 seeds, about 1 attack in 10, after Q106 and Q109) are accepted
> for equal players; formations (T10) and traits (T1, T9) may change them
> later. No code change.

### Q106 — Your replay notes: hard flicks, the corners and a "miss" (2026-12-18)

Traced on the current code (harness settings), no project code changed.

**1. Seed 23, 00:14 (hard flick).** home-4 is on its third touch, 112 mm
from the ball, and only exploratory flicks are left. Three keep the ball:
strength 0.59 (ball moves 155 mm, 35 mm forward), 0.59 (251 mm, 74 mm
forward) and **1.00 (227 mm, 116 mm forward)**. The ranking puts forward
progress (counted up to 100 mm) before strength, so the full-strength
flick won. A gentler flick that kept the ball existed. The real flick, with
its error, sent the ball 320 mm into the corner, and the attack ended
stuck at 00:18. You are right that the gentler flick would probably have
kept the attack going.

**2. Seed 15, 00:16 (hard flick).** home-2 is on its third touch,
touching the ball, boxed in by three Away pieces. Every gentle flick was
rejected: each one handed the ball over, or the defender's reply would
cut every route (the Q44 lookahead). The only flicks left were 0.70 to
0.90, sending the ball 300 to 460 mm, so the AI played 0.70. A lone-run
symptom, as in Q95.

**3. Seed 20, around 00:30 to 00:38 (towards the corner; your screenshot
`S20_0037.png`).** home-1 carries the ball up the wide channel, about
170 mm off the centre line, with advances of 115 and 129 mm, then a
setup. The attack ends stuck at 00:41. Cause: outside the shooting area,
**progress is measured only along the pitch** (how much nearer the
opponent's goal line). A flick straight up the wing gains the most of
that. A flick angled toward the middle gains less, so it ranks lower,
though the advance targets themselves point toward the goal. The ball
therefore stays wide until it reaches the shooting area at a tight
angle. Of the 48 stuck attacks in the shooting area (seeds 0 to 59), 28
had the ball more than 120 mm off centre (outside the goal area's width).

**4. Seed 26, 03:24 (the "miss").** This was not a missed shot. At 03:21
away-2 (its third touch, the ball 251 mm from goal but 209 mm wide) had no
shot that scored in simulation: the angle was tight and home-1 and the
keeper covered it. So it played a setup pass toward away-4, about 480 mm
away. Home then closed in across that lane. With away-2 spent and no
other piece able to reach the ball, Away was stuck. The rules then make
it move one piece off the ball (the stuck move, Q21), and possession
changes, which looks like a complete miss. It is the same wide-angle
problem as point 3, plus "shoot only at a simulated goal" (Q64).

Options (each one named setting, measured on 60 seeds before keeping):

- **A. Progress toward the goal, not only up the pitch.** Measure
  progress everywhere as how much nearer the ball gets to the centre of
  the goal mouth (as already done inside the shooting area). An inward
  flick then counts as more progress, and play should drift to the
  middle, giving better shooting angles. Makes the attack stronger.
- **B. Prefer controlled flicks.** A flick whose ball travels more than
  200 mm (twice the 100 mm balanced limit) ranks below every controlled
  flick of the same kind, unless it scores. In seed 23 the 0.59 flick
  would then be chosen. In seed 15 nothing changes, because every option
  was long. This fits the rules' balanced advance rule ("power is never
  used merely to maximize distance") and is a possible answer to Q95.
- **C. Measure A and B separately, then together.** Three runs of 60
  seeds against today's code.
- **D. Leave it.**

On point 4: the stuck move is a rule (a player always makes a move), so
it stays. Shooting at a likely save (Q64 C) waits for traits. The view
already names it ("stuck") in the message line.

Suggested: **C**. Q105 (stuck attacks after lone runs) and Q95 (hard
flicks) are best settled after this, since both changes touch the same
attacks.

**Your response (given in the session on 2026-12-18):** Agreed: C.

> **AI note (2026-12-18):** Built behind `PROGRESS_TOWARD_GOAL_EVERYWHERE` (A)
> and `PREFER_CONTROLLED_FLICKS` with `CONTROLLED_TRAVEL_MM` = 200 (B) in
> `sim_ai_verify.py`, both off; measuring A, B and both on seeds 0 to 59.

> **AI note (2026-12-18, measured):** seeds 0 to 59, against today's code:
>
> | | Today | A | B | A + B |
> |---|---|---|---|---|
> | Goals (own goals) | 48 (0) | 44 (0) | 40 (1) | 44 (0) |
> | Saves | 41 | 43 | 45 | 56 |
> | Stuck attacks | 71 | 62 | 66 | 65 |
> | Blocked by a defender | 169 | 176 | 170 | 175 |
> | Missed flicks | 71 | 77 | 76 | 80 |
> | Goal-line transfers | 32 | 38 | 28 | 32 |
> | Last-resort flicks | 190 | 152 | 193 | 168 |
> | Scores changed (of 60) | | 39 | 22 | 40 |
>
> No option raises scoring. A + B gives more saves (more shots reach the
> keeper) and a few fewer stuck attacks; all moves are within what has been
> chance before. Decision times were not comparable (the three ran side by
> side). Not yet known: whether shots now come from more central positions,
> which is what A is for.

> **AI note (2026-12-18, shot positions traced, at your request):** seeds 0 to
> 59, today against A + B. Distances are across the pitch from the centre
> line:

> | | Today | A + B |
> |---|---|---|
> | Shots (planned / last resort) | 122 (94 / 28) | 131 (105 / 26) |
> | Shots in front of the goal mouth (under 60 mm) | 41 | 52 |
> | Shots from wide (over 195 mm) | 25 | 16 |
> | Shot distance off centre, median | 80 mm | 76 mm |
> | Attacks reaching the shooting area | 308 of 610 | 300 of 628 |
> | Entering the area wide (over 195 mm) | 76 | 62 |
> | Entry distance off centre, median | 104 mm | 96 mm |

> A + B does move play inward: more shots, more of them in front of the
> goal, a third fewer from wide, and fewer attacks entering the area out
> wide. The change is modest, and goals did not rise (48 to 44). Suggested:
> confirm A + B on seeds 60 to 119, then keep it and measure Q107
> (chance-based shooting) on top, since central positions give shots a
> better chance.

> **AI note (2026-12-18, confirmed on seeds 60 to 119, at your request):**

> | | Seeds 60 to 119: today | A + B | All 120: today | A + B |
> |---|---|---|---|---|
> | Goals (own goals) | 43 (0) | 50 (1) | 91 (0) | 94 (1) |
> | Shots | 134 | 151 | 256 | 282 |
> | Shots in front of the mouth / from wide | 44 / 30 | 44 / 29 | 85 / 53 | 96 / 45 |
> | Attacks entering the area wide | 87 | 74 | 163 | 136 |
> | Saves | 63 | 59 | 104 | 115 |
> | Stuck attacks | 70 | 76 | 141 | 141 |
> | Missed flicks | 83 | 74 | 154 | 154 |
> | Goal-line transfers | 41 | 37 | 73 | 69 |

> Over 120 seeds A + B gives a tenth more shots, a sixth fewer attacks
> entering the area out wide, and fewer shots from wide. Scoring, stuck
> attacks and misses are about the same. 40 of these 60 scores changed.
> The effect is modest but holds in both sets. Suggested: keep A + B, then
> measure Q107 on top.

**Your response (given in the session on 2026-12-18):** Keep A + B and update
the docs.

> **AI note (2026-12-18):** Kept: both settings on. The rules ("Balanced
> advance rule", "Attacking AI", the harness figures), `MODULES.md`,
> `AI_SEEDS.md` and the baselines are updated. Next: Q107.

### Q107 — Shoot more: take shots the keeper may save? (your question, 2026-12-18)

You asked whether shooting only at a goal in the AI's simulation harms the
game by cutting shots and saves, when some of those shots might lead to
goals.

How it works today:

- The attacker plans with perfect aim. A shot that its simulation shows
  being saved loses the ball (any keeper touch is a save, and the
  defender takes over), so it is rejected like any flick that loses the
  ball (Q64 A).
- Saveable shots are played only as a last resort, when no flick keeps
  the ball at all (Q65).
- So in practice a shot is taken only when the simulation says it goes
  in. The real shot then varies with the flick error, and saves come
  from that.

What a saveable shot could still give:

- **A goal by error or deflection.** With the flick error, a shot aimed
  just inside the keeper may go past it, or deflect off the keeper and
  in. A goal counts if the ball enters the net, even after touching the
  keeper first.
- **Not much from rebounds.** Unlike real football, a ball that touches
  the keeper or a defender gives possession to the defending team at
  once, so the attacker cannot follow up a rebound. A shot that goes
  wide and rebounds off the goal line outside the goal-area span, or
  off a touchline, does keep the ball.
- **The look of the game.** More shots and more saves, instead of setup
  passes from wide that get cut off (seed 26, 03:21).

Current rates (seeds 0 to 59): about 2 shots and 0.7 saves per 4-minute
match.

Options (each one named setting, measured on 60 seeds before keeping):

- **A. Chance-based shooting (Q64 C, brought forward for equal players).**
  Simulate each shot a few times (for example 8) with sampled flick
  errors, estimate its chance of scoring, and shoot when the chance
  clears a threshold (for example 25%). The shot then ranks with the
  other moves by that chance. The most realistic option; decisions get
  slower near goal (up to about 8 more simulations per shot aim). The
  threshold is a natural later trait (T1, T2, T8).
- **B. A shot on a piece's final touch in the shooting area.** If the
  piece is on its last touch and the best alternative is a setup or an
  advance that the defender's reply would cut off, play a shot the keeper
  may save instead. Cheap and narrow, and it targets seed 26's kind of
  moment.
- **C. Keep today's rule**, and leave chance-based shooting to traits.

Suggested: **A**, measured, after Q106. It is the real answer to your
point and makes the attack stronger, not weaker. B is a cheaper fallback
if A is too slow.

**Your response (given in the session on 2026-12-18):** Agreed: A, measured
after Q106.

### Q108 — Chance-based shooting: design to agree before building (Q107 A, 2026-12-20)

How shots work today: shots are planned with the opposing keeper as an
obstacle, so the planner aims round it. Each shot (and its stronger
versions, Q97) is simulated with perfect aim. A shot that scores is
played. A shot that hits the keeper is rejected, because a save loses
the ball.

Proposed, behind one named setting (`CHANCE_BASED_SHOOTING`, off until
measured):

1. **When:** only with the ball strictly inside the shooting area, not
   at a kick-off, and only when no shot scores with perfect aim.
2. **Which shots:** the planner's shots, planned **with and without**
   the keeper as an obstacle (as the last resort already does), with
   their stronger versions. Up to **3** shot aims per decision are
   tested, strongest first. Shots that miss the ball, foul or are own
   goals are skipped as today.
3. **The chance:** each tested shot is simulated **8** times with flick
   errors drawn exactly as a real flick's would be (1.5 degrees and 4.5%,
   with the smaller aim error close to the ball). The draws come from a
   generator local to the decision and seeded from the board, so the
   match's own flick draws and seeded results stay repeatable. The
   chance is the share of the 8 that score.
4. **Usable:** a shot with a chance of at least **25%** (2 of 8) becomes
   a usable flick, even though it may be saved. Among usable shots, the
   best chance wins, then the stronger shot.
5. **Cost:** at most 24 extra simulations, only in those decisions (an
   estimated 0.1 to 0.2 s more in each).

The open choice is **where a usable shot ranks** against the team's
other flicks (a shot with a perfect-aim goal stays first in every case):

- **A. Above every flick but a sure goal.** Always take a good-chance
  shot. Shoots the most, and gives up the ball whenever the keeper
  saves.
- **B. By chance.** A chance of **50% or more** ranks like a goal. A
  chance of 25% to 50% ranks above flicks that use up the piece's
  last touch (setup passes and advances on touch 3), fallback
  (exploratory) flicks, step backs and dead ends, but below a safe
  move on touches 1 and 2, so the attack can still work the ball
  closer first.
- **C. Last touch only.** A usable shot is taken only when the piece is
  on its last touch, or when nothing but fallback flicks is left. This
  is the narrowest change (close to Q107 B).

Measured as before: seeds 0 to 59 against today's code (goals, shots,
saves, stuck attacks, missed flicks, where shots come from, decision
time), then confirmed on seeds 60 to 119, before anything is kept.

Suggested: **B**, with the figures as written (3 aims, 8 samples, 25%
and 50%). It shoots when the chance is good and keeps the attack's
build-up when it is not. The figures are natural trait settings later
(T1 intelligence, T2 risk, T8 composure).

**Your response (given in the session on 2026-12-20):** Agree B; build it
and measure on 60 seeds.

> **AI note (2026-12-20, built and measured):** built behind
> `CHANCE_BASED_SHOOTING` in `sim_ai_verify.py` (off), with
> `CHANCE_SHOT_AIMS` = 3, `CHANCE_SHOT_SAMPLES` = 8,
> `CHANCE_SHOT_MIN_CHANCE` = 0.25 and `CHANCE_SHOT_SURE_CHANCE` = 0.5.
> 60 seeded matches each (seeds 0 to 59, line defence, 2-minute halves),
> today's code against the setting on, run side by side:
>
> | | Today | Chance-based shooting |
> |---|---|---|
> | Goals (own goals) | 44 (0) | 45 (0) |
> | Shots (planned) | 131 (105) | 167 (155) |
> | Shots in front of the mouth / from wide | 52 / 16 | 58 / 21 |
> | Saves | 56 | 66 |
> | Blocked by a defender | 175 | 193 |
> | Stuck attacks | 65 | 57 |
> | Missed flicks | 80 | 81 |
> | Last-resort flicks | 168 | 162 |
> | Attacks | 637 | 661 |
> | Attacker decision mean / p95 | 174 / 509 ms | 190 / 563 ms |
>
> - **More shots, not more goals.** Shots rise by a quarter and saves by
>   a sixth; goals are unchanged. 25 of 60 scores changed.
> - **Most of the new shots are not saveable ones.** The chance step ran
>   in 991 decisions. In 42 of them a shot planned *without* the keeper
>   as an obstacle scores with perfect aim: the usual planner never
>   offered it, because it treats the keeper's rectangle as blocking the
>   lane. Only 14 shots were taken on an estimated chance (6 at 25%, 2 at
>   37.5%, 2 at 50%, 3 at 62.5%, 1 at 75%). In 749 decisions no legal
>   shot existed at all, and in 148 the best had no chance in 8 tries.
>   So shots are limited mostly by whether a piece can reach a shooting
>   line, not by the keeper.
> - A change of this size on 60 short matches can still be chance (Q83).

**Options:** A. confirm on seeds 60 to 119, then decide; B. keep it now;
C. keep only the keeper-free planning of sure shots (the 42), without the
chance estimate; D. do not keep it. Suggested: **A**. It makes the game
livelier (more shots and saves, fewer stuck attacks) without weakening
anything, but the goal figure needs the second set.

**Your response (given in the session on 2026-12-20):** A, and draw the
goal heat map with it on, to see whether it cuts the goals from around
the 6-yard box, which are not very entertaining to watch.

> **AI note (2026-12-20, confirmed on seeds 60 to 119):**
>
> | | Seeds 60 to 119: today | On | All 120: today | On |
> |---|---|---|---|---|
> | Goals (own goals) | 50 (1) | 67 (1) | 94 (1) | 112 (1) |
> | Goals per 30 minutes | 6.2 | 8.4 | 5.9 | 7.0 |
> | Saves | 59 | 57 | 115 | 123 |
> | Stuck attacks | 76 | 64 | 141 | 121 |
> | Blocked by a defender | 165 | 174 | 340 | 367 |
> | Missed flicks | 74 | 80 | 154 | 161 |
> | Attacker decision mean | 241 ms | 255 ms | | |
>
> 26 of these 60 scores changed. Over 120 seeds the attack scores about
> a fifth more, with fewer stuck attacks; the rise is mostly on these
> seeds (17 more goals; 1 more on seeds 0 to 59).
>
> **Goal heat maps** (scratch `heatmap_goals_today.png` and
> `heatmap_goals_chance.png` in
> `C:\Users\peers\AppData\Local\Temp\claude\s\624424543561\scratchpad`;
> where the ball was when the scoring flick began, own goals left out):
>
> | Where the scoring flick began | Today (93) | On (111) |
> |---|---|---|
> | Inside the goal area (6-yard box) | 12 (12%) | 16 (14%) |
> | Under 100 mm from the goal line | 19 (20%) | 33 (29%) |
> | 100 to 200 mm | 31 (33%) | 33 (29%) |
> | 200 to 280 mm (near the shooting line) | 43 (46%) | 45 (40%) |
> | Within 60 mm of the centre line | 48 (51%) | 46 (41%) |
>
> **It does not cut the goals from around the 6-yard box; it adds some.**
> Nearly all the extra goals are from under 100 mm, mostly beside the
> posts: shots the keeper may save, taken from close in, where the flick
> error squeezes the ball past it. Goals from near the shooting line are
> unchanged.

**Options now:** A. keep it (more goals and shots, fewer stuck attacks,
but more close-in goals); B. keep only the keeper-free planning of sure
shots; C. do not keep it, and look at the close-in goals as their own
question (Q109). Suggested: **C, then Q109**: you want fewer
goal-mouth goals, and chance shooting adds them.

**Your response (given in the session on 2026-12-20):** Leave chance
shooting off and trace the 6-yard box goals.

> **AI note (2026-12-20):** Recorded: C. Not kept; the code stays in
> `sim_ai_verify.py` with `CHANCE_BASED_SHOOTING = False`, a named
> setting for later traits (T1, T2, T8). Q109 traced next.

### Q109 — Goals from around the 6-yard box (your note, 2026-12-20)

You find goals from around the goal area dull to watch. With today's
code a fifth of goals start under 100 mm from the goal line (19 of 93
over 120 seeds), 12 of them inside the goal area, mostly beside the
posts. Before choosing a change, suggested: **trace them first** (what
the play looks like before them: a ball worked along the goal line, a
rebound, a keeper beaten at the near post, a pass across the mouth),
with seeds to watch, then propose options. Watch now: seed 6 at 03:41
(Home, from about 20 mm out) and seed 18 at 03:57 (Away, about 20 mm
out).

**Your response (given in the session on 2026-12-20):** Trace the 6-yard
box goals.

> **AI note (2026-12-20, traced):** every goal over seeds 0 to 119
> (today's code) whose scoring flick began under 100 mm from the goal
> line: 19, plus 1 own goal. Scratch `trace_close_goals.py`, output
> `close_goals.txt` in
> `C:\Users\peers\AppData\Local\Temp\claude\s\624424543561\scratchpad`.
>
> - **12 of 19 are a slow siege.** The attack spends 12 to 58 seconds
>   within about 250 mm of goal. After each flick a defending piece
>   blocks the shot line again, about 50 mm from the ball, and the
>   keeper covers the rest, so no shot scores in the AI's simulation.
>   The attacker therefore keeps making small advances (many of them
>   exploratory or last-resort flicks) that bring the ball nearer the
>   goal mouth. The ball crawls toward the goal line, often along it
>   beside the post, until a flick finally gets it past the keeper.
>   **Eight of the 12 go in from an "advance", not a shot:** the ball is
>   walked in. Seeds 2, 6 (both goals), 18, 31, 50, 59 (03:26), 68, 86
>   (both goals), 104, 105.
> - **4 are a quick tap-in after a mistake by the defending team at its
>   own goal:** its last-resort or exploratory flick from its own goal
>   area hits an attacker or a teammate, and the attacker scores within
>   3 seconds. Seeds 53, 54, 79, 116.
> - **3 are other:** a shot from 278 mm that came back to the attacker,
>   then a second shot (seed 8); a hard run down the wing (seeds 16 and
>   59 at 01:30).
>
> **Why the siege:** inside the shooting area the attacker's flicks are
> ranked by progress toward the centre of the goal mouth (Q106 A, and
> inside the area since step 2.4). With every shot blocked, getting
> nearer is the best thing on offer, so it crawls in. Nothing rewards
> making a shooting chance (an open angle) from where the ball is.
>
> **Seeds to watch** (default settings): seed 18 from 03:19 to 03:57;
> seed 31 from 02:07 to 03:05 (nearly a minute); seed 50 from 00:36 to
> 00:57 (worked along the goal line beside the post); seed 54 at 03:56
> and seed 116 at 00:52 (tap-ins after a mistake).

**Options** (each one named setting, measured on 120 seeds against
today's code with the heat map, judged by the share of goals from
under 100 mm, total goals, shots and saves; the attacker is not
weakened):

- **A. Stop rewarding the crawl:** inside the shooting area, progress
  counts only until the ball is about 150 mm from the goal line;
  nearer gains nothing extra. The attack then prefers passes, setups
  and recycling over inching in. Cheap.
- **B. Reward a shooting chance:** inside the shooting area, rank flicks
  by how much open goal (the part of the mouth not covered by the
  keeper or a defender) the next piece would see from the ball, not by
  nearness. Builds toward a shot; more work and slower decisions.
- **C. Both**, A first.
- **D. Leave it.** The tap-ins after a mistake (4 of 19) are a separate
  matter and are left for now either way.

Suggested: **measure A first**, and B only if A does not cut the
close-in goals.

**Your response (given in the session on 2026-12-20):** Slow siege is the
perfect name for this behaviour. Go for A.

> **AI note (2026-12-20):** Built behind `STOP_THE_SLOW_SIEGE` in
> `sim_ai_verify.py` (off), with `SLOW_SIEGE_FLOOR_MM` = 150 (measured
> from the centre of the goal mouth). Being measured on 120 seeds.

> **AI note (2026-12-20, measured on 120 seeds):** today's code against
> the setting on (seeds 0 to 119, harness settings; baselines from this
> session). Heat maps on one colour scale: scratch
> `heatmap_goals_today.png` and `heatmap_goals_siege.png`.
>
> | | Today | Slow siege stopped |
> |---|---|---|
> | Goals (own goals) | 94 (1) | 81 (1) |
> | Goals per 30 minutes | 5.9 | 5.1 |
> | Goals from under 100 mm | 19 (20%) | 12 (14%) |
> | Goals from inside the goal area | 12 | 7 |
> | Goals from 100 to 200 mm | 31 | 31 |
> | Goals from 200 to 280 mm | 43 | 37 |
> | Saves | 115 | 99 |
> | Stuck attacks | 141 | 138 |
> | Missed flicks | 154 | 168 |
> | Goal-line transfers | 69 | 74 |
> | Attacks | 1,286 | 1,258 |
>
> - **The close-in goals fall by a third** (19 to 12; goal area 12 to 7).
>   Goals from 100 to 200 mm hold up.
> - **They are not replaced:** total goals fall by about an eighth, and
>   saves fall too, so fewer shots reach the keeper. Without the crawl,
>   the attack has no better way through a blocked shot line yet.
> - 41 of 120 scores changed. Seeds 0 to 59: 44 to 35 goals; seeds 60
>   to 119: 50 to 46. (Corrected the same day: the first heat map of
>   this run also logged two balls that went in after time was up,
>   which do not count; the figures above are the corrected ones.)
> - The trial matches cannot be watched in the replay viewer (it plays
>   the code as it is, with the setting off).

**Options now:**

- **A. Keep it.** Fewer walked-in goals, about an eighth fewer goals
  overall (5.1 per 30 minutes, inside the 2 to 8 guide).
- **B. Keep it, and build Q109 B on top:** inside the shooting area,
  prefer flicks that open up a shooting angle (more open goal visible
  from the ball), so the attack builds toward a shot instead of
  crawling. This aims to win back the lost goals as shots. Measured on
  120 seeds before keeping.
- **C. Do not keep it.**

Suggested: **B**. A alone removes dull goals but weakens the attack a
little (your Q77 principle); B tries to replace them with shots.

**Your response (given in the session on 2026-12-20):** Build the
shooting-angle preference on top and measure it.

> **AI note (2026-12-20, A + B measured on 120 seeds):** built behind
> `PREFER_SHOOTING_ANGLE` (off): after a flick that leaves the ball in
> the shooting area, rays from the ball to 25 points across the goal
> mouth count how much of it is open past the keeper and every piece;
> more open goal ranks after the safety keys and before progress.
> Heat map: scratch `heatmap_goals_angle.png`.
>
> | | Today | A (siege stopped) | A + B (plus shooting angle) |
> |---|---|---|---|
> | Goals (own goals) | 94 (1) | 81 (1) | 85 (0) |
> | Goals from under 100 mm | 19 | 12 | 15 |
> | Goals from inside the goal area | 12 | 7 | 13 |
> | Goals from 100 to 200 mm | 31 | 31 | 31 |
> | Goals from 200 to 280 mm | 43 | 37 | 39 |
> | Saves | 115 | 99 | 90 |
> | Blocked by a defender | 340 | 334 | 362 |
> | Stuck attacks | 141 | 138 | 148 |
> | Goal-line transfers | 69 | 74 | 59 |
>
> - **B brings the goal-area goals back** (7 to 13). The open-goal count
>   is highest with the ball on the goal line beside the mouth: from
>   there the rays to the mouth run along the line, past the keeper. So
>   B rewards walking the ball to the line, the thing A stopped.
> - It wins back only 4 goals, and saves fall further (99 to 90).
> - 71 of 120 scores changed against today's code.

**Options now:**

- **A. Keep A alone** (no B): goal-area goals 12 to 7, goals 94 to 81.
- **B. Refine B and measure once more:** count open goal only from at
  least the goal-area depth (60 mm) out, and as the angle the open part
  makes from the ball (which shrinks as the ball gets wider and nearer
  the line), so the line beside the post no longer scores well.
- **C. Keep neither**; leave the slow siege for the traits stage.

Suggested: **B**, one more try. If it still does not win back goals
without bringing the goal-area goals back, then A alone.

**Your response (given in the session on 2026-12-20):** Refine the
shooting angle and measure it again.

> **AI note (2026-12-20, refined B measured with A on 120 seeds):** the
> open part of the goal now counts as the angle it makes from the ball
> (less from wide or far out), and nothing within 60 mm of the goal
> line. Heat maps (all on one 1 to 7 scale): scratch
> `heatmap_goals_today.png`, `heatmap_goals_siege.png`,
> `heatmap_goals_angle.png`, `heatmap_goals_angle2.png`.
>
> | | Today | A | A + first B | A + refined B |
> |---|---|---|---|---|
> | Goals (own goals) | 94 (1) | 81 (1) | 85 (0) | 87 (1) |
> | Goals from under 100 mm | 19 | 12 | 15 | 15 |
> | Goals from inside the goal area | 12 | 7 | 13 | 10 |
> | Goals from 100 to 200 mm | 31 | 31 | 31 | 31 |
> | Goals from 200 to 280 mm | 43 | 37 | 39 | 40 |
> | Saves | 115 | 99 | 90 | 94 |
> | Blocked by a defender | 340 | 334 | 362 | 363 |
> | Stuck attacks | 141 | 138 | 148 | 131 |
> | Missed flicks | 154 | 168 | 164 | 142 |
> | Goal-line transfers | 69 | 74 | 59 | 77 |
>
> - The refined B wins back about half of A's lost goals (81 to 87,
>   today 94), with the fewest stuck attacks and missed flicks of all.
> - The goals from close in stay below today (under 100 mm 19 to 15;
>   goal area 12 to 10), but above A alone (12 and 7). Differences of 3
>   to 5 goals out of about 85 can be chance (Q83).
> - 52 of 120 scores changed against today's code. Decision time is not
>   slower.
> - None of these can be watched in the replay viewer until a setting is
>   kept (it plays the code as it is).

**Options now:**

- **A. Keep A + refined B** (both on). Refresh the baselines and
  `AI_SEEDS.md`, so you can watch seeds in the replay viewer and judge
  whether the sieges look better; either setting can be switched off
  again.
- **B. Keep A alone:** fewest close-in goals, about a seventh fewer
  goals.
- **C. Keep neither.**

Suggested: **A**. It cuts the dull goals with the smallest cost to
scoring, and lets you judge the play by eye.

**Your response (given in the session on 2026-12-20):** Switch both on and
refresh the baselines and AI_SEEDS. Update the docs too.

> **AI note (2026-12-20):** Kept: `STOP_THE_SLOW_SIEGE` and
> `PREFER_SHOOTING_ANGLE` are on. 459 tests pass; baselines,
> `AI_SEEDS.md`, the rules ("Balanced advance rule", "Attacking AI",
> the chance-shooting item, "Match harness", "Tuning") and `MODULES.md`
> are updated. Still open from the trace: the tap-ins after a defending
> team's fallback flick at its own goal hits an attacker (4 of 19).

### Q110 — Quick goals after a team loses the ball at its own goal (2026-12-21)

From the Q109 trace (4 of 19 close-in goals were tap-ins after a mistake).
Traced again with today's code (seeds 0 to 119, harness settings, no
project code changed; scratch `trace_tapins.py`). For every goal, the
trace found how the scorer won the ball and what the conceding team had
just done.

- **86 goals** (own goals left out). 61 followed a change of possession
  (the rest came from kick-offs). **6 (7%)** followed the conceding team
  losing the ball with it within 150 mm of its own goal line. Each was
  scored 2 to 8 seconds later, from 11 to 88 mm out. That is about 1
  match in 20.
- **What the conceding team had done:**
  - **No legal touch at all, 2:** seed 28 at 03:48 and seed 33 at 03:14.
    The ball was 22 and 29 mm from its goal line and the dummy goalkeeper
    found no legal flick, so it made the stuck move and lost the ball.
  - **Last-resort flick, nothing kept the ball, 2:** seed 27 at 02:32
    (ball 11 mm out, onto its goal line inside the goal-area span) and
    seed 77 at 00:55 (12 mm out, into an attacker). No flick kept the
    ball even with perfect aim, and none of the dummy's flicks (32 and 16
    tried) kept it either.
  - **Flick error, 2:** seed 14 at 01:36 (a full-strength last-resort
    flick 25 mm out that would have kept the ball with perfect aim,
    missed) and seed 35 at 02:31 (a pass 88 mm out that clipped a
    teammate first, a foul).
- In none of the 6 did the team have a safer option the AI passed over.
  Every one was a position with no flick that keeps the ball, or a flick
  error. Last session's four cases (seeds 53, 54, 79, 116) no longer
  happen with today's code.

Seeds to watch (harness settings): 14 at 01:36, 27 at 02:32, 77 at
00:55, 28 at 03:48.

Options:

- **A. Leave it.** Rare, and each case is a fair result of a hopeless
  position or a flick error.
- **B. A "safest loss" when nothing keeps the ball near the own goal:**
  in the last resort, with the ball within 150 mm of the team's own goal
  line, rank flicks by where the ball ends up away from the team's own
  goal and away from the opponents' reach, instead of by nearness to the
  opponent's goal. A clearance rather than a hand-over. Measure on 120
  seeds; the effect can be at most about 4 goals in 86.
- **C. A wider dummy play-out:** let the dummy also play a ball up to
  60 mm from the goal line (the goal-area depth), not only behind the
  keeper. In the 6 cases the dummy found no keeping flick, so the gain is
  likely small.

Suggested: **A**. The cases are rare, and none shows the AI choosing badly.

**Your response (given in the session on 2026-12-21):** Leave the tap-ins (A).

> **AI note (2026-12-21):** Recorded: A. No change; closed.

### Q111 — Which stage comes next? (2026-12-21)

The 5-a-side tuning list is finished: the last items (Q95, Q105, Q110)
were settled on 2026-12-21. Today's equal players score about 5.3 goals
per 30 minutes, inside your 2 to 8 guide. Three stages are recorded as
"later":

- **A. 11-a-side** (Q74: the target the tuning should work for). Add
  formations with 10 field pieces (4-4-2, and the 10-piece line
  defence), run a first measured trial (goals, how attacks end, decision
  time, run time), then re-tune where needed. The decision-time options
  that change play were left for this step (Q100). The 2026-12-08 trial
  (4 seeds) gave more goals, fewer stuck attacks and decisions about
  three times as slow.
- **B. The full dummy goalkeeper swap** from your expert's spec (Q104
  C): the dummy replaces the rod keeper as a figure, and the goal is
  open until the rod keeper may return; the walls stay. A large rules
  change, planned in stages.
- **C. Player traits** (stage 6): go through the traits log below (G1 to
  G4, T1 to T13) and decide which to keep. Several named settings are
  already waiting for traits (chance-based shooting, the one-two
  lookahead, the support preference).

Suggested: **A**, starting with a report-only trial, since the tuning
is meant to hold at 11-a-side and its results show what B and C need.

**Your response: Parked whilst we work on the new prototype.**

> **AI note (2026-12-22):** Recorded: parked until you choose between the
> two versions (phase 7 of the plan).

### Q112 — A defending centre forward inside the centre circle at kick-off (2026-12-22)

Found while checking whether the 11-a-side formations can be set up with
today's code. The 4-4-2 and the 10-piece line defence are legal. The
**4-3-3** and the **W-M** are not: their middle forward stands at
`X = 0.48`, `Y = 0.50`, 24 mm from the centre spot. When that team is
**not** kicking off, the piece is inside the centre circle, which the
rules forbid (only the kicking team's taker may be inside), so the match
refuses to start. The 6-a-side and 5-a-side formations with a single
forward (2-2-1, 3-1-1, 1-2-1, 3-0-1) fail the same way (checked).

You settled the same clash for the kicking team in Q56: the piece moves
straight back toward its own goal until it is 2 mm outside the circle.

- **A.** Do the same for the defending team: the middle forward moves
  straight back to about `X = 0.39`, keeping its `Y`.
- **B.** Move it sideways to the edge of the circle instead, so it stays
  level with the other forwards.
- **C.** Leave these formations out for now.

Suggested default: **A**, for consistency with Q56. The rules' "Kick-off
and restarts" would need one sentence. Nothing in the suggested first
11-a-side trial (Q111 A) waits on this.

**Your response: A**

> **AI note (2026-12-22):** Recorded: a defending middle forward inside the
> centre circle at kick-off moves straight back toward its own goal until it
> is 2 mm outside, as in Q56. Only the 4-3-3, W-M and lone-forward formations
> need it, so it is built when one of them is first used. The rules' "Kick-off
> and restarts" now says this, marked as not built yet (updated at your
> request the same day).

### Q113 — Approve the improvement plan and its order (2026-12-22)

You asked for a review of the code and an improvement plan. It is in
[IMPROVEMENT_PLAN.md](IMPROVEMENT_PLAN.md). The order is: accurate
contacts, ball feel, the new physics engine, a goalkeeper that reacts, an
AI that plays the odds, support for the lone attacker, then the stages in
Q111.

- **A.** Approve the order and start with phase 1.
- **B.** Approve phase 1 only, then review.
- **C.** A different order.

Suggested default: **B**. Phase 1 changes every seeded match, so it is
worth watching some before going further.

**Your response (given in the session on 2026-12-22):** Take the simulation
idea forward, but without losing what I currently have: as an offshoot from
the original simulation.

> **AI note (2026-12-22):** Recorded. The original simulator is frozen as it
> is. The new version is built in its own folder, `offshoot/`, with its own
> copy of the code and tests, starting with the copy and the new physics
> engine, then a stop for your review. The plan was rewritten for this: the
> small contact fix to the original is dropped, because the new engine
> covers it. Q114 and Q115 would change the rules in the offshoot only.

### Q114 — May the goalkeeper move while a shot is in flight? (2026-12-22)

Today the goalkeeper moves only between flicks (Q57 A). In the official
rules it may move before, during and after a shot, inside the goal area
(FISTF 5.2, rule 8.2.1). Shots here take about 0.18 seconds to reach the
goal line.

- **A.** Yes: it slides along its rod toward the ball after a 0.10 second
  reaction time, at today's 300 mm/s (about 25 mm on a typical shot).
- **B.** As A, and it may also come forward off its line to narrow the
  angle, up to the goal-area line.
- **C.** Keep it still during shots.

Suggested default: **A**, with the reaction time and speed tuned in
testing. Both suit the goalkeeping trait (T11) later.

**Your response: A**

> **AI note (2026-12-22):** Recorded: in the offshoot only, the goalkeeper
> slides along its rod toward the ball during a shot, after 0.10 seconds, at
> 300 mm/s; both figures to tune. Built in phase 4. The new engine already
> handles a goalkeeper that moves while the ball does.

### Q115 — A support flick: may an attacker move a piece off the ball? (2026-12-22)

Lone runs are the main cause of stuck attacks (Q94, Q105). Teammates are
too far away, and a piece may move only by playing the ball (Q17). The
official rules allow one exception, the tick-flick: up to three times per
possession the attacker may flick an offside figure back onside. It may
go anywhere but must touch nothing, and the defender gets a block-flick
in return (FISTF 5.2, rule 13.3).

- **A.** Allow a **support flick**: up to three per possession, by any
  piece, touching neither the ball nor any piece. The defender gets a
  normal block-flick after each. This is wider than the official rule,
  because we have no offside.
- **B.** As A, but only one per possession.
- **C.** Add offside and the tick-flick as written. Much more work.
- **D.** No change.

Suggested default: **B** first, measured, then A if it helps without
slowing the game.

**Your response: Lets circle back to this once the new prototype is built.**

> **AI note (2026-12-22):** Recorded: left open. I will raise it again before
> phase 6.

> **AI note (2026-12-24, raised again now that phase 5 is done):** In the offshoot, about one
> attack in six still ends stuck: 173 of 1,050 over 120 short matches, or about ten in a full
> match. But a quick check this morning suggests 11-a-side nearly cures this without a new rule.
> Over an hour of play each:
>
> | | 5-a-side | 11-a-side, ten in a line | 11-a-side, 4-4-2 |
> |---|---|---|---|
> | Stuck attacks | 38 | 3 | 8 |
> | Goals | 16 | 16 | 11 |
>
> With ten pieces, a teammate is usually close enough to play the ball next. That gives one more
> option:
>
> - **E.** Leave the support flick out for now, and go straight to phase 7, where you choose a
>   version. Look at it again if stuck attacks still bother you at 11-a-side. Until then,
>   5-a-side keeps its ten or so a match.
>
> Suggested default now: **E**. The support flick would go beyond the official rules, to fix a
> problem your target format hardly has.

**Your response (given in the session on 2026-12-24):** Yes, skip the support flick and prepare
the comparison.

> **AI note (2026-12-24):** Recorded: E. Phase 6 is skipped, and the comparison for phase 7 is
> being prepared. The support flick can come back if stuck attacks still bother you at 11-a-side.

### Q116 — Measure how your real ball and pieces slow down (2026-12-22)

You said the ball seems to move like the pieces. It does here: it slows at
900 mm/s² and a piece at 1,200. A rolling ball should probably run on much
further. If you have a set, a phone video is enough:

1. Flick the ball alone along the cloth. Note the distance from release to
   stop (mm) and the time it took (seconds).
2. Do the same with a piece on its own.
3. Repeat each about five times.

I work out the rest: slowing = 2 x distance / time squared. If you have
kitchen scales that read 0.1 g, the weight of a piece and of the ball
would help too (the official ball is 1.5 g).

- **A.** You measure, and I use your figures.
- **B.** No set to hand: I try two or three lower ball figures and you
  pick the one that looks right.

Suggested default: **A** if you can, otherwise **B**.

**Your response: A and B. I've provided a video of a flick but I'm not very good at flicking. Also I use a cloth surface which is different to the astro surface they use in FISTF. Use what you can from the video, try elements of B but also try visiting Youtube https://www.youtube.com/@SubbuteowithSam/videos**

> **AI note (2026-12-22, your video measured):** The video was good enough.
> The ball is in clear view in every frame, and its 22 mm width gives the
> scale. With the camera shake removed, it rolled about **95 mm in 0.84
> seconds** and slowed steadily all the way, at about **270 mm/s²**. A steady
> slowing fits your ball to within 0.5 mm, so the simulator uses the right
> kind of rule with the wrong number: its ball slows at 900, over three times
> too quickly.
>
> - This is one gentle flick (the ball left at about 230 mm/s) on a creased
>   cloth. An astro pitch may be different.
> - The piece toppled and spun, so its sliding could not be measured.
> - At 270, the same hit sends the ball more than three times as far. That
>   changes how the whole game plays, so in phase 3 I will try a few figures
>   (for example 270, 450 and 600) and you can pick by watching.
> - The YouTube channel is not looked at yet. That is also for phase 3, to
>   compare your cloth with a match pitch.
>
> If you film again: a harder flick of the **ball alone** and one of a
> **piece alone**, with the camera held still, would fill the gaps.

### Q117 — Round goalposts in the offshoot? (2026-12-22)

Neither version has real goalposts. A ball that reaches the goal line just
outside the opening (its centre 49 to 60 mm from the middle of the goal)
bounces straight back as if off a flat wall, and possession changes. On a
table it would strike a round post and glance off, sometimes into the net.

The new engine can work this out exactly. By geometry it would let in shots
up to a few millimetres wider on each side, so expect somewhat more goals.

- **A.** Add round posts to the offshoot, measured on 120 seeds before
  keeping. Shots can then go in off the post.
- **B.** Keep the flat edge, as in the original.

Suggested default: **A**, after the ball figures are settled (phase 3), so the
two effects are not mixed up. The rules' "Goal mouth" would need a line.

**Your response: A**

> **AI note (2026-12-22):** Recorded: round posts in the offshoot, built after
> the ball figure is chosen and measured on 120 seeds before they are kept.

### Q118 — Phase 3, ball feel: go ahead as planned? (2026-12-22)

The offshoot's ball slows at 900 mm/s²; the one in your video slowed at about
270. The plan is to try **600, 450 and 270** over 120 seeds each, and let you
pick by watching. Checking the code first raised two points.

**1. Exploratory flicks need adjusting too.** These are the flicks the AI
tries when its planned ones fail (about a quarter of decisions). Planned flicks
already allow for the ball figure. Exploratory ones use fixed strengths, so a
slower-stopping ball sends them much too far. From 100 mm away, the four
strengths send the ball (in open space):

| Ball slows at | Gentlest | Second | Third | Strongest |
|---|---|---|---|---|
| 900 (today) | 57 mm | 338 mm | 1,039 mm | 1,353 mm |
| 600 | 85 mm | 508 mm | 1,559 mm | 2,030 mm |
| 450 | 114 mm | 677 mm | 2,079 mm | 2,707 mm |
| 270 | 190 mm | 1,128 mm | 3,465 mm | 4,513 mm |

I suggest choosing their strengths by how far the ball should run, using
today's distances. Otherwise 270 would look wild because of the AI, not
because of the ball. At 900 nothing would change.

**2. Full strength should stay as it is.** The plan said it may need to come
down. That would also shorten how far a piece can slide: 600 mm today, 417 mm
if full strength were cut from 1,200 to 1,000 mm/s. Teammates are already too
far away (your "lone wolf" note), so I would leave it alone.

Options:

- **A.** Go ahead with both suggestions.
- **B.** Change only the ball figure, and leave the exploratory flicks as they
  are.
- **C.** Other figures or changes.

Suggested default: **A**.

**Your response: A**

> **AI note (2026-12-22):** Recorded: phase 3 goes ahead with 600, 450 and 270.
> Exploratory flicks are set by how far the ball should run, and full strength
> stays at 1,200 mm/s.

### Q119 — Which ball figure? (phase 3 measured, 2026-12-22)

120 matches at each figure (seeds 0 to 119, 2-minute halves), with the
exploratory flicks adjusted as agreed in Q118:

| Ball slows at (mm/s²) | 900 (today) | 600 | 450 | 270 |
|---|---|---|---|---|
| Goals (own goals) | 114 (1) | 130 (2) | 118 (1) | 99 (1) |
| Goals per 30 minutes | 7.1 | 8.1 | 7.4 | 6.2 |
| Saves | 103 | 101 | 68 | 77 |
| Missed flicks | 167 | 258 | 297 | 433 |
| Attacks ending in a miss | 13% | 19% | 20% | 27% |
| Stuck attacks | 140 | 151 | 169 | 199 |
| Fouls | 120 | 115 | 114 | 112 |
| Roll time, typical flick | 0.45 s | 0.52 s | 0.58 s | 0.77 s |
| Roll time, longest tenth, at least | 0.8 s | 1.0 s | 1.2 s | 1.8 s |
| Flicks sending the ball over 400 mm | 7% | 8% | 10% | 13% |

- **Why misses rise:** the further the ball rolls, the softer the touch must be.
  A soft touch from far away needs a flick that only just arrives, and a small
  strength error then leaves it short. From 300 mm away, the softest flick that
  can never fall short sends the ball 78 mm at 900, 118 at 600, 157 at 450 and
  261 at 270.
- **Phase 5 may help:** the AI still plans as if its flicks were perfect. Once it
  allows for its own error, it should stop choosing flicks that barely arrive.

**To compare them yourself,** seed 64 has goals at every figure:

| Figure | Command, from the main folder | What to look for in seed 64 | Also worth watching |
|---|---|---|---|
| 900 | `python offshoot/demo_match.py --replay 64` | Goals 02:46, 03:27 | |
| 600 | `python offshoot/demo_match.py --ball 600 --replay 64` | Goal 00:18, save 00:44 | Seed 5: goals 00:21, 00:39, 03:24 |
| 450 | `python offshoot/demo_match.py --ball 450 --replay 64` | Goals 00:19, 02:54, 03:19; long roll 01:04 | Seed 55: goals 01:39, 02:48, 03:32; saves 01:02, 01:59 |
| 270 | `python offshoot/demo_match.py --ball 270 --replay 64` | Goals 00:16, 01:38, 02:33, 03:09; long roll 03:35 | Seed 11: four goals. Seed 19: nine missed flicks |

Options:

- **A. 450.** The ball clearly rolls, and scoring stays about the same.
- **B. 600.** The smallest change, with the fewest extra misses.
- **C. 270.** Closest to your video, but more than a quarter of attacks end in a
  miss for now. It could be tried again after phase 5.
- **D.** Another figure.

Suggested default: **A**, if it looks right to you.

**Your response (given in the session on 2026-12-22):** 450 looks okay.

> **AI note (2026-12-22):** Recorded: the offshoot's ball slows at 450 mm/s². The
> original stays at 900. Trying 270 again after phase 5 remains an option.

### Q120 — Keep the round goalposts? (Q117 measured, 2026-12-22)

Built in the offshoot and switched off until you decide. Each post is 4 mm thick
(my guess; tell me if yours differ) with its front level with the goal line, so
only the ball can touch it. A ball that comes back off a post counts as touching
the goal line, so possession changes, as it does now.

120 matches each (seeds 0 to 119, ball at 450):

| | Flat edge (now) | Round posts |
|---|---|---|
| Goals (own goals) | 118 (1) | 126 (0) |
| Goals in off a post | Not counted | 27 |
| Saves | 68 | 70 |
| Missed flicks | 297 | 285 |
| Stuck attacks | 169 | 176 |

- Shots up to about 4 mm wider on each side can now go in off the post.
- **About one goal in five goes in off a post.** That is a lot, probably because
  the AI aims for the corners and picks any shot that scores in its simulation.
- The other changes are small enough to be chance.

To watch, from the main folder: `python offshoot/demo_match.py --replay 67`.
Goals in off a post: seed 67 (01:41 and 03:21), seed 21 (00:49 and 02:12), seed 63
(01:34 and 03:55). 

Options:

- **A.** Keep them.
- **B.** Leave them off, with the flat edge as in the original.
- **C.** Keep them, but thinner or thicker (give the thickness).

Suggested default: **A**. It is what a real goal does, and it adds some drama.

**Your response (given in the session on 2026-12-22):** Keep the round goalposts
and draw them in the match view.

> **AI note (2026-12-22):** Done. The posts are on, and drawn to scale at the front
> corners of each goal. The trial `--posts` option is gone, since they are now
> standard.

### Q121 — How the goalkeeper reacts to a shot (phase 4 plan, 2026-12-22)

You agreed in Q114 that the goalkeeper may slide along its rod during a shot,
after a 0.10 second reaction, at 300 mm/s. The plan:

- It reacts when the ball is struck and is heading for its goal mouth. It slides
  toward the point where the ball will cross, never past a post (as now), and
  stops if a piece is in the way.
- Attackers allow for it when they plan a shot. Otherwise they would keep choosing
  shots that are easy to save.
- It returns to its usual place in the next response window, as now.

**The point to settle:** most planned shots are now at full strength, and they
arrive too quickly for that reaction. Calculated for a piece 60 mm behind the ball:

| Ball from the goal line | Half strength | 70% | Full strength |
|---|---|---|---|
| 270 mm | slides 93 mm | 39 mm | 14 mm |
| 200 mm | 51 mm | 17 mm | 1 mm |
| 100 mm | 0 mm | 0 mm | 0 mm |

The goalkeeper is 21 mm wide and the goal 120 mm, so against hard shots it would
hardly move.

Options:

- **A.** As agreed: the 0.10 seconds start when the ball is struck.
- **B.** They start when the piece is flicked, because a real player sees the flick
  coming. A piece 60 mm away takes about 0.05 seconds to reach the ball, so the
  goalkeeper gains about 15 mm. Shots taken from further back give it more warning.
- **C.** Measure A and B over 120 matches each, and you choose.

Suggested default: **C**. Saves have fallen from 103 to 70 since the ball started
rolling further, so I expect B to suit the game better.

**Your response (given in the session on 2026-12-22):** Yes, build the reacting
goalkeeper and measure both versions (C).

> **AI note (2026-12-22):** Built and measured. My expectation was wrong: B nearly
> shuts the goal. Results and the choice are in Q122.

### Q122 — Which reacting goalkeeper? (phase 4 measured, 2026-12-22)

120 matches each (seeds 0 to 119, 2-minute halves). Both versions you asked for cut
scoring a lot, so I also tried two slower reactions. "Strike" counts the reaction
from the ball being struck, "flick" from the piece being flicked.

| | Still (now) | Strike, 0.15 s | Strike, 0.125 s | Strike, 0.10 s (A) | Flick, 0.10 s (B) |
|---|---|---|---|---|---|
| Goals (own goals) | 126 (0) | 104 (0) | 82 (1) | 63 (0) | 34 (0) |
| Goals per 30 minutes | 7.9 | 6.5 | 5.1 | 3.9 | 2.1 |
| Saves | 70 | 86 | 96 | 100 | 85 |
| Planned shots | 263 | 231 | 216 | 187 | 151 |
| Goals from 200 to 280 mm out | 74 | 52 | 31 | 9 | 1 |
| Goalless matches (of 120) | 39 | 44 | 56 | 66 | 88 |
| Stuck attacks | 176 | 166 | 175 | 191 | 194 |

- The quicker the goalkeeper, the fewer shots are taken, not only scored. Attackers
  normally shoot only when their simulation shows a goal, and it now includes the
  goalkeeper's slide.
- Long shots suffer most, because they give the goalkeeper the most time. Goals from
  close in stay about the same at every "strike" setting.
- Phase 5 (an AI that plays the odds) may bring some shots back, since attackers
  could then try a shot that might be saved.

To watch, from the main folder:
`python offshoot/demo_match.py --keeper strike --reaction 0.15 --replay 52`.
Change 0.15 to 0.125 or 0.10, or use `--keeper still`, to compare. Seed 52 from
01:00 shows it best: two saves at 0.15, seven at 0.125, eight at 0.10, and none
with today's goalkeeper. At 0.15, also try seed 61 (goals 00:58 and 02:41, four
saves) and seed 26 (1-2: goals 00:26, 03:07, 03:31; save 01:41).

Options:

- **A. 0.15 seconds from the strike.**
- **B. 0.125 seconds from the strike.** Scoring about the same as the original
  simulator (5.3 per 30 minutes).
- **C. 0.10 seconds from the strike,** as first agreed in Q114.
- **D. 0.10 seconds from the flick.**
- **E.** Keep the goalkeeper still during shots.

Suggested default: **A**. It gives about a fifth more saves, keeps most of the long
shots, and adds few goalless matches.

**Your response (given in the session on 2026-12-22):** Keep 0.15 seconds from the
strike (A).

> **AI note (2026-12-22):** Done. It is now standard in the offshoot, so the trial
> options `--keeper` and `--reaction` are gone. The version that reacts to the flick
> stays in the code, switched off, as a possible setting for the goalkeeping trait
> (T11).

### Q123 — How to build phase 5, the AI that plays the odds (2026-12-22)

Today the AI plans as if every flick were perfect. Before planning the change, I
replayed its own choices many times with real flick error, over 20 matches (seeds 0 to
19, 1,291 decisions).

**Keeping the ball**

| | How often it works |
|---|---|
| The flicks the AI chooses (shots and last resorts left out) | 89% |
| The safest flick it tried each time | 94% |

So always playing the safest flick would halve these failures, from about seven a match
to about three or four. The AI should not always do that, because the safest flick often
gains nothing.

**Shooting:** the ball was in the shooting area for 300 decisions.

| Situation | Decisions |
|---|---|
| No shot at all | 190 |
| A shot existed, but would score less than one time in four | 69 |
| A shot existed that would score at least one time in four | 41, and the AI shot in 32 of them |

So the AI already takes most of its good shots. **What it lacks is chances.** Neither
table includes the defender's reply.

The plan, in three steps, each behind its own setting and measured over 120 matches:

1. **Play the odds.** Try the most promising flicks about a dozen times with real error,
   and prefer those that work more often, while still valuing progress. Expect fewer
   missed flicks and fouls.
2. **Create chances.** For the best few flicks, play the defender's reply and work out
   how good a shot the attack would have next. Prefer flicks that lead to a good one.
   This is where I expect more shots, but it is the less certain step: a similar idea
   (the one-two lookahead, Q98) changed little. It looked for any useful next flick, not
   for a shot.
3. **Correct the pass strength,** which sends the ball too far today, and then perhaps
   try the 270 ball again (Q119).

Options:

- **A.** Step by step in this order, with your review after each step.
- **B.** Start with step 2, since chances are the bigger gap.
- **C.** Build all three, then review once.

Suggested default: **A**. Step 1 is simpler, and step 2 needs its odds to judge the shots.

**Your response (given in the session on 2026-12-22):** Yes: the lighter pieces first
(Q124), then step 1 (A).

> **AI note (2026-12-22, measured again with the lighter pieces):** the AI's flicks now
> work 94% of the time, against 97% for the safest one it tried, so step 1 has less left
> to gain. It has no shot in 279 of 378 shooting-area decisions, and takes 21 of its 34
> good shots. Creating chances (step 2) now matters more, so next session I will ask
> whether you would rather start there.

### Q124 — Lighter pieces, so the ball nudges them (your note, 2026-12-22)

You noticed that pieces don't move when the ball ricochets off them. They do move, but
too little to see. Over 20 matches the ball hit a resting piece 227 times, and in 68% of
those the piece moved less than 1 mm, which is under a pixel at the default window size.

The cause is the weights. Our pieces weigh **8.1 times** as much as the ball. The 1995
FISTF rules, quoted in an [old players' FAQ](https://ftp.lip6.fr/pub/doc/faqs/sports/table-soccer/subbuteo),
allow a figure of 1.4 to 2.8 g and a ball of 1.5 g, so **at most 1.9 times**. It is not
clear whether that includes the base, and newer rules may differ.

Estimated from the same 227 hits:

| A piece weighs | Typical nudge | One hit in four, over | One in ten, over | Ball leaves a square hit at |
|---|---|---|---|---|
| 8.1 balls (now) | 0.5 mm | 1.4 mm | 3.5 mm | 1.43 times the piece's speed |
| 4.3 balls | 1.4 mm | 4.1 mm | 10 mm | 1.30 times |
| 1.9 balls | 4.9 mm | 14 mm | 36 mm | 1.04 times |

It would change more than ricochets:

- The ball leaves each flick more slowly. The hardest shot would drop from about 1,710
  to 1,250 mm/s at 1.9 balls. The goalkeeper would then have more time.
- The flicked piece slows down more when it strikes the ball, so it follows through
  less.
- Defenders knocked 5 mm or more count towards the smashing foul, so there may be more
  of those.
- The AI must plan with the real weights. That also deals with much of step 3 of phase 5
  (Q123), the pass strength.

The goalkeeper stays put when hit, because it is held on its rod.

**The plan:** try two or three weights (for example 4.3, 3 and 1.9 balls) over 120
matches each, with the AI's strengths adjusted to suit, and let you choose by watching.
**If you have kitchen scales,** weigh ten pieces with their bases together, and ten balls
if you have them. That would tell us what your own set does.

When to do it:

- **A.** Before phase 5. It changes every flick, so tuning the AI first would mean
  doing part of that work twice.
- **B.** After phase 5.
- **C.** Leave the weights as they are.

Suggested default: **A**.

**Your response (given in the session on 2026-12-22):** Yes, build the lighter pieces
first and measure them. I feel like something between the 2 weights from the 1995 rules.

> **AI note (2026-12-22):** Recorded: the middle of 1.4 and 2.8 g is **2.1 g**, or 1.4
> times a 1.5 g ball. It is measured next to 2.8 g (the heaviest allowed) and 6.5 g (a
> halfway point). The AI's strengths are adjusted so the ball goes as far as it does
> today. That keeps today's habit of passing a little too far, so step 3 of phase 5
> (Q123) is still needed.
>
> You also asked whether the weight could be **set per team, like a trait**. Yes: it is
> logged as T14.

### Q125 — Which piece weight, and how quick a goalkeeper? (phase 4b measured, 2026-12-22)

120 matches each (seeds 0 to 119, 2-minute halves). The ball weighs 1.5 g in every
trial. "Now" is the same as a 12.2 g piece.

| Piece weight | Now | 6.5 g | 2.8 g | 2.1 g | 2.1 g | 2.1 g |
|---|---|---|---|---|---|---|
| Goalkeeper reacts in | 0.15 s | 0.15 s | 0.15 s | 0.15 s | 0.20 s | **0.25 s** |
| Goals (own goals) | 104 (0) | 95 (0) | 56 (0) | 67 (2) | 84 (2) | 96 (1) |
| Goals per 30 minutes | 6.5 | 5.9 | 3.5 | 4.2 | 5.2 | 6.0 |
| Goals from 200 to 280 mm out | 52 | 38 | 5 | 0 | 21 | 43 |
| Saves | 86 | 83 | 97 | 62 | 60 | 64 |
| Missed flicks | 284 | 262 | 187 | 170 | 165 | 164 |
| Fouls | 114 | 111 | 128 | 104 | 103 | 108 |
| Attacks blocked by a defender | 403 | 325 | 306 | 304 | 300 | 309 |
| Stuck attacks | 166 | 166 | 153 | 160 | 146 | 154 |
| Goalless matches (of 120) | 44 | 48 | 72 | 66 | 57 | 50 |

- **The nudge:** at 2.1 g, a resting piece moves 7.6 mm in a typical hit, and over 25 mm
  in one hit in ten. At 2.8 g it is 5.7 and 21 mm. Today it is 0.5 and 3.5 mm. A base is
  18.5 mm wide.
- **Fewer missed flicks.** The ball leaves a light piece more slowly, so the AI flicks
  harder to send it as far, and a hard flick is less likely to stop short of the ball.
- **Shots are about a third slower,** so at 0.15 seconds the goalkeeper covers every long
  shot and the AI stops trying them. That figure was chosen for the faster shots.
  Allowing 0.25 seconds brings the long shots back.
- Smashing fouls stay rare (2 at 2.1 g, 1 now).

To watch, from the main folder:
`python offshoot/demo_match.py --weight 2.1 --reaction 0.25 --replay 42`.

- **Seed 42:** nudges at 00:33 (28 mm) and 01:27 (up to 70 mm); goals 02:27, 03:01 and
  03:58.
- **Seed 33:** nudges at 00:52 (12 mm) and 00:55 (26 mm); goals 00:35 and 03:27; three
  saves.

Leave out `--weight 2.1 --reaction 0.25` to see today's version of a seed.

Options:

- **A.** 2.1 g, and the goalkeeper reacts in 0.25 seconds.
- **B.** 2.1 g and 0.20 seconds: a stronger goalkeeper and fewer long shots.
- **C.** 6.5 g and 0.15 seconds: a slight nudge (estimated 1.4 mm in a typical hit) and
  play close to today's.
- **D.** Leave the weights as they are.
- **E.** Another weight, for example from weighing your own pieces.

Suggested default: **A**, if the nudges look right to you. If they look too big, C.

**Your response (given in the session on 2026-12-22):** Yes, make 2.1 g and 0.25 seconds
the standard (A).

> **AI note (2026-12-22):** Done, in the offshoot only. The trial options `--weight` and
> `--reaction` are gone. A very hard hit can now send a piece over 100 mm (seed 4 at
> 01:06, seed 3 at 00:51). If that looks wrong when you watch it, a heavier piece would
> calm it down.

### Q126 — A goalkeeper left out of place when the ball changes hands (your note on seed 9674, 2026-12-23)

You saw Home's rod goalkeeper stay at the post, leaving the goal open, while its dummy
played the ball out. That match was the original simulator with the 2-2 formation and
5-minute halves. To see it again:
`python demo_match.py --replay 9674 --formation 2-2 --half-minutes 5`, from 04:46.

**The cause, in both versions:** a goalkeeper moves only after a flick by the other team.

- While its own team has the ball, it stays where it last stopped.
- When the ball changes hands, the new attackers flick first, and the goalkeeper moves
  only after that. So their first flick can be a shot at an open goal.

**How often it matters** (offshoot, 60 matches): 6 of the 54 goals were scored this way,
with the goalkeeper 15 to 57 mm out of place. To watch, from the main folder,
`python offshoot/demo_match.py --replay 58`: Home's goalkeeper stays at the post from
00:36, Home misses the ball at 00:41, and Away scores at 00:44. Also seed 3 (goal 01:13)
and seed 2 (goal 03:46).

**The fix:** when the ball changes hands, the goalkeeper of the team that lost it slides
into place during the 2-second pause, before the first flick. It moves as it does now
(along its rod, touching nothing), and the match clock is not affected.

**Measured** (offshoot, 120 matches, seeds 0 to 119):

| | Now | With the fix |
|---|---|---|
| Goals (own goals) | 96 (1) | 86 (1) |
| Goals per 30 minutes | 6.0 | 5.4 |
| Saves | 64 | 69 |
| Goalless matches (of 120) | 50 | 56 |
| Attacks | 1,148 | 1,146 |

- Nearly all the difference is in seeds 0 to 59 (54 to 45 goals); seeds 60 to 119 went
  from 42 to 41. Only 9 of the 120 scores changed.
- With the fix, the goalkeeper was more than 10 mm out of place for 1 of 99 first flicks
  near goal after the ball changed hands.
- Attacks end much as before otherwise.

Options:

- **A.** Fix it in the offshoot only. The original stays frozen as the yardstick.
- **B.** Fix it in both versions. The original's matches, baselines and seed list would
  change.
- **C.** As A, and the goalkeeper also follows the ball while its own team has it, so the
  goal never looks open. Not measured. It could get in the way of its own team's flicks
  near goal.
- **D.** Leave it.

Suggested default: **A**. The rules' "When it moves" would need a line for the offshoot.

**Your response (given in the session on 2026-12-23):** Build the fix.

> **AI note (2026-12-23):** Built in the offshoot (A), as suggested; the original is
> unchanged. It is one named setting, `GOALKEEPER_RESETS_ON_TURNOVER`, so the goalkeeping
> trait (T11) can vary it per team later.

### Q127 — Phase 5: create chances first, or play the odds first? (2026-12-23)

You approved starting with step 1, "play the odds" (Q123). That was before the lighter
pieces. Measured again with them, over 20 matches:

| | Step 1, play the odds | Step 2, create chances |
|---|---|---|
| The weakness | The AI picks a riskier flick than it needs to | With the ball in the shooting area, no shot is possible |
| How often | Chosen flicks work 94% of the time, the safest it tried 97% | 279 of 378 decisions |
| The most it could gain | About two fewer lost balls a match | Unknown, but the bigger gap |

**What step 2 would do.** When the ball is in or near the shooting area and no shot scores
yet, for the best few safe flicks the AI would:

1. play the flick, then the defender's real reply and the goalkeeper's move;
2. try the shots it would have next, about a dozen times each with real flick error;
3. prefer the flick that leaves the best chance of scoring.

It ranks after keeping the ball safe, so it should not make the attack careless. The
one-two lookahead (Q98) changed little, but it looked for any useful next flick, not for a
shot. The dozen tries are the same tool step 1 needs, so none of that work is wasted.

Options:

- **A.** Step 2 first, then step 1.
- **B.** Step 1 first, as planned.

Suggested default: **A**. Either way it sits behind its own setting, is measured over 120
matches, and stops for your review.

**Your response (given in the session on 2026-12-23):** Go with phase 5, with just the two
of us (no sub-agents for now).

> **AI note (2026-12-23):** Recorded: A, starting with "create chances" as suggested. No
> sub-agents.

### Q128 — Create chances measured: keep it? (phase 5, 2026-12-23)

Near goal, the AI now plays out each promising flick, the defender's reply and the
goalkeeper's move, then tries the shot it would have next, with realistic error on both
flicks. If the best flick gives at least a 25% chance and beats its usual choice, it plays
that one. 120 offshoot matches (seeds 0 to 119, 2-minute halves), switched off and on:

| | Off (now) | On |
|---|---|---|
| Goals (own goals) | 86 (1) | 152 (0) |
| Goals per 30 minutes | 5.4 | 9.5 |
| Goalless matches (of 120) | 56 | 26 |
| Planned shots | 164 | 291 |
| Saves | 69 | 110 |
| Missed flicks | 166 | 132 |
| Fouls | 107 | 84 |
| Stuck attacks | 152 | 132 |
| Goals from under 100 mm | 11 | 8 |
| Goals from 100 to 200 mm | 33 | 78 |
| Goals from 200 to 280 mm | 41 | 66 |
| Average decision | 57 ms | about 125 ms |

- The rise holds in both halves of the run (45 to 75, and 41 to 77 goals).
- Over 20 matches it changed about 2.5 flicks a match, nearly always to set up a shot. Of
  48 setups, 18 led to a goal on the next flick and 11 to a save.
- **The catch is the scoring.** Four full 30-minute matches ended 7-7, 6-10, 5-8 and 6-4,
  about 13 goals each. The same four had 7.5 each before today's changes. Your guide is 2
  to 8.

To watch it, add `--chances`: `python offshoot/demo_match.py --chances --replay 17`.

- **Seed 17** (1-3): goals at 00:12, 01:51, 02:28 and 02:46; three of them were set up this
  way.
- **Seed 12** (1-2): goals at 00:35, 01:14 and 03:59; the first two were set up.
- **Seed 0** (1-1): goals at 01:07 and 01:42, both set up.

Leave out `--chances` to see the same seeds as they play today.

Options:

- **A.** Keep it, then strengthen the defending to match: first a quicker goalkeeper (0.20
  seconds instead of 0.25), measured. The attack stays as good as it now is.
- **B.** Keep it as it is, and accept higher scores.
- **C.** Keep it, but only for chances of 50% or better. Not measured. It would act less
  often, so it should score less.
- **D.** Do not keep it.

Suggested default: **A**. It follows your rule not to weaken the attack.

**Your response (given in the session on 2026-12-23):** Keep create chances and test the
quicker goalkeeper.

> **AI note (2026-12-23):** Recorded: A. "Create chances" is now on in the offshoot, so the
> trial option `--chances` is gone. The quicker goalkeeper is measured in Q129.

### Q129 — The quicker goalkeeper, and how sharp an average player is (phase 5, 2026-12-23)

**The quicker goalkeeper does not help.** 120 matches (seeds 0 to 119), with "create
chances" on:

| | Goalkeeper at 0.25 s (now) | 0.20 s |
|---|---|---|
| Goals (own goals) | 152 (0) | 142 (1) |
| Goals per 30 minutes | 9.5 | 8.9 |
| Saves | 110 | 86 |
| Planned shots | 291 | 243 |
| Goals from under 100 mm | 8 | 21 |
| Goals from 200 to 280 mm | 66 | 37 |
| Goalless matches (of 120) | 26 | 31 |

- The AI only takes shots it expects to score. A quicker goalkeeper covers the long ones,
  so it stops trying them and works the ball closer instead. That gives fewer saves, and
  more of the close-in goals you find dull.

**How sharp should an average player be?** You confirmed that equal teams are meant to be
average, with traits making them better or worse. Today both teams look for the best setup
on every flick near goal, which is closer to an expert.

Options (the goalkeeper stays at 0.25 seconds in all of them):

- **A.** An average player spots only some chances, for example half. The intelligence
  trait (T1) then moves that up or down. Measured over 120 matches before it is kept.
- **B.** Equal teams keep spotting every chance, and scores stay at about 9.5 goals per 30
  minutes.

Suggested default: **A**.

**Your response (given in the session on 2026-12-23):** Yes, work that way and measure the
average player.

> **AI note (2026-12-23):** Recorded: A. It is also the standing approach from now on: each
> skill is built at its best, equal teams use an average setting, and traits move a team up
> or down from there. The game is balanced with average players. The goalkeeper stays at
> 0.25 seconds.

> **AI note (2026-12-23, the average player measured):** 120 matches (seeds 0 to 119),
> by how often both teams spot a chance to set up a shot:
>
> | | Never (before) | Half (average) | Always (expert) |
> |---|---|---|---|
> | Goals (own goals) | 86 (1) | 126 (1) | 152 (0) |
> | Goals per 30 minutes | 5.4 | 7.9 | 9.5 |
> | Goalless matches (of 120) | 56 | 40 | 26 |
> | Planned shots | 164 | 228 | 291 |
> | Saves | 69 | 86 | 110 |
> | Missed flicks | 166 | 135 | 132 |
> | Fouls | 107 | 89 | 84 |
> | Stuck attacks | 152 | 144 | 132 |
> | Goals from under 100 mm | 11 | 15 | 8 |
> | Average decision | 57 ms | 79 ms | about 125 ms |
>
> - Four full 30-minute matches ended 3-3, 7-4, 7-3 and 7-4: about 9.5 goals each, against
>   13 for experts. Full matches score more than the short ones suggest.
> - To watch: `python offshoot/demo_match.py --replay 50` (2-1). All three goals were set
>   up this way: 00:38, 01:45 and 02:19. Also seed 8 (1-2), goals at 02:40 and 03:11.
> - `--spotting 1` shows the same seed with experts, and `--spotting 0` with players who
>   never look.
>
> Options: **A.** keep half as the average; **B.** a lower figure, such as a third, for
> fewer goals (not measured). Suggested: **A**.

**Your response (given in the session on 2026-12-23):** Keep half, refresh the baselines,
then start play the odds.

> **AI note (2026-12-23):** Kept: `CHANCE_SPOTTING = 0.5` in the offshoot.

### Q130 — Play the odds measured: keep half for an average player? (phase 5, 2026-12-23)

Before a flick, the AI now tries it a dozen times with real flick error. If it works less
than 90% of the time, it looks at up to eight other flicks and switches if one is clearly
better, with progress still counting. Scoring shots are left alone, so they stay firm.

120 offshoot matches (seeds 0 to 119), by how often both teams weigh the odds. All spot
half their chances to set up a shot:

| | Never (before) | Half (average) | Always (expert) |
|---|---|---|---|
| Goals (own goals) | 126 (1) | 133 (1) | 144 (0) |
| Goals per 30 minutes | 7.9 | 8.3 | 9.0 |
| Goalless matches (of 120) | 40 | 38 | 32 |
| Missed flicks | 135 | 105 | 88 |
| Fouls | 89 | 80 | 66 |
| Attacks blocked by a defender | 299 | 233 | 178 |
| Stuck attacks | 144 | 161 | 175 |
| Saves | 86 | 95 | 87 |
| Average decision | 79 ms | 99 ms | 123 ms |

- Four full 30-minute matches with average players ended 8-5, 7-8, 5-3 and 5-8: about 12
  goals each, against 9.5 before this step. Four matches are only a rough guide, but it is
  above your 2 to 8.
- To watch: `python offshoot/demo_match.py --replay 47` (2-2: 01:04, 01:38, 02:15, 02:49)
  or seed 38 (2-1: 00:38, 01:17, 02:23; no missed flick all match).
- `--skill weak`, `--skill average` or `--skill expert` sets both skills for both teams.

The attack now thinks a turn ahead, and the defending does not. Options:

- **A.** Keep half, and give the defending the same foresight next: when it chooses a block,
  it looks at the shot the attack would have afterwards. Built as a skill with weak, average
  and expert settings, and measured.
- **B.** Keep half, and go on to correcting the pass strength, the last step of phase 5.
- **C.** Do not keep it.

Suggested default: **A**. It should bring scores down through better defending, not a
weaker attack.

**Your response (given in the session on 2026-12-23):** Yes, continue (A: keep half, then
the smarter defending).

> **AI note (2026-12-23):** Kept: `ODDS_JUDGING = 0.5` in the offshoot. The defending is
> next; its results will be a new question.

### Q131 — Smarter defending measured: keep it, and what next? (phase 5, 2026-12-23)

Near its own goal, the defender now plays out its usual block and the goalkeeper's move, and
checks whether the attack could still score with its next flick. If so, it compares other
legal blocks and plays the one that leaves the least danger. The strength limits on blocks
are the same. An average player looks half the time.

**Full 30-minute matches** (seeds 0 to 31):

| | Before | Smarter defending (average) |
|---|---|---|
| Goals a match | 10.3 | 8.7 |
| Matches with more than 8 goals (of 32) | 26 | 16 |
| Saves a match | 7.3 | 7.2 |
| Planned shots a match (24 matches) | 18.2 | 15.3 |

**Short matches** (seeds 0 to 119, 2-minute halves):

| | Never (before) | Half (average) | Always (expert) |
|---|---|---|---|
| Goals per 30 minutes | 8.4 | 6.0 | 4.3 |
| Goalless matches (of 120) | 38 | 53 | 63 |
| Saves | 94 | 93 | 76 |
| Planned shots | 236 | 197 | 151 |
| Stuck attacks | 160 | 181 | 183 |
| Average attacking decision | 134 ms | 130 ms | 102 ms |

Two things came out of this:

- **Short matches understate scoring.** Every half starts from two spread-out lines, and
  goals are rarer in the first minute. Changes like this are now checked over full matches.
- **Half the goals now come with no defender behind the ball** (96 of 193 over 24 full
  matches). With at least one back, smarter blocking cut the goals per flick from 7.0% to
  4.0%. With nobody back, it made no difference.

**A jam, not new:** in one full match (seed 21), the ball was wedged between Away's
goalkeeper and one of its own pieces from 07:06. Neither team could reach it, and neither had
a blocking move to make, so nothing moved until half time. The old version jams on the same
board.

To watch: `python offshoot/demo_match.py --replay 47`. At 02:12 Away's piece blocks a shot
that had a 67% chance; before this change, Home scored from it at 02:15. Also seed 36 at
03:27.

Options:

- **A.** Keep half, and teach defenders to **get back** next: when no block helps, bring a
  stranded piece back behind the ball, within the same strength limits. The jam gets the same
  cure: a stuck team with no blocking move brings a piece closer to the ball instead of
  standing still, which fits your rule that a player always makes a move (Q21).
- **B.** Keep half, and go on to correcting the pass strength, the last step of phase 5.
- **C.** Do not keep it.

Suggested default: **A**.

**Your response (given in the session on 2026-12-23):** Yes, keep it at half (A: getting
back next).

> **AI note (2026-12-23):** Kept: `DANGER_READING = 0.5` in the offshoot. "Getting back" and
> the cure for the jam are the next task.

### Q132 — The jam and getting back measured: what to keep? (phase 5, 2026-12-24)

Both parts of Q131 are built. Full 30-minute matches, seeds 0 to 31, figures per match:

| | Before | Jam cure | Jam cure and getting back (always) |
|---|---|---|---|
| Goals | 8.7 | 7.6 | 8.2 |
| Goals with no defender back | 4.0 (24 matches) | 3.8 | 2.5 |
| Goals with one defender back | 3.3 (24 matches) | 3.0 | 4.9 |
| Matches with more than 8 goals (of 32) | 16 | 13 | 14 |
| Saves | 7.2 | 7.2 | 7.2 |
| Stuck attacks | 18.2 (11.5 without the jammed match) | 12.5 | 11.2 |

**The jam cure.** A stuck team with no block to make now brings a piece closer to the ball. On
the jammed board, three such moves free the ball and Home gets a shot. It is used about once
every two or three short matches, so it changed 31 of these 32. Goals fell by 1.1 a match
(give or take 0.45), but 120 short matches had 96 goals either way, so do not count on that
drop. No match jammed.

**Getting back.** It works: a passed defender now gets back in front of the goal, where the old
move left it on the wrong side of the ball. But the attack then scores round it. Goals with
nobody back became goals with one back, and the total did not fall. Keeping two back near goal
as well did no better (16 matches). So having nobody back was a sign of a good attack more than
the cause of the goals.

To watch the jam cure: `python offshoot/demo_match.py --replay 17`. Away brings a piece up at
00:56, and Home at 03:33. Also seed 0 at 01:23, just before Home's goal at 01:26.

Options:

- **A.** Keep the jam cure. Leave getting back in the code, switched off, for a later
  defensive trait (T6). Go on to correcting the pass strength, the last step of phase 5.
- **B.** Keep both. Defenders would look more sensible, with scoring about the same.
- **C.** Keep neither.

Suggested default: **A**. Full matches now average 7.6 goals, inside your 2 to 8 guide.

**Your response (given in the session on 2026-12-24):** Keep the jam cure.

> **AI note (2026-12-24):** Kept (A). "Getting back" stays in the offshoot's code, switched off
> (`GETTING_BACK = 0.0`), for a later defensive trait (T6). The pass strength is next.

### Q133 — The pass strength, and a better jam cure: keep both? (phase 5, 2026-12-24)

**The pass strength.** Planned moves ran too long: a 60 mm advance went 73 to 95 mm, and more
the further away the piece started. The planner expected the ball to leave more slowly than it
does. That is corrected, and the 2% of extra strength on top is kept, because without it 1 in
10 advances from over 200 mm away missed the ball.

**The jam cure.** The version you kept in Q132 missed a case: in one full match (seed 19) play
stood still from 21:10 to full time, because the free piece drove at the back of a crowd. Stuck
pieces now head for the nearest open spot, one with a clear way to the ball. Of 1,200 crowded
test boards, 49 were jammed at first and all came free, most within five turns. In 64 full
matches there was never a run of more than two stuck attacks.

32 full matches each (seeds 0 to 31), figures per match, both with the better jam cure:

| | Old pass strength | Corrected |
|---|---|---|
| Goals | 8.2 | 8.4 (difference 0.3, give or take 0.5) |
| Matches with more than 8 goals (of 32) | 13 | 17 |
| Planned shots | 14.8 | 16.5 |
| Saves | 6.2 | 6.5 |
| Missed flicks | 8.2 | 6.6 |
| Fouls | 3.8 | 5.2 |
| Attacks blocked by a defender | 13.7 | 11.6 |
| Stuck attacks | 11.1 | 10.1 |

The attack misses less and shoots a little more, for about the same score. Fouls rose here, but
fell in 120 short matches (82 to 76), so that may be chance. Scoring is at the top of your 2 to
8 guide.

Options:

- **A.** Keep both. That completes phase 5.
- **B.** Keep the better jam cure only.

Suggested default: **A**.

**Your response (given in the session on 2026-12-24):** Yes, keep both and finish phase 5.

> **AI note (2026-12-24):** Kept (A), in the offshoot only: `PLANNED_LAUNCH_RATIO` is 1.4251 and
> stuck pieces head for the nearest open spot. That was the last step of phase 5.

### Q134 — Phase 7: which version carries on? (2026-12-24)

You want to run whole seasons in bulk, so speed, reliability and teams of different quality
matter most. Both versions played the same 32 full 30-minute matches (seeds 0 to 31), measured
the same way:

| | Original | Offshoot |
|---|---|---|
| Time a match on LAPTOP, four at once | 49 seconds | 25 seconds |
| A season of 360 / 1,440 matches (Q70 A / B) | 4.9 / 19 hours | 2.5 / 10 hours |
| Jams, where nobody can play the ball | 1 match in 32 | None in 64 |
| Goals a match (give or take) | 6.1 (0.4) | 8.4 (0.4) |
| Fewest and most goals | 1 and 10 | 4 and 15 |
| Matches with 2 to 8 goals | 26 of 32 | 15 of 32 |
| Saves | 7.5 | 6.5 |
| Missed flicks | 10.2 | 6.6 |
| Attacks blocked by a defender | 19.2 | 11.6 |
| Stuck attacks | 14.9, leaving out the jammed match | 10.1 |
| Fouls | 6.1 | 5.2 |
| Goals that crossed the line slowly (under 400 mm/s) | 18% | 5% (8 matches) |

- **The jam:** in the original's seed 14, neither team could play the ball for the last 13
  minutes (359 stuck attacks in a row). One case is too few for a firm rate, but a long season
  would probably have several. The offshoot has a cure for this (Q132, Q133).
- **Teams of different quality:** the offshoot has three thinking skills that run from 0 to 1. In
  short matches, one of them alone took goals from 86 to 152. The original has little beyond
  flick accuracy. Neither can set skills per team yet.
- **The offshoot's drawbacks:** it scores a little above your 2 to 8 guide, it is newer, and its
  rules still have to be merged into the main documents.

To watch, from the main folder:

| | Original | Offshoot |
|---|---|---|
| Goals | `python demo_match.py --replay 8` (1-1) | `python offshoot/demo_match.py --replay 5` (3-2) |
| Saves | `python demo_match.py --replay 18` (02:46 and 03:57) | `python offshoot/demo_match.py --replay 16` (four, from 03:22) |
| The jam | `python demo_match.py --replay 14 --half-minutes 15` (from 16:43) | |

Options:

- **A.** The offshoot carries on, and the original goes into an archive.
- **B.** The original carries on, and the offshoot goes into an archive.
- **C.** Keep both for now.

Suggested default: **A**. Whichever goes into the archive stays runnable, and I update the
documents to match, as agreed in the session on 2026-12-24.

**Your response (given in the session on 2026-12-24):** The offshoot. I've committed everything, so
go ahead.

> **AI note (2026-12-24):** Done. The offshoot is now the version in the main folder, so it runs with
> plain `python demo_match.py`. The original is in `archive/original/` and still runs, with
> `python archive/original/demo_match.py`. The commands above changed to match. Both test suites pass,
> and eight matches of each version are identical before and after the move.

### Q135 — What comes next, now that the new version is in place? (2026-12-24)

You want to run whole seasons in bulk. The stages waiting, including those from Q111:

- **A. A season.** First, skills set per team, so that teams really differ. Then fixtures, a league
  table and saved results (Q70 decides how many matches make an event). Everything stays at
  5-a-side for now.
- **B. 11-a-side.** Formations with ten field pieces, then retuning. Matches would take nearly three
  times as long, so a 360-match season would take about 7 hours on LAPTOP, not 2.5.
- **C. Player traits in full,** going through the traits log (G1 to G4, T1 to T14).
- **D. The full goalkeeper swap** from your expert's rules (Q104).

Suggested default: **A**, starting with skills per team. A league table means little until teams
differ, the three dials are already there, and the same season runner would work at 11-a-side later.
It is also the first piece of C.

**Your response (given in the session on 2026-12-24):** No, seasons are a long term goal. First I want
to fine tune the traits. Can you prepare a plan for this?

> **AI note (2026-12-24):** Recorded: C. The plan is in [TRAITS_PLAN.md](TRAITS_PLAN.md). Two decisions
> are needed before building, Q136 and Q137.

### Q136 — Which traits to build? (2026-12-24)

The traits log below has 14 ideas. Several change the same thing, and some would hardly show.
[TRAITS_PLAN.md](TRAITS_PLAN.md) describes each one and says what we already know about it. Suggested:

- **Five ratings, from 0 to 100:** Accuracy, Attack, Judgement, Defence and Goalkeeping. Higher is
  better, and 50 is today's average player.
- **Three styles:** Risk, Passing and Formation. They change how a team plays, not how good it is.
- **Later, once those are balanced:** Composure, Form, Stamina and Base weight.
- **Dropped:** Decision speed, because it would depend on the computer.
- One set per AI player (G1), with an overall rating that is the average of the five (G2).

Options:

- **A.** Build this list.
- **B.** Change it: say which to add, drop, split or rename.

Suggested default: **A**.

**Your response (given in the session on 2026-12-24):** Happy with the five ratings and three styles.

> **AI note (2026-12-24):** Recorded: A. Five ratings (Accuracy, Attack, Judgement, Defence and
> Goalkeeping) and three styles (Risk, Passing and Formation), one set per AI player, with 50 as
> today's average player.

### Q137 — How often should the better team win? (2026-12-24)

This sets how strong the ratings are. Too strong, and the better team always wins. Too weak, and
ratings hardly matter. Today, two equal teams draw about one full match in five.

The figures are the better team's share of the points over many matches, counting a draw as half:

| Better in every rating by | A. Close | B. Balanced | C. Strong |
|---|---|---|---|
| 10 points (60 against 50) | 53% | 57% | 62% |
| 25 points (75 against 50) | 60% | 70% | 80% |
| 50 points (100 against 50) | 70% | 85% | 95% |

With B, a team rated 75 would usually beat an average one, but a shock result would never be far away.
I don't know yet whether the game can stretch as far as C. I'll tell you once the first ratings are
measured.

Suggested default: **B**.

**Your response (given in the session on 2026-12-24):** 70% sounds right.

> **AI note (2026-12-24):** Recorded: B. Better in every rating by 10, 25 or 50 points should mean about
> 57%, 70% or 85% of the points. The ratings are balanced to this in step 4 of the plan.

### Q138 — Should a weak defence sometimes miss its block? (your note on 100 against 10, 2026-12-27)

You watched Home at 100 beat Away at 10 by only 1-0 (seed 8, 2-minute halves) and saw attacks getting
clogged. Two things came out of it.

**The score was down to the short match.** The same seed over a full 30 minutes ends 14-1. Four full
matches ended 14-1, 9-0, 16-1 and 13-0 to the team rated 100.

**The clogging is real.** The Defence rating only decides how often a team looks for the most dangerous
shot. Every team, even at 0, still makes the usual block after every flick, and makes it well. So a weak
defence crowds the goal as much as a good one. With the ball near goal, over 16 short matches each:

| | Shot line blocked by a defender | Attacks near goal that score |
|---|---|---|
| 50 against 50 | 59% | 20% |
| 100 against 10, as now | 57% | 45% |
| 100 against 10, missing half its blocks (trial) | 25% | 56% |
| 100 against 10, making a random legal block half the time (trial) | 43% | 60% |

Options:

- **A. A weak defence sometimes misses its block.** Never at 50 or above, rising to half the time at 0.
  You suggested this in Q9: not moving would be "a forced trait of a lower skilled team". The rules
  would change, because they now say a defender always moves.
- **B. A weak defence sometimes makes a poor block instead.** It still always moves, but pieces still
  crowd round the ball.
- **C. Leave it.**

**Either change makes the gap between teams bigger, and it may already be too big.** In four full matches,
80 beat 40 every time, by nearly five goals on average. Your target (Q137) would have the 40 taking about
one point in five. Four matches are too few to be sure, but the ratings will probably need toning down
when they are balanced in step 4.

Suggested default: **A**, tuning Defence first instead of Attack. Matches between average teams would not
change.

**Your response (given in the session on 2026-12-27):** Yes, build the missed blocks and start with Defence.

> **AI note (2026-12-27):** Recorded: A, built and measured over full matches against an average team:
>
> | Defence rating | Blocks missed at 0 | Matches | Share of points | Average margin | Goals let in |
> |---|---|---|---|---|---|
> | 0 | 50% | 64 | 5% | -4.9 | 8.8 |
> | 0 | 20% | 32 | 20% | -2.3 | 6.5 |
> | 0 | **10% (kept)** | 32 | 22% | -2.2 | 6.2 |
> | 100 | | 64 | 74% | +1.4 | 2.6 |
>
> Half was far too many, so a defence rated 0 now misses one block in ten, falling evenly to none at 50.
> That already opens the goal up: in 100 against 10, shots with a piece in the way went from 57% to 44%.

### Q139 — A defender that fetches a piece from far away (your note on seed 1, 2026-12-29)

You noticed that just before the goals at 01:46 and 03:07, Away moved a piece from the far end and left
its nearest piece alone. You're partly right that this is the low Defence rating:

- **A Defence of 100 would have used the near piece both times** (away-4 at 01:43, away-3 at 03:04).
- **But the far piece is the usual move at every rating.** Any team makes it when it doesn't stop to look
  for the most dangerous shot, and an average team looks only half the time.

At 01:43 the far piece started 838 mm from the ball and ended about 450 mm away, where it could not affect
the shot. The rule behind it is "near goal, the shot line comes first": closing in on the shot, even from a
long way off, ranks above using a nearby piece to block a pass.

Measured over six full matches between average teams (1,262 replies near goal): this comes up about **once
a match**. Of the six times it was played, a goal followed within 8 seconds four times. Those were dangerous
positions already, and six is too few to say how many goals it costs.

To watch: average teams, 15 MIN, seed 0 at 08:35 and 12:46, or seed 5 at 04:48.

- **A.** Fix it: near goal, if the piece closing in on the shot would still end more than 300 mm from the
  ball, use a nearer piece to block a pass instead, if one can. Measured over 32 full matches before it is
  kept. It changes average play, so the baselines and seed list would change too.
- **B.** Leave it.

Suggested default: **A**, before Attack is tuned, so that Attack is measured against the final defending.

**Your response (given in the session on 2026-12-29):** Yes, review the far-piece habit first. It's
unrealistic that a player would use a piece further away over a closer one.

> **AI note (2026-12-29):** Recorded: A, and before the statistics. Your reason goes further than the fix above,
> so a wider version is to be measured next to it: a nearer piece that can make a useful, legal block always
> goes first. Both are built behind `NEARER_BLOCK_BEYOND_MM` in `sim_ai_defence.py` (off) and being measured.

**Your response (given in the session on 2026-12-29):** Realistically I'd only want to change the odd-looking,
clearly pointless moves.

> **AI note (2026-12-29):** Recorded: that is the narrow version (300 mm), to be confirmed once you have seen
> the results.

> **AI note (2026-12-29, measured):** 32 full matches each (seeds 0 to 31, average teams), figures per match. In
> brackets, the difference from today and its give or take:
>
> | | Today | Narrow | Wide |
> |---|---|---|---|
> | Goals | 8.4 | 8.3 (-0.1, 0.4) | 8.7 (+0.3, 0.7) |
> | Goals from under 100 mm | 1.3 | 1.2 (-0.1, 0.1) | 1.8 (+0.5, 0.25) |
> | Saves | 6.5 | 6.9 (+0.4, 0.55) | 7.0 (+0.5, 0.7) |
> | Stuck attacks | 10.1 | 10.7 (+0.6, 0.6) | 11.6 (+1.5, 0.9) |
> | Attacks blocked by a defender | 11.6 | 13.3 (+1.75, 1.1) | 13.7 (+2.1, 0.9) |
> | Missed flicks | 6.6 | 6.4 (-0.2, 0.2) | 7.9 (+1.3, 0.6) |
> | Most stuck attacks in a row | 2 | 2 | 4 |
>
> Narrow changed 21 of the 32 matches and does no harm. Wide gives more stuck attacks, more missed flicks and
> more goals from close in. Suggested: **keep narrow**, leave wide out.

**Your response (given in the session on 2026-12-29):** Yes, switch on the narrow version.

> **AI note (2026-12-29):** Done: `NEARER_BLOCK_BEYOND_MM` = 300.0 in `sim_ai_defence.py`. The baselines, `AI_SEEDS.md`,
> the rules ("Defender", "No pointless fetching") and `MODULES.md` are updated.

### Q140 — Match statistics in the match view (your note, 2026-12-29)

There is room at the sides, but only in a wide window. At 1920 x 1017 there are about 270 pixels each side
of the board. At the default 1280 x 900 there are 36. So the draft does both, and the pitch never shrinks:

- **Wide window:** a panel on each side with the team's name and its figures, updated as the match goes on.
- **Any window:** the same figures in a table on the HALF TIME and FULL TIME panels.

The figures: possession, shots, saves, passes, flicks, missed flicks, blocks and fouls. A **pass** is when the
next flick is made by a different piece of the same team, because the ball rarely stops exactly at a teammate.

The **player name** under the team name has nothing to show yet, because players have no names.

- **A.** As drafted, with the player name left out until players have names (the sample teams, step 6 of
  the traits plan).
- **B.** As A, but with "Player 1" and "Player 2" for now.
- **C.** Only the table at half time and full time.

Suggested default: **A**. It would work in the replay viewer as well, and changes no match. The rules' "Match
view" and `MODULES.md` would need a line each.

**Your response (given in the session on 2026-12-29):** They look great.

> **AI note (2026-12-29):** Built as drafted: `sim_stats.py` counts and `sim_stats_panel.py` draws. The panels appear
> once there are at least 182 pixels clear each side of the board. The replay viewer has them too, with the
> figures as they stood at each moment; it has no half-time break, so its table appears at full time only. A **shot** is a
> flick planned as one, or any other that ends in a goal or a save. Player names are left out until players have
> them. The rules gained a "Match statistics rendering standard".

### Q141 — Should the statistics count defensive flicks? (your note, 2026-12-29)

You noticed that the figures mostly move only for the team with the ball, and asked whether defensive flicks
would inflate the numbers beyond anything meaningful. They would. The defender answers nearly every attacking
flick, so adding them makes the two teams look almost the same. Two full matches:

| | Attacking flicks (shown now) | Defensive flicks | Both added |
|---|---|---|---|
| Seed 0, 50 v 50 (6-4) | 229 v 268 | 204 v 179 | 433 v 447 |
| Seed 2, Home's Defence at 100 (5-0) | 273 v 228 | 161 v 204 | 434 v 432 |

**Saves** and **Blocks** already go up for the team without the ball.

- **A.** Leave the statistics as they are.
- **B.** Add one row, **Attacks stopped**: opposing attacks that ended in a save, a block, or with nobody able to
  play the ball. In seed 2 that would be 19 for Home and 10 for Away, so it shows good defending.

Suggested default: **B**. It gives the defending team something that moves, and it means something.

**Your response (given in the session on 2026-12-29):** Yes, add the row.

**Your response (given in the session on 2026-12-30):** Yes, remove Attacks Stopped.

> **AI note (2026-12-30):** Removed. The side panels now need 192 pixels clear each side of the board, not 218.

> **AI note (2026-12-29):** Built (B), between Blocks and Fouls. The side panels now need 218 pixels clear each side of
> the board, not 182, so that the longer label fits. The rules and `MODULES.md` are updated.

### Q142 — Attack measured: keep it as it is? (2026-12-29)

Against an average team, 64 full matches each (seeds 0 to 31, home and away):

| Attack rating | Share of points | Average margin | Its goals a match | Its planned shots | Goals per planned shot |
|---|---|---|---|---|---|
| 100 | 66% | +0.86 (give or take 0.28) | 4.9 | 8.8 | 0.56 |
| 0 | 40% | -0.84 (give or take 0.24) | 2.5 | 7.2 | 0.35 |

- **It is balanced:** 100 is as good as 0 is bad, which was the aim. Defence is not (+1.4 and -2.2).
- **You can see it:** a weak attack shoots nearly as often, but takes poorer chances.
- **It looks right:** a typical goal crosses at about 830 mm/s. The slowest traced were tap-ins from about 30 mm out.
  One run of ten stuck attacks was a loose ball far from everyone, which took 27 seconds to reach.

**Your two notes,** measured on part of four half matches between teams rated 100 for Attack:

- **Passing between two defenders:** near goal the AI tries five aims and four strengths for each piece. Finer aims
  found a clearly better next shot in 27 of 199 positions, but only 5 of those went between two defenders.
  So it is not blind to gaps; it aims a little coarsely everywhere.
- **Using the better-placed piece:** a further piece was used in 87 of 452 decisions while a nearer one had a clear
  way. Usually that made little difference, but in 19 (4%) the nearer piece had a clearly better flick. With Judgement at 100
  that fell to 10 of 464 (2%), because Judgement compares flicks by how often they work. The numbers are small, but
  it suggests this belongs to Judgement, which is tuned next.

Options:

- **A.** Keep Attack as it is, and go on to Judgement.
- **B.** Also give a better Attack finer aims, rising from average at 50. A 100 would find more chances and more gaps,
  but it is already worth more than the half a goal that step 4 allows, so it would then need toning down. Its
  decisions near goal would take longer.

Suggested default: **A**, keeping finer aims in hand for step 4 in case Attack needs a different shape.

**Your response (given in the session on 2026-12-29):** Yes, keep Attack as it is and start measuring Judgement.

> **AI note (2026-12-29):** Recorded: A. No code change. `TRAITS_PLAN.md` has the results.

### Q143 — Judgement measured: should a weak one play worse? (2026-12-29)

Against an average team, 64 full matches each (seeds 0 to 31, home and away). Mistakes are per match, with the average
team's own figure in the same matches in brackets:

| Judgement rating | Share of points | Average margin | Goals | Attacks blocked | Fouls | Missed flicks |
|---|---|---|---|---|---|---|
| 100 | 60% | +0.58 (give or take 0.30) | 4.1 (3.5) | 5.3 (6.5) | 2.0 (2.5) | 3.1 (3.4) |
| 0 | 48% | -0.17 (give or take 0.32) | 3.8 (4.0) | 7.9 (6.5) | 3.2 (2.4) | 3.9 (4.3) |

- **The top is right.** 100 is worth about half a goal, the size step 4 wants.
- **The bottom is too gentle.** A Judgement of 0 loses the ball more, through blocks and fouls, but its results are
  hardly different from average. It only stops weighing up its flicks. The first choice it is left with is still
  a good one, already tried in simulation.
- **It looks right.** A typical goal crosses at about 845 mm/s, and 4 of 975 crossed under 200. The longest stuck run, 7, was a
  crowd that freed itself.

Options:

- **A. A weak Judgement sometimes rushes.** Now and then it plays another flick that looks playable, without checking how
  risky it is. Never at 50 or above, rising to some share at 0. I would measure a few shares and keep the one that makes 0
  about as bad as 100 is good. It is the same idea as a weak Defence missing blocks (Q138), and average matches
  would not change.
- **B. Leave it.** A weak Judgement would then be a rating that hardly matters.

Suggested default: **A**.

**Your response (given in the session on 2026-12-29):** Yes, build the rushing for a weak Judgement and measure it. I
haven't reviewed anything yet, I will do it in bulk later today once everything is built.

> **AI note (2026-12-29):** Built (A). A Judgement of 0 rushes 1 flick in 20, falling evenly to none at 50. Average margins against
> an average team, each give or take about 0.3:
>
> | How often a 0 rushes | Never | 1 in 20 (kept) | 1 in 14 | 1 in 5 |
> |---|---|---|---|---|
> | Average margin | -0.2 | -1.1 | -0.9 | -1.4 |
> | Full matches | 64 | 64 | 64 | 32 |
>
> The luck is too large to tell the middle two apart. Taken together, a 0 is about 0.8 to 1 goal worse than average, a little
> more than the 0.6 that a 100 gains. Step 4 can even that out.

### Q144 — A loose ball nobody goes to fetch (2026-12-29)

Found while measuring the ratings, but it is not caused by them. When the ball runs loose, far from every piece, both teams
are stuck. A stuck team first tries to block the other team's way to the ball, even when nobody is near enough to play it.
So the pieces shuffle about at the far end, and it can be half a minute before one goes to fetch the ball.

It is rare: 5 of 768 full matches had more than three stuck attacks in a row, and at least two of those were a loose ball
(10 and 12 in a row). To watch the longest: 15 MIN, Home's ACCURACY at 100, seed 14, from 21:04 to 21:41.

- **A. Fetch it.** A stuck team blocks a route only if an opponent is near enough to use it (600 mm, a full flick).
  Otherwise it sends its nearest piece towards the ball. This changes average play a little, so the baselines and seed list
  would change too. Best done just before step 4, which measures everything again anyway.
- **B. Leave it.**

Suggested default: **A**.

**Your response (given in `USER_NOTES.md`, read 2026-12-30):** Yes, each team's closest players should aim to
retrieve it.

> **AI note (2026-12-30):** Recorded: A. Built as `STUCK_BLOCKS_IN_REACH_ONLY` in `sim_ai_defence.py`. Tried on both known
> loose balls, with the fix switched on at that moment: each team's nearest piece set off at once, and the ball was played after
> about 6 seconds instead of 32 and 27. Over 32 full matches, goals went from 8.3 to 8.0, stuck attacks from 10.7 to 10.5 and
> missed flicks from 6.4 to 7.4 a match, all within chance (the misses only just). It also changes ordinary stuck moments: a team
> no longer blocks an opponent too far away to play the ball, and brings a piece up instead.

### Q145 — Rewinding a match (your note, 2026-12-30)

You couldn't go back to check whether a shot was taken from outside the shooting line. The replay viewer can only go forwards or back to
the start, though it records every moment.

- **A. A BACK button in the replay viewer,** going back 10 seconds at a time (LEFT ARROW does the same). A match started with
  START still can't be rewound. Typing any seed and pressing REPLAY instead gives a match that can be, and that plays the same every time.
- **B. As A, and record live matches too,** so that BACK works while you watch. More work, because the match has to carry on from
  where it was when you return to it.
- **C. Leave it.**

Suggested default: **A**.

> **AI note (2026-12-30, corrected):** this first said that replaying a live match's seed comes out very close. That is only so if the
> coin toss gives Home the kick-off. START always has Home kick off, but REPLAY tosses a coin, and for seed 69940 it gives Away the
> kick-off, so REPLAY shows a different match.

**Your response (given in the session on 2026-12-30):** Can you add that rewind button. Remove the Next Flick button, as I rarely use it.

> **AI note (2026-12-30):** Built (A): BACK 10S, or LEFT ARROW. It takes NEXT FLICK's place in the row. RIGHT ARROW still plays to the next flick.

### Q146 — Should START toss a coin for the kick-off? (your question, 2026-12-30)

In Q48 you kept the match you start yourself simple: Home always kicks off, attacking left to right. REPLAY and the match harness
toss a coin for the kick-off and the ends.

- **A. Toss a coin for START too.** The seed decides it, and the message line says who kicks off. The same seed then starts the same way in
  START, REPLAY and the harness, and neither team always kicks off first. The match can still drift from its replay, because a
  live match runs on real time. UNSEEDED keeps Home kicking off.
- **B. As A, and START also uses REPLAY's fixed time for each decision.** Any match you watch could then be replayed exactly. It
  would change your decision that the clock counts real thinking time (Q18).
- **C. Leave it.**

Suggested default: **A**.

**Your response (given in the session on 2026-12-30):** Yes, add the coin toss.

> **AI note (2026-12-30):** Built (A). START, RESTART and REMATCH now toss. UNSEEDED still has Home kicking off.

### Q147 — How strong should the ratings be? (whole teams measured, 2026-12-30)

Teams with the same rating in everything, against an average team, over 32 full matches each. Your target is from Q137.

| Rated | Won / drew / lost | Share of points | Your target | Average margin |
|---|---|---|---|---|
| 100 | 32 / 0 / 0 | 100% | 85% | +4.3 (give or take 0.3) |
| 75 | 19 / 4 / 9 | 66% | 70% | +1.3 (0.35) |
| 0 | 0 / 0 / 32 | 0% | 15% | -5.0 (0.3) |

The 75 is already where you wanted it. Only the two ends are too strong: the last 25 points up to 100 add more than twice as much as the
first 25. Separately, some ratings count for more than others: Defence is worth about twice as much as Judgement or Goalkeeping.

- **A. Keep the overall strength, and only even out the five ratings,** so that each is worth about the same. A 100 would still always beat a
  50, but the differences you can see now stay as clear.
- **B. Tame the ends as well,** so that a 100 takes about 85% of the points and a 0 about 15%. A single rating at 0 or 100 would then have about half its
  effect, so it would be harder to see.

- **C. Make the whole scale gentler,** the "Close" column of Q137: about 60% of the points for a 75 and 70% for a 100. Added after your question
  below. Single ratings would then be very hard to see.

Suggested default: **A**. The part of the scale most teams would use already gives the results you asked for.

> **AI note (2026-12-30, on your question whether a 75 should thrash a 50):** the 8-0 (seed 7, Away at 75) was the most one-sided of the 32. The middle
> result was a win by one goal, and 19 of the 32 finished level or within two. But a 75 did win by five or more in 4 of them and lose by five once,
> against 1 in 64 between equal teams. With both teams at 50, seed 7 ends 4-4. A 75 is halfway from average to perfect, so it is meant to be clearly
> better, not slightly. That would be about 60, which has not been measured.

**Your response so far (given in the session on 2026-12-30):** A better player should win in most cases but not all, and upsets are part of the
entertainment. They come down to luck on the day, as opposed to skill. Leaning towards A.

> **AI note (2026-12-30):** Not final yet: 60 against 50 is still being measured. Two points to settle with you. The 70% for a 100 was option C, not B
> (B is 85%). And as measured, A leaves no upsets at the very top: the 100 won all 32. Suggested: **A, with the 100 brought down just enough to
> take about 95% of the points,** leaving the 75 as it is.

**Your response (given in the session on 2026-12-30):** Yes, go ahead and aim for 95% for a 100.

> **AI note (2026-12-30):** 60 against 50, over 64 full matches with the ratings as they were: won 30, drew 11, lost 23, which is 55% of the points (your target was
> 57%). It won by five or more twice, and lost by five once. So a 60 is slightly better and a 75 clearly better.

**Your response (given in the session on 2026-12-30):** I wouldn't class a 50 beating a 60 as an upset. In a league they'd likely be in the same division. An upset
is something like a 20 beating an 80.

> **AI note (2026-12-30):** Recorded. 80 against 20 is added to the final check, to see how often that happens.

### Q148 — The Risk style: should every team break faster, or only bold ones? (2026-12-30)

The plan for Risk is at the end of [TRAITS_PLAN.md](TRAITS_PLAN.md). One point is yours to decide.

The two-against-one breaks you saw wasted were played by teams that would count as balanced. They break slowly because the AI likes the ball to
stop within 100 mm of one of its own pieces, even when a longer flick would also keep it.

- **A. Only bold teams break faster.** A balanced team plays exactly as today, so the balancing just finished still holds. You would go on
  seeing slow breaks from balanced and cautious teams.
- **B. Every team plays longer on a break,** and a bold team does so everywhere. Fewer wasted breaks, but average play changes: probably more goals
  (already about 8 a match), and the ratings would need checking again: about 40 minutes of computer time for whole teams, and over three hours to redo every rating.

Suggested default: **A**. If slow breaks still bother you once you have watched bold against balanced, B can follow.

**Your response (given in the session on 2026-12-30):** Yes, build the Risk style, only bold teams break faster.

> **AI note (2026-12-30):** Built (A): a RISK bar from 0 (cautious) through 50 (as before) to 100 (bold). Balanced teams play exactly the same
> matches as before. Against a balanced team, over 64 full matches each, give or take about 0.3 goals:
>
> | | Won / drew / lost | Points | Average margin |
> |---|---|---|---|
> | Bold (100) | 24 / 16 / 24 | 50% | 0.0 |
> | Cautious (0) | 29 / 12 / 23 | 55% | +0.1 |
>
> One change from the plan. Playing the ball further made a bold team better (+0.7 goals a match), and playing it shorter made a cautious one
> worse (-0.5). Shooting at worse odds could not even that out, because few such shots come up. So each now pays or gains in its thinking: a bold team
> forgets, nearly a third of the time, to ask whether the defender's reply could cut it off, and a cautious one thinks twice about more of its flicks.

## Player traits (later stage)

This is a log for the **player traits stage**, which comes after a full match
works with equal AI players (your decision on Q25 and Q26). Nothing here is
needed before then. At that stage, go through each item and mark it keep,
change or remove. Each trait would be rated 0.0 to 1.0 in code and 0 to 100
on screen (Q25), in the spirit of old FIFA team ratings.

> **AI note (2026-12-24, settled by your answer to Q136):**
>
> - **G1 and G2:** one set of traits per AI player, and an overall rating that is the average of its
>   five ratings. **G3:** as suggested. **G4:** sample teams come in step 6 of the plan.
> - **Ratings:** Accuracy (T3 and T4), Attack (T1), Judgement (T1 and T7), Defence (T6) and
>   Goalkeeping (T11).
> - **Styles:** Risk (T2), Passing (T9) and Formation (T10).
> - **Later:** Composure (T8), Form (T12), Stamina (T13) and Base weight (T14). **Dropped:** Decision
>   speed (T5).
>
> [TRAITS_PLAN.md](TRAITS_PLAN.md) has the plan. The entries below are kept for their details.

Each entry says what the trait would change in the simulator, and where in
the code. "Equal players today" says what both AI players do until then.

### General questions for the traits stage

- **G1. Who has traits:** the AI player (one set per team), or each piece
  (for example a sharper-shooting forward)? Subbuteo pieces are identical
  figures, so per team seems the natural fit. Suggested: per AI player.
- **G2. Overall rating:** combine the traits into one overall rating per team
  for display and match-ups, like FIFA? Suggested: yes, an average shown
  0 to 100, with the individual traits behind it.
- **G3. Randomness:** traits that work through chance (T1 skip, T3 and T4
  errors) need random draws. Suggested: one seeded generator per match so a
  match can be replayed exactly. (Since 2026-12-05 each match already has
  one for flick errors, `Random(f"flicks:{seed}")`, Q52 and Q63.)
- **G4. Presets:** name a few ready-made team profiles (for example
  "Balanced", "Possession", "Counter-attack", "Park the bus")? Suggested:
  yes, later. "Balanced" is the style equal AI players use until then (Q29).

> **AI note (2026-12-07, your decision in the session):** Today's equal
> AI players stand for an **average** player, not the top of each scale.
> Traits will move a team either way from there: better (less flick
> error, more lookahead, smart skipping, readier bank passes) or worse.
> This replaces the earlier note under Q25 that equal players behave as
> if intelligence were 1.0. It bears on G2: the equal player's rating
> sits around the middle of the 0 to 100 scale.

> **AI note (2026-12-23, your note in the session):** Weak, average and expert are fine for
> now, but you eventually want something more dynamic, like the ratings in the FIFA games.
> Each thinking skill in the offshoot is already a dial from 0 to 1, and the three levels
> are points on it (0.2, 0.5 and 1.0), so a 0 to 100 rating per skill can drive the same
> dials, with an overall rating on top (G2). To settle at this stage: which rating counts
> as average, whether a step from 50 to 60 should matter as much as one from 80 to 90, and
> whether "dynamic" also means ratings that change over time, with form (T12) or over a
> season.

**Keep / change / remove: TBD**

### T1 — Intelligence (reading the game)

- Defender skips its block-flick when already well placed (Q14, Q25: skip
  probability equal to intelligence). **To settle first (Q28):** you
  wondered whether the equal-player behaviour should stay the standard even
  with traits, so that a well-placed defender blocks a second route with
  another piece instead of skipping. Intelligence would then decide which
  extra route is worth blocking, not whether to move.
- More bank passes: a high-intelligence player considers them alongside
  direct routes, not only when direct routes fail (Q7). Bank shots are not
  allowed (Q31).
- Better "good position" judgement: a high-intelligence player could use the
  slower simulation test (Q27) instead of the geometric one.
- Looking further ahead: more lookahead checks (today `MAX_SHOT_CHECKS = 3`
  in `sim_ai_verify.py`), and more setup passes that plan two touches ahead.
- Anticipating the defender (Q44, user: "needs to link in to the
  intelligence trait"): whether, how often or how deeply the attacker
  simulates the defender's block-flick before a final touch. A low
  intelligence player might skip the check or apply it only sometimes; a
  high one might check more candidates or every touch, not only the last.
  Since Q69 the check also runs before any flick that leaves only one
  attacking piece able to reach the ball (its own setting,
  `ANTICIPATE_DEFENDER_ON_SINGLE_ROUTE`), so a trait could drive the two
  triggers separately.
- Creating chances (Q128, offshoot): how often the attacker looks for the flick that sets
  up a shot, how many flicks it compares, and how good a chance must be. Equal players do
  this at every chance they get today, which is close to the ceiling. If they are to stay
  average (your aim, confirmed 2026-12-23), they may need to spot only some chances, so
  that a trait can make a team better as well as worse.
- Equal players today: intelligence 1.0 behaviour, bank shots only when no
  direct route works; from step 4.8, the final-touch defender check on
  (Q44).

**Keep / change / remove: TBD**

### T2 — Risk (cautious to bold)

- How far an advance may move the ball when the lane is clear (step 3
  replaces the fixed `BALL_ADVANCE_MM = 30` with one balanced rule for both
  teams, Q29 and Q30). Linked to style of play (Q29): a possession style
  prefers short moves and passes, a counter-attacking style advances as fast
  as it safely can; the balanced style sits between them.
- Riskier flicks that may lose possession, instead of a step back (Q17).
- Shooting from tighter angles, or with defenders close to the shot line.
- Equal players today: one fixed, moderate setting for both teams.

**Keep / change / remove: TBD**

### T3 — Accuracy (aim)

- A small random error in the flick's direction when it is carried out. The
  planner would still plan as if the flick were perfect, so a less accurate
  player sometimes misses the ball, hits a piece first (a foul) or sends a
  pass wide. Code: built for equal players in 5.6 part 1
  (`sim_variation.FlickVariation`, applied by `TurnController` to each
  real flick, never inside the planner's simulation); a trait would set
  `aim_limit_deg` per team.
- Equal players today: the same bell-shaped aim error for both, at most
  1 degree (Q61; 1.5 degrees since Q77).
- Your idea (Q85, 2026-12-11): accuracy could also depend on the piece's
  distance from the ball, a short flick from close being more precise
  than its angle alone gives (the error is an angle, so distance already
  counts in part).

**Keep / change / remove: TBD**

### T4 — Touch (strength control)

- A small random error in flick strength, separate from aim: passes run long
  or short, and close control near defenders gets harder. Same code place as
  T3 (`strength_limit`).
- Equal players today: the same bell-shaped strength error for both, at
  most 3% (Q61).

**Keep / change / remove: TBD**

### T5 — Decision speed

- The match clock is real time (Q18), so a slower thinker uses more of the
  match. Speed could set how many candidates are simulated per decision
  (today 12 planned and 40 sampled in `sim_ai_verify.py`): fast but shallow,
  or slow but thorough.
- A defender too slow for the 0.10 s response window misses its block-flick
  (the "forced trait of a lower-skilled team" mentioned in Q9).
- Equal players today: the same candidate limits; decision time does not yet
  affect play.

**Keep / change / remove: TBD**

### T6 — Defensive awareness

- Where the block goes: blocking the shot line or the pass lane, and how well
  it anticipates the attacker's next pass rather than the current one.
- Which piece it moves: today's rule is the piece closest to the ball (Q22);
  a weaker defender might move a poorly placed piece instead.
- Equal players today: the step 4 rules (Q22, Q27).

**Keep / change / remove: TBD**

### T7 — Discipline

- How close a flick may come to fouling: a disciplined player rejects flicks
  that pass very near another piece before reaching the ball, which matters
  once T3 and T4 add errors. Also how willing it is to risk a smashing foul
  (Q16).
- Equal players today: the verifier rejects any simulated foul, with no
  extra margin.

**Keep / change / remove: TBD**

### T8 — Composure

- Accuracy (T3, T4) drops under pressure: inside the shooting area, late in a
  half, when behind, or with defenders close.
- Equal players today: no pressure effects.

**Keep / change / remove: TBD**

### T9 — Passing style (teamwork)

- Dribbling with one piece (using all three touches) or passing early,
  setup passes as against direct passes, and how strongly to prefer a ball
  stopping near a teammate (today `SAFE_REACH_MM = 100`).
- Moving up in a group (Q71, the expert "groups of three" tactic) or
  playing a **long-ball** style that sends the ball forward quickly with
  less support (your note on Q71): a trait would set `PREFER_SUPPORT` and
  `SUPPORT_MIN_ROUTES` per team (off, 2 or 3 pieces), possibly together
  with the advance limit (T2).
- Equal players today: the current ranking, with the Q71 support
  preference (two pieces able to reach the ball) if it is kept.

**Keep / change / remove: TBD**

### T10 — Tactics and formation

- Preferred formation (Q19, Q23), how far up the pitch the defending pieces
  sit, and pressing as against sitting back. More a style choice than a
  0 to 100 rating; it may fit G4 presets better.
- Each player choosing its own formation from the established list
  (Q54: "later development will allow players to pick their
  formations"); no free placement.
- Measured 2026-12-15 (Q94): with equal players, the 2-2 scores about
  44% more than the line defence (46 against 32 attacking goals over
  seeds 0 to 59), with more shots and fewer stuck attacks.
- Equal players today: the 4-0 line defence for both teams (Q54; 2-2
  until 2026-12-03).

**Keep / change / remove: TBD**

### T11 — Goalkeeping

- Once the goalkeeper exists: reaction speed along the rod, positioning
  ahead of a shot, and how it uses its three touches (Q4).
- Equal players today: the same goalkeeper for both (5.5, Q57 to Q60):
  it slides at 300 mm/s to the angle bisector near goal, to the middle
  otherwise, and never plays the ball.
- **Positioning as a trait (your idea, 2026-12-23):** how well a goalkeeper gets back into
  place, for example after the ball changes hands (Q126). A weak one could stop some way
  from the right spot, or sometimes not recover at all; a strong one would always be spot
  on. Slide speed alone would not show: the pause between flicks is 2 seconds, and even
  post to post takes a third of a second.
- Ready to vary per team in the offshoot: the reaction time (0.25 seconds, Q125), the
  slide speed, and whether it reacts to the flick or the strike (Q122).

**Keep / change / remove: TBD**

### T12 — Consistency (form)

- How much the other traits vary from match to match or half to half, so a
  strong team can have an off day.
- Equal players today: no variation.

**Keep / change / remove: TBD**

### T13 — Stamina (optional)

- A real Subbuteo player tires over 30 minutes; accuracy (T3, T4) or decision
  speed (T5) could drop late in each half. It may not suit an AI player, so it
  is listed as optional.
- Equal players today: none.

**Keep / change / remove: TBD**

### T14 — Base weight (your idea, 2026-12-22)

- What a team's pieces weigh, within the 1.4 to 2.8 g of the 1995 rules (Q124). It is a
  choice of equipment more than a skill, so it may suit the team presets (G4) better
  than a 0 to 100 rating.
- It is a trade-off, not simply better or worse. With a 1.5 g ball:

  | | 2.8 g (heaviest) | 1.4 g (lightest) |
  |---|---|---|
  | Hardest shot | 1,250 mm/s | 930 mm/s |
  | How far the ball pushes it | Least | 2.2 times as far |
  | After hitting the ball | Follows through more | Nearly stops |
  | Against the other team's pieces | Shoves them further | Is shoved further |

- To settle: a real finger may not be able to flick a heavier piece as fast. Today
  every piece can reach the same top speed.
- Each piece already carries its own weight in the engine. The AI's planning would need
  to use the weight of the team it plays for.
- Equal players today: 2.1 g for both teams in the offshoot (Q125).

**Keep / change / remove: TBD**

### T15 — Context: the score and the clock (your idea, 2026-12-30)

- A team that is behind late in the match takes more risks to find a goal. A team that is ahead late on might park the bus.
- It would move the **styles** (T2 risk, T9 passing), not the ratings, so it needs those built first (step 5 of
  `TRAITS_PLAN.md`). It is different from composure (T8), which makes a player's flicks worse under pressure.
- To settle: how late is late, how many goals behind or ahead, and whether every player does it or only a clever one.
- Equal players today: the score and the clock change nothing.

**Keep / change / remove: TBD**
