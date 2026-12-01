# AI notes: handover and plan

This file hands the project over to a new agent or session. Read it together
with [SUBBUTEO_SIM_RULES.md](SUBBUTEO_SIM_RULES.md) (rules and terminology,
including the "Implementation status" section), [MODULES.md](MODULES.md)
(module guide) and [AI_QUERIES.md](AI_QUERIES.md) (the decisions the user
still has to make, and the answers already given). Nothing has been committed;
the user reviews and commits manually.

## Next task

The agent works from this section when the user opens a session with "HELLO
THERE". The start and end of session procedures are written once, in
`CLAUDE.md` (carried over from `.github/copilot-instructions.md`, which is
kept). This section holds only the task and the baselines, and is rewritten
when the user says "EXECUTE ORDER 66".

**Commands and baselines** (confirmed at the end of the session on
2026-12-01, after step 4 closed: 4.7, the closing move Q42/Q43 and the
defender lookahead Q44; all runs 100 seeds from 0, home team; times on
LAPTOP, one run at a time):

| Command | Expected |
|---|---|
| `python -m unittest discover -p "test_*.py"` | 221 tests passing (about 3.6 s) |
| `python sim_scenarios.py --count 100 --seed 0 --team home` | 100% goals, 5.4 flicks per goal, 540 decisions (486 planned / 54 sampled), 0 `no_plan`, 0 `flick_limit` (about 11 s) |
| `python sim_scenarios.py --count 100 --seed 0 --team home --pieces 4` | 100%, 5.4, 540 (499 / 41) (about 14 s) |
| `python sim_scenarios.py --count 100 --seed 0 --team home --blockers 2` | 100%, 5.6, 556 (496 / 60) (about 17 s) |
| `python sim_scenarios.py --count 100 --seed 0 --team home --pieces 4 --blockers 2` | 100%, 5.8, 578 (532 / 46) (about 23 s) |
| `python sim_scenarios.py --count 100 --seed 0 --team home --defenders 2` | 95%, 6.4, 641 (529 / 107, 5 no move), 5 `possession_lost:stuck` (seeds 2, 42, 78, 81, 84); defender 541 responses: 179 blocks, 318 closing in, 0 illegal, 44 no move (about 27 s) |
| `python sim_scenarios.py --count 100 --seed 0 --team home --pieces 4 --defenders 2` | 98%, 6.2, 615 (548 / 65, 2 no move), 2 `stuck` (seeds 7, 84); 515 responses: 164 / 279 / 0 / 72 (about 29 s) |
| `python sim_scenarios.py --count 100 --seed 0 --team home --pieces 4 --defenders 4` | 90%, 5.9, 595 (505 / 80, 10 no move), 10 `stuck` (seeds 1, 22, 45, 47, 84, 85, 89, 90, 98, 99); 495 responses: 303 / 188 / 0 / 4 (about 41 s) |

Attacker decision time on LAPTOP (mean / median / p95 / max, ms), end of
2026-12-01: 17 / 10 / 76 / 138 (3 pieces), 22 / 16 / 80 / 165 (4
pieces), 27 / 16 / 111 / 181 and 35 / 24 / 127 / 249 (blockers), 34 / 20
/ 127 / 415 (3 v 2), 38 / 25 / 135 / 239 (4 v 2), 54 / 33 / 201 / 599 (4
v 4). Defender decisions: median 3 ms, p95 9 to 26 ms. Max times vary a
lot between runs. The defender runs are slower than before the session
(the closing move and the Q44 lookahead simulate more). Early on
2026-12-01 the blocker and defender runs were about twice as slow as
recorded with no code change, probably the laptop's power state.

The goal rates, flicks per goal, outcome counts, test count and decision
counts are seeded and must match on any machine. Compare timings only with
figures for the same machine (see "Machines"). DESKTOP has not been timed
since the 2026-11-30 physics speed-up; its older figures (for example 4
pieces 91 / 65 / 329 / 652 ms, runs two at a time) are not comparable. Run
harness commands with `run_in_background`; report the two standard runs
after every change, and the blocker and defender runs when a change
affects opposing pieces.

**Step 4 loose ends, settled by the user 2026-12-01:** (1) the Q44
lookahead is kept; (2) shot-line blocking near goal and the block-flick
cap are tuned later, in a full match with more attackers and defenders
(after step 5 and the goalkeeper), not now; (3) the remaining stuck
seeds were not re-traced (optional, scratch `trace_stuck.py`); (4) the
user checked ATTACK VS DEFENCE in a real window on 2026-12-01: the ring
(attackers and defenders), the counters and the messages all work. The
user noticed that defenders "don't move very far sometimes, a heavier
touch might have helped block"; this is the 20% to 60% cap (Q40) and is
an input to the fine-tuning (5.6 under "Planned work").

**Task: step 5, the full match; the plan is written and awaits the
user's approval.** Step 4 is closed (2026-12-01): 4.1 to 4.7 built, and 4.8 became the closing
move (Q42/Q43) and the defender lookahead on a final touch (Q44); the
cap stays at 20% to 60% (Q40). The rules and `MODULES.md` are up to date
for all of it. Q45 set the tuning target: a realistic 2 to 8 goals per
30-minute match; per-attack rates are diagnostics. At the start of the
session:

1. Run the eight commands above and say whether the results match.
2. The user checked ATTACK VS DEFENCE in a window (works). The animation
   fix in MOVEMENT (see "Known issues") has not been reported on; do not
   ask, act on what the user reports.
3. Step 5 is planned under "Planned work", step 5 (5.1 match flow,
   5.2 match harness, 5.3 match view, 5.4 planning pause, 5.5
   goalkeeper, 5.6 fine-tuning). Wait for the user's approval of the
   plan and answers to Q46 (harness clock), Q47 (keeping the demo
   modes) and Q48 (kick-off conventions) before changing code; start
   with 5.1. 5.5 needs Q11.
4. Tell the user if a change makes the rules or `MODULES.md` out of date;
   update them only when asked. Optional doc updates offered on
   2026-12-01 and declined for now: the Q45 target as a line under the
   rules' "Match at a glance", a dated follow-up in `USER_NOTES.md`, and
   `demo_match.py` and 5.1 to 5.6 in `MODULES.md` "Planned modules"
   (after the plan is approved).

If the user gives a different instruction, follow it.

## Working agreements

- Do not commit or push. Summarise changes and let the user commit.
- Documentation, session start and session end rules are in `CLAUDE.md`. In
  short: edit only this file and `AI_QUERIES.md`, and say so if other
  documentation is out of date. The user may ask for the rules file to be
  updated, as on 2026-11-24.
- Docstrings are required on all code objects (multi-line, with args, returns
  and raises where relevant).
- Core `sim_*` modules are named for their responsibility, never for a mode
  such as "training". Only `demo_ai_flick.py` keeps training terminology.
- Keep physics and AI headless; convert to pixels only when drawing.
- Terminology: **player** is the AI decision-maker; **player piece** is a
  flicked figure.
- Barlow fonts in `assets/fonts/` for UI text.
- Tests: `python -m unittest discover -p "test_*.py"` (221 passing at the
  end of 2026-12-01, about 3.6 s on LAPTOP).
- Never use `git stash` to compare with the committed code: running Python
  rewrites the tracked `__pycache__/*.pyc` files and blocks `git stash pop`
  (it happened on 2026-11-27 and was recovered with `git checkout --
  __pycache__` then `git stash pop`). Use `git show HEAD:<file>` into the
  scratchpad instead.
- Pyflakes and the Pylance MCP server were not available in earlier sessions; a
  temporary `pip install --target` of pyflakes into the temp folder worked for
  linting. The 2026-11-27 and 2026-11-30 changes were not linted.
- Since the 2026-11-30 physics speed-up a 100-scenario harness run takes
  about 11 to 30 s on LAPTOP. Run harness commands with
  `run_in_background` and wait for the notification; do not start them as a
  detached shell job (`&`), which gives no notification.
- Windows PowerShell 5.1 `Set-Content -Encoding utf8` writes a byte-order
  mark; it was stripped from two files on 2026-11-30. Prefer the Edit tool
  for source changes. In PowerShell double-quoted strings, `$n` followed by
  letters is read as a variable name (`"$nclass"`), so avoid building
  multi-line replacements that way.
- Comparing seeded results with the committed code: copy the committed
  modules with `git show HEAD:<file>` into a scratchpad folder and run a
  per-seed script against each (done for seed 48 on 2026-11-30).
- Machines: the user works on two machines, synced through GitHub
  (`origin main`); the user always pulls manually before a session. Find the
  current machine with `$env:COMPUTERNAME`. Record each machine here when it
  is first used. The user refers to the machines by nickname (**DESKTOP**,
  **LAPTOP**); use the nickname in discussion and notes, with the computer
  name where it helps:

  | Nickname | Machine | Python | pygame | Checked | Notes |
  |---|---|---|---|---|---|
  | **DESKTOP** | `DESKTOP-QIQAIK7` | 3.13.5 | 2.6.1 | 2026-11-28 | Baselines and timings up to 2026-11-28; not yet timed after the 2026-11-30 speed-up |
  | **LAPTOP** | `DESKTOP-PM18PGL` | 3.13.7 | 2.6.1 (SDL 2.28.4) | 2026-12-01 | First used 2026-11-28; all 2026-11-30 and 2026-12-01 work and timings. Python is the python.org install in `%LOCALAPPDATA%\Programs\Python\Python313`; `pip` is not on PATH (use `python -m pip`). Branch switched from `master` to `main` tracking `origin/main` on 2026-11-28 |

  pymunk is not installed and nothing imports it. pygame prints a harmless
  `pkg_resources` deprecation warning on import.
- Tooling note for Claude Code on this machine: multi-line Python passed to the
  Bash tool through a heredoc fails when it contains triple quotes; write the
  script to the scratchpad and run the file instead.

## Where things stand

Done in earlier sessions:

- Core names made neutral (`Scenario`, `FlickPlan`, `plan_team_flick`,
  `plan_piece_flick`, `choose_waypoint`, `waypoint_flick_strength`).
- Attack-direction support (`attack_direction`, `opposing_team` in
  `sim_physics`; mirrored planning in `sim_ai_brain`).
- `sim_turns.TurnController`: headless turn logic, extracted from the demo.
- `sim_scenarios.py`: seeded headless harness.
- `demo_ai_flick.py` ball mode drives `TurnController`.
- Step 1, simulation-verified planning: `PhysicsWorld.clone()`,
  `PhysicsWorld.last_piece_contacts`, `sim_ai_verify.py` with
  `simulate_flick`, `FlickOutcome`, `plan_verified_team_flick()` and the
  sampled fallback (`sample_flick_candidates()` in `sim_ai_brain.py`),
  `plan_team_flick_candidates()`, decision statistics in the controller and
  harness, and `--no-verify`.

Done in the session on 2026-11-24 (first session in Claude Code, moved over
from GitHub Copilot; `CLAUDE.md` added):

- The user answered Q6, Q7, Q10, Q12, Q15 to Q19 and Q21 to Q23. Q21 to Q23 were
  new follow-up questions. At the user's request, `SUBBUTEO_SIM_RULES.md` was
  updated with these decisions and with the step 2 implementation status, and
  `MODULES.md` was updated for step 2 and the demo's frame-time cap.
- Step 2 sub-steps 2.1 to 2.4 implemented (see "Planned work"), raising the
  harness from 74% to 93%.
- The animation problem in `USER_NOTES.md` was diagnosed and fixed with a
  frame-time cap in `demo_ai_flick.py` (see "Known issues").

Files changed in that session: `sim_ai_verify.py`, `sim_turns.py`,
`demo_ai_flick.py`, `test_sim_ai_verify.py`, `test_sim_turns.py`,
`SUBBUTEO_SIM_RULES.md`, `MODULES.md`, `AI_QUERIES.md`, this file, and
`CLAUDE.md` (new).

Baseline history (`python sim_scenarios.py --count 100 --seed 0 --team home`,
3 pieces):

| | Goal rate | Mean flicks per goal | Failures |
|---|---|---|---|
| Original planner (`--no-verify`) | 23% | 9.6 | 68 no_plan, 8 missed flick, 1 possession transfer |
| Planner flicks simulated first | 29% | 9.4 | 71 no_plan |
| Plus sampled fallback (step 1) | 74% | 14.2 | 18 no_plan, 8 flick_limit |
| Plus step 2.1 to 2.4 (2026-11-24) | 93% | 12.7 | 5 no_plan, 2 flick_limit |
| Plus step 2.5 dead-end lookahead (2026-11-26) | 98% | 12.2 | 2 flick_limit |
| Plus step 3.1 merge and 3.2 shot aims (2026-11-26) | 98% | 11.7 | 2 flick_limit |
| Plus step 3.3 longer advances (2026-11-27) | 100% | 5.5 | none |
| Plus step 3.4 bank passes (2026-11-27) | **100%** | **5.4** | none |

Things learned:

- Simulating only the planner's own candidates gave 29%. Most failures were
  cases where the planner proposed nothing, so the sampled fallback produced
  the large gain.
- Counting the flicking piece as a nearby teammate (while it has touches left)
  matters: excluding it dropped the goal rate from 74% to 63%.
- The old `no_plan` runs all came from a third touch that left the spent piece
  resting against the ball, blocking every teammate's route (or with teammates
  out of range). A "riskier flick" fallback could not have rescued them: the
  only remaining flicks were fouls. Prevention (the next-contact check) fixed
  them.
- Small ranking changes alter whole sequences, so individual seeds flip
  between goal and `flick_limit` from one change to the next. Judge changes
  on the totals and on the failure causes, not on single seeds.
- Home and away no longer match exactly over long sequences, because mirroring
  rounds positions slightly and physics amplifies the difference; they match
  over the first few flicks, and the totals agree (98% both since step 2.5).
- (2026-11-26) Tracing failing seeds flick by flick with a small scratch
  script (`TurnController` stepped at 1/60 s, printing pieces, ball and touch
  counts at each `flick` event) found the step 2.5 causes quickly; the
  "obvious" fix (in shooting area = safe) was not enough, and seed 84 showed
  why. Trace before fixing.
- (2026-11-26) The sampled fallback's strengths scale from the strength
  needed to reach the ball, so a piece already touching the ball can only
  sample weak flicks (at most 0.35); longer moves need explicit strengths.

## User decisions already made

- Build for **both teams** (HOME and AWAY) in the controller, attacker and
  defender.
- Defender block-flick is a **real capped-strength flick resolved to rest, then
  validated for legality** (not an instant reposition). The 0.10 s window is
  decision time (Q9).
- A block-flicked defending piece **stays where it ends**.
- "Near the shooting area" for the shot-blocking priority means the 280 mm
  shooting depth plus a margin.
- When the ball hits a defender, the **controller supports hand-over** to the
  defending team, but the **training UI ends the drill** and counts a block.
- Training defenders start at **default spots in the defending half and are
  draggable** in the editor.
- Two defenders against the attackers in training, to keep the advantage with
  the attack.
- A ball ending near a teammate is **preferred, not required**; sampled flicks
  may move the ball backward only when no forward candidate is safe.
- A decision time in the tens of milliseconds is acceptable; the user will say
  if the demo feels slow in physical testing.
- Long-term goal: retire training mode and build a full match sequence on the
  same physics, planner and turn controller.

Answered on 2026-11-24 in `AI_QUERIES.md` (all now in the rules file):

- **Q6:** clear lanes are judged by simulating the flick ("simulate and see"),
  for now; no explicit clearance rule.
- **Q7:** bank passes are proposed only when no direct pass survives
  simulation (bank shots were later ruled out, Q31).
- **Q10:** formation lines with unspecified Y use even spacing, for now. The
  rules write this as `Y = k / (n + 1)` for `n` figures in a line; the user may
  want to confirm the formula.
- **Q12:** same-instant tie-break: a defending piece's touch wins.
- **Q15 and Q22:** block-flick cap option A: grows with the piece's distance
  from the ball (starting figures 20% within 100 mm, rising to 60% at 400 mm or
  more, to tune). The defender moves the piece **closest to the ball** that can
  reach a legal blocking spot.
- **Q16:** a defender counts as displaced (smashing) if it ends 5 mm or more
  from its start once everything has stopped, for now.
- **Q17:** (1) a deliberate step back is the standard fallback; riskier flicks
  are a later per-team play-style option, not the default. (2) settled by Q21.
  (3) **No flick limit** in the rules; the harness's 30-flick cut-off is a test
  stop only.
- **Q18:** the match clock is all real time, including planning time.
- **Q19 and Q23:** first full match is 5-a-side, 2-2 for both teams, even Y
  spacing, for review in testing.
- **Q21:** no "give up" option. A stuck attacker makes a block-flick style move
  (one piece, capped, no ball contact) to obstruct the opponent; having missed
  the ball, it loses possession as normal. Built with the defenders (step 4),
  reusing the block-flick planner; until then a stuck attack reports `no_plan`.

Session on 2026-11-26: step 2.5 implemented and step 2 closed (98% home and
away, 0 `no_plan`). At the user's request, `SUBBUTEO_SIM_RULES.md`
("Implementation status": reference result, new "Lone forward lookahead"
item, "No-move outcome") and `MODULES.md` (`sim_ai_verify.py`, tests table,
flick flow) were updated for step 2.5. Files changed: `sim_ai_verify.py`,
`test_sim_ai_verify.py`, `SUBBUTEO_SIM_RULES.md`, `MODULES.md`,
`AI_QUERIES.md` (one status line), this file. Later the same day: step 3
approved; 3.0 to 3.2 done in `sim_ai_brain.py`, `test_sim_ai_brain.py` and
`test_sim_ai_verify.py`. At the user's request, `SUBBUTEO_SIM_RULES.md`
(harness reference result with the 4-piece figure; shot aim points under
"Attacking AI") and `MODULES.md` (`sim_ai_brain.py` merged planning and shot
aim, `--pieces` and `--max-flicks`, tests table) were updated for 3.1 and
3.2. (The rules' strength-first wording was replaced by the balanced,
possession-first rule on 2026-11-27, at the user's request.)

Session on 2026-12-01 (LAPTOP): start-of-session baselines matched
exactly (208 tests; all six harness runs). Timing: the two standard runs
were normal (13 and 14 s), but the blocker and defender runs took about
twice as long as recorded (32, 38, 35, 57 s; 4 v 4 attacker decisions
84 / 51 / 313 / 959 ms), with no code change, so probably the laptop's
power state; re-time before relying on them. The user approved the 4.7
plan and it was built (step 4). At the user's request `MODULES.md`
(`sim_turns` view properties, demo row, tests table with
`test_demo_ai_flick.py`) and `SUBBUTEO_SIM_RULES.md` ("Demo" item) were
updated for 4.7; both are up to date. The user then left feedback in
`USER_NOTES.md` (what the counters are for; defenders rarely
block-flick; the defender's aim) and asked for responses there, which
were written. A scratch trace of the default drill showed why the
defenders never block: on the 2-2 spots each is 136 mm off the shot
line, reach is 121 mm at 287 mm from the ball and falls to 57 and 24 mm
as the ball nears (the cap grows with distance from the ball), and pass
lanes run back to attackers behind the ball, so their nearest point is
the ball. Asked as **Q42** (close in part of the way when no route is
reachable; suggested B, measure first). Later the same day: Q42 B built
(closing move), Q43 A kept it, stuck attackers traced, Q44 A built (the
defender lookahead), Q45 answered (2 to 8 goals per match), docs
updated, step 4 closed; step 5 advice written. Files changed:
`sim_turns.py`, `sim_ai_defence.py`, `sim_ai_verify.py`,
`sim_scenarios.py`, `demo_ai_flick.py`, `test_sim_turns.py`,
`test_sim_ai_defence.py`, `test_sim_ai_verify.py`,
`test_sim_scenarios.py`, new `test_demo_ai_flick.py`, `MODULES.md`,
`SUBBUTEO_SIM_RULES.md`, `USER_NOTES.md`, `AI_QUERIES.md` (Q42 to Q45,
T1), this file. Tests 208 to 221.

Session on 2026-11-30 (LAPTOP): start-of-session baselines matched (148
tests). Q32 answered B; 3.6 was measured first (setup search only 2% of
decision time) and, by Q33 B, replaced by an exact physics speed-up (2 to
4 times faster, results unchanged). Step 4 planned (Q34 to Q39 answered)
and built through 4.6, plus a basic ATTACK VS DEFENCE demo mode (menu now
SANDBOX / MOVEMENT / ATTACK VS DEFENCE; obstacle, ball and goal buttons
removed from the new mode at the user's request). Measured with defenders:
Q40 (cap kept at 20% to 60%) and Q41 (3.5 built now). 3.5 built: the
planner sees opposing field pieces as circles. At the user's request
`SUBBUTEO_SIM_RULES.md` and `MODULES.md` were updated twice (after the
speed-up, and after 3.5 and step 4). Details under "Planned work", steps 3
and 4. Files changed: `sim_physics.py`, `sim_ai_brain.py`,
`sim_ai_verify.py`, `sim_turns.py`, `sim_scenarios.py`,
`demo_ai_flick.py`, new `sim_fouls.py` and `sim_ai_defence.py`;
`test_sim_physics.py`, `test_sim_ai_brain.py`, `test_sim_ai_verify.py`,
`test_sim_turns.py`, `test_sim_scenarios.py`, new `test_sim_fouls.py` and
`test_sim_ai_defence.py`; `SUBBUTEO_SIM_RULES.md`, `MODULES.md`,
`AI_QUERIES.md` (Q33 to Q41), this file. Tests 148 to 208. Session ended
with "EXECUTE ORDER 66" after the final test and harness runs.

Session on 2026-11-27: start-of-session baselines matched (121 tests; 98% /
11.7 and 99% / 12.5). The user approved the 3.3 plan and it was built in
`sim_ai_brain.py`, `sim_ai_verify.py`, `test_sim_ai_brain.py` and
`test_sim_ai_verify.py` (results under step 3). At the user's request,
`SUBBUTEO_SIM_RULES.md` was then updated for 3.3: a "balanced advance rule
(possession first)" bullet replaces the "lower strength, then shorter
travel" wording under "Attacking flicks", attacker priority 2 and the
touches 1-2 line refer to it, and "Implementation status" has the advance
distances, the exposure test and the new reference figures (100%, 5.5 and
5.3; no scenario reaches the 30-flick stop). `MODULES.md` was updated for
the advance functions, `block_flick_cap`, `is_exposed`, the new ranking
order and the tests table. A 3.4 plan was proposed (step 3). The user
ruled out bank shots (Q31) and asked for "bank shot" to be renamed "bank
pass" in the docs, which was done (rules, queries, this file). The user then
approved 3.4 as amended, with static opposing pieces for testing; it was
built in `sim_ai_brain.py`, `sim_ai_verify.py`, `sim_scenarios.py` and the
three matching test files. At the user's request, the rules'
"Implementation status" (new "Bank passes" item, harness reference figures
with the blocker results, "Clear-lane logic" in place of "Clear-lane and
bank-pass logic") and `MODULES.md` (`FlickPlan.bank`, the bank-pass
functions, the bank stage, limits, `--blockers` and blocker placement, the
tests table, the flick flow) were then updated for 3.4. Then 3.5 was
measured (step 3) and the user was asked Q32 (build now, defer, or drop);
the user is reviewing it. Session ended with "EXECUTE ORDER 66" after the
final test and harness runs.

Files changed on 2026-11-27: `sim_ai_brain.py`, `sim_ai_verify.py`,
`sim_scenarios.py`, `test_sim_ai_brain.py`, `test_sim_ai_verify.py`,
`test_sim_scenarios.py`, `SUBBUTEO_SIM_RULES.md`, `MODULES.md`,
`AI_QUERIES.md` (Q31, Q32, notes under Q7 and T1, status table), this file,
and the tracked `__pycache__` files.

Decisions on 2026-12-01:

- The user approved the 4.7 plan as proposed (built the same day).
- No scrolling event log or per-flick log file is wanted in the demo
  (`USER_NOTES.md`).
- Block breakdown (scratch script counting `plan_defender_block` results,
  100 seeds, 4 attackers): 4 v 2, 130 blocks of 470 responses (deep d1 /
  d2: 85 shot line, 45 pass lane); 4 v 4, 291 of 470 (deep: 65 shot, 19
  pass; forward d3 / d4: 205 pass, 2 shot). More defenders block more
  mostly because the forward pair stands near the ball; shot-line blocks
  stay rare. Answered in `USER_NOTES.md`.
- **Q42 answered B:** when no piece can reach any route, the defender
  still makes a legal block-flick that closes in on the most useful
  route, keeping the 20% to 60% cap. Measure in the harness (3 v 2,
  4 v 2, 4 v 4) and report before keeping it; part of step 4.8. The
  rules ("Defensive block-flicks": "It does not move only when no legal
  block-flick exists"; "Defender") will need updating once it is kept;
  tell the user then.

- **Q43 answered A:** keep the closing move as built. Rules
  ("Defensive block-flicks" no-move sentence, "Defender", "Implementation
  status: Defending") and `MODULES.md` (`sim_ai_defence`, `sim_scenarios`
  report, demo row, tests) are out of date for it; update when the user
  asks. Then trace the stuck attackers with it in place. **Done:** at
  the user's request the rules ("Equal AI players" bullet, new Defender
  priority 4 "Close in", "Defending", the harness figures, "Demo",
  "Clear-lane logic" noting Q44) and `MODULES.md` (`sim_ai_defence`,
  `sim_scenarios` report, demo row, tests rows, flick flow) were updated
  for the closing move on 2026-12-01. Q44 is in the rules only as
  "decided and being built"; describe it once it is kept.
- **Q44 answered A:** on a final touch, the attacker simulates the
  defender's real reply (`plan_defender_block`) on the flick's result
  and ranks flicks that then leave no teammate a route with the dead
  ends (never forbidden). One named setting, on for equal players, so
  the intelligence trait (T1, noted in `AI_QUERIES.md`) can drive it
  later. Measure (3 v 2, 4 v 2, 4 v 4, the two standard runs, decision
  time) and report before keeping it.
- **Q45 answered:** the aim is a realistic simulator; equal AI players
  should give about 2 to 8 goals in total per 30-minute match. Tune at
  match level (step 5 on); drill and harness goal rates are diagnostics.
  The rules have no scoring target yet; tell the user if one should be
  added.
- The user asked to bring step 4 to a close (Q44, then close-out).
- The user confirmed keeping the Q44 lookahead ("I trust your
  judgement"), and decided that shot blocking and the cap are fine-tuned
  later, in a full match with more attackers and defenders, not as part
  of step 4.

Decisions on 2026-11-30:

- **Q32 answered B:** defer 3.5 (pieces as circles in the planner) until
  the step 4 defenders exist, then re-measure the planner's piece
  rejections; build 3.5 if more than about 10% of suggestions are rejected
  or more than about 5% of decisions fall back. Next is 3.6.
- The user approved the 3.6 plan. Its first step, measuring, showed the
  setup-pass search is only 2% of decision time (details under step 3,
  3.6), so work stopped before any code change and the user was asked
  **Q33** (build 3.6 anyway, replace it with an exact physics speed-up,
  or skip to step 4).
- **Q33 answered B:** the exact physics speed-up replaces 3.6; then step
  4. Built the same day (step 3). Files changed: `sim_physics.py`,
  `test_sim_physics.py`, `AI_QUERIES.md` (Q33, notes under Q32 and Q33,
  status table), `MODULES.md`, `SUBBUTEO_SIM_RULES.md`, this file. `MODULES.md`'s tests-table row for
  `test_sim_physics.py` did not mention the new collision tests.
- At the user's request, the docs were then updated for the day's changes:
  `MODULES.md` (`sim_physics.py`: `Vector2` slots, a "Speed" item for the
  exact early exits and resting bodies; the `test_sim_physics.py` row) and
  `SUBBUTEO_SIM_RULES.md` "Implementation status" ("Physics": the faster,
  result-preserving collision checks; "Clear-lane logic": 3.5 deferred
  until defenders exist). Rules and `MODULES.md` are now up to date.
- The user asked for the step 4 plan, with a third demo mode for defenders
  and training renamed. Plan written under step 4; Q34 to Q39 asked.
  Answers (all defaults except Q34, which gave the names only):
  **Q34** modes **SANDBOX**, **MOVEMENT** (keeps the BALL switch: movement
  without the ball, attack with it), **ATTACK VS DEFENCE** (defender drill
  only); **Q35** the 0.10 s window is not enforced while
  players are equal, decision time measured and reported (enforcing it is
  T5); **Q36** an illegal block-flick puts every piece and the ball back,
  resets all attacking touch counts and returns play to the attacker;
  **Q37** smashing exemption covers planned shots and flicks that score;
  **Q38** shot line blocked when the ball is within 280 + 100 mm of the
  goal line (to tune); **Q39** "uncontrolled" = every attacking piece but
  the last to touch the ball, nearest first. The rules file should be
  updated for Q35 to Q39 when step 4 is built (the user was told).

Decisions on 2026-11-27:

- **Q31 (revises Q7):** no deliberate bank shots on goal; bank passes are
  allowed (only when no direct pass works); accidental rebounds from
  exploratory flicks are still accepted. At the user's request the rules
  now say **bank pass** throughout: the section is "Clear lanes and bank
  passes", the dictionary defines "Bank pass", attacker priority 2 and the
  implementation status use it, and a "No bank shots" rule was added. Use
  "bank pass" in code and discussion.
- Static opposing pieces may be used in the harness for testing; a full
  match does not need them.

Decisions on 2026-11-26:

- The user resumed step 2 to finish sub-step 2.5 (the isolated forward). They
  approved the "dead end" approach: a flick that leaves the current piece on
  its final touch, outside the shooting area, with no other piece within
  flick range of the ball, ranks below every other flick but is not
  rejected. The user then asked for the rules file and `MODULES.md` to be
  updated for it, which was done.
- **Q13 answered:** at kick-off all field pieces are outside the scoring
  areas, in formation (matches the rules already); during play a defending
  piece may go anywhere on the pitch. Follow-up Q24 is answered below.
- **Q14 answered:** each AI player will have traits, rated 0 to 1 (0 to 100
  shown), in the spirit of old FIFA team ratings. The first is
  **intelligence**. Skipping the block-flick is a smart decision ("do I need
  to move, or am I already in a good position?"): high intelligence favours
  it, low intelligence tends to always move. Follow-ups Q25 and Q27 are
  answered below.
- The user chose **step 3** as the next piece of work.
- **Player traits are a separate, later stage** (stage 6 below), after a full
  match works with **equal AI players**. Until then no traits, trait profile
  or per-team skill values are built. Tunable behaviour stays in named
  settings that a trait can drive later.
- **Q7 addition:** a high-intelligence player would try bank passes more
  (traits stage, T1; bank shots ruled out by Q31). No code change now; step 3 builds bank passes for equal
  players, only when no direct route survives, with that trigger as one named
  setting.
- **Q25 answered:** 0.0 to 1.0 in code, 0 to 100 on screen; skip probability
  equal to intelligence, seeded (traits stage); all players equal for now.
  Point 2 (which "good position" test) was settled by Q27 (no skip test
  needed until traits).
- **Q26 answered:** yes to a `risk` trait, at the traits stage (T2); step 3
  uses one fixed rule for longer moves.
- **Q24 answered:** in the training editor defenders may be placed anywhere
  (not overlapping another piece); player pieces never enter the net, only
  the ball (the physics already does this).
- **Q27 answered:** until traits exist, a defender **never chooses to skip**;
  it always makes a block-flick. The "good position" test moves to the traits
  stage.
- **Q28 answered:** if a piece already blocks, the defender blocks the next
  most useful route with a different piece; it does not move only when no
  legal block exists. The user wonders whether this should stay the standard
  even with traits (noted in T1, for the traits stage).
- At the user's request, `SUBBUTEO_SIM_RULES.md` was updated with Q13, Q24,
  Q27 and Q28 (player pieces never enter the net; defending pieces may go
  anywhere in play; equal AI players never skip and cover the next route) and
  a "Player traits" line under "Not yet implemented". `MODULES.md` needed no
  change.
- Confirmed with the user: step 4 starts with **two defenders** in training
  (D1, D2) against the three attacking pieces, as decided earlier.
- The user asked for a log of possible
  traits: written as "Player traits (later stage)" in `AI_QUERIES.md` (G1 to
  G4, T1 to T13, each to keep, change or remove at that stage).

Other decisions on 2026-11-24:

- Pause step 2 for now (superseded: resumed and closed on 2026-11-26).
- Keep the frame-time cap in the demo now; consider removing the planning pause
  later, at step 5 (options A to C recorded there).

## Planned work, in order

### 1. Simulation-verified planning (done)

Remaining ideas that were not done: share more of the planner's constants with
the simulation (the hand-tuned `/ 1.3`, `1.02`, `0.25` and `0.88` factors still
exist in the geometric planner but no longer decide whether a flick is used),
and a cheaper clone if decision time becomes a problem.

### 2. No-move fallback and wandering runs (done)

Approved by the user and implemented on 2026-11-24 (2.1 to 2.4, in
`sim_ai_verify.py` and `sim_turns.py`, 13 new tests) and 2026-11-26 (2.5, in
`sim_ai_verify.py`, 9 new tests). Harness results after each sub-step (home,
100 seeds from 0):

| Sub-step | Goal rate | Flicks per goal | no_plan | flick_limit | Decision ms (mean / p95 / max) |
|---|---|---|---|---|---|
| Before step 2 | 74% | 14.2 | 18 | 8 | 47 / 246 / 420 |
| 2.1 next-contact check | 86% | 14.1 | 5 | 9 | 45 / 245 / 399 |
| 2.2 backward passes as step back | 91% | 13.7 | 5 | 4 | 45 / 235 / 395 |
| 2.3 loop guard, purposeful step back | 91% | 13.5 | 6 | 3 | 60 / 270 / 574 |
| 2.4 goal-mouth progress in shooting area | 93% | 12.7 | 5 | 2 | 53 / 264 / 403 |
| 2.5 dead end, long reach, shot check | **98%** | **12.2** | 0 | 2 | 55 / 269 / 689 |

What was built:

- **2.1 Next-contact check.** `FlickOutcome.next_contact_available`, computed
  by `has_next_contact()`: after the simulated flick, at least one piece that
  may flick next (touches left, or the receiver, or the flicker after a pass)
  must have the ball within flick range (600 mm at full strength) on a straight
  path that no other piece blocks. Planned and sampled flicks without it are
  rejected, unless they score.
- **2.2 Step back.** `_rank_key` puts a flick that moves the ball more than
  `STEP_BACK_MM` (50 mm) back into `STEP_BACK_CATEGORY`, after every other
  planned flick.
- **2.3 Loop guard and purposeful step back.** `TurnController.ball_stops`
  records the ball position before each flick of the attack (cleared on
  `reset`) and is passed as `visited_ball_positions`. A flick ending within
  `REPEAT_RADIUS_MM` (8 mm) of one is a repeat and ranks last. Planned and
  sampled flicks share four levels (`LEVEL_GOAL`, `LEVEL_ADVANCE`,
  `LEVEL_STEP_BACK`, `LEVEL_REPEAT`); sampling runs when the best planned flick
  is below "advance", and the better level wins (planned on a tie).
  `FlickOutcome.forward_contact_available` (a next-contact piece behind the
  ball) is the second rank key, so a step back sets up a forward move.
- **2.4 Shooting-area progress.** When the ball starts inside the shooting
  area, `ball_progress_mm` is the reduction in distance to the goal-mouth
  center (`_ball_progress_mm`), so sliding the ball along the goal line toward
  the goal counts as progress.

- **2.5 Isolated forward (dead end).** Cause of the last five `no_plan`
  seeds (22, 24, 69, 77, 84): a lone piece far ahead, teammates more than
  600 mm (full flick range) from the ball, made two short planned advances
  (`BALL_ADVANCE_MM = 30`) and was left on its final touch outside the
  shooting area, unable to shoot or pass. Built in `sim_ai_verify.py`:
  - `FlickOutcome.dead_end`: the flick did not score or pass, the flicker will
    be on its final touch (only one piece can be partway through its touches,
    as the user confirmed), the ball is outside the shooting area, and no
    other team piece is within flick range of the ball (blocked or not). New
    lowest level `LEVEL_DEAD_END` (`DEAD_END_CATEGORY` for planned flicks,
    tier 4 for sampled), below a repeat. Ranked last, never rejected, so it
    cannot create a new `no_plan`.
  - `FlickOutcome.needs_shot_check`: the same, but with the ball inside the
    shooting area. `_ShotChecker` simulates the flick and plans the next one
    on the result; the flick keeps its rank only if that next touch is a
    verified goal, otherwise `_select` re-keys it as a dead end. At most
    `MAX_SHOT_CHECKS = 3` looks per decision (each is a full planning run;
    this is what raised the max decision time). Seed 84 needed this: touch 2
    reached the area beside the touchline, where no shot survived.
  - Long reach: when nothing better than a dead end exists, the sampled
    contact points are tried again at `LONG_SAMPLE_STRENGTHS = (0.5, 0.7,
    0.9)`; the usual sampled strengths top out at 3.5 x 0.1 for a piece
    touching the ball, too weak to carry it about 170 mm into the area (seed
    69).
  - `simulate_flick` now wraps `_run_flick`, which also returns the settled
    clone for the lookahead. `_within_flick_range` is shared with
    `has_next_contact`.
  - The touch-1 lookahead (planned as 2.5c) was not needed: all five seeds
    score.

Remaining failures at the end of step 2 (home): `flick_limit` 59, 91, slow
attacks stopped by the 30-flick cut-off. Resolved by step 3.3 (longer
advances): every seed now scores.

Design decisions in force (from Q17, Q21): fallback order is normal move, then
deliberate step back (then repeat, then dead end, as ranking levels), then
(from step 4) a block-flick style move that loses
possession; until step 4 the last stage is `no_plan`. No riskier-flick fallback
by default (a later per-team style). No repositioning without touching the
ball. The harness keeps its 30-flick cut-off, reported as `flick_limit`, as a
test stop only.

Notes: `_plan_piece_flick` still rejects any advance with
`plan.ball_target.x < ball_position.x`, and the advance waypoints are fixed
points near the opponent's goal.

### 3. Remove remaining hard-coded geometry (approved 2026-11-26; 3.0 to 3.4 done; 3.5 deferred to after step 4 (Q32 B); 3.6 replaced by a physics speed-up, done 2026-11-30 (Q33 B))

Results so far (100 seeds from 0, home):

| Sub-step | Pieces | Goal rate | Flicks per goal | flick_limit | Decision ms (mean / median / p95 / max) |
|---|---|---|---|---|---|
| 3.0 baseline (after step 2) | 3 | 98% | 12.2 | 2 | 55 / 12 / 269 / 689 |
| 3.0 baseline (after step 2) | 4 | 99% | 12.7 | 1 (seed 67) | 79 / 22 / 430 / 889 (CPU shared with tests) |
| 3.1 merge + 3.2 shot aims | 3 | 98% | 11.7 | 2 | 53 / 12 / 266 / 723 |
| 3.1 merge + 3.2 shot aims | 4 | 99% | 12.5 | 1 (seed 67) | 76 / 23 / 403 / 610 |
| 3.3 longer advances | 3 | **100%** | **5.5** | 0 | 62 / 38 / 295 / 407 |
| 3.3 longer advances | 4 | **100%** | **5.3** | 0 | 95 / 63 / 407 / 709 |
| 3.3, with 2 blockers | 3 | 100% | 5.8 | 0 | 118 / 66 / 571 / 837 |
| 3.3, with 2 blockers | 4 | 100% | 5.5 | 0 | 163 / 104 / 717 / 1222 |
| 3.4 bank passes | 3 | **100%** | **5.4** | 0 | 60 / 38 / 259 / 410 |
| 3.4 bank passes | 4 | **100%** | **5.4** | 0 | 89 / 64 / 321 / 597 |
| 3.4, with 2 blockers | 3 | 100% | 5.6 (8 of 564 decisions banked) | 0 | 111 / 65 / 527 / 810 |
| 3.4, with 2 blockers | 4 | 100% | 5.7 (13 of 566 decisions banked) | 0 | 150 / 102 / 609 / 1050 |

What was built:

- **3.4** (2026-11-27, bank passes only, Q31). In `sim_ai_brain.py`:
  `FlickPlan.bank`; `_ball_contact_plan` takes an optional
  `ball_launch_speed_mm_s`; `bank_bounce_point()` (mirror image at the
  target's wall distance / `WALL_RESTITUTION`; refuses opposite sides,
  bounces within `BANK_WALL_MARGIN_MM` = 20 mm of a corner, and goal-line
  bounces within the goal-area span plus that margin); `_bank_walls()`
  (both touchlines and the attacked goal line, never the own goal line);
  `_bank_pass_plans()` (launch speed covers both legs and the speed kept
  at the bounce; offered at `BANK_STRENGTH_FACTORS` = 0.9, 1.0, 1.15);
  `bank_pass_candidates()` (every piece with touches left to every
  teammate, mirrored per team, weakest first). `_mirror_plan` now uses
  `dataclasses.replace` so new fields carry over. In `sim_ai_verify.py`:
  `BANK_ONLY_WHEN_NO_DIRECT = True`, `MAX_BANK_CANDIDATES = 20`, and a
  bank stage in `plan_verified_team_flick` (parameter
  `bank_only_when_no_direct`) that runs when no planned entry has a
  category below `STEP_BACK_CATEGORY`, simulates the bank passes and adds
  them to the planned entries before `_select`. In `sim_scenarios.py`:
  `ScenarioSetup.blocker_positions`, `random_setup(..., blocker_count)`
  (separate `Random(f"blockers:{seed}")`, ahead of the ball up to
  `BLOCKER_MAX_X` = 0.92, at least `BLOCKER_MIN_BALL_GAP_MM` = 60 mm from
  it), opposing bodies in `build_world`, `run_batch(blocker_count=...)` and
  `--blockers`. 13 new tests (7 brain, 3 verify, 3 scenarios).
- Learned: a passer straight behind the ball cannot bank it sharply off a
  touchline (the contact angle is too oblique), so bank passes come from
  pieces diagonally behind the ball. The bank stage also runs when the best
  direct flick is only a step back, which is why the standard runs changed
  slightly (5.5 to 5.4, and 5.3 to 5.4 with four pieces). With two random
  blockers, bank passes are used in about 1.5 to 2.5% of decisions. The
  bank count came from a scratch script that wraps
  `sim_turns.plan_verified_team_flick`; the harness itself does not report
  it.

- **3.3** (2026-11-27, approved by the user the same day). In
  `sim_ai_brain.py`: `ADVANCE_DISTANCES_MM = (30, 60, 100)`,
  `MAX_ADVANCE_MM = 100` (the balanced limit; a later `risk` trait or style
  sets it, T2), `PROGRESS_STEP_MM = 10`. `_ball_advance_waypoints` places a
  target at each distance toward each progress area (deduplicated).
  `_piece_advance_plans` lists one piece's advances; `_advances_by_distance`
  keeps the weakest advance per distance, so team candidates offer up to
  three advances per piece, listed by progress (`progress_steps`, 10 mm
  steps capped at 100 mm) then strength. `plan_piece_flick` (single plan)
  still returns the weakest advance. `BALL_ADVANCE_MM = 30` remains for the
  setup-pass receiver check (`_angled_advance_waypoints`).
  `block_flick_cap(distance_mm)` gives the Q22 cap (20% to 60%, linear
  from 100 to 400 mm), for reuse by step 4. In `sim_ai_verify.py`:
  `FlickOutcome.exposed` from `is_exposed()` (the nearest next piece
  behind the ball, else the nearest next piece; exposed if any opposing
  field piece's base could slide onto the piece-to-ball segment within
  `_flick_reach_mm(block_flick_cap(...))`; it does not check that block's
  own legality). `_rank_key` and `_sampled_rank_key` are now (category,
  forward contact, near teammate, exposed, -progress steps, strength,
  travel), type `_RankKey`. 14 new tests (6 in `test_sim_ai_brain.py`, 8
  in `test_sim_ai_verify.py`).
- Learned: with progress before strength, advances run about 60 to 100 mm
  and flicks per goal halved; no seed hits the 30-flick cut-off any more,
  so the harness no longer separates small changes by `flick_limit`.
  Decisions simulate more candidates (median time up from 13 to 38 ms with
  3 pieces), but the 4-piece p95 is unchanged at about 400 ms.

- **3.1** `_ball_followup_plan` removed. `_plan_piece_flick` is the single
  shot / pass / advance decision; the setup-pass search calls it with
  `_angled_advance_waypoints()` (straight and 30 degrees either side,
  `BALL_ADVANCE_MM`), which reproduces the old follow-up behaviour exactly.
- **3.2** `_shot_plans()` aims at `SHOT_AIM_OFFSETS_MM` = 0, -20, 20, -38,
  38 mm across the goal mouth, `SHOT_AIM_DEPTH_MM` = 24 mm behind the goal
  line (the old `Vector2(1.02, 0.5)` is the 0 mm aim). 38 mm keeps the ball
  11 mm inside the posts. `plan_piece_flick` still returns the centre shot
  first; team candidates offer every aim, and simulation picks one that
  scores. 3 new tests (two in `test_sim_ai_brain.py`, one in
  `test_sim_ai_verify.py` with an opposing piece on the centre line).

Decided: **Q6** clear lanes are judged by simulation; **Q7** with **Q31**:
bank passes are proposed only when no direct pass survives simulation, and
there are no bank shots.
**Q29** answered: a standard **balanced** style for equal players
(possession and counter-attack styles later, with traits); the user is
concerned that a long advance lets a defender get between attacker and ball.
**Q30** answered: the balanced rule as proposed, "possession is key".
Ranking order: possession safety first (piece behind the ball, ball near a
teammate, and from step 4 not "exposed", that is no defending piece able to
block-flick into the gap between the next attacking piece and the ball
within its cap), then progress up to 100 mm, then lower strength. Built in
3.3; the rules text was updated to match on 2026-11-27.

Context from the user (2026-11-26, extended 2026-11-27): rectangular
obstacles exist only for the training test of flicking around large
obstacles; in a full match the only rectangular piece is the goalkeeper. So
3.5 is about treating real pieces as circles in the planner's pre-check
(see 3.5 and Q32).

Sub-steps approved by the user (each followed by the tests and both harness
runs, 3 and 4 pieces):

- 3.0 4-piece baseline: **done**.
- 3.1 Merge the duplicated shot / advance / pass logic: **done**.
- 3.2 Shot aim across the goal mouth: **done**.
- 3.3 **Longer advances: done 2026-11-27** (see "What was built"). Agreed
  design, as built:
  - Offer advances at several distances toward each target (for example 30,
    60 and 100 mm). `BALL_ADVANCE_MM` becomes the balanced limit, 100 mm, a
    named setting (a later style or `risk` trait sets it per team, T2).
    `_ball_advance_waypoints` aims at fixed areas near the goal; the
    advance must still not move the ball backward (`_plan_piece_flick`
    rejects `ball_target.x < ball_position.x`).
  - Ranking (`_rank_key` and `_sampled_rank_key` in `sim_ai_verify.py`, and
    the planner's own ordering): possession safety first (forward contact
    available, ball near a teammate, and "not exposed"), then more forward
    progress, then lower strength. Today the key is category, forward
    contact, near teammate, strength, travel, so progress must be inserted
    before strength.
  - "Exposed": some opposing piece could block-flick into the segment from
    the next attacking piece to the ball within its cap (Q22: 20% of a full
    flick within 100 mm of the ball, rising to 60% at 400 mm or more). With
    no opposing pieces in training or the harness it has no effect yet; test
    it with a static opposing piece.
  - Tests: a longer safe advance beats a short one; the 100 mm limit holds;
    an exposed advance ranks below an unexposed one.
  - Expected: fewer flicks per goal; seeds 59, 91 (3 pieces) and 67
    (4 pieces) finishing.
  - Afterwards tell the user that the rules' "prefer lower strength, then
    shorter travel" wording is out of date.
- 3.4 **Bank passes: done 2026-11-27** (Q7; **Q31: no bank shots**, bank passes
  allowed, accidental rebounds allowed). Original wording, now superseded
  for shots: only when no direct shot or pass survives
  simulation (trigger as one named setting, T1 may widen it later). Aim at
  the target's reflection in a touchline, or a goal line outside the mouth,
  with the target's distance from the wall divided by the 0.65 restitution;
  simulation confirms the path. The physics scales only the velocity
  component across the wall by `WALL_RESTITUTION` (`_reflect_velocity`), so
  the 1/0.65 mirror is exact apart from friction.
  Amended plan, approved and built 2026-11-27: `FlickPlan.bank` flag
  (action stays `pass`); `bank_pass_plans` in `sim_ai_brain.py` (bounce
  line offset by the ball radius, strength from the two legs with the
  speed lost at the bounce, offered at 0.9x, 1x and 1.15x); walls are the
  touchlines and the attacked goal line outside the goal-area span (never
  the team's own goal line, to avoid own goals); a bank stage in
  `plan_verified_team_flick` after the planned candidates, controlled by
  `BANK_ONLY_WHEN_NO_DIRECT = True`, run when nothing planned survives or
  the best planned flick is below advance level, capped at
  `MAX_BANK_CANDIDATES`; same ranking as other flicks. No bank shot code;
  a test confirms no planned shot is aimed off a wall. Harness: new
  `--blockers N` option (approved by the user for testing only, not
  needed in a full match) adds N static opposing pieces from a separate
  seeded generator, so `--blockers 0` reproduces today's results exactly.
- 3.5 **Circle obstacles, next.** User clarification (2026-11-27): in a full
  match the only rectangular piece is the goalkeeper; there are no static
  rectangles as in training. So in a match the planner's pre-check would
  otherwise see nothing but the goalkeeper, which makes 3.5 likely needed
  (lean toward building it; measure first with `--blockers` for a
  before/after figure). Scope: every outfield piece of both teams as a
  circle of its real radius; the goalkeeper as an axis-aligned rectangle
  (the existing `Obstacle` shape fits) at the goalkeeper stage, once Q11
  (thickness) is answered; training rectangles kept until training mode is
  retired.
  **Measured 2026-11-27** (scratch script wrapping
  `sim_turns.plan_verified_team_flick` and `sim_ai_verify.simulate_plan`,
  100 seeds from 0, home; a "piece rejection" is a planner suggestion
  rejected because the ball touched an opposing piece or the flicking piece
  touched a piece before the ball):

  | Pieces / blockers | Suggestions | Piece rejections | Decisions affected | Fell back (sampled or bank) after one | Flicks per goal |
  |---|---|---|---|---|---|
  | 3 / 0 | 2672 | 0 | 0 of 541 | 0 | 5.4 |
  | 3 / 2 | 2728 | 55 (2%)* | 24 of 564 | 2 | 5.6 |
  | 4 / 0 | 3260 | 0 | 0 of 541 | 0 | 5.4 |
  | 4 / 2 | 3361 | 109 (3%) | 40 of 566 (7%) | 9 (1.6%) | 5.7 |
  | 4 / 4 | 3423 | 207 (6%) | 75 of 593 (13%) | 15 (2.5%) | 5.9 |

  \* The 3-piece blocker run counted a piece that hit a blocker and never
  reached the ball as a miss, so it undercounts (the 4-piece rows use the
  corrected order). Goal rate 100% in every run. The 12-suggestion cap cut
  suggestions in 8 to 20 decisions per run, with or without blockers.
  Reading: the cost grows with the number of opposing pieces but is still
  small with static, randomly placed blockers; real defenders that stand in
  lanes on purpose and move will cost more, so these are a lower bound.
  Recommendation to the user: defer 3.5 to step 4 and re-measure with real
  defenders (Q32). Original note: treat real pieces as circles in the planner's
  pre-check (rectangles are only for the training test). May be dropped if
  simulation alone is enough with defenders.
- 3.6 Setup-pass search that scales: only receivers within flick range of
  the ball's new position, closest first, stop at a setup that leads to a
  shot. The search currently tries every receiver x 2 offsets x 12
  directions with a full follow-up plan each time. Check decision time with
  4 pieces (today p95 about 400 ms).
  **Measured 2026-11-30 on LAPTOP, before any code change** (scratch
  scripts wrapping `sim_ai_brain._ball_setup_plan` and cProfile; 4 pieces,
  100 seeds, one run at a time): decision time 70 / 47 / 287 / 529 ms (a
  clean LAPTOP figure; the run took 42 s). The setup search ran 69 times,
  11 ms each, 0.8 s in total: 2% of decision time. All of
  `_team_flick_candidates` is about 13%. About 85% is `simulate_flick`
  (about 20 ms per simulated flick), mostly `PhysicsWorld._step_once`:
  `_resolve_collision` runs for every pair of bodies on every substep and
  converts positions to mm each time (`position_mm`, custom `Vector2`).
  The sampled fallback (`_best_sampled_flick`) took about 0.76 s per call
  and a quarter of all decision time (8 calls in 30 seeds). Exact
  improvements found for 3.6, if built: compute each (offset, direction)
  setup flick once, not once per receiver; skip receivers that cannot
  reach the nudged ball (every receiver route goes through
  `_ball_contact_plan`, which fails above full strength, so the filter is
  exact); search 15 mm nudges first and skip the 30 mm ones once a 15 mm
  nudge leads to a shot, breaking ties in the old order. Not built (Q33
  B); worth revisiting for 11-a-side, where there are 10 receivers.
- **3.6 replaced by an exact physics speed-up: done 2026-11-30** (Q33 B).
  In `sim_physics.py`: `Vector2` is `@dataclass(frozen=True, slots=True)`;
  `_resolve_collision` computes the millimetre offset from raw floats and
  returns early when the bodies are at least their combined radii apart
  along either axis (the full distance would then also be too large), then
  uses the same arithmetic as before; new module function
  `_circles_overlap()` does the same for the ball-contact record in
  `_step_once`; `_step_once` skips moving and slowing bodies whose velocity
  is exactly zero (neither would change them). Seeded results are
  bit-identical: a scratch fingerprint (outcome, flicks, simulated time,
  planned / sampled per seed for 30 seeds with 4 pieces and 2 blockers,
  plus every body's final state in a 22-piece world after 600 frames) was
  the same before and after, and all four harness runs match exactly.
  Speed on LAPTOP: those 30 scenarios 16.8 s to 6.3 s, the 22-piece world
  1.41 s to 0.36 s, tests 7.5 to 10 s down to about 3 s, 4-piece decision
  time 70 / 47 / 287 / 529 ms to 34 / 24 / 100 / 225 ms. 5 new tests in
  `test_sim_physics.py` (`FastCollisionTests`: overlap check against a
  plain distance test, diagonal near miss, resting overlapping pieces still
  separated, resting body unchanged, and the collision response against a
  copy of the original formula on 300 random pairs, compared exactly).
  After the change, profiling shows simulation and the planner's
  `_segment_is_clear` path checks as the main remaining costs; the sampled
  fallback still makes the max decision times.
- Deferred unless needed: carrying plan intent across turns (for example
  "this setup is for piece 3"), so a later plan does not undo a setup.

### 4. Defenders (approved 2026-11-30; closed 2026-12-01)

**Plan proposed and approved 2026-11-30.** Q35 to
Q39 answered (defaults). Q34: SANDBOX, MOVEMENT (today's training mode
renamed, keeps the BALL switch) and ATTACK VS DEFENCE (defender drill
only: three attackers and the ball against D1 and D2). Advice given in
session and adopted unless the user objects: a basic ATTACK VS DEFENCE
mode right after 4.4 (polish stays in 4.7); D1 and D2 start on the 2-2
defender line, (0.80, 0.33) and (0.80, 0.67) in home attacking
coordinates, draggable; harness defenders use those spots with a small
seeded variation; attacker and defender decision times reported
separately.
Sub-steps, each followed by the tests and both standard harness runs (the
blocker runs too where routes change):

- 4.1 Ordered contact log in `sim_physics.py`: each step records contacts
  in order (sub-step, bodies, kind), same-sub-step ties put a defending
  piece's touch first (Q12). Recording only; results unchanged.
- 4.2 Fouls as rulings: the controller rules illegal contact and teammate
  contact before the ball, and smashing (2+ defending pieces in their half
  displaced 5 mm or more, Q16; shot exemption Q37), each a possession
  change; the verifier also rejects smashing candidates.
- 4.3 `sim_ai_defence.py`, headless and direction-aware: routes in order
  (shot line when the ball is within 280 mm + margin of goal, Q38; pass
  lanes to attackers other than the last toucher, nearest first, Q39);
  skip routes already blocked (Q28); per route, spots along the line;
  the piece closest to the ball that reaches a spot within
  `block_flick_cap`, checked by simulating the block-flick on a clone (no
  contact with the ball or an attacking piece). No legal block: no move.
- 4.4 Response window in `TurnController`: after the attack settles with
  possession kept, the defender plans and makes one block-flick, resolved
  to rest and validated from the contact log; illegal: restore the board
  (Q36), reset all attacking touch counts, back to the attacker. New
  events; decision time recorded (Q35).
- 4.5 Stuck attacker: when no flick survives, the same planner makes a
  block-flick style move for the attacker, then possession changes
  (replaces `no_plan` where opponents exist).
- 4.6 Harness `--defenders N` (real defending pieces that block-flick,
  seeded placement in the defending half); reports blocks, fouls, illegal
  blocks and defender decision time; re-measure the planner's piece
  rejections (Q32 B, decides 3.5).
- 4.7 Demo: modes renamed and the new defender mode (Q34), two draggable
  defenders D1 and D2 in away colours, window and outcome messages,
  counters for goals, blocks, misses and fouls.
- 4.8 Tuning from harness figures; tell the user which docs need updating.

The user approved the plan with the advice on 2026-11-30. Progress:

- **4.1 done.** `sim_physics.ContactEvent` (time, two body ids, kind
  `"ball"` / `"piece"`, `involves()`, `other()`); `PhysicsWorld.contact_log`
  (cleared each `step()`, like the contact sets) and `PhysicsWorld.time_s`
  (running clock); both copied by `clone()`. Same-sub-step contacts are
  stable-sorted so a contact involving a piece of a team other than
  `last_flick_team` comes first (Q12). Results unchanged (fingerprint and
  both standard runs identical). 5 tests (`ContactLogTests`).
- **4.2 done.** New `sim_fouls.py`: `FoulTracker(world, piece_id, is_shot,
  ball_already_touched)`, `observe(world)` after each step reads the
  contact log (first contact of the flicker that is not the ball is
  `illegal_contact` or `teammate_contact`), `ruling(world, goal=)` adds
  `smashing` (`SMASH_DISPLACEMENT_MM` = 5, `SMASH_MIN_PIECES` = 2, movable
  defending field pieces that started strictly inside their own half;
  exempt for planned shots and goals, Q37). `sim_ai_verify`: `_run_flick`
  uses the tracker; `FlickOutcome.smashing`; `keeps_possession` excludes
  it; `simulate_flick(..., is_shot=)`, set from `plan.action` by
  `simulate_plan` and `_ShotChecker`. `sim_turns`: new loss reasons
  `illegal_contact`, `teammate_contact`, `smashing`, ruled at settle before
  the missed-flick check; the demo shows them. 17 tests
  (`test_sim_fouls.py` 12, `test_sim_turns.py` 4, `test_sim_ai_verify.py`
  1). Harness: one decision fewer in every run (seed 48, 6 to 5
  flicks): its old first flick clipped teammate home-3 just before the
  ball within one 1/60 s frame, which the old per-frame check missed and
  the ordered log now rules a teammate-contact foul. New figures: 540
  decisions (486 / 54) 3 pieces; 540 (499 / 41) 4 pieces; 563 (501 / 62)
  and 565 (518 / 47) with 2 blockers; goal rates and flicks per goal
  unchanged (100%, 5.4 / 5.4 / 5.6 / 5.7). Known gap: a goal is not
  checked for a contact foul (the controller returns on the goal before
  ruling); the verifier never chooses such a flick.
- **4.3 done.** New `sim_ai_defence.py`: `BlockRoute`, `BlockPlan`,
  `BlockOutcome`; `defender_routes()` (shot line first when the ball is
  within 280 + `SHOT_LINE_MARGIN_MM` = 100 mm of the defended goal line,
  otherwise last; pass lanes to every attacking field piece except the
  last toucher, nearest first), `approach_routes()` (stuck attacker:
  lanes from the ball to each opponent), `piece_blocks_route()` (centre
  within piece + ball radius of the segment, not at its ends),
  `plan_block_flick()` (pieces already blocking a route are kept and that
  route skipped; movers closest to the ball first; spots every
  `BLOCK_SPOT_SPACING_MM` = 25 mm along the route, the
  `MAX_SPOTS_PER_PIECE` = 4 cheapest within `block_flick_cap` and with a
  clear straight path; each simulated, legal if no contact involves the
  ball or a protected piece, used only if the piece ends across the
  route; at most `MAX_BLOCK_SIMULATIONS` = 40), `plan_defender_block()`,
  `plan_stuck_attacker_move()`, `simulate_block_flick()`,
  `apply_block_flick()`. 13 tests. Seen while trying it: with the cap's
  starting figures a piece within 100 mm of the ball moves at most about
  24 mm, so with the ball near goal and both drill defenders within
  about 200 mm of it, often no block can reach the shot line (cap tuning
  is part of 4.8). A plan takes about 1 to 2 ms.
- **4.4 and 4.5 done.** `sim_physics`: `WorldSnapshot` and
  `PhysicsWorld.snapshot()` / `restore(snapshot, include_bodies=True)`
  (bodies, possession, last flick team, shot start, net state, scores;
  `include_bodies=False` puts back only the possession and flick state).
  `sim_turns`: `RESPONSE_WINDOW_SECONDS` = 0.10 (constructor
  `response_window_seconds`, not enforced on planning time, Q35);
  constructor `defender_responds` (default `True`); `defending_pieces()`;
  `block_stats` (`DecisionStats`); events `block_flick`, `block_illegal`,
  `block_none`, `stuck_move` and `TurnEvent.block`; loss reason `stuck`.
  After every attacking flick that keeps possession, if the defence is
  active (responds and has field pieces), the window passes, the defender
  plans (`plan_defender_block`, last toucher = `active_piece_id`) and its
  block-flick is applied with a snapshot; while it moves, any contact
  involving the ball or an attacking piece marks it illegal; once settled,
  legal: possession state restored without bodies; illegal: everything
  restored and all attacking touch counts reset (Q36); then the usual
  flick delay. Goals are ignored while a block moves. Stuck attacker (no
  verified flick and the defence active): `plan_stuck_attacker_move`,
  then on settle possession is lost with reason `stuck`; with no legal
  move, lost at once. Without opponents, still `no_plan`. 8 tests
  (6 controller, 2 snapshot).
- **4.6 done.** `sim_scenarios`: `DEFENDER_SPOTS` (2-2 spots in the
  attacking frame: (0.80, 0.33), (0.80, 0.67), then (0.55, 0.33),
  (0.55, 0.67)), `DEFENDER_JITTER_MM` = 20 (separate generator
  `defenders:{seed}`; jitter widens by 5 mm until clear),
  `ScenarioSetup.defender_positions`, ids `{opponent}-d{n}`,
  `random_setup(..., defender_count)`, `run_batch(defender_count=)`,
  `--defenders N` (0 to 4); `run_scenario` sets `defender_responds` only
  when defenders exist, so `--blockers` stay static (with defenders,
  blockers respond too). Results gain block counts and defender times;
  the report adds "Defender responses" and "Defender decision ms". 4
  tests. Standard and blocker runs unchanged from the 4.2 figures.
- **Basic ATTACK VS DEFENCE demo done** (ahead of 4.7, as agreed):
  menu SANDBOX / MOVEMENT / ATTACK VS DEFENCE (`ATTACK_DEFENCE_MODE`,
  `EDITOR_MODES`); the new mode reuses the editor with the ball always on
  (`_create_defence_world`, D1 and D2 in away colours at
  `DEFAULT_DEFENDER_POSITIONS`, draggable; BALL button refused);
  MOVEMENT keeps its own BALL state (`movement_ball_enabled`); messages
  for the new events and reasons. Checked headlessly only (smoke script),
  not in a window. Counters and polish remain for 4.7.

**Defender results (2026-11-30, LAPTOP, 100 seeds from 0, home; cap as
decided, 20% to 60%):**

| Attackers v defenders | Goals | Flicks per goal | Failures | Defender responses: blocks / none | Attacker ms mean / p95 | Planner piece rejections | Decisions fell back |
|---|---|---|---|---|---|---|---|
| 3 v 2 | 92% | 5.8 | 8 `stuck` | 130 / 350 of 480 | 39 / 143 | 11.7% | 4.7% |
| 4 v 2 | 97% | 5.8 | 3 `stuck` | 132 / 350 of 482 | 42 / 154 | 12.4% | 3.6% |
| 4 v 4 | 91% | 6.0 | 9 `stuck` | 315 / 180 of 495 | 72 / 260 | 24.6% | 8.2% |

No illegal blocks (each is simulated first). Defender decisions take a
median of 0 to 1 ms. Every failure is a stuck attacker. With two
defenders, 73% of responses find no legal block: the cap (Q22 figures)
lets a piece within 100 mm of the ball move only about 24 mm and one
at 400 mm about 216 mm, and from the 2-2 spots the routes are usually
further away; in the demo's default drill the defenders found no block
in a whole attack. Raised with the user as Q40. Q32 re-measure: piece
rejections are above the 10% mark in every case and fall-backs above 5%
with four defenders, so by the agreed test 3.5 is now due (Q41).

Cap comparison (scratch script patching `BLOCK_CAP_NEAR` / `_FAR`; same
seeds): 30% to 70% gives 73% goals (3 v 2) and 67% (4 v 4); 40% to 80%
gives 61% and 63% (one `flick_limit`); blocks rise to 48 to 87% of
responses; all failures `stuck`, no illegal blocks. Details in Q40.
Answers the same day: **Q40** keep the 20% to 60% cap for now, compare
again after 3.5; **Q41** build 3.5 now, then rerun the defender figures
and the cap comparison. The user also asked for the obstacle buttons
(RECT, DUMMY X, DUMMY Y, and the TARGET / GOAL and BALL buttons that do
nothing there) to be removed from ATTACK VS DEFENCE. Then 4.7 (counters,
polish) and 4.8 (tuning). Next free question number: Q49 (Q42 to Q48
asked 2026-12-01).

- **Demo buttons done:** `_training_button_rects(field, defence)` and
  `_draw_training_buttons(..., defence=)` give ATTACK VS DEFENCE only MENU,
  START and RESET; MOVEMENT keeps all its buttons. Checked headlessly.
- **3.5 done (2026-11-30, Q41).** `sim_ai_brain.CircleObstacle` (centre,
  `radius_mm`, `body_id`; `contains(point, clearance)` in mm, clearance
  converted along the pitch width, so the planner's usual clearance adds
  the ball radius), `PlanObstacle = Obstacle | CircleObstacle` (planner
  type hints widened; `Scenario` keeps rectangles), `_mirror_obstacles`
  uses `dataclasses.replace` for both shapes, `opposing_piece_circles()`
  (opposing movable field pieces only: no teammates, as their approach
  is checked already and a ball reaching one is a pass; no goalkeepers
  until Q11; no dummies). `_segment_is_clear` checks circles exactly by
  segment distance (from the first 8 mm step on, like the rectangle
  samples, so a piece beside the start does not block a path away); a
  sampled version was 50% slower. `plan_verified_team_flick` adds the
  circles to the obstacles for planned, bank and sampled candidates (the
  shot checker gets the caller's list; it re-enters the verifier). The
  advance planner's detours (`choose_waypoint`) now route round them too.
  Tests: 6 brain (`CircleObstacleTests`), 2 new verify; the blocked-lane
  bank test now accepts a setup pass, which the planner finds once it sees
  the blocker (bank passes still checked separately). 208 tests pass.

**Results after 3.5 (LAPTOP, 100 seeds, one run at a time):**

| Run | Goals | Flicks per goal | Decisions (planned / sampled) | Attacker ms mean / p95 |
|---|---|---|---|---|
| 3 pieces | 100% | 5.4 | 540 (486 / 54), unchanged | 17 / 72 |
| 4 pieces | 100% | 5.4 | 540 (499 / 41), unchanged | 20 / 69 |
| 3 pieces, 2 blockers | 100% | 5.6 | 559 (500 / 59), was 563 | 24 / 100 |
| 4 pieces, 2 blockers | 100% | 5.8 (was 5.7) | 577 (532 / 45), was 565 | 30 / 104 |
| 3 v 2 defenders | 95% (was 92%) | 5.8 | 580; 5 `stuck` | 24 / 100 (was 39 / 143) |
| 4 v 2 defenders | 97% (same) | 5.7 | 570; 3 `stuck` | 30 / 106 (was 42 / 154) |
| 4 v 4 defenders | 88% (was 91%) | 5.7 | 570; 12 `stuck` | 45 / 168 (was 72 / 260) |

Planner piece rejections fell from 11.7 / 12.4 / 24.6% to 2.1 / 2.5 /
3.2%, and fall-backs from 4.7 / 3.6 / 8.2% to 0.2 / 0.2 / 0.5%. Cap
comparison rerun (Q40): 30% to 70% gives 67% goals (3 v 2 and 4 v 4);
40% to 80% gives 58% and 53%; all failures `stuck`, no illegal blocks.
3.5 does not change the picture, so the cap stays at 20% to 60% (Q40).
The remaining failures are all stuck attackers (no verified flick);
investigating them is part of 4.8.

- **4.7 done (2026-12-01, LAPTOP; plan approved by the user the same
  day).** `sim_turns.TurnController` gains two read-only properties:
  `response_window_open` (true while the 0.10 s window counts down) and
  `blocking_piece_id` (the piece whose block-flick or stuck move is still
  moving). `demo_ai_flick.py`: `DefenceCounters` dataclass (goals, blocked
  = ball hit a defender, missed, fouls, stuck, other; block-flicks, no
  block, illegal), counted only from controller events in ATTACK VS
  DEFENCE, kept across STARTs, cleared on RESET and on entering the mode;
  `_draw_defence_counters` draws them as chips with fixed-width values on
  the second button row (empty in that mode), shrinking the font to fit;
  the hint shows "Defender response window: 0.xxs" while it is open; the
  piece that block-flicked gets a white outer ring (`blocking=` on
  `_draw_training_player`), kept from the `block_flick` event until the
  next attacking flick, and the stuck attacker's moving piece is ringed
  too. MOVEMENT and SANDBOX unchanged. Tests: 1 in `test_sim_turns.py`,
  new `test_demo_ai_flick.py` (3) for the counters; 212 pass. Checked
  headlessly (scratch scripts driving `main()` with scripted clicks and
  saving screenshots); not yet seen in a window by the user.
- **4.8 part 1, Q42 B closing move built (2026-12-01), pending the
  user's decision to keep it.** `sim_ai_defence`: `BlockPlan.closing`;
  helpers `_protected_ids`, `_open_routes` (shared with
  `plan_block_flick`), `_capped_step` (furthest point toward a spot
  within the cap, by bisection); `plan_closing_move()` (open routes, shot
  line first, then pass lanes; every piece not already blocking aims at
  its `CLOSING_SPOTS_PER_PIECE` = 3 nearest blocking spots, as far as its
  cap allows; simulated, legal, and at least `MIN_CLOSING_GAIN_MM` = 10
  mm nearer the route; nearest end to the route wins, ties to the piece
  nearer the ball; first route with a candidate used; at most
  `MAX_CLOSING_SIMULATIONS` = 16). `plan_defender_block` falls back to it;
  the stuck attacker's move does not. `sim_scenarios`:
  `ScenarioResult.closing_moves`, `BatchSummary.closing_moves`; `blocks`
  now excludes closing moves; report line "blocks, closing in, illegal,
  no move". Demo: CLOSING IN counter, NO MOVE (was NO BLOCK), message
  "Defender D1 closes in on the shot line (n%)". Tests: 4 new in
  `test_sim_ai_defence.py` (one old test split), the harness sum, the
  demo counter; 216 pass. Results (LAPTOP, 100 seeds, home):

  | Run | Goals (before) | Flicks per goal | Stuck | Responses: blocks / closing / no move (before: blocks / no move) |
  |---|---|---|---|---|
  | 3 v 2 | 90% (95%) | 6.1 (5.8) | 10 | 172 / 307 / 41 of 520 (125 / 355 of 480) |
  | 4 v 2 | 95% (97%) | 6.0 (5.7) | 5 | 164 / 274 / 72 of 510 (130 / 340 of 470) |
  | 4 v 4 | 83% (88%) | 5.9 (5.7) | 17 | 296 / 184 / 3 of 483 (291 / 179 of 470) |

  No illegal blocks. Defender decision time median 3 to 4 ms, max 71 ms.
  Every failure is still a stuck attacker. The default demo drill: the
  defenders close in at all three responses and the attack still scores.
  Standard runs unchanged (100%, 5.4, 540 (486 / 54) and 540 (499 / 41)).
  Breakdown (scratch `who_blocks.py`): full shot-line blocks barely
  rise, 4 v 2 85 to 89, 4 v 4 66 (deep pair 65 before); closing moves
  split about evenly between the shot line (141 in 4 v 2) and pass lanes
  (133), the latter when no shot-line closing move gains 10 mm. So the
  defenders now nearly always move, and full blocks rise mainly on pass
  lanes (3 v 2 125 to 172), but shots are still rarely blocked. Asked the
  user whether to keep it (Q43): **kept (A)**.
- **4.8 part 2, stuck attackers traced (2026-12-01), report only.**
  Scratch `trace_stuck.py PIECES DEFENDERS [seeds]` wraps
  `sim_turns.plan_verified_team_flick`, clones the world when it returns
  `None`, and prints each attacker's touches, gap, behind/ahead and
  straight access (spent / out of range / blocked by which body / clear),
  the defenders, the last four moves, and the rejection reason of every
  planned and sampled candidate. With the closing move: 3 v 2 stuck seeds
  2, 28, 33, 42, 45, 58, 78, 81, 84, 90; 4 v 4 seeds 1, 6, 19, 22, 27,
  45, 47, 66, 69, 83, 84, 85, 87, 89, 90, 98, 99. Findings: in 25 of 27
  there were no candidates at all (every piece with touches left out of
  600 mm range or with a defender or teammate in its straight path); in
  21 of 27 the ball holder had just used its third touch (7 of them a
  setup pass) and the defender then blocked the one or two remaining
  lanes; closing moves were among the last moves in 6. Seed 2 (3 v 2):
  ball pinned at the goal line inside the goal-area span, every flick
  transfers possession. No planner gap. The "exposed" rank only checks
  the nearest next piece and is a preference. Asked **Q44** (anticipate
  the defender's reply on a final touch; suggested A, measure first).
- **4.8 part 3, Q44 defender lookahead built and kept (2026-12-01); step
  4 closed.** `sim_ai_verify`: `ANTICIPATE_DEFENDER_ON_FINAL_TOUCH = True`,
  `MAX_DEFENDER_CHECKS = 4`, `FlickOutcome.final_touch` (no goal, no
  receiver, touches used up), `_ShotChecker.cut_off()` (re-simulates the
  flick, plays `plan_defender_block` with the new
  `sim_ai_defence.play_block_flick()`, then `has_next_contact` for the
  other pieces with touches left; false when off, out of budget, no
  defending field pieces, no legal move or an illegal move), `_select`
  re-keys a cut-off flick as a dead end, `plan_verified_team_flick(...,
  anticipate_defender=)`. 5 tests (`DefenderLookaheadTests`); 221 pass.
  Results (before, with the closing move → after): 3 v 2 90% → 95%, 10 →
  5 stuck, 6.1 → 6.4 flicks per goal; 4 v 2 95% → 98%, 5 → 2; 4 v 4 83% →
  90%, 17 → 10; decision times unchanged; standard runs unchanged.
  Static `--blockers` are opposing field pieces, so the check runs
  against them too (they never respond): 559 → 556 and 577 → 578
  decisions, still 100%. Kept, with the rules and `MODULES.md` updated,
  because the user asked to bring step 4 to a close; the user can still
  ask for it to be switched off. The remaining stuck seeds were not
  traced again.
- **Docs updated at the user's request (2026-11-30)** for 3.5 and 4.1 to
  4.6 and the demo modes. `SUBBUTEO_SIM_RULES.md`: decided rules added in
  place (Q36 every piece and the ball put back after an illegal block; a
  "Decision time" bullet for Q35; Q37 shot definition under smashing; Q38
  380 mm under "Block shots"; Q39 "uncontrolled" under "Intercept
  passes"; "Engine state cycle" now says contacts are ordered by sub-step
  with the tie-break inside one); "Implementation status": new
  Implemented items "Fouls in play", "Defending", "Stuck attacker move",
  "Demo", planner circles under "Attacking AI", contact order and
  snapshots under "Physics", defender figures under "Scenario harness";
  "Not yet implemented" trimmed (goalkeeper, spin and curl, exact
  time-of-contact within a sub-step, traits, clear-lane anticipation,
  match flow, `no_plan` only without opponents). The shot line being
  blocked last away from goal is written as implementation status only,
  not as a rule. `MODULES.md`: dependency diagram, `sim_physics`
  (contact log, snapshots), `sim_ai_brain` (circles), `sim_ai_verify`
  (fouls, smashing, circles), new `sim_fouls.py` and `sim_ai_defence.py`
  sections, `sim_turns` (fouls, response window, stuck attacker, events),
  `sim_scenarios` (defenders, report, `--defenders`), the demo row, the
  tests table (with `test_sim_fouls.py` and `test_sim_ai_defence.py`),
  the flick flow and planned modules (defender planner removed).

New module (suggested name `sim_ai_defence.py`), headless, mirroring the
attacker planner and direction-aware.

Questions: Q6, Q12, Q13, Q14, Q15/Q22 and Q16 are answered (see "User
decisions"), as are Q24 (drill placement anywhere; pieces never enter the
net), Q27 (never skip until traits exist) and Q28 (if a piece already blocks,
block the next route with another piece; no move only when no legal block
exists). Q25 applies at the traits stage. No traits in step 4. Nothing open
blocks step 4.

Rules to implement (from `SUBBUTEO_SIM_RULES.md`):

- After the attack settles, the defender gets a 0.10 s response window to move
  **one** field piece with a block-flick, or skip.
- The block-flick must not touch the ball or an attacking piece. An illegal
  one is invalidated: restore the piece's position, reset **all** attacking
  field-piece touch counts to 0, and return play to the attacker. This is not a
  possession change.
- Priorities: (1) avoid illegal contact; (2) when the ball is in or near the
  shooting area, place a piece on the line from the ball to the goal-mouth
  centre; (3) otherwise place a piece between the ball and the nearest
  uncontrolled attacking piece. Never skip by choice (Q27). If a piece
  already blocks the chosen route, block the next most useful route with a
  different piece; no move only when no legal block exists (Q28).
- Strength cap grows with the piece's distance from the ball (Q22: 20% within
  100 mm rising to 60% at 400 mm or more). Choose the defending piece closest
  to the ball that can reach a legal blocking spot, reusing
  `waypoint_flick_strength` and `choose_waypoint`.
- The same block-flick planner gives a stuck attacker its last-resort move
  (Q21): obstruct the opponent's next move, then possession changes. This
  replaces the `no_plan` outcome in a match.
- Smashing foul: a defender counts as displaced if it ends 5 mm or more from
  its start (Q16). Same-instant events: a defending touch wins (Q12).

Required engine changes:

- `PhysicsWorld.last_ball_contacts` is an unordered set, and
  `last_piece_contacts` is also per step. Add an ordered contact log (which
  body the flicking piece or ball touched first, and when). This is also the
  placeholder for time-of-contact ordering (Q3, tie-break Q12). The verifier
  already detects "flicker hit a piece before the ball" at step granularity
  using `last_piece_contacts`; reuse that for fouls in play.
- Detect outcomes: ball hits a defender (block, possession transfers); flicking
  piece touches a defender or teammate before the ball (foul, possession
  transfers); flick displaces two or more defenders in their half and is not a
  shot (smashing foul). Currently only `opponent_contact`, a missed flick and a
  possession transfer are handled in `sim_turns.py`, and `sim_ai_verify.py`
  only uses the foul checks to reject its own candidates.
- The verifier clones the world, so it already sees defender pieces as bodies.
  Defenders make shots and passes verify correctly without extra geometry, as
  long as they are real bodies in the world and not only `Obstacle`s. Moving
  dummies in the demo are static in a clone.
- Extend `TurnController` with the response window and block-flick validation.
  The 0.10 s window is decision time; resolve the capped flick to rest before
  the next attack.
- Training UI (`demo_ai_flick.py`): two draggable defenders in away colours with
  D1 and D2 labels, window timer and outcome messages, counters for goals,
  blocks, misses and fouls, and an `Obstacle`-style hand-off so the attacker's
  planner sees defenders (or, if Q32 is answered A or later built under B,
  the circle obstacles from 3.5 instead). After the defenders work,
  re-measure the planner's piece rejections as in 3.5 if Q32 is B.
- `_training_player_pieces` in the demo filters by `TRAINING_PIECE_NUMBERS`;
  split attackers and defenders by team.

Suggested sub-order: defenders as static bodies and obstacles, then the ordered
contact log and foul outcomes, then defender target selection with no movement,
then block-flick execution and validation, then the stuck-attacker move, then
the turn cycle and UI, then tuning with harness metrics.

Tests to add: each outcome including contact order, an illegal block being
reverted, the touch-count reset, defender selection and placement, the skip
case, the stuck-attacker move, and an attacker-versus-two-defenders scenario in
the harness.

### 5. Toward a full match

Decided: even Y spacing (Q10), real-time clock including planning time (Q18),
5-a-side (Q19) in a 2-2 for both teams (Q23), no flick limit (Q17), and a stuck
attacker makes a block-flick move then loses possession (Q21). The goalkeeper
stage depends on **Q11** (collision thickness, 6 mm or 8 mm), still open.

**Plan updated 2026-12-01 (step 4 closed; awaiting the user's
approval).** Order: 5.1 to 5.4 build a playable match with equal AI
players and no goalkeeper; 5.5 adds the goalkeeper; 5.6 fine-tunes the
balance against Q45 (2 to 8 goals per 30-minute match); then stage 6,
traits. Each sub-step is followed by the tests and the standard harness
runs, and reported before the next.

- **5.1 Match flow, headless (`sim_match.py`, new).** A `Match` object
  that owns two teams of four field pieces in the 2-2 formation
  (`Y = k / (n + 1)`, each in its own attacking frame), the score, the
  half (1 or 2) and the match clock, and drives one `TurnController`
  with `hand_over_on_loss=True`. Kick-off: ball on the centre spot,
  every piece on its formation spot (all outside both shooting areas and
  the defending side outside the centre circle; the 2-2 forward spots at
  X 0.45 are already about 149 mm from the centre spot, outside the 120
  mm circle). Defaults (conventional, to confirm): home kicks off the
  first half, away the second; after a goal the team that conceded kicks
  off; teams change ends at half time. Events: kick-off, goal, half
  time, full time, plus the controller's. Tests: formation spots and
  mirroring, kick-off legality, hand-over on loss, the score and restart
  after a goal, half time and full time from the clock, ends changing.
- **5.2 Match harness (`sim_scenarios.py` or a small `sim_match` command
  line).** Seeded headless matches reporting the score, goals per match,
  attacks, possession changes, how attacks end (goal, blocked, missed,
  fouls, stuck), defender responses and decision times. Option for
  shorter halves (for example `--half-minutes 3`) so runs stay quick;
  a full 30-minute match may take tens of seconds. How the clock counts
  thinking time here is **Q46**. Without a goalkeeper, scores will be far
  above the Q45 target; 5.2 records a baseline, it is not judged yet.
- **5.3 Match view (`demo_match.py`, new).** Pitch, score bug with team
  names and colours, the timer from match state, pieces in team colours,
  messages for goals, half time and full time; a start / pause control.
  Draws only; all rules stay in `sim_match.py`.
- **5.4 Remove the planning pause** in the match view (option B below:
  plan in a background thread; the clock runs on real time, Q18). The
  harness keeps synchronous planning.
- **5.5 Goalkeeper** (needs **Q11**, thickness 6 or 8 mm): rectangular
  collision, movement along the goal area, the three-touch rule (Q4),
  its saves, and the planner seeing it.
- **5.6 Fine-tuning** against Q45, with full teams and the goalkeeper:
  the block-flick cap (Q40; user, 2026-12-01: defenders "don't move very
  far sometimes, a heavier touch might have helped"), shot-line blocking
  near goal, the closing-move gain, the Q44 check budget, the flick
  delay. The figures to judge by: goals per match first, then how
  attacks end.
- **The demo (`demo_ai_flick.py`)** stays as the test bench; earlier
  notes said to retire the training mode once a match exists. Suggest
  keeping SANDBOX, MOVEMENT and ATTACK VS DEFENCE, since they reproduce
  single situations a match cannot; the user decides.
- `TurnController` with `hand_over_on_loss=True` already supports alternating
  attacks; the demo does not use it.
- Add match flow in a new module (for example `sim_match.py`): kick-off at the
  start of each half and after goals, the 2-2 formation with
  `Y = k / (n + 1)` spacing, the 15-minute real-time halves and match clock,
  scores, and restarts. Render with `sim_pitch.py` and `sim_scorebug.py`,
  which already follow the design standard.
- **Remove the planning pause** (user asked for this to be recorded here, to
  consider later). Today verified planning runs on the main loop and can take
  up to about 0.4 s; the demo caps simulated time per frame
  (`MAX_FRAME_SECONDS = 1/30`), so the picture pauses while the AI thinks and
  the flick then plays smoothly. Options:
  - **A. Plan during the wait.** The controller plans as soon as play settles,
    while nothing moves, stores the plan, and launches it when the 1 s delay
    ends. The freeze still happens but while everything is at rest, so it is
    barely visible. Catch: the plan goes stale if the board changes during the
    wait (moving demo dummies; in a match, the defender's block-flick). Then
    re-check it with one simulation (about 10 to 30 ms) and re-plan fully only
    if it fails. About 30 to 50 lines in `sim_turns.py` plus tests; harness
    unaffected. Suits training; does not help a match, because the attacker
    can only plan after the defender's block-flick.
  - **B. Plan in the background.** The controller hands a cloned world to a
    worker and polls each frame; the drawing loop stays at 60 fps throughout,
    and the flick launches when the plan is ready and any wait or defender
    window is over. Thread version: simple, but Python's GIL means planning
    shares time with drawing, so it slows (perhaps 0.5 to 0.8 s) while
    animation stays smooth. Process version (a persistent
    `ProcessPoolExecutor`): full speed on a second core, but the world must be
    copied across and Windows has a start-up cost. The harness keeps synchronous
    planning so results stay reproducible. The match clock (Q18, real time)
    must run on uncapped real time, separate from the capped physics step, so
    thinking time costs match time as a real opponent's would. About 150 lines
    plus careful timing tests. **Recommended for the match**, starting with the
    thread version and moving to a process only if planning becomes too slow.
  - **C. Make planning faster.** Simulate fewer candidates, stop earlier once
    a good flick is found, or make `PhysicsWorld.clone()` cheaper. Shortens the
    pause but never removes it; worth doing alongside A or B.
- Goalkeeper behaviour (rectangular collision, touch rules) is 5.5 above.

### 6. Player traits (after the full match)

Decided by the user on 2026-11-26: traits are a fine-tuning stage for realism
and depth, built only once a full match works with equal AI players. The
candidate list is the "Player traits (later stage)" section of
`AI_QUERIES.md` (G1 to G4 general questions, T1 to T13 traits). Start the
stage by going through that list with the user, keeping, changing or removing
each item. Decided so far: 0.0 to 1.0 in code, 0 to 100 on screen (Q25);
defender skip probability equal to intelligence, seeded (Q25); more bank
passes with higher intelligence (Q7; widen `BANK_ONLY_WHEN_NO_DIRECT`; no
bank shots, Q31); a `risk` trait (Q26, driving `MAX_ADVANCE_MM`).

## Open questions for the user

`AI_QUERIES.md` is the single list of questions and the place where the user
records answers. Do not keep a second list here. Read it at the start of every
session, because the user may have answered questions since this file was
written, and an answer there overrides any default or assumption in this file.

Open as of 2026-11-30 (see the status table at the top of `AI_QUERIES.md`):

| ID | Topic | Needed for |
|---|---|---|
| Q11 | Goalkeeper collision thickness | Goalkeeper stage |
| Q20 | Numeric rule for a setup pass (optional) | Nothing blocked |
| Q46 | How the match harness counts thinking time | Step 5.2 |
| Q47 | Keep the demo modes once a match exists | Step 5.3 |
| Q48 | Kick-off conventions | Step 5.1 |
| G1 to G4, T1 to T13 | Player traits log | Traits stage (6) |

All others (Q1 to Q10, Q12 to Q19, Q21 to Q45) are answered and recorded
in "User decisions already made" above or in earlier sessions.

If a question comes up that is not in `AI_QUERIES.md`, add it there (next free
number, Q49 at the time of writing; trait ideas go in the traits log as T14
onward; suggested default; `**Your response: TBD**`
line; and a row in its status table), and also ask in the session if it blocks
the current task. Never change a response the user has written.

## Known issues and notes

- (2026-12-01) **ATTACK VS DEFENCE seen in a window by the user:** ring,
  counters and messages confirmed. Defenders close in but sometimes move
  only a little (the cap); left for fine-tuning. The response-window
  message lasts 0.10 s (about six frames), so it is only a flash.
- (2026-11-30, updated 2026-12-01) **Stuck attackers** are the only
  failures with defenders (5 of 100 for 3 v 2, 2 for 4 v 2, 10 for 4 v
  4 after Q44). Traced on 2026-12-01 (before Q44): no planner gap; most
  followed a final touch and a defender block across the last lane. The
  remaining ones were not traced again; scratch `trace_stuck.py` does it.
- (2026-12-01) The Q44 lookahead also runs against the harness's static
  `--blockers`, which never respond; harmless (still 100%).
- (2026-11-30) A goal is not checked for a contact foul: the controller
  returns on the goal before ruling. The verifier never chooses such a
  flick, so it only matters for unverified flicks.
- (2026-11-30) In the harness, `--blockers` stay static only without
  defenders; with `--defenders` too, blockers block-flick as well.
- (2026-11-30) Code written this session was not linted.

- **Animation (from `USER_NOTES.md`), fixed but not seen by the user yet:**
  pieces jumped instead of moving smoothly. Cause: verified planning runs
  inside `controller.update()` on the demo's main loop and takes up to about
  0.4 s; the next `clock.tick(60)` returned that whole stall as `elapsed`, and
  the world stepped through it in one frame just as the flick launched
  (measured headlessly: 130 to 234 mm in one frame against about 20 mm
  normally). Fix: `elapsed = min(clock.tick(60) / 1000.0, MAX_FRAME_SECONDS)`
  with `MAX_FRAME_SECONDS = 1.0 / 30.0` in `demo_ai_flick.py`; measured with
  the cap, the largest per-frame move is about 30 mm. The picture now pauses
  briefly during planning; removing the pause is recorded under step 5. The
  user has noted to check the fix in the real window themselves, and can then
  clear `USER_NOTES.md`.
- (2026-11-28) `__pycache__/*.pyc` files are no longer tracked: a
  `.gitignore` (`__pycache__/`, `*.pyc`) was added and the 18 files were
  untracked with `git rm -r --cached` (staged; the user commits). On the
  user's other machine, the first pull after that commit may need
  `git checkout -- __pycache__` first. The user works on two machines and
  always pulls from GitHub manually before a session.
- (2026-11-28, LAPTOP, fixed the same day) LAPTOP had a
  local `master` branch with no upstream (two old test commits merged
  with `origin/main`, differing only by `TEST-PUSH.txt`). The user
  switched to a local `main` tracking `origin/main` and deleted `master`;
  checked: `main` at `b236e14`, level with `origin/main`. Both machines
  now work on `main`.
- Pre-existing lint warnings: unused `radius_x` in `sim_physics.py`
  (`_resolve_net_boundaries`) and an unused `PITCH_WIDTH_MM` import in
  `test_sim_ai_brain.py`.
- The demo ends a run when possession is lost only after play settles.
- The simulated team in training is always HOME; `_new_turn_controller` in
  `demo_ai_flick.py` hard-codes it.
- The simulation runs a candidate at 1/60 s updates, while the demo's frame
  time varies (now capped at 1/30 s), so a real flick can differ slightly from
  its simulation. Over 100 scenarios no run lost possession after
  verification.
- Mirroring a scenario for the away team rounds positions slightly, so long
  sequences diverge from the home result; compare only the first few flicks.
- `SCENARIO_NOTES.md` is no longer in the folder, so its old "Remove goal kick
  restart pending" note no longer applies.
- `NOTES.md` (shot-blocking drill ideas) and `SCENARIO_TEMPLATE.md` (manual
  scenario record template) are the user's reference files; they need no
  action.
