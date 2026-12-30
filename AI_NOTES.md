# AI notes: handover and plan

This file hands the project over to a new agent or session. Read it together
with [SUBBUTEO_SIM_RULES.md](SUBBUTEO_SIM_RULES.md) (rules and terminology,
including the "Implementation status" section), [MODULES.md](MODULES.md)
(module guide) and [AI_QUERIES.md](AI_QUERIES.md) (the decisions the user
still has to make, and the answers already given). The user reviews and
commits manually.

## Next task

The agent works from this section when the user opens a session with "HELLO
THERE". The start and end of session procedures are written once, in
`CLAUDE.md` (carried over from `.github/copilot-instructions.md`, which is
kept). This section holds only the task and the baselines, and is rewritten
when the user says "EXECUTE ORDER 66".

**Commands and baselines** (2026-12-30, after Q144, which changed only the match harness, short and full matches; all rerun on the final code after the Risk style and the pinned-ball cure, and the same; scenario runs 100 seeds from 0, home team).
Average players (rated 50) create chances, play the odds and read the danger half the time. The short names stand for
`python sim_scenarios.py --count 100 --seed 0 --team home` with `--pieces 4`, `--blockers 2`,
`--defenders N` and `--goalkeeper` as named:

| Run | Expected |
|---|---|
| Test suite: `bash prototype/run_suite.sh .` | 613 tests passing, 24 files OK (about 40 s; one process per test file, four at a time) |
| 3 pieces | 100%, 5.0 flicks per goal, 504 decisions (373 planned / 131 sampled) |
| 4 pieces | 100%, 4.8, 476 (361 / 115) |
| 3 pieces, 2 blockers | 100%, 5.7, 571 (441 / 130) |
| 4 pieces, 2 blockers | 100%, 5.4, 536 (426 / 110) |
| 3 v 2 defenders | 85%, 7.6, 797 (484 / 284 / 16 last resort, 13 no move), 13 `stuck`, 2 `opponent_contact`; 697 responses: 370 / 187 / 0 / 140 |
| 4 v 2 | 93%, 6.9, 695 (483 / 196 / 10, 6 no move), 6 `stuck`, 1 `opponent_contact`; 595 responses: 330 / 147 / 0 / 118 |
| 4 v 4 | 87%, 6.6, 680 (448 / 209 / 12, 11 no move), 11 `stuck`, 1 `opponent_contact`, 1 `possession_transfer`; 580 responses: 415 / 145 / 0 / 20 |
| 3 pieces, goalkeeper | 100%, 5.4, 541 (407 / 134) |
| 4 pieces, goalkeeper | 100%, 5.0, 498 (385 / 113) |
| 4 v 4, goalkeeper | 61%, 9.8, 1225 (697 / 460 / 49, 19 no move), 10 `save`, 19 `stuck`, 1 `opponent_contact`, 2 `possession_transfer`, 7 `flick_limit`; 1125 responses: 711 / 267 / 0 / 147 |
| `python sim_match_harness.py --count 10 --seed 0 --half-minutes 2` | **10 goals** (home 7, away 3); scores 1-0, 0-0, 0-0, 1-0, 0-1, 3-2, 1-0, 0-0, 0-0, 1-0; 83 attacks, 660 flicks; goal 10, save 4, blocked 25, missed 7, illegal contact 2, teammate contact 1, stuck 12, goal-line transfer 2, time up 20; 673 decisions (386 / 244 / 30 / 1 goalkeeper / 12 no move); 1 dummy flick; 603 responses (365 / 176 / 1 / 61) |
| Quick check: `python -c "import sim_match as m; mt = m.Match(use_coin_toss=False, half_seconds=60); m.play_match(mt); print(mt.home_score, mt.away_score)"` | 0-0 |
| `python prototype/check_live_vs_plan.py .` | 20 of 20 flicks exact at each of three frame rates |

- **Seeds 0 to 119, 2-minute halves (`short_all.jsonl`):** 98 goals (no own; 6.1 per 30 minutes),
  75 saves, 243 blocked, 127 missed, 80 fouls, 168 stuck, 44 goal-line transfers, 198 planned shots, 1,070 attacks.
- **Goal speeds, seeds 0 to 39:** 33 goals, middle 842 mm/s (seeds 0 to 19) and 944 (20 to 39), one under 400 (seed 10 at 01:53,
  357 mm/s, struck at full strength).
- **Full matches, seeds 0 to 31, this code (`q144_full.jsonl`):** 8.0 goals each, over 8 in 11; a match: saves 7.5, stuck
  10.5, blocked 13.8, missed 7.4, fouls 4.6, planned shots 16.2; goals with nobody back 4.2, one back 2.9, two or more 0.9.
  Before Q144: `narrow.jsonl`, below.
- This code's result files are in the 2026-12-30 scratchpad (`C:\Users\peers\AppData\Local\Temp\claude\s\444082195356\scratchpad`): `q144_full.jsonl`,
  `short_all.jsonl` and `base/`. Older ones, and every rating's (`f_*.jsonl`, `att*.jsonl`, `jud100.jsonl`), are in the 2026-12-29 scratchpad
  (`C:\Users\peers\AppData\Local\Temp\claude\s\704518575362\scratchpad`, which may be
  cleared); `cmp3.py BASE NEW...` there compares full-match files seed by seed. `base/jobs.txt` and
  `base/run.sh` run every baseline, four at a time, from a frozen copy of the code (about 15 minutes
  with the 120 short matches); `chk/` holds the last run. To rebuild them, use the commands under "Measure" below.
- All fourteen baseline commands, four at a time, take about 5 minutes.
- Seeded figures must match on any machine; compare timings only on the same machine. Run harness
  commands with `run_in_background`, never as detached `&` jobs.
- **The archived original** (`bash prototype/run_suite.sh archive/original`): 469 tests, and 7 goals
  on the match harness. Its other baselines are in `archive/OFFSHOOT.md`. It needs no checking
  unless something in `archive/` or `assets/` changes.

**The offshoot is now the simulator** (Q134 A, 2026-12-24). It moved from `offshoot/` to the main
folder, and the original to `archive/original/`. In older entries below, `offshoot/x.py` is now
`x.py`, `offshoot/prototype/` is `prototype/`, and "the original" is the archived version. Leave
the archive alone unless the user asks. No sub-agents (user, 2026-12-23).

**Task: the playing styles** (`TRAITS_PLAN.md`, step 5; Q135 C, Q136 A). Running whole seasons in bulk is the **long-term** aim, not the next step. Any
team can be tried with the bars on the setup screen, or `python demo_match.py --home 80,risk=100 --away attack=30 --replay 2`.

1. **First, the user's review.** They meant to work through the checklist at the top of "THINGS TO CHECK" in `USER_NOTES.md` on the evening of
   2026-12-30, and might then be away for a few days. It covers a blind test of the ratings, the screen changes, loose balls, the balanced ratings, upsets and Risk. **Act on
   their ticks and notes before anything else.** They asked for `REPORT_2026-12-30.md`, which sums up that day. Offer a fresh checklist with each batch of changes: they like them.
   The finished list of 2026-12-29 sits below it; clear it only if they say so.
   - Accuracy is the rating to watch: they have never watched its matches, and the gap between 0 and 100 is small.
   - Risk has not been seen in a window yet. If they find bold or cautious too strong or too hard to see, everything it sets is at the top of `sim_traits.py`.
2. **Then plan the Passing style** (T9: one piece runs / short passing / long ball). **Present a short plan and wait for approval before building,** as with Risk. Where to look:
   `TRAITS_PLAN.md` ("The styles"), T9 and Q71 in `AI_QUERIES.md`, `PREFER_SUPPORT` and `SUPPORT_MIN_ROUTES` (built and off: a second piece in reach), `long_pass_candidates()`, and the
   measurements under Q94. Those found that ranking alone hardly changed lone runs in the line defence, because teammates are too far away. So first measure what a passing side could do
   differently today, as `why.py` did for Risk. A balanced team must keep playing exactly the same matches.
3. **What is settled so far.** Balancing the five ratings is done (step 4, Q147 A). Goals a match against an average team, 64 full matches each:

   | Rating | 100 | 0 | What it sets, at 0 / 50 / 100 |
   |---|---|---|---|
   | Defence | +0.7 | -1.1 | Reads the danger 30 / 50 / 85% of the time; misses 1 block in 20 at 0 |
   | Attack | +0.9 | -0.8 | Looks for a chance never / half / always |
   | Judgement | +0.6 | -1.1 | Plays the odds never / half / always; rushes 1 flick in 20 at 0 |
   | Goalkeeping | +0.6 | -0.95 | Reacts in 0.35 / 0.25 / 0.20 s; stops up to half its slide short at 0 |
   | Accuracy | about +0.7 | about -0.7 | 1.15 / 1 / 0.85 times the average flick error (0.89 / 1.11 gave +0.3 / +0.2) |

   - **Whole teams** (session entry of 2026-12-30): 60 takes 55% of the points off a 50, 75 takes 66%, 100 takes 95%, 0 takes 2%; 80 takes 95% off a 20.
   - **Commands:** `python prototype/pairing.py play OUT attack=100 50 0 32 4`, then `show`. 64 full matches take about 17 to 24 minutes with four jobs. The last
     argument after the half length changes a setting, for example `15 sim_traits.ACCURACY_ERROR_RANGE=0.1`. Measure from a frozen copy of the code. Judge
     strength only over full matches, and distrust a single run of 64: Accuracy's first pair of results was about twice its real worth.
   - Every figure behind a rating is in `sim_traits.py`, with what was measured beside it. Average teams must still play the same matches as the baselines above.
   - Luck between equal teams: the winning margin has a spread of 2.35 goals a full match, so 32 matches give it within 0.4 and 64 within 0.3.
   - **Risk is built and level** (Q148 A; `TeamRatings.risk`, `--home risk=100`, a RISK bar on the setup screen): bold takes 50% of the points off a balanced team and cautious 55%, 64 full
     matches each. After Passing come Formation, and about six sample teams (step 6). T15 (context) builds on the styles.
   - **A style must not win more.** Reach alone did (bold +0.7, cautious -0.5), so each end has a price or a gain in `sim_traits`: `REPLY_FORGOTTEN_AT_BOLD` and `SECOND_THOUGHTS_AT_CAUTIOUS`. Expect
     the same with Passing, and allow for two or three rounds of 64 matches (about 25 minutes each).
   - **What holds breaks back:** the safe reach (`FlickLimits.safe_reach_mm`, 100 for a balanced team: the ball near one of its own pieces) ranks above progress, so longer flicks lose on it.
   - **Scripts in the 2026-12-30 scratchpad** (which may be cleared): `style.py CODE risk=100 0 16 4 OUT` plays a style against balanced and gives the margin, how far flicks send the ball,
     how quickly breaks move and how attacks end; `quick_breaks.py CODE SEED HOME AWAY ...` gives a match's goals, breaks and final figures (used to check every checklist match);
     `same.py` fingerprints matches, to show that balanced play is unchanged; `around.py` prints a stretch of a match. `risk7/` is the final code.
4. **Perhaps the 270 ball again** (`demo_match.py --ball 270`), promised after phase 5 (Q119). Not
   measured with today's AI.
5. The 2.1 g pieces, the goalposts and the sliding goalkeeper **look right to the user in a window**
   (2026-12-29). Their real pieces weigh 2.0 g (ten weighed together), so 2.1 g was left as it is.
6. Leave `REFERENCE_PIECE_MASS` and `REFERENCE_BALL_MASS` in `sim_ai_brain` alone when
   weights change: the AI's fixed strengths were chosen at those weights.
7. Housekeeping waiting for a quiet moment, both in `IMPROVEMENT_PLAN.md`: shortening these notes,
   and tidying the code (switched-off experiments, two very long functions).

**Measure** changes to average play with 120 short matches (`prototype/compare_ball.py play OUT 450 0 120 4
module.NAME=VALUE`, about 6 minutes), then **32 full matches** (`prototype/full_matches.py play
OUT 0 32 4 module.NAME=VALUE`, about 13 minutes), because short matches understate scoring. Look
for runs of stuck attacks as well: a jam shows as hundreds in one match. A jam of dummy flicks does not show there at all, only as one match that never seems to finish.

11-a-side and the full goalkeeper swap (Q111, Q135) wait until the traits are done. The 11-a-side trial plan
is under Q74 and Q111 in `AI_QUERIES.md`; the 4-4-2 and `line_defence(10)`
already build legal kick-offs. Try "getting back" (`GETTING_BACK`) again at
11-a-side: see the 2026-12-24 session entry. Older scratch scripts are listed in the
2026-12-20 to 2026-12-22 session entries and may have been cleared.

**Average players (user, 2026-12-23, Q129):** build each skill at its best, give equal
teams an average setting, and let traits move a team up or down from there. Balance the
game with average players. Give every new skill a weak, average and expert setting from the
start. Eventually these become FIFA-style ratings, more dynamic than three levels (user,
2026-12-23, logged under G4), so keep every skill a dial from 0 to 1. Change one skill at a
time.

**Shots stay firm (user, 2026-12-23, after Q97):** no change may bring back goals that
trickle in. Planned shots are the hardest that score, and any other flick that would score
is swapped for the one with the fastest ball over the line (`sim_ai_chances.firmest_goal`,
`FIRM_GOALS`). Run `prototype/goal_speeds.py` after any change to shooting: a typical
goal crosses at about 800 mm/s.

**Standing principles:** realistic but entertaining; do not weaken the
attacker's decision-making to lower scoring (Q77); report each change's
effect on goals and on how attacks end before keeping it; changes of a
fifth or less on 60 short matches can be chance (Q83), so confirm on 60
more seeds; name seeds to watch in every report (`AI_SEEDS.md`); goal
heat maps show where goals come from, and the user finds goals walked in
from the goal area dull (Q109).

At the start of the session:

1. Start the test suite and the match harness in the background and say whether they match (Q80
   A). The archived original needs no checking.
2. **Check with `git status` whether the 2026-12-30 work has been committed.** It had not been when the session ended (HEAD `48a2c90`; 31 files changed and one new).
3. Read `USER_NOTES.md` and act on new findings first.
4. Open question: Q70 (league, long term). Next free question number: Q149, next trait T16.

If the user gives a different instruction, follow it.

## Working agreements

- Do not commit or push. Summarise changes and let the user commit.
- **Seeds to watch (user, 2026-12-10):** in every report of harness
  results (tuning, testing, tracing), recommend seeds for the user to
  replay, with the seed number, the settings if not the harness defaults
  (line defence, 2-minute halves) and roughly when the moment happens
  (for example "seed 12, saves from 00:56"). `AI_SEEDS.md` (new, at the
  user's request) explains seeds and lists harness seeds 0 to 19 with
  what happens in each; refresh its listing and code-state line after
  every change that alters matches, with
  `python prototype/seed_catalogue.py 0 20 table`. At the user's request
  `CLAUDE.md` now lists `AI_SEEDS.md` as an AI-maintained file, with a
  "Seeds to watch" section and an end-of-session check;
  `.github/copilot-instructions.md` updated to match.
- **One set of documents again (2026-12-24):** the offshoot's guide was merged into the rules and
  `MODULES.md` when it became the main version. `archive/original/` keeps the original's rules,
  module guide and seed list, and `archive/OFFSHOOT.md` how the two differed. Do not edit them.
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
- Tests: `bash prototype/run_suite.sh .` (four parallel parts), or `python -m unittest discover -p "test_*.py"`.
  The current count is under "Next task".
- Line endings: the working copies use CRLF (git normalises on commit).
  Python `Path.write_text` on Windows writes CRLF; edit through bytes
  (`read_bytes` / `write_bytes`) and keep each file's existing endings,
  or use the Edit tool. On 2026-12-03 `AI_NOTES.md` was converted once
  and restored; it is LF in the working copy, which git accepts.
  Checked 2026-12-05: `AI_NOTES.md` and `SUBBUTEO_SIM_RULES.md` are LF,
  `MODULES.md` and `AI_QUERIES.md` CRLF; edit through bytes and match
  each file's endings (a CRLF pattern fails silently on an LF file).
  Rechecked 2026-12-08 (by counting bytes in Python; a Git Bash
  `grep -c $'
'` miscounted): still `AI_NOTES.md` and the rules LF,
  `MODULES.md` and `AI_QUERIES.md` CRLF, none mixed.
- Linting: pyflakes was installed with `python -m pip install --target`
  into the session scratchpad and run with `PYTHONPATH` set to it; all
  2026-12-03 code was linted clean.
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
  | **LAPTOP** | `DESKTOP-PM18PGL` | 3.13.7 | 2.6.1 (SDL 2.28.4) | 2026-12-05 | First used 2026-11-28; all 2026-11-30 to 2026-12-05 work and timings. Python is the python.org install in `%LOCALAPPDATA%\Programs\Python\Python313`; `pip` is not on PATH (use `python -m pip`). Branch switched from `master` to `main` tracking `origin/main` on 2026-11-28 |

  pymunk is not installed and nothing imports it. pygame prints a harmless
  `pkg_resources` deprecation warning on import.
- Tooling note for Claude Code on this machine: multi-line Python passed to the
  Bash tool through a quoted heredoc (`<<'EOF'`) worked on 2026-12-03,
  including triple quotes; earlier sessions saw failures, so fall back to
  writing the script to the scratchpad if one fails.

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

Session on 2026-12-03 (LAPTOP, versions unchanged): start-of-session
baselines matched exactly (221 tests; all seven harness runs: goal rates,
flicks per goal, decisions, stuck counts, defender responses). Timings
were 10 to 40% slower than recorded (4 pieces 19 s, 4 v 4 51 s; tests
4.0 s) with no code change, as on 2026-12-01; probably the laptop's
power state. The step 5 plan was presented again with the Q46 to Q48
answers and the `USER_NOTES.md` items. The user approved **5.0**, which
was built (see step 5), confirmed it in a window, then approved **5.1**,
which was built. Q49 to Q52 answered; 5.2 moved into 5.6; the rules
and `MODULES.md` updated at the user's request. Then 5.3 (match view,
Q53), the line defence (user's match-view notes, Q54), and the official
FISTF kick-off routine (user's notes, Q55, Q56) were built, each checked
by the user or headlessly, with the rules and `MODULES.md` updated at the
user's request each time. Session ended with "EXECUTE ORDER 66" after
the final runs (270 tests; all seven harness runs unchanged).

Files changed on 2026-12-03: new `sim_match.py`, `demo_match.py`,
`test_sim_match.py`, `test_demo_match.py`; changed `sim_ai_verify.py`,
`sim_turns.py`, `demo_ai_flick.py`, `test_sim_ai_verify.py`,
`test_sim_turns.py`, `test_demo_ai_flick.py`; docs
`SUBBUTEO_SIM_RULES.md`, `MODULES.md`, `AI_QUERIES.md` (Q11 and Q20
notes, Q46 to Q56 recorded, T10), this file. `USER_NOTES.md` was edited
by the user only.

Session on 2026-12-04 (LAPTOP, versions unchanged): start-of-session
baselines matched exactly (270 tests in 8.9 s; all seven harness runs:
goal rates, flicks per goal, decisions, stuck seeds, defender
responses). No new answers in `AI_QUERIES.md`. `USER_NOTES.md`: the
kick-off routine is confirmed in a window, and a new item asks for a
**half-time break with a continue button** (the second half starts
straight away today, which is jarring). Planned together with 5.4
(A: `Match(half_time_break=True)` holds a `half_time` phase until
`start_second_half()`, the view shows HALF TIME with CONTINUE; B:
`TurnController(background_planning=True)` plans on one worker thread
from a world clone at the same points as today, stale plans dropped on
reset or time up, `Match.close()`; headless stays synchronous). The
user approved both the same day; **built the same day**:

- `sim_turns`: `TurnController(background_planning=False,
  planning_executor=None)`; `_decide_attack()` (module function: the
  verified or unverified flick, plus the stuck move when planned in the
  background; `_AttackDecision`); `_start_planning` hands a
  `world.clone()` and copied arguments to the worker (`_PlanningJob`);
  `update` waits while `planning`, then the `finish` callback records
  the decision (wall time from hand-over to ready) and launches it;
  `_finish_attack_planning`, `_finish_block_planning`,
  `_apply_stuck_move` split out; `reset` and `close()` drop a pending
  plan (cancelled if not started, ignored if finished late). In-step
  planning still uses the real world; only the inputs are now copies
  (the planner never changed them).
- `sim_match`: `Match(half_time_break=False, background_planning=False)`,
  phase `half_time`, `at_half_time`, `start_second_half()` (raises
  `RuntimeError` otherwise), `_begin_second_half`, `close()`.
- `demo_match`: `_new_match` sets both; HALF TIME panel
  (`half_time_rects`, `_draw_half_time_panel`: title, score, CONTINUE;
  also SPACE / ENTER; the user checked it in a window on 2026-12-04 and
  asked for the "Teams change ends" line to be removed from the panel,
  which was done); HALF TIME period label; PAUSE
  ignored during the break; the match is closed on MENU, ESC, START,
  RESTART and quit; `THREAD_SWITCH_INTERVAL_SECONDS = 0.001` set in
  `main()` and restored on exit.
- Tests 270 to 282: `test_sim_turns.BackgroundPlanningTests` (6, with
  a `ManualExecutor`: same events, board and stats as in step for 3 v 2
  seeds 0, 2 (stuck, no move), 7 and 4 v 4 seed 1 (stuck move); board
  waits; reset cancels; late plan ignored; real thread then `close`;
  default in step), 3 in `test_sim_match.py`, 3 plus the HALF TIME
  label in `test_demo_match.py`. Pyflakes clean. All seven harness
  runs identical to the session start.
- Headless view check (scratch `smoke_view.py` drives `main()` with 12 s
  halves, CONTINUE at half time): attacker decisions median 50 to 100
  ms, max 120 to 420 ms, no longer freeze the window. Frames while the
  AI plans (the board is at rest then): median 42 ms with Python's
  default 5 ms switch interval, 28 ms with 1 ms; worst about 90 ms
  either way. Other frames 16.6 ms. Not yet seen in a window by the
  user.
- The user checked the half-time panel in a window and asked for
  "teams change ends" to be removed from the panel and from the
  message line; the half-time message is now "Half time: Home 0 - 0
  Away".
- **Docs updated at the user's request (2026-12-04):** rules
  "Implementation status", "Match view" (the half-time break; planning
  in the background, same choices) and "Not yet implemented", "Full
  match" (the planning pause removed from the list); `MODULES.md`
  (`sim_turns` background planning bullet, `sim_match` half-time break
  and background planning, `demo_match` row, the three tests rows, 5.4
  removed from "Planned modules"). 282 tests pass.
- **Full-time panel (user request after checking the half-time panel
  in a window, 2026-12-04):** `demo_match` draws a FULL TIME panel in
  the same style (`full_time_rects`: score, **REMATCH** and **MENU**
  side by side; `_panel_rect`, `_panel_buttons` and
  `_draw_break_panel` shared with the half-time panel,
  `PANEL_BUTTON_LABELS`); REMATCH (or ENTER) starts a new match with the
  same settings, MENU returns to setup; both close the old match.
  `draw_match` returns `rematch` and `full_time_menu` at full time. 1
  new test plus the panel test extended; 283 pass; lint clean.
  Checked headlessly (two matches: REMATCH, then MENU; renders at
  1280 Ã— 900 and 640 Ã— 480). Not yet seen in a window by the user.
  The user then checked it in a window (both buttons work). Docs
  updated at the user's request: rules "Match view" and `MODULES.md`
  (`demo_match` row, tests row). Rules and `MODULES.md` are up to date.
- **Step 5.5, the goalkeeper (2026-12-04):** Q57 to Q59 asked and
  answered, the plan approved and built, then Q60 (angle bisector)
  asked after the user's window check, answered A and built; rules and
  `MODULES.md` updated at the user's request. Details under step 5,
  "5.5 Goalkeeper". Session ended with "EXECUTE ORDER 66" after the
  final runs (306 tests; all seven baselines unchanged; three new
  `--goalkeeper` baselines).
- **Files changed on 2026-12-04:** `sim_physics.py`, `sim_ai_brain.py`,
  `sim_ai_verify.py`, `sim_ai_defence.py`, `sim_turns.py`,
  `sim_match.py`, `sim_scenarios.py`, `demo_match.py`; tests
  `test_sim_turns.py`, `test_sim_match.py`, `test_demo_match.py`, new
  `test_sim_goalkeeper.py`; docs `SUBBUTEO_SIM_RULES.md`, `MODULES.md`,
  `AI_QUERIES.md` (Q57 to Q60), this file. `USER_NOTES.md` was edited
  by the user only.
- **Future idea (user, 2026-12-04; not for now):** a touch-count
  indicator on the score bug for the team in possession, so spectators
  can follow the three-touch rule. Recorded under "Planned work",
  "Later ideas".

Session on 2026-12-05 (LAPTOP, versions unchanged): start-of-session
baselines matched exactly (306 tests in 15 s; all ten harness runs:
goal rates, flicks per goal, decisions, stuck seeds, defender
responses; the "Next task" text says eleven commands, but the table
lists ten). Timings slower than recorded with no code change (for
example standard 24 s, 4 pieces 29 s, 4 v 4 with keeper 98 s), as on
earlier days. No new answers in `AI_QUERIES.md`; nothing new in
`USER_NOTES.md`. 5.6 part 1 planned; **Q61 to Q63** asked (error
shape and size, which flicks vary, where it is on and the view's
seed). The user then asked whether the attacker could decline a shot
because simulation predicts a save: yes, it already does (a simulated
save loses possession, so the verifier rejects it); asked as **Q64**.
**Answers the same day, all defaults:** **Q61 A** (bell-shaped: normal,
standard deviation 0.5Â° aim and 1.5% strength, cut off at Â±1Â° and Â±3%);
**Q62** (attacking flicks including the kick-off, block-flicks, closing
moves and the stuck move all vary; a block-flick's varied strength never
exceeds its cap; the keeper's slide and the AI's simulated checks stay
exact); **Q63** (on in the headless match and the match view; off by
default in the attack harness, new `--variation` option, and in the AI
tester; the view picks a new seed at every START and REMATCH and shows it
in the lower frame); **Q64 A** (keep shooting only at simulated goals for
part 1; while measuring, count stuck attacks that had a shot the keeper
would save; if many, build B, a last-resort shot ranked above dead ends
and the stuck move, in the tuning; C, chance-based shooting, at the
traits stage). The user approved the plan the same day and **5.6 part 1
was built** (see step 5, "5.6 part 1, seeded flick variation"). Q65 (a
deadlocked ball) asked after measuring; **answered A the same day and
built** (see step 5, "Q65 last-resort flick"). At the user's request
the rules and `MODULES.md` were then updated for 5.6 part 1 and Q65;
both are up to date. Then, at the user's request, Q45's 2 to 8 goals
was recorded as a guide, not a requirement (rules, `MODULES.md`,
`AI_QUERIES.md`), and the traits log entries T3, T4, T11 and G3 were
brought up to date. Session ended with "EXECUTE ORDER 66"; the final
tests (332) and all ten harness runs had been run after the last code
change. **Files changed on 2026-12-05:** new
`sim_variation.py`, `test_sim_variation.py`; changed `sim_ai_brain.py`
(`offsets_mm`), `sim_ai_verify.py`, `sim_turns.py`, `sim_match.py`,
`sim_scenarios.py`, `demo_match.py`, `test_sim_ai_verify.py`,
`test_sim_turns.py`, `test_sim_scenarios.py`, `test_demo_match.py`;
docs `SUBBUTEO_SIM_RULES.md`, `MODULES.md`, `AI_QUERIES.md` (Q61 to
Q65), this file. Tests 306 to 332.
Tooling: `/usr/bin/time` does not exist in Git Bash here.

Session on 2026-12-07 (LAPTOP, versions unchanged): start-of-session
baselines matched exactly (332 tests; all ten harness runs: goal rates,
flicks per goal, decisions, outcomes, failing seeds, defender
responses). Timings: tests 63 s (run alongside the harness); harness
25, 28, 28, 26, 37, 35, 49, 20, 26, 140 s (the first runs shared the
CPU with the tests). No new answers in `AI_QUERIES.md`.
`USER_NOTES.md` has a new visual inspection note: the goalkeeper goes
beyond a post; on a rod it should stop at the posts. Cause:
`sim_ai_defence.GOALKEEPER_RANGE_MM` = 109.5 mm (Q58, whole keeper
inside the goal area) against posts at 60 mm. Asked as **Q66**
(suggested A: centre at most 49.5 mm out, outer edge at the post).
5.6 part 2 planned; its open points asked as **Q67** (new
`sim_match_harness.py`; 10 matches, 2-minute halves, full-match
settings, optional `--jobs`; goals as played and per 30 minutes;
`--seeds` and `--events` to replay). The user answered both in
`AI_QUERIES.md` (**Q66 A**, **Q67 all four defaults**) and said
"update the docs and then proceed". Built the same day:
- **Q66:** `sim_ai_defence.GOALKEEPER_RANGE_MM` = `GOAL_WIDTH_MM / 2 -
  GOALKEEPER_WIDTH_MM / 2` = 49.5 mm (was the goal-area width, 109.5
  mm); `GOAL_AREA_WIDTH_MM` import dropped; docstring. Test
  `test_stops_at_the_posts` replaces the range test (both ends, a ball
  outside the post, a ball matched across inside the cap). Only the 4 v
  4 keeper scenario run changed (66%, 6.8, 864; 18 saves, 10 stuck);
  quick match 2-1 to 1-1.
- **5.6 part 2:** new `sim_match_harness.py` (`MatchSettings`,
  `MatchResult`, `HarnessSummary`, `run_match`, `run_matches` with an
  optional `ProcessPoolExecutor`, `format_summary`, `format_event`,
  `format_clock`, `percentile_ms`, `parse_seeds`, `main`) and
  `test_sim_match_harness.py` (11 tests). Attacks are counted from the
  events: a spell in possession from a kick-off or change of possession
  to a goal, a loss (by reason), a hand-over or time up. Defender
  responses counted as in `sim_scenarios` (closing moves and illegal
  blocks from the events). 343 tests pass; pyflakes clean.
- **Docs, at the user's request:** rules "Goalkeeper" (stops at the
  posts, 49.5 mm), "Scenario harness" keeper figures, a new "Match
  harness" implemented item with the reference result, and the "Full
  match" not-yet item replaced by "Tuning for realistic play";
  `MODULES.md` dependency diagram and imports, new
  `sim_match_harness.py` section, `sim_ai_defence` keeper range, tests
  table (new row, keeper row), flick flow step 9, planned modules.
  Rules and `MODULES.md` are up to date.
- **Q68 answered B (session) and built:** `sim_ai_brain.BLOCK_CAP_NEAR`
  0.3, `BLOCK_CAP_FAR` 0.7 (docstring), cap test updated; two tests
  moved to new seeds because play changed (`test_sim_match`
  goal-then-kick-off now `Match(seed=5, ...)`, which scores at about
  40 s; `test_sim_turns` background-planning 4 v 4 stuck case now seed
  7). 343 pass. The match harness reproduces the trial exactly (20
  goals, 15 per 30 min, stuck 21%). Not yet in the rules ("Strength
  cap" bullet, "Defending" and harness figures still say 20% to 60%):
  tell the user.
- **Stuck attacks traced** (scratch `trace_stuck_match.py`, 10 matches,
  each stuck attack once): 34; 33 straight after an advance, 29 after
  a defender's block across a pass lane, 28 with the ball within
  380 mm of goal; none had a clear straight path; most often one piece
  blocked by a defender, two out of 600 mm range, one spent. Asked
  **Q69** (widen the Q44 lookahead to any flick leaving only one piece
  able to reach the ball; suggested A, measure first).
- **Docs updated at the user's request for Q68:** rules "Strength cap"
  (30% to 70%, with the reason), "Defending", the scenario harness
  defender and keeper figures and the match harness reference result;
  `MODULES.md` `block_flick_cap`. Up to date for Q68.
- **Q69 answered A (user, in `AI_QUERIES.md`), built, and kept (user, in
  session, after asking for the alternatives; docs updated at the
  user's request: rules "Anticipating the block" and "Defender
  lookahead", `MODULES.md` single-route item and tests row,
  `AI_QUERIES.md` Q69 and T1):** `sim_ai_verify.ANTICIPATE_DEFENDER_ON_SINGLE_ROUTE`
  (on); `FlickOutcome.single_route` (no goal and exactly one next piece
  with a clear in-range path; `next_contact_available` now reuses the
  per-piece count); `_ShotChecker(anticipate_single_route=)`,
  `defender_check_due(outcome)`; `cut_off` now counts the flicker as a
  route while it has touches left; `_select` checks either reason;
  `plan_verified_team_flick(anticipate_single_route=)`. Tests: 3 in
  `SingleRouteTests` (+ `_CountingChecker`), `_FixedChecker` gains
  `defender_check_due`, the switched-off test turns both settings off.
  346 pass; pyflakes clean. A second trace first (scratch
  `trace_lookahead.py`): of 34 stuck attacks, 20 followed a non-final
  flick, 9 a final touch left unchecked (budget of 4 spent), 3 a
  checked flick undone by the real play, 2 every option cut off.
  Measured (scratch `try_budget.py`, patches only): seeds 0 to 9,
  stuck 34 -> 23 (budget 4) or 24 (budget 8), goals 20 -> 18 / 22;
  seeds 10 to 29, off vs on (budget 4): goals 52 and 52 (19.5 per 30
  min), stuck 73 (23%) -> 56 (18%), blocked 64 -> 73, missed 19 -> 27,
  attacker mean 238 -> 256 ms, max 4.4 -> 5.1 s. Budget stays 4. Seen
  too: own goals are 10 to 11 of 52 goals (about a fifth), and 1 to 3
  illegal block-flicks in 20 matches (flick error with the higher cap).
  Baselines rerun with Q69 kept (table above): match harness 18 goals,
  13.5 per 30 min, stuck 23 (17%).
- **5.6 part 3 started (user: "Let's go").** Measured only (scratch
  `diag_defence.py`, `diag_goals.py`, `try_cap.py` in the session
  scratchpad; no project code changed). 10 matches, 2-minute halves:
  58 planned shots (23 goals, 15 saves, 8 wide, 10 kept); only 5 of 58
  had a defender between ball and goal; near-goal responses 201
  closing in on the shot line against 32 full shot-line blocks. 42 of
  the 43 goals traced: 22 planned shots, 16 verified advances, 2
  last-resort flicks, 2 own goals; shots median about 230 mm out. Cap
  trial (patched `BLOCK_CAP_NEAR` / `_FAR`): 30/70 gives 20 goals (15
  per 30 min), stuck 21%; 40/80 gives 18 (13.5), stuck 26%; decision
  times up. Asked **Q68** (suggested B, 30% to 70%, then trace the
  stuck attacks).
- **Equal players are average (user, in session, 2026-12-07):** today's
  equal AI players represent an average skill level, not the maximum;
  traits will make a team better or worse from there (recorded under
  G2 in `AI_QUERIES.md`; replaces the Q25 "as if intelligence were 1.0"
  reading). Some current behaviour sits below the top already (the
  defender never skips, bank passes only as a fallback, shots only at
  simulated goals, fixed flick error, capped check budgets).
- **Session ended with "EXECUTE ORDER 66"** after the final runs: 346
  tests pass; all ten scenario runs and the match harness were run after
  the last code change (Q69) and are the baselines above.
**Files changed on 2026-12-07:** `sim_ai_defence.py`,
`sim_ai_brain.py` (Q68 cap), `sim_ai_verify.py` (Q69),
`test_sim_ai_brain.py`, `test_sim_ai_verify.py`,
`test_sim_match.py`, `test_sim_turns.py`, `test_sim_goalkeeper.py`, new `sim_match_harness.py` and
`test_sim_match_harness.py`; docs `SUBBUTEO_SIM_RULES.md`,
`MODULES.md`, `AI_QUERIES.md` (Q66 to Q69, G2 note, T1), this file. `USER_NOTES.md`
was edited by the user only.

Session on 2026-12-08 (LAPTOP, versions unchanged): start-of-session
baselines matched exactly (346 tests; all ten scenario runs and the
match harness: goal rates, flicks per goal, decisions, outcomes,
failing seeds, defender responses, match scores). All run at once, so
timings were slow (tests 130 s; harness runs 26 to 213 s; match
harness 140 s with `--jobs 4`). No new answers in `AI_QUERIES.md`.
`USER_NOTES.md` has a new visual inspection note: play looks more
realistic, though the attack sometimes seems "nerfed"; the user
expects that from the flick error and hopes traits will show stronger
players. Next: own-goal tracing plan, awaiting approval. Suspect found
while planning: `sim_physics._handle_goal_line` counts any ball entering
a team's goal as a valid own goal when that team flicked last, so a
ball left in the net after an ineligible shot (known issue, 2026-12-03)
may become an own goal on the new attacker's first flick.
The user then asked (`USER_NOTES.md`, general query) how long a
headless match takes, for a future league season; measured four full
30-minute matches (seeds 0 to 3, `--jobs 4`): 284 s in all, 220 to
283 s each; scores 10-13, 10-9, 12-8, 8-7 (77 goals, 19.2 per 30
minutes, 10 own goals, 13%); stuck 23%. Full-length matches confirm
the short-match rate. Asked **Q70** (matches per event); recorded
under "Later ideas".
**Own goals traced (user: "Proceed with the trace"; no project code
changed).** Scratch `trace_own_goals.py` and `replay_own_goals.py` in
the session scratchpad. Seeds 0 to 29, 2-minute halves: 70 goals, 12
own goals (seeds 0, 11, 12, 15, 16, 18, 21 x2, 25 x2, 27 x2). All 12:
the ball at rest 5 to 46 mm from the team's own goal line, in front of
the goal mouth (y 327 to 454 mm), usually just after a save (7) or a
goal-line transfer (3); the new attacker's flick (11 sampled fallback,
1 last resort) puts it into its own net, mostly touching only the
flicker. Replayed exactly (no flick error) with `simulate_plan`: **11
of 12 were own goals in the AI's own simulation**, yet accepted,
because `FlickOutcome.keeps_possession` does not exclude `own_goal`
(possession stays with the flicking team in the trial). Only seed 0
(a last-resort flick at 19 mm, strength 1.0) came from flick error.
**Fix approved by the user and built:** `FlickOutcome.keeps_possession`
also requires `not own_goal` (docstring); `test_sim_ai_verify`: new
`OwnGoalVerifyTests` (the seed 15 board, 6.6 mm from home's line; fails
with the old check) and `test_own_goal_is_not_a_legal_touch` also
asserts `keeps_possession` is false. 347 tests pass. All ten scenario
runs identical (they never start near the attacker's own goal). Match
harness (seeds 0 to 9): only seed 8 changed (1-3 to 1-1): 16 goals,
12.0 per 30 min (was 18, 13.5); new baseline in "Next task". Seeds 0 to
29: 62 goals (was 70), **own goals 12 to 1** (the seed 0 flick-error
case remains), about 15.5 goals per 30 min (was 17.5). Not linted
(pyflakes not installed this session; one-line change). **Docs updated
at the user's request:** rules "Simulation-verified flicks" (own goal
rejected) and the match harness reference result (16 goals, 12 per 30
min, seeds 10 to 29 about 17); `MODULES.md` `keeps_possession` and the
`test_sim_ai_verify.py` row. Rules and `MODULES.md` up to date. Timings
this session were taken with jobs running side by side; not comparable.
Next (user: "proceed with the next tuning candidate"): trace the stuck
attacks (16% of attacks), report only.
**Stuck attacks traced** (scratch `trace_stuck2.py`, output
`stuck_out.txt` in the session scratchpad; seeds 0 to 19, after the
own-goal fix): 50 stuck. 37 with the ball in the shooting area, 6 just
outside; 46 straight after an advance; 23 in the kick-off attack (3 to
11 flicks in); last events: a defender's block (or closing move) then
the keeper's slide. Commonest board (23): carrier spent, one teammate
300 to 400 mm back blocked by a defender, two more than 600 mm away on
the line-defence spots; 32 of 50 had the second-nearest piece more
than 300 mm from the ball; only 1 had a clear straight route. Cause: a
lone carrier runs the ball up the pitch, support never comes into
range (pieces move only when they play the ball), and the Q44 / Q69
checks pass while the carrier is next to the ball. Asked **Q71**
(suggested A: rank flicks leaving two or more pieces able to reach the
ball above those leaving one, before progress; measure first).
**Q71 answered A** (user, in `AI_QUERIES.md`: the expert "groups of
three" tactic; keep in mind a later long-ball style, noted under T9 and
T2). Built: `sim_ai_verify.PREFER_SUPPORT` (True) and
`SUPPORT_MIN_ROUTES` (2); `FlickOutcome.next_routes` (the `routes`
count already computed for Q69) and `supported` (goal or routes >= 2);
`_support_rank` inserted in `_rank_key` and `_sampled_rank_key` after
"exposed", before progress (`_RankKey` now 8 elements). Tests: new
`SupportTests` (4; the `patch` import added), `_outcome(next_routes=)`;
77 verifier tests pass. Measuring off vs on with scratch
`try_support.py` (match harness, seeds 0 to 19, worker initializer sets
the setting). **Measured:** off 42 goals, 50 stuck (17%), 34 saves,
290 attacks; on 42 goals (3 own), 105 stuck (31%), 30 saves, 344
attacks; decision time the same. 48 of the 105 in seed 15 (a goal-mouth
deadlock, below); without it stuck still rose 45 to 57. Not an
improvement: asked **Q72** (suggested A: keep the code, switch it off).
(The working copy had it on until Q72 was answered; now off.) **Seed 15 deadlock** (scratch `stuck15_on.txt`): the ball at rest
across away's goal line in the goal mouth beside away's keeper (centre
1 mm in front of the line); away can reach it but every flick is an own
goal (now refused by the verifier and the last resort), home is blocked
by the keeper and defenders; 46 alternating stuck attacks, about 20 s
of match time. Exposed by today's own-goal fix; possible with the
preference off too. Asked **Q73** (suggested A: a dummy goalkeeper
flick, the user's Q59 note).
**11-a-side trial** (user asked whether more pieces would help; scratch
`try_eleven.py`, worker initializer adds formations `442` and `line10`
to `sim_match_harness.FORMATIONS` and turns the support preference
off; seeds 0 to 3, 2-minute halves): 5-a-side 5 goals, 46 attacks, 9
stuck (20%); 4-4-2 9 goals, 55 attacks, 7 stuck (13%), attacker mean
706 ms, 77 to 98 s per match; line defence (10) 10 goals, 61 attacks,
7 stuck (11%), 801 ms, 93 to 115 s. No code change needed to run it.
Asked **Q74** (suggested A: keep tuning at 5-a-side, 11-a-side as a
later step and the target).
**Answers (user, in `AI_QUERIES.md`):** **Q72 A** (done:
`PREFER_SUPPORT = False`, comment says why; `SupportTests` patch it on
where needed; 77 verifier tests pass; full suite, the two standard runs
and the match harness rerun: identical to the post-fix baseline;
351 tests pass). **Q73 A, but with
the real rectangular goalkeeper, allowed to shunt forward, not a dummy
keeper.** **Q74 A** (tune at 5-a-side; 11-a-side later, the target).
Geometry check for Q73 (scratch `dump_deadlock.py`): seed 15 deadlock
ball at x 1199.5 mm, y 387.6, away keeper centre x 1178 (back face
1182), y 403.3, so the ball is wholly between keeper and goal line;
the 4 stuck attacks near a team's own goal line (support off, seeds 0
to 19: seeds 5, 6, 12, 15) had the ball centre 8 to 13 mm from the
line, level with the keeper. A forward shunt cannot reach either kind.
Asked **Q75** (suggested C with A: a sideways knock by the keeper when
it can reach the ball, the dummy goalkeeper flick when it cannot; only
when the team has no legal flick and the ball rests in its own goal
area; simulated first, no other contact, no own goal; counts as a
touch, team keeps possession).
The user asked under Q75 whether setting the keeper further back would
reduce stuck positions. Measured (scratch `try_keeper.py`, patches
`GOALKEEPER_LINE_OFFSET_MM` in `sim_physics` and `sim_ai_defence`;
seeds 0 to 19): 22 mm 42 goals (1 own), 34 saves, 50 stuck; 12 mm 50
goals (7 own), 32 saves, 44 stuck; 4 mm 56 goals (4 own), 26 saves, 59
stuck. No real gain, more goals; suggested keeping 22 mm. Answered in
`AI_QUERIES.md` under Q75, with a new option D (leave the goal-line
case for now). Q75 still open.
**Q75 answered: C with A** (user); the user asked how the dummy keeper
would look. Proposed in `AI_QUERIES.md`: the sideways knock is the
rectangular keeper sliding on its rod as now; the dummy is a temporary
circular piece (team-colour disc with a keeper ring) that appears in
the net behind the ball, flicks it out, and is removed once play
stops; the rectangular keeper stays on its rod. Build plan given in
the session; awaiting the user's confirmation of the look and approval.
User agreed the suggestions (knock at 300 mm/s first, faster only if
needed; dummy flick up to full strength) and asked how the dummy comes
on. Options in `AI_QUERIES.md` (A always resting beside the goal and
sliding in, B sliding in from the frame beside the goal only when
needed, C appear and vanish); suggested B. **User chose A** (as on a
real table) and asked for the plan to be adjusted but not built yet:
plan under step 5, "Goalkeeper plays the ball out".
**Docs updated at the user's request (end of 2026-12-08):** rules
"Goalkeeper" (no open-play passing; new "Playing the ball out of its
own goal area" item: sideways knock, dummy goalkeeper flick, legality,
keeps possession), "Stuck attacker" and attacker priority 6 (the own
goal area exception), the rendering standard ("Dummy goalkeepers
(match view)"), "Implementation status" (new "Support preference
(built, switched off)" item; "Tuning" says 5-a-side now, 11-a-side
later) and "Not yet implemented" (the play-out, decided not built);
`MODULES.md` (`sim_ai_verify` support preference item, the
`test_sim_ai_verify.py` row with `SupportTests`, "Planned modules":
5-a-side tuning and the keeper play-out). Rules and `MODULES.md` are up
to date. The play-out is still not built: wait for the user.
**Session ended with "EXECUTE ORDER 66"** after the final test run and
the standard scenario run (100%, 5.4, 540 (486 / 54), unchanged). The
other nine scenario runs and the match harness were run after the
last behaviour change (own-goal fix; the Q72 switch-off was rerun on
the suite, the two standard runs and the match harness) and match the
baselines in "Next task".
**Files changed on 2026-12-08:** `sim_ai_verify.py` (own-goal fix,
support preference, off), `test_sim_ai_verify.py`; docs
`SUBBUTEO_SIM_RULES.md`, `MODULES.md`, `AI_QUERIES.md` (Q70 to Q75, T9
note), this file. `USER_NOTES.md` was edited by the user only.

Session on 2026-12-09 (LAPTOP, versions unchanged): start-of-session
baselines matched exactly (351 tests; all ten scenario runs and the
match harness: goal rates, flicks per goal, decisions, outcomes,
failing seeds, defender responses, match scores). Run in four parallel
groups, so timings are not comparable (tests 97 s; 4 v 4 keeper 335 s;
match harness 133 s with `--jobs 2`). No new answers in
`AI_QUERIES.md`; nothing new in `USER_NOTES.md`. Goalkeeper play-out
plan (Q73, Q75) presented again; **the user said "Yes" and it was
built** (results being measured):
- `sim_physics`: `Body.slide_stop_y`; a non-movable body with a velocity
  slides kinematically (`_slide_kinematic`, no friction, stops at
  `slide_stop_y`), so the knock's speed passes into the ball's rebound
  (the rectangle collision already used both velocities);
  `start_goalkeeper_knock`, `DUMMY_GOALKEEPER_KIND`,
  `dummy_goalkeeper_id`, `add_dummy_goalkeeper`, `remove_body`,
  `remove_dummy_goalkeepers`, `_resolve_dummy_boundaries` (its own net
  only: goal line open level with the mouth, net sides and back walls).
  Existing worlds unchanged (keepers never had a velocity).
- New `sim_ai_play_out.py` (not in `sim_ai_defence`: `sim_ai_verify`
  imports that, and the planner needs `has_next_contact`):
  `PlayOutPlan`, `PlayOutOutcome`, `ball_in_own_goal_area` (240 x 60 mm,
  the mouth and the net), `play_out_due`, `apply_play_out`,
  `simulate_play_out`, `knock_plans` (toward the ball's side to the post
  limit at 300 / 600 / 900 mm/s, only if the sweep can meet the ball),
  `dummy_plans` (9 aims -60 to +60 degrees x 4 strengths, dummy 2 mm
  behind the ball on the aim line, whole base inside the net, clear),
  `plan_goalkeeper_play_out` (first knock that is legal, out of the area
  and keeps the ball; else best legal knock; else best legal dummy
  flick; at most 40 simulations).
- `sim_turns`: `_decide_attack` looks for the play-out when no flick
  exists and the defence is active (source `goalkeeper`,
  `DecisionStats.goalkeeper`); `_start_play_out` (dummy slides in for
  `DUMMY_SLIDE_SECONDS` = 0.5 s first), `_launch_play_out` (ruled like a
  flick on settle; keeper touch count +1; keeper becomes active piece;
  flick error on the dummy only), `_take_off_dummy` (slide out),
  `dummy_slide` property / `DummySlide`; events `goalkeeper_knock`,
  `dummy_flick` (`TurnEvent.play_out`); `_world_is_settled` counts every
  piece; `reset` removes dummies; `_vary` takes an origin.
- `sim_match`: settle counts a sliding keeper; dummies removed at the
  end of a half. `sim_match_harness`: `goalkeeper_decisions`, `knocks`,
  `dummy_flicks`, a "Goalkeeper play-outs" line.
- `demo_match`: `dummy_rest_position` (30 mm behind the goal line, 85 mm
  from the goal centre, home +Y, away -Y), `dummy_view_positions`
  (rest, sliding), the keeper ring, `PLAY_OUT_MESSAGE`. Rendered
  headlessly; not yet seen in a window by the user.
- New `test_sim_ai_play_out.py` (18 tests); harness test counts the new
  fields. Planning a play-out takes about 0.8 to 1.3 s (seed 15 board:
  3.7 s for the whole decision, verifier and last resort included);
  rare, and the view plans in the background.
- **Measured:** 369 tests pass; all ten scenario runs identical to the
  baselines. Match harness seeds 0 to 19: 42 goals, 50 stuck (the same
  totals as before), 2 play-outs, both in seed 6: a dummy flick at 01:47
  (after a save; pass to away-3, play went on) and a knock at 01:25 that
  was legal but ran the ball along the goal line in the goal-area span,
  so possession passed (it would have been a stuck move before). Only
  seed 6 changed in seeds 0 to 9 (3-0 to 2-1); new baseline in "Next
  task". Attacker decision max 5.1 s in that run. Asked **Q76** (try the
  dummy when no knock keeps the ball?); **answered A** by the user and
  built: `plan_goalkeeper_play_out` returns a keeping knock first, else
  a keeping dummy flick, else the best legal knock, else the best legal
  dummy flick (`_best`); test
  `test_dummy_when_every_knock_loses_the_ball` (19 play-out tests).
  Rerun: 370 tests pass; match harness seeds 0 to 19 identical to the
  run before Q76 (baseline unchanged). Seed 6's knock is still played:
  the ball was at x 1186.6, y 452.7 mm (wide of the mouth), all three
  knocks legal but losing the ball, and no dummy flick kept it either,
  so the fallback knock is right by the rule.
- **Docs updated at the user's request (2026-12-09)** for the
  play-out and Q76. Rules: "Goalkeeper" (play-out item: a ball in the
  net included, a knock must play the ball out and keep it, the dummy
  when no knock keeps it, the preference order, ruled like a flick),
  "Implementation status" ("Physics": the knock and the dummy; new
  "Goalkeeper playing the ball out" item; "Turn controller": the
  play-out source; "Match harness": play-out counts and the new
  reference result; "Match view": the dummy and its message), the play-out
  removed from "Not yet implemented". `MODULES.md`: dependency diagram
  and imports, `sim_physics` play-out item, new `sim_ai_play_out.py`
  section, `sim_turns` play-out item, decision source, event kinds and
  imports, `sim_match`, `sim_match_harness`, the `demo_match` row, the
  tests table (new `test_sim_ai_play_out.py` row, harness row), flick
  flow step 4, and the play-out removed from "Planned modules". Rules
  and `MODULES.md` are up to date.
- **Session ended with "EXECUTE ORDER 66"** after the final runs: 370
  tests pass (123 s, run alongside the harness); all ten scenario runs
  and the match harness identical to the baselines in "Next task"
  (match harness 203 s with `--jobs 2`, attacker decisions mean 332 /
  median 182 / p95 985 / max 4512 ms; timings taken side by side, not
  comparable).
**Files changed on 2026-12-09:** new `sim_ai_play_out.py`,
`test_sim_ai_play_out.py`; changed `sim_physics.py`, `sim_turns.py`,
`sim_match.py`, `sim_match_harness.py`, `demo_match.py`,
`test_sim_match_harness.py`; docs `SUBBUTEO_SIM_RULES.md`, `MODULES.md`,
`AI_QUERIES.md` (Q76, Q75 status), this file. `USER_NOTES.md` was not
changed.

Session on 2026-12-10 (LAPTOP, versions unchanged): start-of-session
baselines matched exactly (370 tests; all ten scenario runs and the
match harness: goal rates, flicks per goal, decisions, outcomes,
failing seeds, defender responses, match scores, play-outs). Run in
four parallel groups, so timings are not comparable (tests 135 s;
match harness 229 s with `--jobs 2`, attacker decisions mean 375 /
median 198 / p95 1132 / max 6607 ms). No new answers in
`AI_QUERIES.md`; nothing new in `USER_NOTES.md`. Tuning candidates
presented; the user chose to take them **in order**, starting with
**1, the flick error size (Q61)**, then shot-line blocking, the
closing-move gain, the flick delay, decision time, the smaller issues.
Measuring first (scratch `try_error.py` in the session scratchpad:
the match harness with `EQUAL_PLAYER_VARIATION` patched in a worker
initializer; seeds 0 to 19, 2-minute halves, `--jobs 4`), at the
current +-1 deg / +-3% and at 1.5x, 2x and 3x. No project code changed.
Results (output `error_out.txt` in the scratchpad): goals 42 / 33 / 31
/ 25 (15.8 / 12.4 / 11.6 / 9.4 per 30 min); saves 35 / 33 / 29 / 27
(fall: fewer shots on target); missed 10 / 13 / 16 / 26%; fouls 4 / 9
/ 11 / 13%; stuck 17 / 17 / 15 / 22%; illegal block-flicks 2 / 1 / 1
/ 10; decision time unchanged. Seeds 0 to 19 at 1x reproduce the known
42 goals, 50 stuck. Asked **Q77** (suggested A: 1.5 deg / 4.5%).
**Q77 answered A** (user, in `AI_QUERIES.md`), **on condition that
attacks are not nerfed**: the user wants a realistic simulator that is
still entertaining. Treat this as a standing tuning principle: do not
weaken the attacker's decision-making to lower scoring; prefer better
defending, and report each candidate's effect on goals and attacks.
Built: `sim_variation.FlickVariation` defaults 1.5 deg and 0.045
(`EQUAL_PLAYER_VARIATION` uses them; module docstring);
`test_sim_variation` defaults test and the distribution test now scale
with the limits. The rules' "Flick accuracy" (1 degree, 3%) is out of
date: tell the user. Measured after the change: the two standard
scenario runs unchanged (variation off); the other eight scenario runs
are unaffected for the same reason (not rerun); match harness seeds 0
to 9 changed (new row in "Next task"). One test moved seed:
`test_sim_match.test_goal_then_conceding_team_kicks_off` now uses seed
0 (first goal about 66 s; seed 5's first goal became an own goal); 370
pass. Oddity seen: the harness counts 1 goalkeeper play-out decision
but 0 knocks and 0 dummy flicks. **Traced** (scratch
`trace_playout.py`, seeds 0 to 9): seed 8, away chose a dummy flick at
119.38 s of the second 120 s half; the 0.5 s dummy slide-in (plus the
0.2 s decision allowance) ran past time up, so the flick never started
(correct by the rules: no new flick after time up). Side effect:
`TurnController._dummy_due` and `_dummy_slide` are left set until the
next `reset`; at half time the second-half kick-off clears them, but at
full time (and during the half-time break panel) `demo_match` would
draw that team's dummy frozen part way between its rest spot and the
net. Physics and results are unaffected. Fix approved by the user and
built: `TurnController.abandon_play_out()` (drops `_dummy_due`; a slide
in turns round into a slide out from the same point, remaining =
`DUMMY_SLIDE_SECONDS` - remaining) and `advance_dummy_slide()` (was
private); `Match._call_time` calls `abandon_play_out`, `_play_out`
advances the slide, and the half ends only when `_run_out_finished()`
(settled and no dummy slide). A dummy already on the board at time up
is still simply taken off at the end of the half. Tests: new
`test_sim_match.TimeUpPlayOutTests` (3). Not linted (pyflakes not
installed this session). Rerun: 373 tests pass; the two standard
runs and the match harness (seeds 0 to 9) identical to the Q77
baseline (the seed 8 match now ends after the dummy is back; scores and
counts unchanged).
**Docs updated at the user's request (2026-12-10)** for Q77 and the
time-up fix. Rules: "Time up" (a dummy flick not yet started is
dropped, the dummy returns to rest), "Flick accuracy" (1.5 degrees,
4.5%, raised after testing), "Implementation status" ("Goalkeeper
playing the ball out": time up during the slide in; "Flick accuracy"
figures; "Match harness" reference result with the Q77 figures and the
seeds 0 to 19 comparison). `MODULES.md`: `sim_turns` play-out item
(`abandon_play_out`, `advance_dummy_slide`), `sim_variation`
`FlickVariation` figures, `sim_match` time-up item, the
`test_sim_match.py` row. Rules and `MODULES.md` are up to date.
Optional `--variation` runs refreshed (67% and 17%; "Next task").
**Session ended with "EXECUTE ORDER 66"**: the suite (373), the two
standard runs and the match harness were run after the last code
change; quick match check now 0-1.
**Files changed on 2026-12-10:** `sim_variation.py`, `sim_turns.py`,
`sim_match.py`, `test_sim_variation.py`, `test_sim_match.py`; docs
`SUBBUTEO_SIM_RULES.md`, `MODULES.md`, `AI_QUERIES.md` (Q77), this
file. `USER_NOTES.md` was not changed. The `--variation` optional figures in "Next
task" are now out of date. Next: candidate 2 (shot-line blocking).

Second session on 2026-12-10 (LAPTOP, versions unchanged): all twelve
start-of-session commands matched the baselines exactly (373 tests in
133 s; ten scenario runs; match harness 15 goals, same scores and attack
ends; run in four parallel groups, match harness 272 s with `--jobs 2`,
attacker mean 431 / max 4532 ms, not comparable). No new answers in
`AI_QUERIES.md`. `USER_NOTES.md`: attacks still look "nerfed" at times,
the user will wait for traits before commenting further; new requests:
a seeded replay viewer (**Q79**) and whether the session checks are
worth their time (**Q80**).
**Candidate 2 measured** (scratch
`C:\Users\peers\AppData\Local\Temp\claude\s\382906078279\scratchpad\diag_shotline.py`,
output `shotline_out.txt` there; seeds 0 to 19; wraps
`sim_turns.plan_defender_block` and `sim_turns.flick_toward_target`, so
results are unchanged; no project code changed). 79 shots: 20 goals, 21
saves; goal mouth at the shot 58% keeper, 13% field pieces, 29% open;
15 of 79 had any field-piece cover. Response before the shot: closing
on the shot line 30, full pass-lane block 29, none 11, closing pass 5;
shot line unreachable 64 of 79. Near-goal responses 660: shot line
already blocked 165, blocked 129 (always when reachable), unreachable
366. Unreachable per piece: cap 899, held for a pass lane (Q28) 553,
legality / path 12; best piece's shortfall median 88 mm (quartiles 46 /
124). `plan_block_flick` tries a full block on any route before
`plan_closing_move`, so a pass-lane block beats closing on the shot
line. Asked **Q78** (measure A shot-line closing first near goal, B free
a pass-lane blocker, D both; C a larger shot-line cap only if needed).
**Answers (user, in `AI_QUERIES.md`):** **Q78** as suggested (measure
A, B and D with scratch patches, 20 seeds; C only if they do little;
nothing kept until the user chooses). **Q80 A**: `CLAUDE.md` "Starting a
session" step 1 changed at the user's request (tests and match harness
in the background at the start; full set only on a machine change,
outside code, or new Python / pygame); end-of-session runs unchanged.
`.github/copilot-instructions.md` still has the old routine, if it
holds one (not edited). **Q79**: the user asked what the viewer would
give; answered in `AI_QUERIES.md`, waiting on A / B / C.
**Q78 measured** (scratch `try_shotline.py` in the session scratchpad,
`install(variant)` worker initializer patches
`sim_turns.plan_defender_block`; a rebuilt "base" order matched the
project code exactly on seeds 0 to 3; outputs `q78_*.txt`; seeds 0 to
19, `--jobs 4`): today 33 goals, 33 saves, 55 stuck (17%); A (near
goal: block shot, close shot, block lanes, close lanes) 33 goals, 38
saves, 32 stuck (10%), attacker mean 262 ms; B (held pass-lane blocker
may block the shot line) 32, 45 saves, 54 stuck, 340 ms; D (both) 31,
40, 32 stuck, 356 ms. Goals do not move; A cuts stuck attacks. Asked
**Q81** (suggested: keep A, then measure C on top).
**Q79 answered B** (replay viewer after candidate 2). **Q81 answered B**
and A built: `sim_ai_defence.SHOT_LINE_FIRST_NEAR_GOAL` (on), `_Budget`,
`_blocks_over` and `_closing_over` (the search loops of
`plan_block_flick` and `plan_closing_move`, now with a shared budget;
results unchanged when the setting is off), `_shot_line_first` (block
shot, close shot, block lanes, close lanes), called from
`plan_defender_block` when `ball_near_shooting_area`. Tests: 2 new in
`test_sim_ai_defence.py` (closing on the shot line beats a lane block,
and the old order with the setting patched off; a reachable shot line
is still blocked); `test_sim_match.test_goal_then_conceding_team_kicks_off`
moved to seed 5 (seed 0 now scores first in the second half). 375 tests.
The trial patched only the real response; the built planner is also
used by the attacker's lookahead (`sim_ai_verify` `_ShotChecker`), so
seeds differ from the trial but totals agree: seeds 0 to 19, 33 goals
(1 own), 37 saves, stuck 34 (10%), blocked 87, attacker mean 307 ms
(scratchpad `q81_built.txt`). Not linted (no pyflakes). Rules
("Defender" priorities, "Defending") and `MODULES.md`
(`sim_ai_defence`) are now out of date: tell the user. Next: C on top
(scratch `try_shotcap.py BONUS`, shot-line moves only). **Measured** (on
top of A, lookahead patched too; `q81_C10.txt`, `q81_C20.txt`): +10
points 26 goals (9.8 per 30 min), 32 saves, blocked 93, stuck 52
(15%), 2 illegal blocks; +20 17 goals (6.4), 17 saves, stuck 65 (19%),
6 illegal. Asked **Q82** (suggested +10).
Defender scenario runs with A built (100 seeds, home; would change
again if Q82 keeps a bonus): 3 v 2 92%, 7.7, 806 (597 / 190 / 13 / 6),
6 stuck, 2 `opponent_contact`, responses 706 (306 / 282 / 0 / 118); 4 v
2 98%, 7.4, 747 (621 / 121 / 4 / 1), 1 stuck, 1 transfer, 647 (279 /
200 / 0 / 168); 4 v 4 92%, 7.1, 721 (548 / 154 / 15 / 4), 4 stuck, 4
`opponent_contact`, 621 (369 / 225 / 0 / 27); 4 v 4 keeper 60%, 8.0,
958 (601 / 284 / 64 / 9), 20 saves, 9 stuck, 7 `opponent_contact`, 3
transfer, 1 `flick_limit`, 858 (430 / 372 / 0 / 56). Per-attack goal
rates rise (fewer stuck attacks); the scenario runs without defenders
cannot change.
**Q82 answered A** and built: `sim_ai_defence.SHOT_LINE_CAP_BONUS` =
0.10; `_blocks_over` and `_closing_over` take `cap_bonus` (cap = min(1,
cap + bonus)); `_shot_line_first` passes it for the shot-line steps only.
The controller already allows a varied block-flick up to the planned
strength (`max(cap, plan.strength)` in `sim_turns`). Test
`test_shot_line_cap_bonus_turns_closing_in_into_a_block` (20 defence
tests). Rules ("Strength cap", "Defender", "Defending") and `MODULES.md`
out of date: tell the user. **Updated at the user's request** the same
session (rules, `MODULES.md`, `.github/copilot-instructions.md` for
Q80), then the replay viewer was built (Q79 B; see "Next task"), and at
the user's request: the setup screen's REPLAY SEED row; `AI_SEEDS.md`
(seed explanation and catalogue of seeds 0 to 19); `CLAUDE.md` and
`.github/copilot-instructions.md` naming `AI_SEEDS.md` as AI-maintained
("Seeds to watch"); `MODULES.md` and the rules for the replay viewer.
The user asked that every harness report names seeds to replay (saved
in "Working agreements" and in the agent memory). Candidate 3 measured
(Q83); the user chose C (trace), then D (keep 10 mm); see "Next task".
**Session ended with "EXECUTE ORDER 66"**: 396 tests pass (129 s), the
two standard scenario runs unchanged (100%, 5.4, 540 (486 / 54) and 540
(499 / 41)), the match harness seeds 0 to 9 as after Q82 (7 goals; the
baselines table row corrected, it still showed the Q77 figures). The
other eight scenario runs were last run after Q82 (defender runs) and
cannot change from the viewer work.
**Files changed in the second session of 2026-12-10:**
`sim_ai_defence.py`, `sim_match_harness.py` (`build_match`),
`demo_match.py`, new `sim_replay.py`; tests `test_sim_ai_defence.py`,
`test_sim_match.py`, `test_sim_variation.py`, `test_demo_match.py`, new
`test_sim_replay.py`; docs `SUBBUTEO_SIM_RULES.md`, `MODULES.md`,
`CLAUDE.md`, `.github/copilot-instructions.md`, `AI_QUERIES.md` (Q78 to
Q83), new `AI_SEEDS.md`, this file. `USER_NOTES.md` was edited by the
user only.

Session on 2026-12-11 (LAPTOP, versions unchanged; no outside code):
start-of-session runs (Q80 A) matched exactly: 396 tests (165 s), match
harness seeds 0 to 9 the same 7 goals, scores, attack ends, decisions,
play-outs and responses (249 s with `--jobs 2`; attacker mean 384 /
max 4136 ms). No new answers in `AI_QUERIES.md`; nothing new in
`USER_NOTES.md`. **Candidate 4, the flick delay, measured** (no project
code changed; scratch
`C:\Users\peers\AppData\Local\Temp\claude\s\288799592529\scratchpad\try_delay.py
DELAY FIRST COUNT JOBS` wraps `sim_match_harness.build_match` in a
worker initializer to pass `flick_delay_seconds` (a module constant
patch would not work: `Match` binds it as a default argument);
`same_play.py` and an inline half-by-half check; `sum_delay.py` adds
the outputs `d{1,2,3}_{0,20,40}.txt`). Found: `DEFAULT_FLICK_DELAY_SECONDS`
= 1.0 (`sim_turns`) is set after each settled flick, block-flick,
no-move and loss; after an attacking flick with the defence active it is
replaced by the 0.10 s window, so per attacking flick the clock gains
about window + one delay. The delay changes **pace only**: seed 3 (60 s
halves) plays an identical first half at 1 s and 2 s (2 s just stops
sooner, 45 of 64 events); the second half differs from its first flick
because the match's flick generator continues from where the first half
stopped. Seeds 0 to 59 (1 s reproduces 26 goals on 0 to 19 and 38 on
20 to 39): 1 s 90 goals (11.2 per 30 min), 100 flicks a match, 2.4 s
of clock per flick; 2 s 65 (8.1), 71, 3.4 s; 3 s 42 (5.2), 55, 4.4 s.
Attack-end shares unchanged within chance apart from time up (12 / 17 /
21%). Asked **Q84** (suggested B, 2 s, if the slower pace looks right
in the view; else A).
**User watched seed 18 in the replay viewer** (first window use of the
viewer): away pieces right next to the ball miss it at about 01:27 and
02:27. Traced (scratch `trace_miss.py SEED`, hooks
`TurnController._finish_attack_planning` and `_vary`, re-simulates the
plan exact and varied): all five missed flicks in seed 18 were planned
razor-thin cuts, aim line 17.8 to 20.1 mm from the ball centre (contact
< 20.25 mm); exact replays all touch and keep the ball, varied ones
(0.44 to 0.92 deg) miss. Cause: `_ball_contact_plan` accepts
`alignment > 0.25` (approach up to about 75 deg off the ball's line).
Seeds 0 to 19 (`edge_stats.py`): 2,001 attacking flicks, 42 missed;
202 flicks (10%) aimed 17 mm or more off centre, 24 of them missed (12%,
57% of all misses); under 14 mm, 13 of 1,642. Of the 202: planned 164
(advance 106, pass 25, setup 21, shot 12), last resort 38. Asked
**Q85** (suggested A: planned flicks' aim within 16 mm of the ball
centre, named setting, last resort exempt; measure on 60 seeds first).
**Answers (user, in `AI_QUERIES.md`):** **Q84 B** (2 s) and "perhaps a
longer delay after goals" (asked as **Q86**: suggested 10 s, with the
pieces sliding back to formation in the view). **Q85:** the user asked
whether accuracy should depend on skill and on the piece's distance
from the ball; answered there (the error is an angle, so distance
already counts; these misses had 0.15 to 0.35 mm margin, so the cause
is the flick chosen; distance-dependent error noted under T3), still
waiting on A / B / C. **Q84 built:** `sim_match.MATCH_FLICK_DELAY_SECONDS
= 2.0` (comment; `Match` default; the `DEFAULT_FLICK_DELAY_SECONDS`
import dropped). The AI tester keeps `TRAINING_FLICK_DELAY_SECONDS`;
the scenario harness has no pause. Three tests needed a goal in a short
match and moved seed: `test_sim_match.test_goal_then_conceding_team_kicks_off`
seed 5 to 19 (home goal at about 37 s; seed 5's old goal was 11 s into
the second half), `test_sim_replay` `SEED` 9 to 7 and
`test_demo_match.ReplayPlayerTests` 9 to 7 (20 s halves, an away goal
at 02:00 + 11.8 s), with its "Replay seed 7" label. 396 tests pass; the
two standard scenario runs unchanged; match harness seeds 0 to 9 10
goals (was 7; seeds 0 to 59 trial 8.1 per 30 min); quick check 0-0.
`AI_SEEDS.md` refreshed (scratch `seed_catalogue.py 0 20` from the
2026-12-10 scratchpad; output `catalogue_q84.txt` in this session's):
16 goals, 20 saves, 4 play-outs, no illegal blocks. The rules ("Match
flow (headless)", "Match harness" reference result, the per-decision
clock) are out of date for Q84: tell the user. Not linted (no
pyflakes).
**Q86 answered A with D, built, then revised by the user** ("A with D
later once the simulation is built and fully tuned, for now go for 5
seconds"; in session: "park the long pause"). Built in `sim_match`:
`GOAL_RESTART_SECONDS` = 5.0 (was 2.0), counted once the ball and every
piece have stopped (was counted from the goal, concurrently; the rules
already said "once the ball has stopped"); `GOAL_RESET_SLIDE` = False
and `Match(goal_reset_slide=)`: when on, every field piece, keeper and
the ball slide linearly to their kick-off spots over the pause (placed,
not simulated; `_advance_goal_restart`, `_kick_off_targets` (shared
with `_kick_off`), `_reset_slide`, property `resetting` = the pause has
started); time up clears it. Tests: new `test_sim_match.GoalResetTests`
(slide switched on: halfway positions, exact kick-off spots; default:
board stays put, pause = 5 s of clock; time up during the pause). 399
pass; harness seeds 0 to 9 the same scores as with the 2 s goal pause
(705 flicks); quick check 0-0; `AI_SEEDS.md` refreshed (16 goals, 19
saves, 5 play-outs; output `catalogue_q86.txt`). The user's question
(is 10 s enough for 10 pieces?) answered in `AI_QUERIES.md`: about 2.5
s per piece per team; settle when the slide is unparked.
**Q85 A measured** (scratch `try_cut.py LIMIT FIRST COUNT JOBS` wraps
`sim_ai_brain._ball_contact_plan` and refuses plans whose aim passes
the ball centre by more than LIMIT; `plan_last_resort_flick` exempt via
a flag, also patched in `sim_turns`; `sum_runs.py PREFIX...` totals the
`PREFIX_{0,20,40}.txt` outputs). Both runs on the 10 s goal pause code
(the 5 s edit landed after the last 16 mm group had started; checked by
file times). Seeds 0 to 59: today 56 goals (2 own), 63 saves, 71
missed, 45 fouls, sampled 1,296, mean 290 ms; 16 mm 41 (3), 45, 39, 64,
1,537, 318 ms. Not kept (weakens the attack). Seed 15 traced: misses
also from sampled flicks 250 to 390 mm out aimed 14 mm off centre, and
one 554 mm flick that fell short. Asked **Q87** (A: risky if aim offset
> 20.25 - distance x tan(1.5 deg); ranked below safe flicks of the same
kind, not refused; planned and sampled; one named setting; measure on
60 seeds).
**Q87 answered A and measured** (scratch `try_margin.py ERROR_DEG FIRST
COUNT JOBS`: wraps `_rank_key` and `_sampled_rank_key` to insert a
"risky" element after the category, and `plan_verified_team_flick` (in
`sim_ai_verify` and `sim_turns`) to keep a stack of the boards planned
on; 0 deg reproduces the harness exactly). Seeds 0 to 59, current code
(2 s pause, 5 s goal pause): today 58 goals (2 own), 62 saves, 71
missed, 62 stuck, mean 288 ms; 1.5 deg 44 (4), 42, 64, 85, 286 ms. Not
kept. Asked **Q88** (A: leave misses to traits; B: mark only aims with
under 1 mm to spare; C: bring a distance-dependent aim error forward for
equal players, smaller within about 100 mm of the ball; suggested C,
else A).
**Q88 answered C (session) and built:** `sim_variation.FlickVariation`
gains `close_range_mm` (100; 0 turns it off) and
`close_range_aim_factor(variation, distance_mm)` (distance / range, at
most 1); `TurnController._vary(..., at_ball=True)` scales the aim error
for the attacking flick (kick-off included) and the dummy flick, by the
piece's centre distance from the ball; block-flicks unchanged. Tests:
`CloseRangeAimTests` (3) and defaults / bad-settings checks. Measured
(scratch `try_close.py CLOSE_MM FIRST COUNT JOBS`, `edge_dist.py`;
outputs `c100_*` against `m0_*`): seeds 0 to 59, goals 58 (2 own) to 61
(5), saves 62 to 50, missed 71 to 62, stuck 62 to 78, fouls 49 to 62,
attacker mean 288 to 304 ms: within chance. Misses within 100 mm, seeds
0 to 19: 2 of 693 to 1 of 689; misses are mostly flicks from 250 mm or
more (19 of 300). Three `test_sim_match` tests needed a goal early in a
120 s half and moved from seed 19 to seed 8 (home goal at about 22 s).
Match harness and `AI_SEEDS.md` refreshed (19 goals, 18 saves, 3
play-outs, 3 illegal block-flicks). **Seen:** seed 11 (harness
settings) loops from 02:51 to the end: Home stuck, then Away's flick
sends the ball onto its own goal line inside the goal-area span
(possession passes back), 14 stuck attacks and 12 transfers. Not traced
yet; a candidate 6 item. The rules ("Flick accuracy"; also "Match flow
(headless)", "Match harness" and the goal pause for Q84 and Q86) and
`MODULES.md` (`sim_variation`, `sim_turns`, `sim_match`) are out of
date: tell the user.
**Docs updated at the user's request (end of 2026-12-11):** rules
"Flick accuracy" (new "Close to the ball" item), "Implementation status"
("Flick accuracy", "Match flow (headless)": the 2 s pause between
flicks and the 5 s goal pause, slide parked; "Match harness" reference
result for the current code; "Tuning for realistic play"); `MODULES.md`
(`sim_turns` flick variation, `sim_variation` `close_range_mm` and
`close_range_aim_factor`, `sim_match` goal pause, slide and flick delay,
the tests rows for `test_sim_variation`, `test_sim_match`,
`test_demo_match` and `test_sim_replay`). All docs are up to date.
**Session ended with "EXECUTE ORDER 66"**: after the last code change
the suite (401 tests), the two standard scenario runs (unchanged: 100%,
5.4, 540 (486 / 54) and 540 (499 / 41)), the quick check (0-0) and the
match harness (seeds 0 to 9, the row in "Next task") were run;
`AI_SEEDS.md` is for the final code.
**Files changed on 2026-12-11:** `sim_match.py`, `sim_turns.py`,
`sim_variation.py`; tests `test_sim_match.py`, `test_sim_variation.py`,
`test_sim_replay.py`, `test_demo_match.py`; docs
`SUBBUTEO_SIM_RULES.md`, `MODULES.md`, `AI_QUERIES.md` (Q84 to Q88, T3
note), `AI_SEEDS.md`, this file. `USER_NOTES.md` was not changed.

Session on 2026-12-12 (LAPTOP, versions unchanged; no outside code):
start-of-session runs (Q80 A) matched exactly: 401 tests (109 s), match
harness seeds 0 to 9 the same 9 goals, scores, attack ends, decisions,
play-outs and responses (143 s with `--jobs 2`; attacker mean 303 /
max 4836 ms). No new answers in `AI_QUERIES.md`. `USER_NOTES.md` has
two new items: (1) can pygame draw team logos (circular badge with
text round it, shield, a baseball-style letter)? Answered in session
(yes, with basic shapes, `gfxdraw` antialiasing, per-letter rotated
text; demonstration only, no design code touched). (2) can the replay
viewer show a match with no randomness? The harness already has
`--no-variation`; the replay viewer does not (`demo_match.new_replay`
always uses `MatchSettings` with variation on). Measured exact matches
(seeds 0 to 3, `--no-variation`): every one 1-1, 8 attacks, 70 flicks,
0 saves, 0 stuck; they differ only in who kicks off (the coin toss),
so an exact replay is one match (two, mirrored). The user agreed the
exact match should also switch the coin toss off (one match per
formation and half length) and asked for it to be built first, then
to discuss the logo idea further. **Built:** `demo_match.exact_settings`
(variation and coin toss off), `is_exact`, `EXACT_SEED` = 0,
`new_replay(..., exact=False)`, an EXACT button on the setup screen's
replay row (`setup_button_rects` key `"exact"`, right of REPLAY; hint
shortened to fit 640 px), `--exact` on the command line (with
`--formation` and `--half-minutes`), side text "Exact match, no
randomness". Tests: `ExactMatchTests` (3: settings; seeds 0 and 5 give
byte-identical frames and the same events, home kicks off; `new_replay`
ignores the seed), layout and argument checks extended; full suite
passes (404 tests). Rendered
headlessly at 1280 x 900 and 640 x 480; not yet seen in a window by the
user. Matches unchanged (view only), so `AI_SEEDS.md` and baselines
stand. `MODULES.md` (`demo_match` row) and the rules ("Replay viewer")
do not mention EXACT: tell the user. Not linted (no pyflakes).
The user said EXACT is exactly what was wanted. New idea from the user:
show the touch count on the score bug, NFL style (this is the "Score
bug touch-count indicator" under "Later ideas"). Asked as **Q89**
(suggested A: three pips beside the attacking team's badge plus a
possession marker, match view and replay viewer; replay frames would
need to record touch counts; design standard change, so a rules
update). Next free question number: Q90. Mock-ups (scratch
`touch_mockups.py`, renders `touch_options_*.png`, `touch_option_D_*.png`):
A and B hit the timer on the home side at 640 x 480; C fits but
covers some pitch. The user asked for D (A and C combined: a tab under
the score pill with the triangle at the possessing team's end and the
three pips) and then chose **D reversed: pips show touches left** (all
lit before the first touch, the one farthest from the triangle empties
first). **Q89 answered.** The user then said build it and update the
docs alongside. **Built:** `sim_scorebug` (`TOUCH_YELLOW`, `PIP_EMPTY`,
`MAX_TOUCHES`, `POSSESSION_SIDES`, `touch_indicator_pips`,
`draw_touch_indicator`, `draw_scorebug(..., possession=None,
touches_left=3)`; unchanged pixels without `possession`);
`demo_match.touch_indicator(match)` (team, touches left of the ringed
piece; `None` at half and full time), passed to the score bug;
`sim_replay` records `home_attacking` and `active_touches` per frame and
`_ReplayController` gains `attacking_team` and `touch_counts`;
`demo_scorebug` shows home with two left. Tests: new
`test_sim_scorebug.py` (6; `sim_scorebug` caches its fonts, so an
earlier test's `pygame.quit()` leaves dead fonts: the class clears the
caches in `setUpClass` and does not quit), one replay-frame test in
`test_demo_match.py`. Full suite: **411 tests pass** (83 s). Rendered headlessly at both sizes;
not yet seen in a window by the user. **Docs updated at the user's
request:** rules ("Score bug rendering standard": new "Touch indicator"
item and "Integration"; "Match view"; "Replay viewer" with EXACT and the
indicator) and `MODULES.md` (`sim_replay` frames, `sim_scorebug` row,
`demo_match` row with EXACT and the indicator, `demo_scorebug` row,
tests rows for `test_demo_match.py` and new `test_sim_scorebug.py`).
All docs up to date. The "Score bug touch-count indicator" later idea
is now built. Matches unchanged (drawing only). Then, at the user's
request, the tab's yellow outline was removed (code, rules "Touch
indicator" item, `MODULES.md`); score bug and match view tests pass.
The user's window screenshot (1920 x 1080) then showed the pips
crowding the pill: with no outline the tab is invisible (its fill is
the frame colour) and it started 2 px above the pill's bottom. Fixed:
`TOUCH_TAB_GAP` = 3 px below the pill, pips smaller (radius 0.14 of the
row height, was 0.18; tab 2r + 4 tall, was 2r + 8). Clear of the pill
and the touchline at 1920 x 1017 and 1280 x 900; at 640 x 480 it
overlaps the top of the pitch (the frame is too shallow), readable on
its dark fill. Rules and `MODULES.md` updated to match. Then (user:
the pips shifted on a change of possession, distracting) the middle pip
is fixed on `center_x` (the halfway line; `draw_scorebug` passes its
`center_x`, not the pill's centre) and the tab leaves room for a
triangle at both ends, so only the triangle moves; new test
`test_nothing_moves_on_a_change_of_possession` (412 tests in all).
Rules and `MODULES.md` updated.
**Exact match traced** (user's screenshot at 01:00: why does the last
Home defender not block before the first goal?). Scratch
`trace_exact.py` and `diag_block.py` in the session scratchpad. At
59.5 s the ball is at 158, 496 mm (last touch away-1); Home's response
is `block_none`; Away scores at 62.0 s. All four Home field pieces
already block a pass lane (home-3 the lane to away-4; home-1, home-2,
home-4 the lanes to away-2 and away-3, which are about 740 mm from the
ball, beyond flick range), so Q28 holds them all and the open shot line
gets no move. home-3 could have blocked it (spot 116, 470 mm, strength
0.39 within its 0.40 cap, simulated legal). Asked **Q90** (A free a
lane blocker for the shot line near goal, which was Q78 B; B count only
pass lanes to receivers within reach; C both, suggested; D leave).
Next free question number: Q91.
**Logo templates drafted** (user's `USER_NOTES.md` idea; scratch
`logo_templates.py`, render `logo_templates.png`: roundel, shield
crest, varsity letter, hexagon, built from team colours and names, at
large and 30 px sizes; no project code). The user liked them and
suggested a logo design studio with an exportable spec; asked as
**Q91**; the user deferred it to team development ("Later ideas"). Next free question number: Q92.
**Q90 answered C** (user, in `AI_QUERIES.md`). Built behind two settings
in `sim_ai_defence.py`, off until the user decides:
`FREE_LANE_BLOCKER_FOR_SHOT` (in `_shot_line_first`, a "block_held" step
after blocking the shot with free pieces: held lane blockers, nearest
first, full block only, same budget and bonus) and
`PASS_LANES_IN_REACH_ONLY` with `PASS_LANE_REACH_MM` = 700 (in
`defender_routes`; measured: a full flick carries the ball 683 mm from
touching, 627 mm from 50 mm back). Off reproduces the baseline exactly
(seeds 0 to 3). Measured (scratch `try_q90.py A B FIRST COUNT JOBS`,
outputs `c90_*`, baseline `base_*` = last session's `c100_*`,
`sum_runs.py`): seeds 0 to 59, goals 61 (5 own) to 48 (3), 7.6 to 6.0
per 30 min, saves 50 to 33, stuck 78 to 62, blocked 193 to 183,
attacks 686 to 628, defender no move 355 to 398, attacker mean 304 to
278 ms. Exact match with C: 1-1, first goal 01:31 (was 01:02). Not
yet kept; no tests for the settings yet. The user asked for 60 more seeds first
(`sum_runs.py` now takes `FIRSTS`): seeds 60 to 119, goals 56 (4 own)
to 39 (5), saves 50 to 39, stuck 49 to 55, defender no move 311 to
428. All 120: goals 117 to 87 (7.3 to 5.4 per 30 min), saves 100 to 72,
stuck 127 to 117. Confirmed.
**Q90 C kept** (user: "Yes, keep C and update the docs"):
`FREE_LANE_BLOCKER_FOR_SHOT` and `PASS_LANES_IN_REACH_ONLY` on in
`sim_ai_defence.py`; two tests in `test_sim_ai_defence.py` (lanes beyond
700 mm left out; the 00:59 exact-match board: both off no move, B only
home-4 closes in, both on home-3 blocks the shot line). 414 tests pass
(122 s). Docs updated at the user's request: rules ("Equal AI players"
bullet, "Intercept passes", "Near goal, the shot line first",
"Defending", scenario and match harness figures, "Tuning"),
`MODULES.md` (`sim_ai_defence` routes and `_shot_line_first`, the tests
row), `AI_QUERIES.md` (Q90 kept). New baselines: the two standard runs
unchanged; the four defender scenario runs changed (per-attack goal
rates fall about 8 to 11 points: 69%, 74%, 66%, 34%); match harness
seeds 0 to 9: 8 goals, 6.0 per 30 min; quick check 1-0. `AI_SEEDS.md`
refreshed (output `catalogue_q90.txt` in this session's scratchpad):
16 goals, 0 own, 13 saves, 5 play-outs, 2 illegal block-flicks; the
seed 11 loop no longer happens (seed 11 now 1-0, three saves 01:10 to
01:25). Not linted (no pyflakes).
The user asked whether docs needed updating: the rules, `MODULES.md`,
`AI_SEEDS.md` and `AI_QUERIES.md` were current; stale passages in this
file (baselines heading, the seed 11 loop task, question numbers) were
fixed. Logo templates drafted and Q91 deferred (see "Later ideas").
**Session ended with "EXECUTE ORDER 66"**: after the last code change
the suite (414 tests, 122 s), all ten scenario runs, the quick check
(1-0) and the match harness (seeds 0 to 9: 8 goals) were run; the
baselines table is current and `AI_SEEDS.md` is for the final code.
**Files changed on 2026-12-12:** `demo_match.py` (EXACT, touch
indicator), `sim_scorebug.py` (touch indicator), `sim_replay.py`
(touch counts in frames), `demo_scorebug.py`, `sim_ai_defence.py`
(Q90); tests `test_demo_match.py`, `test_sim_ai_defence.py`, new
`test_sim_scorebug.py`; docs `SUBBUTEO_SIM_RULES.md`, `MODULES.md`,
`AI_QUERIES.md` (Q89 to Q91), `AI_SEEDS.md`, this file. `USER_NOTES.md`
was edited by the user only.

Session on 2026-12-13 (LAPTOP, versions unchanged; no outside code):
start-of-session suite 414 tests pass (160 s, alongside the harness);
match harness seeds 0 to 9 identical to the baseline (8 goals, same
scores, attack ends, decisions, play-outs and responses; 189 s with
`--jobs 2`, attacker mean 413 / p95 1250 / max 5607 ms, run alongside
the tests, so not comparable).
No new answers in `AI_QUERIES.md`. `USER_NOTES.md` has new items:
(1) seed 15, before the only goal (01:13), and the EXACT match: why
does the defender sit in front of the keeper instead of closing on the
ball? Traced (scratch `trace_goal.py PROJECT SEED START [exact]` in
`C:\Users\peers\AppData\Local\Temp\claude\s\830351335481\scratchpad`):
shot-line spots run up to the goal line and the cheapest is used, so
home-4 parks beside its keeper (seed 15 at 40, 378 mm; EXACT at 35,
400 mm), still counts as blocking the shot line, and the next response
moves home-3 to a pass lane; the goal follows. Asked **Q92** (A: no
shot-line spots or "blocked" credit inside the goal area; B: rank
shot-line spots by goal-mouth coverage; C both; measure first).
(2) rename EXACT to UNSEEDED and (3) a GOAL! overlay: asked **Q93**
with suggested defaults. Next free question number: Q94. Candidate 5
(attacker decision time) planned, measurement not started.
**User responses:** Q93 (1) agreed and built: `demo_match` setup button
and hint read UNSEEDED, replay side text "Unseeded match, no
randomness", `--unseeded` added with `--exact` kept as an alias
(`dest="exact"`); internal names (`exact_settings`, `is_exact`,
`EXACT_SEED`) unchanged; `test_demo_match` updated (side text, the new
flag); 33 match view tests pass; setup screen rendered at 640 x 480,
the button fits. The rules ("Replay viewer") and `MODULES.md`
(`demo_match` row) still say EXACT: tell the user. Q93 (2): the user
asked for drafts; three rendered (scratch `mockups.py`, outputs in the
scratchpad `mock` folder: A outlined text, B banner, C pill). Q92: the
user asked whether H4 is treated as already well placed; answered yes
in `AI_QUERIES.md` with a labelled board picture.
**Then (user, session): Q93 B (banner) and Q92 "measure all three".**
Built Q93 B: `sim_match.GOAL_BANNER_FADE_IN_SECONDS` (0.3),
`GOAL_BANNER_FADE_OUT_SECONDS` (1.0), `Match.goal_banner_alpha`
(phase `goal` only, so not after time up); `sim_replay` records it per
frame (`ReplayFrame.goal_banner_alpha`); `demo_match.goal_banner_text`,
`_draw_goal_banner` (drawn after the ball, before the frame UI; fonts
not cached because cached fonts die with `pygame.quit()`). Tests:
`test_sim_match.GoalResetTests.test_goal_banner_fades_in_and_out`,
`test_demo_match` `test_frames_carry_the_goal_banner`; 46 tests in the
three affected files pass. Matches unchanged (drawing only). Rendered
at 1280 x 900 and 640 x 480; not yet seen in a window by the user.
Built Q92 A and B behind `sim_ai_defence.SHOT_BLOCK_OUTSIDE_GOAL_AREA`
(with `SHOT_BLOCK_MIN_DEPTH_MM` = 60: no shot-line spots, and no
"already blocking" credit, within 60 mm of the defended goal line, via
`_deep_enough_for_shot_block` in `piece_blocks_route` and
`_route_spots`) and `SHOT_SPOTS_NEAR_BALL_FIRST` (full shot-line blocks
sort reachable spots by distance from the ball, then strength; closing
moves unchanged); both off. Measuring with scratch `try_q92.py A B
FIRST COUNT JOBS` (worker initializer), outputs `q92{A,B,C}_{0,20,40}.txt`
against `base_*` (copies of the 2026-12-12 `c90_*`, the current code);
`sum_runs.py` totals.
**Q92 measured** (seeds 0 to 59): today 48 goals, 33 saves, 62 stuck;
A 37 / 56 / 83 (attacker mean 278 to 309 ms); B 54 / 43 / 72, illegal
blocks 7 to 14; C 48 / 65 / 76, 339 ms. Results under Q92 in
`AI_QUERIES.md`; suggested: confirm A on seeds 60 to 119 (baseline
`c90_{60,80,100}.txt` in the 2026-12-12 scratchpad
`C:\Users\peers\AppData\Local\Temp\claude\s\916399122902\scratchpad`). Seen: with
A on, the ball inside the goal area leaves no shot-line spot at all
(seed 15 goal at 01:36). Both settings still off.
User (session): yes, confirm A on seeds 60 to 119 and measure the
refinement. Built `SHOT_BLOCK_IN_GOAL_AREA_WHEN_BALL_IS` (off): with the
ball itself within 60 mm of the goal line, A's limit is lifted.
`try_q92.py` takes a sixth argument R for it; outputs
`q92A_{60,80,100}.txt` and `q92R_*` (A plus R, seeds 0 to 119).
**Measured over 120 seeds:** today 87 goals / 72 saves / 117 stuck /
285 ms; A 80 / 122 / 156 / 288 ms; A + R 78 / 75 / 133 / 320 ms. Goals
unchanged within chance (seeds 60 to 119: A 43 against 39); A raises
saves in every set. Asked under Q92 (A alone, A with R, neither;
suggested A alone).  (`sum_runs.py` prints the
attacker mean wrong for other than 60 seeds; it divides by 60.)
**Q92 A kept (user: "Keep A alone and update the docs").**
`SHOT_BLOCK_OUTSIDE_GOAL_AREA = True`; B and the refinement off (named
settings for T6). Tests: `test_no_shot_block_credit_beside_the_goalkeeper`
(seed 15's 01:10 board: before, home-3 to a pass lane; now home-4 steps
up to 81 mm, a full shot-line block) and
`test_shot_block_in_goal_area_when_the_ball_is_there`. 418 tests pass
(108 s); no test needed a new seed. Baselines rerun (table above): the
two standard runs, the 4-piece blocker run and the two keeper runs
without defenders unchanged; the 3-piece blocker run 574 to 568
decisions; defender runs changed (without a keeper the per-attack goal
rate rises, since a ball in the goal area gets no shot-line block; 4 v 4
with keeper 34% to 23%, saves 17 to 34). Match harness seeds 0 to 9: 8
goals, 14 saves. `AI_SEEDS.md` refreshed (scratch `seed_catalogue.py 0
20`, output `catalogue_q92.txt`): 15 goals (1 own), 17 saves, 2
play-outs, 2 illegal block-flicks; seed 15 now scores at 01:36.
**Docs updated at the user's request:** rules ("Defender" rule 2 and
"Near goal, the shot line first", "Defending", scenario and match
harness figures, "Match view" GOAL! banner, "Replay viewer" UNSEEDED),
`MODULES.md` (`sim_ai_defence` blocking test and the unkept settings,
`sim_match.goal_banner_alpha`, `sim_replay` frame field, `demo_match`
row, tests rows), `AI_SEEDS.md`, `AI_QUERIES.md` (Q92, Q93). All docs
up to date. Not linted (no pyflakes).
**Files changed on 2026-12-13:** `sim_ai_defence.py` (Q92),
`sim_match.py`, `sim_replay.py`, `demo_match.py` (banner, UNSEEDED);
tests `test_sim_ai_defence.py`, `test_sim_match.py`,
`test_demo_match.py`; docs `SUBBUTEO_SIM_RULES.md`, `MODULES.md`,
`AI_QUERIES.md` (Q92, Q93), `AI_SEEDS.md`, this file. `USER_NOTES.md`
was not changed (its four items are now handled).
**Session ended with "EXECUTE ORDER 66"**: after the last code change
(Q92 A kept) the suite (418 tests, 108 s), all ten scenario runs and the
match harness (seeds 0 to 9: 8 goals, 14 saves) were run and are the
baselines in "Next task"; quick check 0-1 (was 1-0). Only docs changed
after that. `AI_SEEDS.md` is for the final code. All docs (rules,
`MODULES.md`, `AI_SEEDS.md`, `AI_QUERIES.md`) are up to date; nothing
else is out of date. Next session: candidate 5, attacker decision time.

Session on 2026-12-15 (LAPTOP, versions unchanged; no outside code):
start-of-session runs matched exactly: 418 tests (145 s, alongside the
harness), match harness seeds 0 to 9 the same 8 goals, scores, attack
ends, decisions, play-outs and responses (164 s with `--jobs 2`;
attacker mean 350 / p95 1037 / max 3885 ms). No new answers in
`AI_QUERIES.md`. `USER_NOTES.md` has new items: the defence now
counters most attacks, goals come from mistakes; "lone wolf" attacks;
attack in pairs (one-twos, screenshot `Screenshots/S2_0040.png`, seed 2
00:40) and pieces taking turns one flick each; hard flicks (seed 1
01:35, seed 2 01:05, seed 5 01:15); seed 3 keeper and post; seed 4
00:10 angled shot; seed 5 01:20 small flicks near goal; the GOAL!
banner liked (now seen in a window). Traced, no project code changed
(scratch `trace_flicks.py PROJECT SEEDS [FROM TO]` and
`trace_shots.py PROJECT SEED FROM TO` in
`C:\Users\peers\AppData\Local\Temp\claude\s\389128825390\scratchpad`).
Seeds 0 to 19: 1,398 attacking flicks, sources planned 895 / sampled
423 / last resort 80; actions advance 1,108, pass 131, setup 122, shot
37; runs by one piece: 241 of three, 132 of two, 431 of one. Sampled
median strength 0.66 (planned 0.50), 30 sampled flicks moved the ball
over 300 mm. Findings and options asked as **Q94** (pair play:
A alternate when safe, B pass to bring a partner in, C one-two
lookahead, D A+B; suggested measure A, B, D) and **Q95** (hard flicks:
suggested trace seed 5 01:14 first). Seed 4: home-1 had away-3 between
it and the ball; the only scoring shot was home-2's from 344 mm, missed
by flick error. Seed 5 01:22: no simulated scoring shot (Q64), so small
advances. Candidate 5 waits behind Q94 and Q95. Next free question
number: Q96.
User (session): measure Q94 A, B and D and trace seed 5. **Seed 5
01:14 traced** (scratch `trace_decision.py`, `trace_cut.py`): away-2 on
its third touch, no planned flick, only sampled; the Q44 lookahead cut
off the 0.72 and the first 1.00 flick, and only a 1.00 flick sending
the ball about 430 mm kept a route, so the hard flick is a lone-run
symptom. **Q94 measured** (scratch `try_pairs.py A B FIRST COUNT JOBS
TAG`: worker initializer inserts the elements after the support rank in
`_rank_key` and `_sampled_rank_key`, keeps a stack of (world,
touch_counts) from `plan_verified_team_flick`, logs flicks to
`flicks_TAG_pid.txt`; `sum_flicks.py TAG`; `sum_runs.py p0 pA pB pD`;
off reproduces the baseline exactly; baseline outputs `base_*` = the
2026-12-13 `q92A_*`). Seeds 0 to 59: today 37 goals (5 own), 56 saves,
83 stuck, 63 missed, 725 third touches; A 44 (6), 56, 83, 94 missed, 608;
B 39 (4), 58, 92, 76, 691; D 39 (8), 59, 73, 69, 613. A is the only one
that raises attacking goals (32 to 38, shots 97 to 129) but misses rise
by half; none ends the lone runs (partners too far in the line
defence). Results and options under Q94 (suggested: confirm A on
seeds 60 to 119, baseline `q92A_{60,80,100}.txt` in the 2026-12-13
scratchpad; then measure with the 2-2 formation). No project code
changed this session.
User (session): confirm A on seeds 60 to 119, then try the 2-2.
`try_pairs.py` reads `FORMATION` from the environment; outputs
`pA_{60,80,100}`, `t0_*`, `tA_*`, `tB_*`, `tD_*` (2-2, seeds 0 to 59).
A on seeds 60 to 119: attacking goals 39 against 39, stuck 73 to 98;
over 120 seeds 71 to 77, so not confirmed. 2-2 today against line
today (seeds 0 to 59): attacking goals 32 to 46, shots 97 to 140, stuck
83 to 61; on the 2-2, A, B and D give 48, 46, 47. The formation matters
far more than the ranking; third-touch runs stay about 18%. Options
under Q94 (suggested: keep none, note the formation result for T10,
move on to candidate 5).
User (session): seed 6 (2-2) own goal at 01:50 looks like a flaw.
Traced (scratch `og_check.py`): ball 108 mm from Home's goal line in
front of the mouth, home-2 beyond it; an exploratory 0.72 flick through
the ball toward its own goal, which in the exact simulation rebounds off
Home's own keeper (+109 mm, kept), so it was accepted; with aim errors
up to 0.5 deg it still rebounds, from 0.75 deg it goes in (real error
0.748 deg). Asked **Q96** (A rank own-keeper rebounds with the dead
ends; B refuse a flick touching the own keeper or ending near the own
goal if either aim limit, 1.5 deg, puts it in; C both; suggested B).
Next free question number: Q97.
Q96 answered in session (never play off the own keeper): built as
`sim_ai_verify.NEVER_PLAY_OFF_OWN_KEEPER` (on), `FlickOutcome.own_keeper_contact`
and `off_own_keeper` (excluded from `keeps_possession` and
`is_legal_touch`); tests `OwnKeeperTests` (3, the seed 6 board). On that
board the AI now plays home-1's 13 mm nudge. Seeds 0 to 59: goals 37 (5
own) to 42 (5), saves 56 to 62, stuck 83 to 74, goal-line transfers 68
to 46; 16 of 60 matches changed. User asked for a shot-speed review:
**Q97**. Next free question number: Q98.
**User (session): keep Q96, update the docs, test Q94 C next session,
then "EXECUTE ORDER 66".** Docs updated at the user's request: rules
(new "Never off the own goalkeeper" bullet under "Attacking flicks",
the last-resort flick, "Simulation-verified flicks", the last-resort
implementation item, the match harness reference result), `MODULES.md`
(`sim_ai_verify` `keeps_possession` / `is_legal_touch`, the
`test_sim_ai_verify.py` row), `AI_SEEDS.md` (seeds 0 to 19 after Q96:
15 goals, no own goals, 22 saves, 3 play-outs, 3 illegal
block-flicks), `AI_QUERIES.md` (Q94 to Q97). **Session ended with
"EXECUTE ORDER 66"**: after the last code change the suite (421 tests,
96 s), all ten scenario runs (identical to the baselines) and the match
harness (seeds 0 to 9: 6 goals, 16 saves) were run; quick check 0-1.
Pyflakes not run (not installed). **Files changed on 2026-12-15:**
`sim_ai_verify.py` (Q96), `test_sim_ai_verify.py`; docs
`SUBBUTEO_SIM_RULES.md`, `MODULES.md`, `AI_SEEDS.md`, `AI_QUERIES.md`
(Q94 to Q97, T10 note), this file. `USER_NOTES.md` and `Screenshots/`
were added or edited by the user only.

Session on 2026-12-16 (LAPTOP, versions unchanged; no outside code):
start-of-session suite and match harness started in the background. No
new answers in `AI_QUERIES.md`; nothing new in `USER_NOTES.md`. Q94 C
(the one-two lookahead) planned: hook in `sim_ai_verify._select` (used
by planned and sampled flicks), design asked as **Q98** (suggested A:
defender reply played between the flicks, 3 checks, 6 follow-ups,
ranked after the safety keys, before progress). Start-of-session runs
matched exactly (421 tests, 126 s; match harness seeds 0 to 9 identical,
148 s with `--jobs 2`, attacker mean 318 / p95 984 / max 4737 ms,
alongside the tests). **User answered Q98 A and Q97 A** (measure A
after Q98). **Q98 A built** in `sim_ai_verify.py`, off:
`ONE_TWO_LOOKAHEAD`, `MAX_ONE_TWO_CHECKS` (3 per `_select` call, so
up to 9 a decision if the sampled and long-sampled stages run too),
`ONE_TWO_FOLLOWUP_CANDIDATES` (6), `ONE_TWO_MIN_PROGRESS_MM` (10),
`_SAFETY_KEY_LENGTH` (5); `_ShotChecker(one_two=)` and
`good_follow_up(plan)` (flick, defender reply with an illegal block
undone and a legal one's possession state restored, keeper slide,
then up to 6 planner flicks by other pieces with touches left);
`_select` collects up to 3 usable entries with the same key up to the
safety keys and returns the first with a good follow-up;
`plan_verified_team_flick(one_two_lookahead=None)` reads the setting
at call time; the nested shot check passes False. Tests: `OneTwoTests`
(8) and `_FixedChecker.one_two`; 88 verifier tests pass. Measuring with
scratch `try_onetwo.py FLAG FIRST COUNT JOBS TAG` in
`C:\Users\peers\AppData\Local\Temp\claude\s\511795126108\scratchpad`
(baseline `base_*` rerun alongside `ot_*`, both `--jobs 2`, so timings
compare; flick logs, follow-up logs `onetwo_*`, decision times
`dec_*.json`). Q97 A found: shots aim to stop 24 mm behind the goal
line, so A needs stronger strength variants of each shot too.
**Q98 measured** (seeds 0 to 59; `base_*` off reproduces `k96_*`
exactly on seeds 0 to 19): attacking goals 37 / 37, own goals 5 / 1,
saves 62 / 43, stuck 74 / 109 (79 without seed 52), missed 65 / 89,
third touches 17% / 17%, attacker decision mean / p95 / max 303 / 881
/ 4483 ms against 486 / 1273 / 9722 ms; the choice changed in 365 of
4,028 checked selections; in 58% no checked flick had a good follow-up.
Suggested not keeping it (results under Q98). **Seed 52 deadlock**
(lookahead on, 03:01 to full time): ball at 10.5, 331.9 mm (10 mm
from Home's goal line, just outside the mouth), home-3 at 9.4, 311.7,
home-4 at 35.0, 330.4, Home keeper at 22.0, 350.5; neither team has a
verified or last-resort flick, no play-out; 30 stuck attacks. Possible
with today's code too: a candidate 6 item (see "Known issues").
**Q97 A built**, off: `PREFER_STRONG_SHOTS`, `SHOT_STRENGTH_FACTORS`
(1.5, 2, 3) and `_with_strong_shots` (each shot also offered stronger,
capped at 1.0, shots tried strongest first); `StrongShotTests` (4).
Measured with `SETTING=PREFER_STRONG_SHOTS python try_onetwo.py 1
FIRST 20 2 ss` (outputs `ss_*`). Twice this session a run was started
as a detached shell job by mistake and had to be stopped (its partial
logs deleted): always use `run_in_background`.
**Q97 A measured** (seeds 0 to 59, `ss_*` against `base_*`): attacking
goals 37 to 47 (own 5 to 3), shots 103 to 124, shot strength median
0.61 to 0.91, saves 62 to 54, goal-line transfers 46 to 62, stuck 74
to 89, missed 65 to 63, decision mean / p95 303 / 881 to 322 / 969 ms;
19 of 60 scores changed. Suggested B (confirm on seeds 60 to 119; a
new baseline is needed there, the old `q92A_6*` predate Q96).
Both settings are off; full suite **433 tests pass** (421 + 8
`OneTwoTests` + 4 `StrongShotTests`). **User: Q98 A** (not kept; code
stays, off, for T1) and **Q97 B** (confirm on seeds 60 to 119; runs
`base_{60,80,100}` and `ss_{60,80,100}` started). **Confirmed**
(seeds 60 to 119): goals 41 / 39, saves 75 / 72, goal-line transfers
56 / 57, stuck 118 / 118; over 120 seeds attacking goals 78 / 86, shot
strength median 0.66 / 0.91. Asked under Q97 whether to keep it
(suggested A, keep). **User: keep strong shots and update the docs.**
`PREFER_STRONG_SHOTS = True`; `StrongShotTests` updated (on for equal
players). **Bug found** while refreshing `AI_SEEDS.md`: a hard shot
could rebound out of the net and back in (off the keeper) and score
twice (seed 14 was 0-2 from one shot, seed 8 1-2). Fixed in
`sim_physics.py`: `PhysicsWorld._goal_this_flick` (set on a valid goal,
cleared by `flick()`, the keeper knock and `reset_pieces_and_ball`,
copied by `clone()`), so a flick scores at most once; test
`test_ball_back_into_the_net_does_not_score_twice`. The trial had
counted two such goals per 60-seed block, so strong shots over 120
seeds are 78 to **82** attacking goals. Scenario runs cannot change
from the fix (each attack ends at its first goal). Reran: 434 tests
pass; all ten scenario runs and the match harness (new baselines in
"Next task"); quick check 0-0; `AI_SEEDS.md` refreshed (15 goals, 15
saves, 4 dummy flicks, 1 illegal block-flick). **Docs updated at the
user's request:** rules (attacker priority 1 "Shoot hard", "Goal net":
one goal per flick, "Attacking AI": strong shots and the one-two item,
"Match harness" reference result, and the "Scenario harness" defender
and keeper figures), `MODULES.md` (`PhysicsWorld` one goal
per flick, `sim_ai_verify` strong shots and one-two items, the
`test_sim_physics.py` and `test_sim_ai_verify.py` rows), `AI_SEEDS.md`,
`AI_QUERIES.md` (Q97, Q98). Not linted (no pyflakes).
**Session ended with "EXECUTE ORDER 66"**: after the last code change
(the physics fix) the suite (434 tests), the match harness (seeds 0 to
9: 7 goals, 7 saves), the quick check (0-0) and all ten scenario runs
were run; the scenario runs were identical to the earlier run with
strong shots, and are the baselines in "Next task". `AI_SEEDS.md` is
for the final code. All docs are up to date; `CLAUDE.md` and
`.github/copilot-instructions.md` unchanged.
**Files changed on 2026-12-16:** `sim_ai_verify.py` (one-two, off;
strong shots, on), `sim_physics.py` (one goal per flick);
`test_sim_ai_verify.py`, `test_sim_physics.py`; docs
`SUBBUTEO_SIM_RULES.md`, `MODULES.md`, `AI_SEEDS.md`, `AI_QUERIES.md`
(Q97, Q98), this file.
Next free question number: Q99.

Session on 2026-12-17 (LAPTOP, versions unchanged; no outside code):
start-of-session runs matched exactly: 434 tests (224 s, alongside the
harness); match harness seeds 0 to 9 the same 7 goals, scores, attack
ends, saves, decisions, play-outs and responses (154 s with `--jobs 2`;
attacker mean 334 / median 207 / p95 970 / max 3125 ms, alongside the
tests, not comparable). No new answers in `AI_QUERIES.md`; nothing new
in `USER_NOTES.md`. Candidate 5 (attacker decision time) planned:
phase 1 profiles per decision (source, time and simulations per search
stage) with a scratch script on seeds 0 to 59, no project code changed;
phase 2 proposes results-identical speed-ups first, anything that
changes play only after measuring and asking (Q99 onward). The user
approved phase 1 ("once ready start phase 1"). The user also noted
(seed 8, goal-line scrambles) that the dummy goalkeeper might always be
allowed to play out a ball behind the rod keeper, which may also cover
the ball squeezed behind the keeper: recorded as **Q99** for candidate
6. Q100 (decision time: stop or go further) was added after the exact
speed-ups. Next free question number: Q101.
**Candidate 5 phase 1 done (profile, no project code changed).**
Scratch scripts in
`C:\Users\peers\AppData\Local\Temp\claude\s\934921233855\scratchpad`:
`prof_decisions.py FIRST COUNT JOBS TAG` (wraps `sim_turns._decide_attack`
and the search stages in a worker initializer; one JSON line per
attacker decision in `prof_TAG_<pid>.jsonl`: seed, clock, source, total,
per stage exclusive time, physics and clone time, simulations, physics
steps), `sum_prof.py TAG` (output `prof_summary_0_59.txt`), and
`prof_slow.py SEED MIN_MS` (cProfile of each slow decision in one match;
`slow_5.txt`, `slow_5.prof`). The wrappers change no result: seeds 0 to
9 reproduce the baseline exactly. Seeds 0 to 59 (`--jobs 2`, nothing
else running): 4,279 decisions, mean 235 / median 143 / p95 683 / max
3,562 ms; 48 goals.
- By source: sampled 1,224 decisions, mean 397 ms, 48% of all time;
  planned 2,793, 119 ms, 33%; last resort 247, 677 ms, 17% (they run the
  whole verified search first); goalkeeper 15, 1,228 ms, 2%.
- By stage: sampled flicks 39%; the planner's geometry
  (`plan_team_flick_candidates`) 22%; last resort 14%; planned flick
  simulations 14%; defender checks 6%; long sampling 3%; banks, shot
  checks, play-outs about 1% each. **Physics steps are 70% of all
  time** (16 simulations a decision, 43 steps each, 238 us a step);
  world copies under 1%.
- **Slowest decisions:** the slowest 5% spend 31% in the planner's
  geometry, 29% last resort, 24% sampled. The geometry spikes (18
  decisions over 1 s, up to 2.8 s) are all `sim_ai_brain._find_path`:
  when no route exists the A* search floods the whole 49 x 33 grid and
  rechecks every obstacle for each neighbour (about 24 times per cell);
  an advance plans up to about 20 such searches. In seed 5's slow
  decisions `_find_path` is about 90% of the geometry.
- **Physics hot spots** (cProfile): `_resolve_collision` runs for every
  pair each sub-step (55 pairs with 11 bodies; most are two resting
  pieces during a flick); pairs with a goalkeeper go straight to the full
  `_rectangle_contact` with no quick rejection; `Body.is_rectangle` is a
  property called about 650,000 times in one slow decision.
- Exact (results-identical) proposals for phase 2: (1) a blocked-cell
  table in `_find_path` (once per search, or shared within a decision);
  (2) physics: a quick rejection for goalkeeper pairs, skipping pairs
  where neither body has moved since the pair was last found apart,
  cheaper `is_rectangle`; (3) reuse the simulated outcome in the defender
  and shot checks (small). Play-changing options (fewer sampled or
  last-resort candidates, a decision time budget) only if needed, asked
  as Q100.
- Seeds with long pauses: 24 at 00:23 (3.6 s, last resort), 50 at 01:09
  (3.3 s), 56 at 01:49 (2.8 s, route search), 3 at 03:43 (2.5 s), 5 at
  00:20 (2.4 s).
**Candidate 5 phase 2 built (user: "Yes, build the Phase 2 exact
speed-ups"); every result identical.**
- `sim_ai_brain._find_path`: each grid point's blocked state is worked
  out once per search (`is_blocked`, a list indexed by cell) instead of
  once per neighbour test; same checks on the same points. Docstring
  added.
- `sim_physics._step_once`: every pair first gets `_pair_apart`, the same
  "too far apart" test, with the same arithmetic, that the full checks
  start with (`_resolve_collision`, `_circles_overlap`, and
  `_rectangle_contact` for a goalkeeper; two rectangles never touch); a
  rejected pair is skipped, since the full check would return False and
  change nothing. Cached mm positions are refreshed (`_refresh_mm`) after
  every full check made (positions change only there).
- `sim_ai_verify`: `_simulate_candidate` (planned, bank and sampled
  candidates) hands each settled board to the checker
  (`_ShotChecker.remember`, keyed on the plan object); `cut_off` takes
  it (`_settled(keep=False)`, as it changes the board) and `scores_next`
  reads it (`keep=True`), instead of simulating the flick again.
  `good_follow_up` (one-two, off) unchanged. `simulated` counts unchanged.
- Tests (437): `test_sim_ai_brain.FindPathSpeedTests` (24 random boards,
  6 walled-in targets, against a copy of the old search; about 13 s),
  `test_sim_physics.FastPairLoopTests` (25 crowded boards with both
  keepers, a sliding keeper and moving pieces, 240 frames each, every
  position, velocity and contact equal to `_ReferenceStepWorld`, the old
  loop), and `DefenderLookaheadTests.test_reused_candidate_board_gives_the_same_answer`.
  Pyflakes clean (installed to the scratchpad `pylib`; only the old
  `radius_x` warning).
- Checked identical: scratch `fingerprint.py FIRST COUNT JOBS TAG`
  (`PROJECT_DIR` picks the code; every attacker decision, defender
  plan, keeper move and match event with full float precision) on seeds
  0 to 59, today's code copied to `base_code/` against the new code:
  byte-identical (`fp_base_*` / `fp_new_*`, about 22,400 lines). All ten
  scenario runs and the match harness (seeds 0 to 9) as the baselines.
- Measured (`prof_decisions.py ... q`, `prof_summary_q_0_59.txt`; seeds
  0 to 59, `--jobs 2`, nothing else running): attacker mean 235 to 142
  ms, median 143 to 84, p95 683 to 417, max 3,562 to 1,529; physics step
  238 to 159 us; planner geometry 216 to 83 s of the total; defender
  checks no longer re-simulate (1,760 flicks saved). Slowest now: seed 2
  at 01:41 (1.5 s, shot checks), seed 24 at 00:23 (1.3 s, last resort).
  Remaining time: sampled 44%, planned 15%, last resort 15%, geometry
  14%, defender checks 5%.
- Twice this session a scratch run was started as a detached shell job
  (`&`) by mistake and stopped (partial logs deleted, runs redone with
  `run_in_background`).
- Docs now out of date (not edited; tell the user): `MODULES.md`
  (`sim_physics` speed item, `sim_ai_brain` route search,
  `sim_ai_verify` remembered boards, the three tests rows) and the
  rules' "Implementation status" ("Physics" speed sentence). Matches
  are unchanged, so `AI_SEEDS.md` stands. **Updated at the user's
  request the same day** (see below).
**User answers (in `AI_QUERIES.md`, 2026-12-17):** **Q99**, the
suggested default: the team in possession whose goal it is may choose a
dummy goalkeeper play-out whenever the ball rests between its keeper's
front face and its own goal line, within the goal-area width, ranked
against its field flicks (not forced); the dummy may also stand behind
the goal line beside the net (in the frame) within the goal-area width;
only for that team. Reviewed after tracing seed 8; not built. **Q100
A:** candidate 5 stops at the exact speed-ups; options that change
play wait for 11-a-side. Q100 was first mentioned in the session and
notes without an entry in `AI_QUERIES.md`; the user noticed and it was
added before being answered.
**League timings revised** (user's request): see "Later ideas", "League
season", and the AI note under Q70.
**Docs updated at the user's request (2026-12-17):** rules
("Implementation status": "Physics", the further step speed-up;
"Tuning for realistic play", the decision time cut and Q100);
`MODULES.md` (`sim_physics` "Speed", `sim_ai_brain` "Navigation" and
`_find_path`, a new `sim_ai_verify` "Remembered boards" item, and the
`test_sim_physics.py`, `test_sim_ai_brain.py` and `test_sim_ai_verify.py`
rows); `AI_QUERIES.md` (Q99, Q100 answered, notes). The rules'
"Goalkeeper" section will change for Q99 once it is built. `AI_SEEDS.md`
needs nothing (matches unchanged). All docs are up to date.
**Files changed on 2026-12-17:** `sim_ai_brain.py`, `sim_physics.py`,
`sim_ai_verify.py`; tests `test_sim_ai_brain.py`, `test_sim_physics.py`,
`test_sim_ai_verify.py`; docs `SUBBUTEO_SIM_RULES.md`, `MODULES.md`,
`AI_QUERIES.md` (Q99, Q100, Q70 note), this file.
**Candidate 6 started (user: "Continue with candidate 6"): Q99 traced.**
Scratch `trace_goalline.py window SEED FROM TO` (every attacker decision
with ball and keeper positions, flagged "behind the keeper" when the
ball's centre is under 26 mm from the decider's own goal line within the
goal-area width) and `trace_goalline.py count FIRST COUNT JOBS` with
`sum_q99.py` (outputs `q99_zone_*.json`). Seed 8: 00:14 Home's hard shot
runs wide onto Away's goal line (transfer); 00:17 Away last resort (ball
11 mm deep, 80 mm off centre) gives it back; 00:20 Home stuck; 00:23 to
00:29 away-1 nudges it along the line (0.21, 0.11, 0.11); 00:32 dummy
flick (ball in the mouth, away-1 spent) hits home-2. 02:31 to 02:47 both
teams trade last-resort flicks along Home's goal line, 80 to 100 mm off
centre (four changes in 8 s, then a save); 02:49 to 02:56 Home nudges it
along its line and misses; 02:59 Away stuck; 03:02 Home's dummy flick, a
pass to home-2. Seeds 0 to 59: 103 decisions with the ball behind the
decider's own keeper, in 27 matches; 76 beside the mouth (beyond where
the dummy may stand today); sources last resort 47, sampled 26, planned
15, goalkeeper 15; within 3 s possession lost 43 times and 3 own goals
(seed 51 00:45, seed 53 01:08 and 02:48). Seed 52's deadlock board (see
"Known issues") is the same case beside the mouth. Plan proposed in the
session; the ranking choice asked as **Q101** (suggested A: the dummy
beats fallback flicks, not planned ones). **Q101 answered A** (in
session). The 2026-12-16 scratchpad
(`C:\Users\peers\AppData\Local\Temp\claude\s\511795126108\scratchpad`)
still exists.
**Q99 built (Q101 A) behind two settings, on in the working copy until
the user decides (Q102):** `sim_physics.DUMMY_BEHIND_LINE_HALF_WIDTH_MM`
(the goal-area half width; `_resolve_dummy_boundaries` holds the dummy
behind the goal line within it, not only within the mouth);
`sim_ai_play_out`: `DUMMY_PLAY_OUT_BEHIND_KEEPER`, `DUMMY_FRAME_SPOTS`,
`KEEPER_FRONT_MM` (26 mm), `ball_behind_keeper`, `plan_dummy_play_out`
(dummy flicks only, keeping ones with a next contact, best first);
`_dummy_spot_clear` allows frame spots; `sim_turns._decide_attack`, after
the verified and last-resort search, plays a keeping dummy flick when the
chosen field flick is not planned (sampled or last resort) and it is not
a kick-off; with no field flick at all the old play-out order (knock
first) is unchanged. Tests: `test_sim_ai_play_out.BehindKeeperTests` (5),
`test_decision_prefers_a_legal_flick` patches the setting off; five
`test_sim_match` goal tests moved from seed 8 (no longer scores early) to
seed 25 (home goal at about 18 s). **Measured** (seeds 0 to 59, scratch
`q99_run_0.txt` and `q99_run_30.txt` against `prof_q_out_*`): goals 48 (3
own) to 42 (0), attacking goals 45 to 42, saves 54 to 42, dummy flicks 14
to 38, last resort 247 to 184, stuck 89 to 65, goal-line transfers 62 to
35, missed 63 to 72, attacks 694 to 607, attacker mean 142 to 157 ms; 9
of 60 scores changed (0, 8, 12, 24, 48, 50, 51, 53, 58). Seed 8 0-0, dummy
play-out at 00:18; seed 52's deadlock board is played from the frame.
Asked **Q102** (suggested B: confirm on seeds 60 to 119); the user chose
B. **Confirmed** (scratch `base99/`, a copy of the code with the two
settings off and `DUMMY_BEHIND_LINE_HALF_WIDTH_MM` at the mouth width,
which reproduces `prof_q_out_0.txt` exactly; outputs `q102_base_*`,
`q102_new_*`): seeds 60 to 119 goals 37 (0 own) to 41 (1), saves 72 to
65, stuck 118 to 72, goal-line transfers 57 to 40, dummy flicks 3 to 41,
decision mean 174 to 172 ms. Over 120 seeds attacking goals 82 and 82,
saves 126 to 107, stuck 207 to 137, transfers 119 to 75, own goals 3 to
1 (seed 79 02:44, a Home pass sent in by flick error). Suggested keeping
it (Q102 A). **User: keep it and update the docs.** Kept (both settings
on). Reran: 442 tests pass (70 s); match harness seeds 0 to 9 (new row
in "Next task": 6 goals, 7 saves, 4 dummy flicks); all ten scenario runs
identical; quick check 0-0. `AI_SEEDS.md` refreshed (scratch
`seed_catalogue.py 0 20`, output `catalogue_q99.txt`): 15 goals, no own
goals, 12 saves, 10 play-outs (9 dummy flicks, 1 knock), 2 illegal
block-flicks; seed 8 now 0-0 with a dummy play-out at 00:18. **Docs
updated at the user's request:** rules ("Goalkeeper": the dummy's spots
and a new "A ball behind the goalkeeper" item; "Stuck attacker"; the
dummy's look; "Physics"; "Goalkeeper playing the ball out" with the
120-seed figures; the match harness reference result), `MODULES.md`
(`sim_physics` dummy boundaries, `sim_ai_play_out` behind-keeper item,
`sim_turns` play-out item, the `test_sim_ai_play_out.py` and
`test_sim_match.py` rows), `AI_QUERIES.md` (Q102 answered). All docs up
to date. **Files changed (Q99):** `sim_physics.py`, `sim_ai_play_out.py`,
`sim_turns.py`; tests `test_sim_ai_play_out.py`, `test_sim_match.py`;
docs `SUBBUTEO_SIM_RULES.md`, `MODULES.md`, `AI_SEEDS.md`,
`AI_QUERIES.md` (Q101, Q102), this file. Next free question number:
Q103.
**Session ended with "EXECUTE ORDER 66"**: after the last code change
(Q99) the suite (442 tests), all ten scenario runs (identical), the match
harness (seeds 0 to 9: 6 goals, 7 saves) and the quick check (0-0) were
run; `AI_SEEDS.md` is for the final code. All docs (rules, `MODULES.md`,
`AI_SEEDS.md`, `AI_QUERIES.md`) are up to date; `CLAUDE.md` and
`.github/copilot-instructions.md` unchanged. **All files changed on
2026-12-17:** `sim_ai_brain.py`, `sim_physics.py`, `sim_ai_verify.py`,
`sim_ai_play_out.py`, `sim_turns.py`; tests `test_sim_ai_brain.py`,
`test_sim_physics.py`, `test_sim_ai_verify.py`,
`test_sim_ai_play_out.py`, `test_sim_match.py`; docs
`SUBBUTEO_SIM_RULES.md`, `MODULES.md`, `AI_SEEDS.md`, `AI_QUERIES.md`
(Q99 to Q102, Q70 note), this file.

Session on 2026-12-18 (LAPTOP, versions unchanged; no outside code):
start-of-session runs matched exactly: 442 tests (99 s, alongside the
harness); match harness seeds 0 to 9 the same 6 goals, scores, attack
ends, saves, decisions, play-outs and responses (80 s with `--jobs 2`;
attacker mean 162 / median 90 / p95 490 / max 1,578 ms, alongside the
tests). No new answers in `AI_QUERIES.md`; nothing new in
`USER_NOTES.md`. Candidate 6 plan proposed: trace the squeezed ball
(the 2026-12-05 board, ball 7 mm from the line within the goal-area
width, is inside the Q99 zone, so it should no longer jam play; the
4 mm overlap past the wall may remain) and the illegal block-flicks
together first; close the seed 11 loop unless it recurs; then ask the
lone-run stuck attacks next. The user approved the trace.
**Traced** (scratch `trace_c6.py PROJECT FIRST COUNT JOBS OUT` in
`C:\Users\peers\AppData\Local\Temp\claude\s\219264000439\scratchpad`,
output `c6_0_59.txt`; seeds 0 to 59; results unchanged): 5 illegal
block-flicks (seeds 3, 7, 27, 41, 54), all legal when replayed exact,
so all from flick error (0.4 to 1.3 deg over 140 to 370 mm); 1 hit the
ball, 4 an attacker (one by knocking a teammate into it). Squeezed
ball: 29 moments with the ball centre 0.5 to 2.6 mm past the goal-line
limit outside the mouth, mostly rolling along the line; cause:
`_resolve_ball_boundaries` clamps only while the ball moves toward the
line. One at rest beside a keeper (seed 20 at 01:57, after a save),
played out by the dummy at 01:59 (Q99 covers it). Asked **Q103**
(suggested B: accept the illegal blocks, fix the wall clamp, measure
60 seeds). Seeds 60 to 119 traced too (`c6_60_119.txt`): 6 more illegal
blocks (83, 86, 97, 100, 105, 117), all flick error; squeezed balls at
rest beside a keeper in seed 77 (00:57 to 01:07, after saves; two dummy
play-outs that hit an attacker; goal 01:18) and seed 88 (01:55, 3.5 mm).
The user added `subbuteo-goalkeeper-rules-spec.md` (from a Subbuteo
expert; untracked): the rod keeper into the ball is a foul (our knock),
the dummy replaces the rod keeper as a full figure with an open goal
until it may return, no walls. Asked **Q104** (suggested C: remove the
knock now, plan the full swap as its own step; keep the walls). The
lone-run question moves to Q105. Next free number: Q105.
**Q104 answered C** (session: keep the walls, "the pinball style"; remove
the knock now, the full dummy swap later as its own step). Built
`sim_ai_play_out.KEEPER_KNOCK_PLAY_OUT` (on until the user decides; off:
`plan_goalkeeper_play_out` tries no knock) and
`test_no_knock_when_the_knock_is_switched_off`. Measured (scratch
`try_knock.py PROJECT KNOCK FIRST COUNT JOBS`, outputs `k_on.txt`,
`k_off.txt`; seeds 0 to 59): only 1 knock in 60 matches (seed 15,
03:21); with it off only seed 15 changes (0-1 to 0-0: the dummy plays
out instead and Away's 03:23 goal does not happen). Totals otherwise
the same (41 against 42 goals, 39 dummy flicks against 38). Knock-on run
reproduces the Q99 figures exactly. **Kept (user: "switch the knock off
and update the docs")**: `KEEPER_KNOCK_PLAY_OUT = False`; the three knock
tests patch it on. Reran: 443 tests pass (178 s); match harness seeds 0
to 9 identical (no knock there); the two standard scenario runs
identical; quick check 0-0. The other eight scenario runs were not rerun
(no scenario reaches a play-out). `AI_SEEDS.md` refreshed (scratch
`seed_catalogue.py 0 20`, output `catalogue_q104.txt`): only seed 15
changed (0-0); 14 goals, 12 saves, 10 dummy flicks, 2 illegal blocks.
Docs updated at the user's request: rules ("Goalkeeper" play-out item,
"Physics", "Goalkeeper playing the ball out", the seeds 0 to 19
figure), `MODULES.md` (`knock_plans`, `plan_goalkeeper_play_out`,
`sim_turns` play-out, flick flow, the `test_sim_ai_play_out.py` row),
`AI_SEEDS.md`, `AI_QUERIES.md` (Q104). Files changed: `sim_ai_play_out.py`,
`test_sim_ai_play_out.py` and those docs. Q103 still open.
**Q103 B (user): build the wall fix and measure.** Built
`sim_physics.GOAL_LINE_HOLDS_BALL` (off): outside the goal mouth, with the
ball not in the net, `_resolve_ball_boundaries` puts the ball's centre
back on its goal-line limit whichever way it moves (position only, no
rebound, no possession change). Tests `test_sim_physics.GoalLineHoldTests`
(3). Measured (scratch `try_wall.py PROJECT WALL FIRST COUNT JOBS`,
`w_on.txt` against `k_off.txt`; seeds 0 to 59): squeezed balls 29 to 0;
goals 41 to 48 (5 matches changed: 15 0-0 to 1-1, 35 0-0 to 0-1, 40 1-0
to 0-3, 43 0-0 to 1-0, 56 0-0 to 0-1); saves 42 / 41, stuck 65 / 71,
goal-line transfers 35 / 32, illegal blocks 5 / 6, decision mean 162 /
165 ms. Asked the user whether to confirm on seeds 60 to 119.
Confirmed (`w_off_60.txt`, `w_on_60.txt`; seeds 60 to 119): goals 42 / 43,
saves 64 / 63, stuck 72 / 70, transfers 40 / 41; 120 seeds goals 83 / 91,
so the earlier rise was chance. **Kept (user: "keep the wall fix and
update the docs")**: `GOAL_LINE_HOLDS_BALL = True`. Reran: 446 tests pass;
match harness seeds 0 to 9 same scores, only seed 4 changed (103 attacks,
689 flicks; new row in "Next task"); quick check 0-0; all ten scenario
runs: seven identical, 3 v 2, 4 v 2 and 4 v 4 with keeper changed slightly
(same goal rates; new rows). `AI_SEEDS.md` refreshed (output
`catalogue_q103.txt`): seeds 4, 13, 15 changed; 16 goals, 12 saves, 12
dummy flicks, 2 illegal blocks. Docs updated at the user's request: rules
("Goal lines" bullet, "Physics" item), `MODULES.md` (goal-line hold
item), `AI_SEEDS.md`, `AI_QUERIES.md` (Q103). Files changed:
`sim_physics.py`, `test_sim_physics.py`. Q103 closed; candidate 6 left:
the lone-run stuck attacks (Q105) and closing the seed 11 loop.
The user asked for Q105 to be written up and the seed 11 loop closed:
done (**Q105** in `AI_QUERIES.md`: suggested A, trace the current stuck
attacks, then most likely C, accept for equal players). Next free
question number: Q106.
**Q105 A traced** (scratch `trace_stuck.py PROJECT FIRST COUNT JOBS OUT`,
output `st_0_59.txt`; seeds 0 to 59, results unchanged): 71 stuck; 5 right
after winning the ball deep in the own goal area; 66 after own flicks (48
in the opponent's shooting area); 55 ended a three-touch run by one piece;
at the run's start 24 had no supporting piece in reach (lone from the
start), 29 had one or more that was lost by the last flick (what a
two-touch lookahead could reach, about 40%). Asked B or C under Q105
(suggested C).
The user then reviewed seeds 23 (00:18), 15 (00:15), 20 (00:30,
screenshot `Screenshots/S20_0037.png`) and 26 (03:20). Traced (scratch
`trace_flicks.py`, `trace_decision.py`, copied from the 2026-12-15
scratchpad): seed 23 00:14 a 1.00 sampled flick chosen over a 0.59 one that
kept the ball, because progress (to 100 mm) ranks before strength; seed
15 00:16 only hard sampled flicks survived (boxed in, final touch); seed
20 progress is counted along the pitch only outside the shooting area
(`_ball_progress_mm`), so wing advances beat inward ones (28 of 48 stuck
attacks in the shooting area were more than 120 mm off centre); seed 26
03:24 is the stuck move after a setup (no scoring shot from 209 mm wide).
Asked **Q106** (A progress toward the goal-mouth centre everywhere, B ball
travel over 200 mm ranks below controlled flicks, C measure both; suggested
C; Q105 and Q95 after it). 
The user asked (1) whether distance to the shooting line counts in
decisions (answered: only through along-the-pitch progress, up to 100 mm
a flick; entering the area adds nothing extra, except that a dead end is
judged differently inside it and sampled flicks there may rank as
tier 2) and (2) whether shooting only at simulated goals harms play;
asked as **Q107** (A chance-based shooting with sampled errors, B a
saveable shot on a final touch instead of a cut-off setup, C keep;
suggested A after Q106). Next free number: Q108.
**User agreed all three suggestions:** Q106 C (measure A, B, both), Q107 A
(chance-based shooting, measured after Q106), Q105 C (accept for equal
players, confirmed after Q106 and Q107). Built Q106 behind
`sim_ai_verify.PROGRESS_TOWARD_GOAL_EVERYWHERE` (A) and
`PREFER_CONTROLLED_FLICKS` / `CONTROLLED_TRAVEL_MM` = 200 (B, new rank
element `_control_rank` after the support rank, 0 when off; `_RankKey`
now 9 elements); both off; 93 verifier tests pass. Measuring with scratch
`try_set.py PROJECT module.NAME=VALUE,... FIRST COUNT JOBS` (outputs
`q106A.txt`, `q106B.txt`, `q106AB.txt`; baseline `w_on.txt`, which is the
current code on seeds 0 to 59).
Measured: goals 48 / A 44 / B 40 / A+B 44; saves 41 / 43 / 45 / 56; stuck 71
/ 62 / 66 / 65; missed 71 / 77 / 76 / 80; last resort 190 / 152 / 193 /
168; scores changed 39 / 22 / 40 of 60. Decision times not comparable
(three runs side by side). Shot positions traced (scratch
`trace_shots_pos.py PROJECT SETTINGS FIRST COUNT JOBS OUT`, outputs
`sp_today.txt`, `sp_ab.txt`): shots 122 to 131, in front of the mouth 41
to 52, from wide 25 to 16, wide entries to the area 76 to 62, entry
median off centre 104 to 96 mm. Suggested confirming A + B on seeds 60 to
119, then keeping it and measuring Q107 on top.
Confirmed on seeds 60 to 119 (`q106AB_60.txt` against `w_on_60.txt`;
`sp_today_60.txt`, `sp_ab_60.txt`): over 120 seeds goals 91 / 94, shots 256
/ 282, wide entries 163 / 136, wide shots 53 / 45, saves 104 / 115, stuck
141 / 141. **Kept (user: "keep A + B and update the docs")**: both
settings on; tests `test_progress_toward_the_goal_everywhere`,
`test_long_advance_ranks_below_a_controlled_one`, and the along-the-length
test now patches A off. Three replay tests needed a goal in a 20-second
half match and moved from seed 7 to seed 4 (Away goal at 00:38):
`test_sim_replay.SEED`, `test_demo_match.ReplayPlayerTests` ("Replay seed
4"). Reran: 448 tests pass; match harness seeds 0 to 9 6 goals, 12 saves,
8 stuck (new row); quick check 0-0; all ten scenario runs changed (new
rows; standard 5.4 to 5.6 flicks per goal). `AI_SEEDS.md` rebuilt (output
`catalogue_q106.txt`): every match changed; 13 goals, 18 saves, 9 dummy
flicks, 1 illegal block. Docs updated at the user's request: rules
("Balanced advance rule", "Attacking AI", "Deliberate step back", the
scenario and match harness figures), `MODULES.md` (progress, controlled
flicks, the tests row), `AI_SEEDS.md`, `AI_QUERIES.md` (Q106). Files
changed: `sim_ai_verify.py`, `test_sim_ai_verify.py`, `test_sim_replay.py`,
`test_demo_match.py`. Next: Q107 (chance-based shooting).
**Session ended with "EXECUTE ORDER 66"**: after the last code change
the suite (448), all ten scenario runs, the match harness and the quick
check (0-0) were run and are the baselines in "Next task"; `AI_SEEDS.md`
is for the final code. At the user's request, out-of-date references
were then fixed: the rules' "Tuning for realistic play" (squeezed ball
and goal-line loops resolved; chance-based shooting and lone runs
open; illegal blocks accepted) and "Clear-lane logic" (the lookahead
also covers a single route, Q69), and the `_rank_key` and
`_sampled_rank_key` docstrings in `sim_ai_verify.py` (the Q106 control
rank and progress toward the goal mouth; docstrings only, 95 verifier
tests pass). All docs are up to date. `CLAUDE.md` and
`.github/copilot-instructions.md` unchanged. Untracked: the user's
`subbuteo-goalkeeper-rules-spec.md` and `screenshots/S20_0037.png`.
**All files changed on 2026-12-18:** `sim_ai_play_out.py` (Q104),
`sim_physics.py` (Q103), `sim_ai_verify.py` (Q106); tests
`test_sim_ai_play_out.py`, `test_sim_physics.py`, `test_sim_ai_verify.py`,
`test_sim_replay.py`, `test_demo_match.py`; docs `SUBBUTEO_SIM_RULES.md`,
`MODULES.md`, `AI_SEEDS.md`, `AI_QUERIES.md` (Q103 to Q107), this file.

Session on 2026-12-20 (LAPTOP, versions unchanged: Python 3.13.7,
pygame 2.6.1; no outside code, HEAD `1f883f8`): suite and match harness
started in the background at the start; both matched exactly (448
tests in 127 s; match harness seeds 0 to 9 identical to the baseline,
108 s with `--jobs 2`, attacker mean 228 / max 2020 ms, alongside the
tests). No new answers in
`AI_QUERIES.md`; `USER_NOTES.md` unchanged (its items were all handled
on 2026-12-15). Q107 plan presented; its open design choice (where a
likely-save shot ranks, and the figures) asked as **Q108** (suggested
B: a chance of 50% or more ranks like a goal, 25% to 50% above
final-touch and fallback flicks but below safe moves on touches 1 and
2; 3 aims, 8 samples, local seeded generator; shots planned with and
without the keeper as an obstacle). **User: Q108 B, build and measure
on 60 seeds.** Built in `sim_ai_verify.py`, off:
`CHANCE_BASED_SHOOTING`, `CHANCE_SHOT_AIMS` (3), `CHANCE_SHOT_SAMPLES`
(8), `CHANCE_SHOT_MIN_CHANCE` (0.25), `CHANCE_SHOT_SURE_CHANCE` (0.5),
`CHANCE_SHOT_VARIATION`; `_ChanceShot`, `_chance_shot_rng` (seeded from
team and ball position), `_plan_chance_shot` (returns its best estimate
whatever the chance; the caller applies the threshold);
`plan_verified_team_flick(chance_shots=None)` runs it after the planned
and bank flicks when the ball is in the shooting area, no planned flick
scores and it is not a kick-off; a sure chance returns at once, a 25 to
50% one beats everything but an advance-level planned flick by a piece
with more than its last touch left (and skips exploratory sampling);
`VerifiedFlick.chance`; the nested `scores_next` passes
`chance_shots=False`. Tests: `ChanceShotTests` (6); 101 verifier tests
pass. Measured on seeds 0 to 59 (scratch `try_chance.py`, outputs
`base_0_59.txt`, `cs_0_59.txt`, `chance_cs_*`, `estimate_cs_*`,
`sp_cs.txt` in
`C:\Users\peers\AppData\Local\Temp\claude\s\624424543561\scratchpad`;
the baseline reproduces last session's `q106AB.txt` exactly): goals 44
/ 45, shots 131 / 167, saves 56 / 66, stuck 65 / 57, decision mean 174
/ 190 ms. 42 of 56 chance decisions were sure shots the normal planner
never offers (it treats the keeper as blocking); 14 real chance shots.
Results and options under Q108 (suggested: confirm on seeds 60 to 119).
The user also asked for a heat map of where goal-scoring shots start:
scratch `hm_collect.py` (logs the ball position at the start of every
scoring flick in real harness matches, turned to attack +X) and
`hm_render.py` (pygame PNG, attacking end, 40 mm cells, blue ramp).
**User: confirm on seeds 60 to 119 and draw the map with it on** (to
see whether it cuts dull goals from around the 6-yard box). Seeds 60
to 119 (`base_60_119.txt`, `cs_60_119.txt`; baseline reproduces
`q106AB_60.txt`): goals 50 / 67, saves 59 / 57, stuck 76 / 64. Over
120 seeds: goals 94 / 112, saves 115 / 123, stuck 141 / 121. Heat maps
(`heatmap_goals_today.png`, `heatmap_goals_chance.png`): goals from
under 100 mm 19 / 33, inside the goal area 12 / 16; near the shooting
line 43 / 45. So it adds close-in goals. Asked under Q108 whether to
keep it (suggested C: not kept, then Q109) and added **Q109** (goals
from around the 6-yard box; suggested: trace first). Setting still off.
**User: leave chance shooting off (Q108 C, code kept, off) and trace
the 6-yard box goals.** Traced (scratch `trace_close_goals.py PROJECT
SEEDS JOBS OUT`, output `close_goals.txt`): 19 goals from under 100 mm
over seeds 0 to 119. 12 are a slow siege (12 to 58 s within about 250
mm, the shot line re-blocked after every flick, small advances
crawling the ball to the goal line; 8 of the 12 go in from an advance,
not a shot); 4 are tap-ins after the defending team's fallback flick
at its own goal hits an attacker (seeds 53, 54, 79, 116); 3 other.
Cause: inside the shooting area progress toward the goal-mouth centre
is the best key once every shot is blocked. Options under Q109
(suggested: measure A, progress counts only down to about 150 mm from
the goal line inside the area). **User: "Slow siege is the perfect name
for this behaviour. Go for A."** Built `sim_ai_verify.STOP_THE_SLOW_SIEGE`
(off) and `SLOW_SIEGE_FLOOR_MM` = 150: `_ball_progress_mm` takes both
distances to the goal-mouth centre as at least the floor. Tests
`test_slow_siege_floor`, `test_slow_siege_floor_off_until_measured`
(103 verifier tests pass). Measuring on seeds 0 to 119 with
`hm_collect.py` (outputs `siege_0_59.txt`, `siege_60_119.txt`,
`hm_siege_*.jsonl`; baselines `base_0_59.txt`, `base_60_119.txt`,
`hm_today_0_119.jsonl`). **Measured** (120 seeds): goals 94 / 82,
from under 100 mm 19 / 12, goal area 12 / 7, saves 115 / 99, stuck 141
/ 138, missed 154 / 168; 41 of 120 scores changed. Heat maps redrawn on
one scale (`HM_TOP=6 python hm_render.py ...`). Asked under Q109
(suggested B: keep it and build the shooting-angle preference on top,
measured). Setting still off. **User: build the shooting-angle
preference on top and measure it.** Built in `sim_ai_verify.py`, off:
`PREFER_SHOOTING_ANGLE`, `OPEN_GOAL_RAYS` (25), `OPEN_GOAL_STEP_MM`
(10); `open_goal_mm(world, team)` (rays from the ball across the span
the ball's centre can pass through, blocked by any piece or keeper
widened by the ball radius); `FlickOutcome.open_goal_mm` (set in
`_run_flick` when on, the ball in the shooting area and no goal);
`_angle_rank` inserted after `_control_rank` in `_rank_key` and
`_sampled_rank_key` (`_RankKey` now 10 elements; `_SAFETY_KEY_LENGTH`
unchanged). Tests `test_open_goal_counts_what_the_keeper_and_pieces_leave`,
`test_more_open_goal_ranks_first` (105 verifier tests pass). Measuring
A + B on seeds 0 to 119 (`angle_0_59.txt`, `angle_60_119.txt`,
`hm_angle_*.jsonl`). **Measured:** goals today 94 / A 81 / A + B 85;
from under 100 mm 19 / 12 / 15; goal area 12 / 7 / 13; saves 115 / 99 /
90; stuck 141 / 138 / 148. B brings goal-area goals back (its open-goal
count is highest on the goal line beside the mouth). The first A heat
map had logged two balls that went in after time up (not goals);
`hm_collect.py` now stops logging at `Match._call_time` and restarts
at `_kick_off`; A's seeds 0 to 59 were recollected (35 goals, as the
harness). Options under Q109 (suggested: refine B, measure once more).
Both settings off. **User: refine the shooting angle and measure
again.** Refined: `open_goal_mm` renamed `open_goal_deg` (field
`FlickOutcome.open_goal_deg`), the open part counted as the angle it
makes from the ball, zero within `OPEN_GOAL_MIN_DEPTH_MM` (60) of the
goal line; `OPEN_GOAL_STEP_DEG` = 3. Test
`test_open_goal_counts_nothing_in_the_goal_area_depth` (106 verifier
tests pass). A `sed -i` turned `sim_ai_verify.py` to LF endings once;
restored to CRLF (use Python on bytes, not `sed -i`, on CRLF files).
Measuring A + refined B on seeds 0 to 119 (`angle2_*.txt`,
`hm_angle2_*.jsonl`). **Measured:** goals 87 (1 own; today 94, A 81),
under 100 mm 15 (19 / 12), goal area 10 (12 / 7), saves 94, stuck 131
(141), missed 142 (154), goal-line transfers 77 (69); 52 of 120 scores
changed. Heat maps redrawn on one 1 to 7 scale (`HM_TOP=7`). Asked under
Q109 (suggested: keep A + refined B, refresh baselines and `AI_SEEDS.md`
so the user can watch). Both settings off. **User: switch both on,
refresh the baselines and AI_SEEDS, update the docs.** Done:
`STOP_THE_SLOW_SIEGE = True`, `PREFER_SHOOTING_ANGLE = True` (tests now
check they are on). 459 tests pass (173 s); all ten scenario runs
changed (new rows above; standard 5.5 flicks per goal, defenders 80 /
91 / 82%, 4 v 4 with keeper 33%, 17 saves); match harness seeds 0 to 9:
6 goals, 9 saves, 4 dummy flicks (new row); quick check 0-0.
`AI_SEEDS.md` rebuilt (scratch `seed_catalogue.py 0 20`, output
`catalogue_q109.txt`): 16 goals, 12 saves, 5 dummy flicks, 2 illegal
block-flicks. Docs updated at the user's request: rules ("Balanced
advance rule": no slow siege and the open-goal preference; "Attacking
AI"; a chance-based shooting item, built and off; scenario and match
harness figures; "Tuning"), `MODULES.md` (`sim_ai_verify` progress
floor, shooting angle and chance-shooting items; the
`test_sim_ai_verify.py` row), `AI_QUERIES.md` (Q108, Q109). The user
asked whether the dummy still plays: yes, less often (120 seeds, 68 to
49 dummy flicks). Still open from the trace: tap-ins after a defending
team's fallback flick at its own goal (4 of 19 close goals). Not
linted. **Files changed on 2026-12-20:** `sim_ai_verify.py`,
`test_sim_ai_verify.py`; docs `SUBBUTEO_SIM_RULES.md`, `MODULES.md`,
`AI_SEEDS.md`, `AI_QUERIES.md` (Q108, Q109), this file. Next free
question number: Q110.
**Session ended with "EXECUTE ORDER 66"**: no code changed after the
final runs (459 tests, all ten scenario runs, the match harness, quick
check 0-0), so they are the baselines in "Next task"; `AI_SEEDS.md` is
for the final code. "Next task" rewritten (settle Q105 and Q95, then
trace the tap-ins after a mistake). All docs (rules, `MODULES.md`,
`AI_SEEDS.md`, `AI_QUERIES.md`) are up to date; `CLAUDE.md` and
`.github/copilot-instructions.md` unchanged. Line endings: the rules and
this file were rewritten with CRLF this session (they were LF; git
normalises on commit); `AI_SEEDS.md` is LF.

Session on 2026-12-21 (LAPTOP, versions unchanged: Python 3.13.7,
pygame 2.6.1; no outside code, HEAD `0dc84f7`): suite and match harness
started in the background at the start; both matched exactly (459
tests in 118 s; match harness seeds 0 to 9 identical to the baseline,
97 s with `--jobs 2`, attacker mean 205 / max 4277 ms, alongside the
tests). No new answers in `AI_QUERIES.md`; `USER_NOTES.md` unchanged
since 2026-12-15. "Next task" plan presented (Q105 confirm C, close
Q95, trace the tap-ins after a mistake). The user asked why a last
touch would be flicked at full power: it is an unaimed exploratory
flick, the only one whose ball still leaves a route after the
defender's reply (Q44). **Answers (session):** Q95 D (aimed long
passes on a last touch, to stop the ball within easy reach of a
teammate with touches left, ranked before exploratory flicks; named
setting, measured on 60 seeds first); Q105 C confirmed and closed.
**Tap-in trace** (scratch `trace_tapins.py PROJECT FIRST COUNT JOBS OUT`
in `C:\Users\peers\AppData\Local\Temp\claude\s\923050356828\scratchpad`,
output `tap_0_119.jsonl`; seeds 0 to 119, no project code changed): 86
goals, 6 (7%) within 8 s of the conceding team losing the ball within
150 mm of its own goal line (seeds 14, 27, 28, 33, 35, 77): 2 stuck (no
legal touch, no dummy flick), 2 last resort with nothing keeping the
ball, 2 flick error. No safer option passed over. Asked **Q110**
(suggested A, leave it). Next free question number: Q111.
**Q95 D built, off** (`sim_ai_brain.long_pass_candidates` with
`LONG_PASS_STOP_SHORT_MM` (60, 100, 150), `LONG_PASS_SIDE_OFFSET_MM` 50,
`LONG_PASS_EDGE_MARGIN_MM` 15; `sim_ai_verify.LONG_PASSES_ON_LAST_TOUCH`
(False), `MAX_LONG_PASS_CANDIDATES` 20; a stage in
`plan_verified_team_flick` before sampling: a forward or sideways long
pass is played at once; a step-back one beats an exploratory flick that
sends the ball over `CONTROLLED_TRAVEL_MM` without scoring). Tests
`LongPassTests` (4) and `LongPassVerifyTests` (5). Seen: the planner's
pass strengths overshoot by 35 to 60 mm in simulation. Measuring with
scratch `try_long.py PROJECT SETTINGS FIRST COUNT JOBS TAG` (logs
last-touch flicks to `last_TAG_<pid>.txt`).
**Measured** (seeds 0 to 59, off and on side by side, `--jobs 2` each;
outputs `long_off_0_59.txt`, `long_on_0_59.txt`, `last_off_all.txt`,
`last_on_all.txt`): goals 44 / 38, saves 45 / 41, stuck 64 / 66, missed
81 / 78; 37 long passes in 731 last touches; exploratory last touches
over 300 mm 43 / 31; last touches at 0.9 or more 83 / 75; decision mean
166 / 165 ms; 12 of 60 scores changed. Asked under Q95 (suggested
confirm on seeds 60 to 119). Setting still off.
**User:** confirm Q95 D on seeds 60 to 119 (running); Q110 A (leave the
tap-ins; closed).
**Confirmed on seeds 60 to 119** (`long_off_60_119.txt`,
`long_on_60_119.txt`): goals 43 / 41, saves 49 / 45, stuck 67 / 71; 41
long passes; hoofs 52 / 36. Over 120 seeds: goals 87 / 79, saves 94 /
86, stuck 131 / 137, hoofs 95 / 67, last touches at 0.9 or more 169 /
149, decision time the same. The off run reproduces the baseline (87
goals). Asked under Q95 (suggested B: a long pass replaces only an
exploratory flick over 200 mm, measured once more). Setting still off.
**User: B.** Narrowed: the early return is gone; `_best_long_pass` (new
helper) runs only when the chosen flick is exploratory, does not score
and sends the ball over `CONTROLLED_TRAVEL_MM`, and its pass (level at
most step back) replaces it. Tests `LongPassVerifyTests` rewritten (6).
Measuring on seeds 0 to 119 (`long_nb_*`, `last_nb0_*`, `last_nb60_*`)
against the earlier off runs.
**Measured** (120 seeds): goals 87 / 84, saves 94 / 89, stuck 131 /
134, missed 142 / 129, 39 long passes, hoofs 95 / 64, last touches at
0.9 or more 169 / 150, decision time the same, 15 of 120 scores changed
(0, 8, 16, 17, 23, 25, 31, 47, 58, 74, 77, 85, 100, 101, 102). Asked
under Q95 whether to keep it (suggested keep). Setting still off.
**Kept (user: "switch them on and refresh the baselines and AI_SEEDS;
update the docs too"):** `LONG_PASSES_ON_LAST_TOUCH = True`; test
`test_on_for_equal_players`. 469 tests pass (118 s); no test needed a new
seed. Match harness seeds 0 to 9: 7 goals (seeds 0 and 8 changed); quick
check 0-0; scenario runs: six unchanged, the 4-piece blocker run and the
four defender runs changed slightly (new rows above). `AI_SEEDS.md`
refreshed (scratch `seed_catalogue.py 0 20`, output `catalogue_q95.txt`;
`find_long.py` lists the long passes): only seeds 0, 8, 16, 17 changed;
14 goals, 12 saves, 8 dummy flicks, 3 illegal block-flicks, 6 long
passes. Docs updated at the user's request: rules (new "An aimed pass,
not a hoof, on a last touch" bullet under "Attacking flicks", a new
"Aimed long passes on a last touch" implementation item, the scenario
and match harness figures, "Tuning for realistic play"), `MODULES.md`
(`long_pass_candidates`, the verifier item, the flick flow, both tests
rows), `AI_QUERIES.md` (Q95 kept and closed, Q105 and Q110 closed),
`AI_SEEDS.md`. Not linted. **Files changed on 2026-12-21:**
`sim_ai_brain.py`, `sim_ai_verify.py`, `test_sim_ai_brain.py`,
`test_sim_ai_verify.py`; docs `SUBBUTEO_SIM_RULES.md`, `MODULES.md`,
`AI_SEEDS.md`, `AI_QUERIES.md` (Q95, Q105, Q110, Q111), this file.
**Session ended with "EXECUTE ORDER 66"**: no code changed after the
final runs (469 tests, all ten scenario runs, the match harness, quick
check 0-0), so they are the baselines in "Next task"; `AI_SEEDS.md` is
for the final code. "Next task" rewritten (choose the next stage, Q111).
All docs (rules, `MODULES.md`, `AI_SEEDS.md`, `AI_QUERIES.md`) are up to
date; `CLAUDE.md` and `.github/copilot-instructions.md` unchanged.

Session on 2026-12-22 (LAPTOP, versions unchanged: Python 3.13.7,
pygame 2.6.1; no outside code, HEAD `67a0c57`): suite and match harness
started in the background at the start; both matched exactly (469 tests
in 95 s; match harness seeds 0 to 9 identical to the baseline, 80 s with
`--jobs 2`, attacker mean 167 / max 1416 ms, alongside the tests). No
new answers in `AI_QUERIES.md`; `USER_NOTES.md` unchanged since
2026-12-15. Q111
presented with a plan for option A. Checked in memory (no project code
changed): `Match` builds a legal kick-off for the 4-4-2 and
`line_defence(10)`; the 4-3-3, W-M, 2-2-1, 3-1-1, 1-2-1 and 3-0-1 raise
"Illegal kick-off" because the defending team's lone or middle forward
(`X = 0.48`, `Y = 0.50`) is inside the centre circle. Asked **Q112**
(suggested A: move it straight back, as Q56).
**Code review and improvement plan (user request; 11-a-side parked).** All
`sim_*` modules read; no project code changed. Findings, evidence and
phases are in `IMPROVEMENT_PLAN.md` (new, asked for by the user). Scratch
work in `C:\Users\peers\AppData\Local\Temp\claude\s\813202740459\scratchpad`
(may be cleared): `phys_check.py PROJECT` (contact angle and speed),
`boards.py` / `boards.pkl` (557 decisions, seeds 0 to 7),
`replay_boards.py`, `plan_ratio.py`, `chances.py`, `caps.py`,
`patch_toi.py DIR 0|1` (exact contact time in `_resolve_collision` and
`_resolve_rectangle_collision`; 1 also corrects the planner's 1.3 and
1.02 to 1.425 and 1.0), `event_sim.py` (event-driven prototype: ball,
pieces, keepers, walls and goal; no net rebounds or dummy). Match trials,
seeds 0 to 59 (`h_v0.txt`, `h_v1.txt`, `h_v2.txt`): today / exact contacts /
exact contacts and strength: goals 40 / 46 / 51, saves 43 / 52 / 34,
missed 76 / 67 / 110, fouls 68 / 50 / 99, stuck 65 / 77 / 94, attacker
mean 243 / 245 / 216 ms (other jobs running). Today's run reproduces the
recorded 40 goals. The rules' and `sim_ai_defence.py`'s "a full flick
carries the ball about 680 mm" is wrong (over 1,080 mm, to the wall):
told the user. The user then chose to take the idea forward as an
**offshoot**, original frozen (Q113): plan rewritten, four prototypes saved
to `offshoot/prototype/` and run from there (one match, seed 0: 0.43
against 5.44 ms a flick, about 13 times faster; 17 times on the 557
decisions with other jobs running). **Session ended with "EXECUTE ORDER
66"** (the user's request, logging off): no original code changed, so the
start-of-session suite (469) and match harness are the final runs and the
other ten commands were not rerun; `AI_SEEDS.md` is current. Out of date,
not edited: the rules' "about 680 mm" (Defender rule 3) and `MODULES.md`
(does not mention `offshoot/`). **Files changed on 2026-12-22:** new
`IMPROVEMENT_PLAN.md` and `offshoot/prototype/` (`proto_boards.py`,
`proto_event_sim.py`, `proto_contact_check.py`, `proto_chances.py`);
`AI_QUERIES.md` (Q112 to Q116), this file. Next free question number: Q117.

Second session on 2026-12-22 (LAPTOP, versions unchanged; no outside code,
HEAD `1859272`): the original's suite (469) and match harness matched the
baseline exactly. The user had answered Q111 (parked), Q112 A, Q114 A, Q115
(later) and Q116 (A and B, with a video in `videos/`). **Phase 1 done:**
code and tests copied to `offshoot/`, font paths point at the shared
`assets/`; the copy gave the same 469 tests and identical matches.
**Phase 2 done; the user watched the seeds and said they looked good,
especially the 3-0 (seed 18):**
- New `offshoot/sim_motion.py` (`Motion`, `Mover`, `Pocket`,
  `meeting_time`, `distance_to_box`, ...): event queue; every body keeps the
  start of its current slide (its anchor), and a frame only reads the
  formula, so the frame length cannot change anything. `sim_physics`
  (offshoot) keeps the board and rules: `step`, new `run_until_settled`,
  `_current_motion` (starts afresh when a body was moved, noticed by object
  identity), `_separate` (tidies overlapping boards), `ContactEvent.ball_position`.
  Gone: `FIXED_STEP_S`, `_step_once`, `_resolve_collision`,
  `GOAL_LINE_HOLDS_BALL` (now part of the board's shape).
- Verifier, defence, play-out run whole flicks at once. Whether a teammate
  received a pass is judged by the ball's position at the touch
  (`pass_was_received`, shared by verifier and controller), not per frame.
- Planner clearance round the goalkeeper is 11 mm both ways
  (`Obstacle.contains`). `PASS_LANE_REACH_MM` measured again: 700 mm 114
  goals, no limit 128, saves 103 / 105; kept at 700, its reason corrected
  (offshoot only; the rules' "about 680 mm" is still wrong).
- Tests 484: new `test_sim_motion.py` (17), tests of removed internals
  deleted, new seeds or boards for the ones that need a particular match.
  Windows are titled "(offshoot)". Pyflakes clean apart from the old
  `demo_physics.py` import.
- **Accuracy** (557 recorded decisions, seeds 0 to 7): against the original
  at 1/7680 s the ball ends 0.07 mm away at the median and within 2.4 mm in
  95%; 13 of the 16 largest differences shrank against a 1/61440 s
  reference. The check found two bugs in the new engine (a ball beside the
  keeper's centre, a graze between two moving bodies), both fixed and
  tested. One real difference is left: a ball already in the goal mouth
  rebounds off the inside of the post; the original moves it out past the
  post.
- **Speed:** 0.31 ms a flick against 7.6 (24 times faster); attacker
  decision mean about 55 ms against 165 to 250; ten harness matches about
  20 s against 124.
- **Live play equals the plan:** with no flick error every flick ends exactly
  where simulated, at 60, 25 or uneven frames a second (22 of 22, 0 mm); the
  original is up to 258 mm off.
- **120 seeds, original / offshoot:** goals 84 / 114 (5.3 / 7.1 per 30
  minutes, both halves of the seeds up), saves 89 / 103, blocked 369 / 358,
  missed 129 / 167, fouls 134 / 120, stuck 134 / 140, goal-line transfers 81
  / 62, dummy flicks 51 / 64. Goals from under 100 mm 18 of 114 (original 15
  of 87 on 2026-12-20), 100 to 200 mm 41, 200 to 280 mm 55; 7 off the inside
  of a post. On the same 557 boards the chosen flicks miss 3.4% / 3.7% of
  the time with real error, so most of the rise in misses is not the
  planner; with perfect aim 94% / 99% keep the ball.
- **Video (Q116):** ball rolled 93 to 100 mm in 0.84 s, slowing 264 to 277
  mm/s² (range is the assumed lens), fit error 0.5 mm. The piece toppled.
- Seeds to watch in the offshoot: 18 (3-0: 01:21, 02:11, 02:58), 2 (0-3:
  01:33, 02:11, 03:32), 8 (saves 01:13 and 03:25, dummy 01:16), 4 (saves
  01:00, 03:16), 16 (01:19 off the post), 60 (03:49 off the post).
  `offshoot/AI_SEEDS.md` lists seeds 0 to 19.
- Asked **Q117** (round goalposts), still open.
- **Documents, at the user's request:** new `offshoot/OFFSHOOT.md` and
  `offshoot/AI_SEEDS.md` (see "Working agreements"); `IMPROVEMENT_PLAN.md`
  (status, results, Q114 to Q116); the rules (a pointer to the offshoot, the
  700 mm pass lanes as a choice instead of the wrong "about 680 mm", Q112 as
  decided and not built, the formations that cannot start a match);
  `MODULES.md` (the pointer, the 700 mm reason, two test rows that named seed
  7 where the tests use seed 4). Measured again for the rules: at full
  strength the ball travels 1,149 mm to the far wall. The comment on
  `PASS_LANE_REACH_MM` in the original's `sim_ai_defence.py` still says 680 mm
  (its code is frozen).
- Check scripts kept in `offshoot/prototype/`: `check_reference.py` and
  `check_engine.py` (accuracy), `check_live_vs_plan.py`, `try_set.py`,
  `sum_runs.py`, `goals_from.py`, `seed_catalogue.py`, `run_suite.sh`,
  `video_track.py`, `video_roll.py` (need opencv).
- Tooling: Git Bash `grep`, `cat -A` and `sed -i` hide or strip CRLF; count
  endings in Python. `AI_NOTES.md` and `AI_QUERIES.md` are CRLF.
- `seed_catalogue.py` had a path fixed to LAPTOP; it now finds the folder
  itself, so it also works on DESKTOP. The full accuracy check was run again
  on the final engine (median 0.07 mm, 95% within 2.3 mm).
**Session ended with "EXECUTE ORDER 66"**: after the last code change the
offshoot's suite (484), all ten scenario runs, the match harness (seeds 0 to
9: 13 goals), the quick check (0-0) and the seed listing were run and match
the baselines in "Next task". The original's suite (469) and match harness (7
goals) match theirs; its scenario runs were not rerun because its code is
the same as the last commit. All documents are up to date; `CLAUDE.md` and
`.github/copilot-instructions.md` unchanged.
**Files changed:** everything new under `offshoot/`; `IMPROVEMENT_PLAN.md`,
`SUBBUTEO_SIM_RULES.md`, `MODULES.md`, `AI_QUERIES.md`, this file. No original
code changed. Untracked: the user's `videos/`.

Third session on 2026-12-22 (LAPTOP, versions unchanged; no outside code,
HEAD `4f9ffbe`): no new answers in `AI_QUERIES.md` at the start; `USER_NOTES.md`
unchanged since 2026-12-15. Phases 3, 4 and 4b of the offshoot built; the original's
code unchanged.
Start-of-session runs matched both baselines exactly: original 469 tests and 7
goals (55 s, `--jobs 3`, attacker mean 162 ms); offshoot 484 tests and 13
goals (19 s, 60 ms).
Checked first with scratch `ball_run.py` (one piece, one ball, the planner's own
strengths, the real engine; it reproduces the 1.425 speed ratio):
- Planned flicks scale with `BALL_FRICTION_MM_S2`, but
  `sample_flick_candidates` uses fixed multiples of the strength needed to
  reach the ball. From 100 mm the four send the ball 57 / 338 / 1,039 / 1,353 mm
  at 900 and 190 / 1,128 / 3,465 / 4,513 mm at 270. Proposed: choose strengths
  by today's ball distances (unchanged at 900).
- Planned flicks from far off overshoot more as the ball slows less (300 mm
  gap, 100 mm wanted: 155 mm at 900, 225 at 270), because of the 1.02 margin.
  Strength error also grows in effect: from 300 mm, a typical 2.25% error on a
  100 mm roll gives 59 to 142 mm at 900 and 0 to 229 at 270 (calculated).
  Expect more missed and overhit flicks at 270 whatever the AI does.
- Lowering `MAX_FLICK_SPEED_MM_S` would cut a piece's reach (600 mm to 417 mm at
  1,000 mm/s), so leave it.
- `BALL_FRICTION_MM_S2` is imported by name into `sim_ai_brain`, `sim_match`,
  `sim_scenarios` and `demo_ai_flick`; `try_set.py` must patch each one. The
  replay viewer needs a way to choose the figure (proposed: `--ball 450`).
- The YouTube channel (Q116) could not be read: it redirects to a consent page.
  A hobby source says astro pitches run faster than cloth, so 270 may be the
  slow end.
Asked **Q118**; the user answered **Q118 A** (go ahead with both suggestions) and
**Q117 A** (round posts, after the ball figure is chosen).
**Phase 3 built** in `offshoot/` (still 900 by default, matches unchanged: 13
goals on seeds 0 to 9, 114 over 120 seeds):
- `sim_ai_brain.same_travel_strength` (`EXPLORE_BY_BALL_TRAVEL` on,
  `REFERENCE_BALL_FRICTION_MM_S2` 900): the sampled strengths,
  `LONG_SAMPLE_STRENGTHS` and the dummy goalkeeper's `DUMMY_STRENGTHS` are scaled
  so the ball runs as far as it did at 900. Exact no-op at 900.
- `demo_match.py --ball 450` (trial): `use_ball_friction` sets the figure in
  `sim_physics`, `sim_ai_brain` and `sim_match`; the title names it. Replays
  match the measured matches (checked at 450 seed 2 and 270 seed 1).
- New `prototype/compare_ball.py` (`play` / `show`): any figures over any seeds in
  one pool, one JSON line a match, low priority workers. 120 matches took about
  2.5 minutes a figure.
- 489 offshoot tests pass (5 new); pyflakes clean.
- **Results, 900 / 600 / 450 / 270 over 120 seeds:** goals 114 / 130 / 118 / 99,
  saves 103 / 101 / 68 / 77, missed 167 / 258 / 297 / 433, stuck 140 / 151 / 169 /
  199. At 270, 331 of the 508 flicks that never moved the ball had under 5%
  strength to spare. Full table and seeds to watch in **Q119** (suggested 450).
**Q119 answered: 450.** `BALL_FRICTION_MM_S2 = 450.0`. Tests: seeds moved (match
goals 25 to 19, replay 2 to 45, 4 v 4 stuck 5 to 2), the wait for a goal in
`test_sim_match` is now bounded (it hung), and four tests that assumed 900
updated. On the own-keeper board the AI now clears the ball 293 mm to the wing
instead of nudging it 11 mm. All baselines rerun, `offshoot/AI_SEEDS.md`
refreshed (`seed_catalogue.py` gained `table`).
**Round goalposts built, off** (Q117 A): `sim_physics.ROUND_GOALPOSTS`,
`GOALPOST_RADIUS_MM` = 2 (a guess), `Pocket.post_radius` / `post_reach` / `mouth`,
`Motion._off_post`. The post's front is level with the goal line, so pieces never
meet it. Touching a post counts as the goal line only if the ball comes back out
(otherwise the AI would reject its own shots that go in off it). `prototype/
check_posts.py`: within 0.0001 mm of an independent simulation on 2,480 shots. 7
tests. Trial `demo_match.py --posts` (replays checked on seeds 8, 21, 63, 67). 120
seeds, flat / round: goals 118 / 126 (60 and 58 / 62 and 64), saves 68 / 70,
missed 297 / 285, stuck 169 / 176; 27 of the 126 go in off a post. **Q120 answered A:
kept and drawn.** `ROUND_GOALPOSTS = True`; `demo_match.goalpost_circles` and
`_draw_goalposts` (to scale, at least 2 pixels in radius, the opening always at its
true width; the empty pitch preview is unchanged); `--posts` removed. Rendered at
1280 x 900, 1920 x 1017 and 640 x 480; not yet seen in a window by the user. Two
goal mouth tests updated, two drawing tests added (498). All baselines rerun and
`offshoot/AI_SEEDS.md`, `OFFSHOOT.md` and `IMPROVEMENT_PLAN.md` refreshed.
**Phase 4 planned** (Q121): planned shots are at full strength at the median, so
with the reaction counted from the strike the keeper would slide only 1 to 14 mm on
them. Suggested measuring it from the flick as well.
**Q121 answered C; phase 4 built, off by default.** In `sim_physics` (offshoot):
`GOALKEEPER_REACTS`, `GOALKEEPER_SEES_THE_FLICK`, `GOALKEEPER_REACTION_S` (0.10),
`GOALKEEPER_SLIDE_GAP_MM` (0.5), `_reacting_goalkeeper`, `_goalkeeper_looks`,
`_clear_slide`; the goalkeeper's speed and range moved there from `sim_ai_defence`.
In `sim_motion`: `Motion(watched=, reaction=, first_look=)`, `drive`, `halt` and
"look" events, which carry the ball's course as it was one reaction time earlier, so
a deflection inside that time does not make the goalkeeper forget the shot. Trial
options `demo_match.py --keeper still|strike|flick` and `--reaction SECONDS`. 509
tests pass (11 new); pyflakes clean; with it off, seeds 0 to 9 are unchanged; with it
on (0.10 s, both versions), live play equalled the plan in 21 of 21 flicks at three
frame rates. 120 seeds, still / strike 0.15 / 0.125 / 0.10 / flick 0.10: goals 126 /
104 / 82 / 63 / 34, saves 70 / 86 / 96 / 100 / 85, planned shots 263 / 231 / 216 / 187
/ 151, goalless matches 39 / 44 / 56 / 66 / 88. The two slower settings were added
because both agreed versions cut scoring so far. Asked **Q122** (suggested 0.15 s from
the strike). Replays checked against the measured matches at every setting.
**Q122 answered A: 0.15 s from the strike, on.** `GOALKEEPER_REACTS = True`,
`GOALKEEPER_REACTION_S = 0.15`; the flick version stays in the code, off (T11). The
trial options `--keeper` and `--reaction` removed. Tests: the reaction tests are fixed
at 0.10 s, a defaults test added, two chance-shot boards replaced (509 pass; pyflakes
clean). Live play equals the plan at three frame rates (21 of 21). The slide shows in
the replay frames. All thirteen baselines rerun; `offshoot/AI_SEEDS.md`,
`OFFSHOOT.md` and `IMPROVEMENT_PLAN.md` refreshed. Sliding saves to watch: seeds 13
(01:19), 16 (00:58), 19 (03:37).
**Phase 5 planned (Q123)** after measuring with the new `prototype/odds.py` (seeds 0 to
19, 16 tries a flick, the defender's reply left out; matches unchanged; output
`odds.jsonl` in the session scratchpad). 1,195 chosen flicks (planned or exploratory, not
shots) work 89% of the time, the safest tried 94% (135 expected failures against 70);
198 work under 75%, and in 73 of those another tried flick works 90% or more. Planned
shots score 54%. Last resorts work 31%. Ball in the shooting area: 300 decisions, no shot
reachable in 190, a best shot under 25% in 69, 25% or more in 41, of which 32 were shot.
So shot selection is already good and chance creation is the gap.
**User's note: pieces do not move when the ball ricochets off them.** Both versions do
move them, but invisibly: a piece weighs 22 against the ball's 2.7. New
`prototype/ball_pushes.py` (seeds 0 to 19): 227 hits on a resting piece, median push
0.48 mm, 68% under 1 mm, 5% over 5 mm. The 1995 FISTF rules (quoted in the
rec.sport.table-soccer FAQ) give figures 1.4 to 2.8 g and the ball 1.5 g. Added to the
plan as phase 4b, asked as **Q124**.
**Q123 and Q124 answered A** (lighter pieces first, "something between the 2 weights from
the 1995 rules", so 2.1 g; then step 1). The user's idea of a base weight per team is
logged as **T14**. Built, old weights still the default: `PIECE_MASS` and `BALL_MASS` in
`sim_physics`, used everywhere; `sim_ai_brain.launch_share`, `PLANNED_LAUNCH_RATIO` (1.3)
and the reference weights, so planned and exploratory flicks send the ball as far at any
weight. The planner's habit of overshooting is kept, so phase 5 step 3 is still needed. Trial options `demo_match.py --weight GRAMS` and `--reaction
SECONDS`. 511 tests; pyflakes clean; 12 of 12 matches identical at the old weights. 120
seeds, now / 6.5 g / 2.8 g / 2.1 g (all 0.15 s) / 2.1 g at 0.20 s / 2.1 g at 0.25 s: goals
104 / 95 / 56 / 67 / 84 / 96, goals from 200 to 280 mm 52 / 38 / 5 / 0 / 21 / 43, saves 86
/ 83 / 97 / 62 / 60 / 64, missed 284 / 262 / 187 / 170 / 165 / 164, goalless matches 44 /
48 / 72 / 66 / 57 / 50. Median push of a resting piece 7.6 mm at 2.1 g, 5.7 at 2.8 g, 0.5
now. Asked **Q125** (suggested 2.1 g and 0.25 s). A stronger full flick would also bring
shots back, but it lengthens every slide (600 mm at most now), so it was not tried.
**Q125 answered A: 2.1 g, a 1.5 g ball and 0.25 s, on.** The trial options `--weight` and
`--reaction` removed (`--ball` stays). Tests: they now use `PIECE_MASS` and `BALL_MASS`
instead of typed-in numbers; the goalkeeper tests describe shots by the ball's speed; new
seeds (match goals 19 to 6, replays 45 to 6, 4 v 4 stuck 2 to 5) and boards (last resort,
both chance shots); the own-keeper board is back to a short sideways nudge (12 mm); new
`test_ball_nudges_a_resting_piece`. 511 pass; pyflakes clean apart from the old
`demo_physics.py` import. Live play equals the plan (18 of 18 flicks at three frame
rates). The harness repeats the trial's matches exactly. Largest nudge in seeds 0 to 19:
169 mm (seed 4, 01:06). All thirteen baselines rerun; `offshoot/AI_SEEDS.md`,
`OFFSHOOT.md` and `IMPROVEMENT_PLAN.md` refreshed.
**Odds measured again with the lighter pieces** (`prototype/odds.py`, seeds 0 to 19, 16
tries; the phase 4 figures in brackets): chosen flicks work 94% of the time (89%), the
safest tried 97% (94%), so 82 expected failures against 36 (135 against 70). Ball in the
shooting area: 378 decisions (300), no shot in 279 (190), a best shot under 25% in 65
(69), 25% or more in 34 (41), of which 21 were shot (32). So step 1 of phase 5 has less
left to gain, and creating chances (step 2) matters more.
**Session ended with "EXECUTE ORDER 66"** (the user's request): every offshoot baseline
was rerun after its last code change. The original's code is the same as the last commit
and its suite (469) and match harness (7 goals) matched at the start of the session, so
its scenario runs were not rerun; its `AI_SEEDS.md` is current. The rules and
`MODULES.md` describe the original and need no change; `CLAUDE.md` and
`.github/copilot-instructions.md` unchanged.
**Files changed:** in `offshoot/`: `sim_physics.py`, `sim_motion.py`, `sim_ai_brain.py`,
`sim_ai_defence.py`, `sim_ai_play_out.py`, `sim_ai_verify.py`, `sim_match.py`,
`sim_scenarios.py`, `sim_turns.py`, `demo_match.py`, `demo_ai_flick.py`, twelve test
files, `prototype/seed_catalogue.py`, new `prototype/compare_ball.py`, `check_posts.py`,
`odds.py` and `ball_pushes.py`, `AI_SEEDS.md`, `OFFSHOOT.md`; outside it
`IMPROVEMENT_PLAN.md`, `AI_QUERIES.md` (Q117 to Q125, T14) and this file.

Session on 2026-12-23 (LAPTOP, versions unchanged; no outside code, HEAD `ed6ea07`):
start-of-session runs matched both baselines exactly: offshoot 511 tests and 8 goals,
original 469 tests and 7 goals. No new answers in `AI_QUERIES.md`. `USER_NOTES.md` had
three new items:
- **Real pieces weigh 2.0 g** (ten weighed 20 g together). The offshoot uses 2.1 g.
- **How long would a season take in the offshoot?** (see "Later ideas", "League season").
- **Seed 9674: Home's goalkeeper leaves the goal open round its dummy flick.** Found: the
  original, 2-2 formation, 5-minute halves (a live match; to replay it, `python
  demo_match.py --replay 9674 --formation 2-2 --half-minutes 5`, from 04:24 to 05:00).
  After the save at 04:46 Home's goalkeeper stays at 450 mm (98 mm from its place) while
  Home has the ball. Cause, in both versions: the goalkeeper moves only after the
  opponent's flick (`_keeper_due`), and `_lose_possession` gives it no move when the ball
  changes hands, so the new attacker's first flick can meet a goalkeeper out of place.
  In the offshoot (seeds 0 to 59) 6 of 54 goals were scored that way (seeds 2 at 03:46, 3
  at 01:13, 30, 46, 57, 58 at 00:44). Fix on trial as a scratch patch (`try_reset.py`,
  `compare_reset.py` in the session scratchpad; no project code changed): set
  `_keeper_due` after `_lose_possession`. 120 seeds, now / fixed: goals 96 / 86 (seeds 0
  to 59 54 / 45, 60 to 119 42 / 41), saves 64 / 69, goalless matches 50 / 56, attacks
  1,148 / 1,146; 9 scores changed (2, 3, 8, 30, 36, 57, 58, 61, 85). Asked as **Q126**
  (suggested: offshoot only). **Built in the offshoot (user: "Build the fix"):**
  `sim_turns.GOALKEEPER_RESETS_ON_TURNOVER` (on), used in `_lose_possession`; the slide
  runs inside the 2 s pause. Test `test_keeper_resets_when_the_ball_changes_hands`. The
  training mode and the scenario runs end at a lost ball, so they cannot change.
  Checked: 512 tests, all ten scenario runs identical, live play equals the plan (54 of
  54 flicks), quick check 0-0, and the 120 matches repeat the trial exactly. Goals from
  under 100 mm fell 17 to 11, the rest 78 to 74. `offshoot/AI_SEEDS.md` and
  `offshoot/OFFSHOOT.md` refreshed. Not linted (no pyflakes).
- **User's idea (2026-12-23):** goalkeeper positioning as a trait; logged under T11.
- Asked **Q127** (phase 5: create chances before playing the odds). Answered: yes, with
  no sub-agents.

- **Phase 5, "create chances", built in the offshoot, off by default** (Q127 A). First
  measured without project changes (scratch `chances.py`, seeds 0 to 19): near goal without
  a scoring shot (550 decisions), the chosen flick led to a next shot worth 3%, the best
  available 14 to 18%; 64 flicks leading to a 50% shot or better were passed over.
  - New `sim_ai_chances.py` (`CREATE_CHANCES`, `CHANCE_REACH_MM` 480, `CHANCE_LEAST` 0.25,
    `CHANCE_SHOT_TRIES` 8, `CHANCE_FINALISTS` 3, `CHANCE_FLICK_TRIES` 8,
    `CHANCE_SHOTS_PER_FLICK_TRY` 3; `plan_chance_flick`, `next_shot_chance`), called from
    `sim_turns._decide_attack` after the verifier, not at a kick-off. The random draws are
    seeded from the board. New `sim_ai_brain.plan_team_shots` (shots only, same as the full
    planner's) and `VerifiedFlick.planned` (the planner's list, reused).
  - `demo_match.py --chances` (trial). New `test_sim_ai_chances.py` (6 tests). 519 pass.
    The replay viewer was checked against the measured matches.
  - 120 seeds, off / on: goals 86 / 152, goalless 56 / 26, planned shots 164 / 291, saves
    69 / 110, missed 166 / 132, fouls 107 / 84, stuck 152 / 132, decision mean 57 / 125
    ms. Four full matches 7-7, 6-10, 5-8, 6-4 (`cc_on.jsonl`, `used.py`, `full.py` in the
    session scratchpad). Asked as **Q128** (suggested: keep, then measure a 0.20 s
    goalkeeper with `sim_physics.GOALKEEPER_REACTION_S=0.20`).
  - **Q128 answered: keep it and test the quicker goalkeeper.** `CREATE_CHANCES = True`;
    `--chances` replaced by `--reaction SECONDS` (trial). One test needed a new seed (4 v 4
    stuck attack, 5 to 157). **The offshoot's baselines and `offshoot/AI_SEEDS.md` are out
    of date until Q129 is settled**, then refresh both and `offshoot/OFFSHOOT.md`.
  - 0.20 s, 120 seeds (`k20.jsonl`): goals 152 to 142, saves 110 to 86, planned shots 291 to
    243, goals from under 100 mm 8 to 21, from 200 to 280 mm 66 to 37. Not recommended.
  - The user confirmed that equal teams are the **average**, with traits either way. Always
    creating chances is near the ceiling, so asked **Q129** (suggested: an average player
    spots about half, set by a share drawn from the board's seeded generator; T1).
    Answered: yes. Built `sim_ai_chances.CHANCE_SPOTTING` with a test.
  - **Average player at 0.5**, 120 seeds (`spot50.jsonl`): goals 126 (7.9 per 30 minutes),
    goalless 40, planned shots 228, saves 86, missed 135, fouls 89, stuck 144, under 100 mm
    15, decision mean 79 ms. Four full matches 3-3, 7-4, 7-3, 7-4 (57 s with `--jobs 4`
    settings, about 14 s a match). In the working copy (0.5), waiting on the user under
    Q129. Trial option now `demo_match.py --spotting SHARE` (`--reaction` removed). 520
    tests pass; replays of seeds 8 and 50 match the measured ones. **Kept at half (user).**
    All baselines, `offshoot/AI_SEEDS.md` and `offshoot/OFFSHOOT.md` refreshed for it.
- **Trickling goals fixed (offshoot):** the user warned about them. 2 of 21 goals (seeds 15
  at 03:37 and 21 at 03:41) crossed the line under 250 mm/s: exploratory flicks are tried
  gentlest first, and the first that scored was played. `firmest_goal` now plays the one
  with the fastest ball; the slowest goal in seeds 0 to 23 went from 139 to 490 mm/s, with
  the same 21 goals.
  It also tries the chosen flick harder, which covers last-resort flicks (seed 36 at 00:37,
  227 to 843 mm/s; added after `odds50.jsonl` was measured). In seeds 0 to 39, 2 of 41 goals
  are still under 400 mm/s, both struck at full strength.
- **"Play the odds" built, off** (`sim_ai_odds.py`: `PLAY_THE_ODDS`, `ODDS_JUDGING` 1.0,
  `ODDS_HAPPY` 0.9, `ODDS_GAIN` 0.1, `ODDS_PROGRESS_VALUE` 0.3; called in
  `_decide_attack` when no chance is on; `test_sim_ai_odds.py`). In 12 matches it changed
  114 flicks: works 69% to 93%, progress 52 to 81 mm. Choosing among shots by their odds
  changed one shot in 12 matches and was dropped.
  - Expert (always), 120 seeds (`odds100.jsonl`, before the trickle fix), against
    `spot50.jsonl`: goals 126 to 144 (9.0 per 30 minutes), goalless 40 to 32, blocked 299 to
    178, missed 135 to 88, fouls 89 to 66, stuck 144 to 175, saves 86 to 87, decision mean
    79 to 123 ms. 
  - Average (half), 120 seeds with the trickle fix (`odds50.jsonl`): goals 133 (8.3),
    goalless 38, blocked 233, missed 105, fouls 80, stuck 161, saves 95, decision mean 99
    ms. Four full matches 8-5, 7-8, 5-3, 5-8. On at 0.5 in the working copy, with
    `demo_match.py --skill weak|average|expert` (0.2 / 0.5 / 1.0 for both skills; replaces
    `--spotting`). 526 tests pass. Asked **Q130** (suggested: keep, then give the defending
    the same foresight). **Answered: kept at half.** Its 120 seeds were
    replayed after the last trickle fix (`odds50b.jsonl`): 134 goals, 94 saves, 38 goalless.
- **Smarter defending built, on at half in the working copy** (`sim_ai_danger.py`:
  `READ_DANGER`, `DANGER_READING` 0.5, `DANGER_GAIN` 0.1; called in the new
  `sim_turns._decide_block`; `test_sim_ai_danger.py`, 6 tests). Near its goal the defender
  rates the usual block by the attack's best scoring flick afterwards, with flick error, and
  compares others: across five lines to the goal and across each attacker's way to the ball.
  The attacker's lookahead still expects the usual block. `sim_ai_verify.goal_speed` is a
  lean goal check that agrees with `simulate_flick` (it made the chance search faster too).
  `--skill` now sets this as well. 532 tests; pyflakes clean apart from `demo_physics.py`.
  - 120 short matches, never / half / always (`odds50b`, `dng50`, `dng100.jsonl`): goals 134 /
    96 / 69, saves 94 / 93 / 76, goalless 38 / 53 / 63, shots 236 / 197 / 151, stuck 160 / 181 /
    183.
  - **32 full matches, never / half: 10.3 / 8.7 goals each (difference 1.6, give or take
    0.5).** The first eight alone showed nothing (10.8 / 10.5). Two-minute halves understate
    scoring, because goals are rarer just after a kick-off: **confirm changes over full
    matches** with the new `prototype/full_matches.py` (about 25 s a match for each job).
  - 96 of 193 goals now come with no defender behind the ball, where blocks cannot help.
  - **Jam** (full match, seed 21, 07:06 to half time, 214 stuck attacks in a row): ball at
    1176.4, 426.7 between Away's goalkeeper (y 404) and away-3 (1179.6, 449.0), 23.6 mm from
    the line, too far out for a dummy placed directly behind it. No flick, play-out or stuck
    move for either team. The old code jams on the same board. Board in `jam.pkl` (scratchpad).
  - Goal speeds (seeds 60 to 99): median 826 mm/s, 3 of 36 under 400, two of them struck at
    full strength.
  - The five early-goal match tests now share `EARLY_GOAL_SEED` (57).
  - Asked **Q131** (suggested: keep, then teach defenders to get back, which also cures the
    jam). **Answered: yes, kept at half.**
- **Session ended with "EXECUTE ORDER 66"** (the user's request, with out-of-date documents to
  be updated): after the last code change the offshoot's suite (532), all ten scenario runs, the
  match harness (seeds 0 to 9: 8 goals), the quick check (0-0), live play against the plan and
  the seed listing were run, and are the baselines in "Next task". The original's code is the
  same as the last commit; its suite (469) and match harness (7 goals) matched at the start of
  the session, so its other runs were not repeated and its `AI_SEEDS.md` is current.
  Updated: `offshoot/OFFSHOOT.md`, `offshoot/AI_SEEDS.md`, `IMPROVEMENT_PLAN.md`,
  `AI_QUERIES.md` and this file. The rules and `MODULES.md` describe the original and need no
  change; `CLAUDE.md` and `.github/copilot-instructions.md` unchanged. None of the new play has
  been seen in a window by the user yet.
- **Files changed on 2026-12-23**, all in `offshoot/` unless named: new `sim_ai_chances.py`,
  `sim_ai_odds.py`, `sim_ai_danger.py`, their three test files, `prototype/full_matches.py` and
  `prototype/goal_speeds.py`; changed `sim_turns.py`, `sim_ai_brain.py`, `sim_ai_verify.py`,
  `sim_physics.py`, `demo_match.py`, `test_demo_match.py`, `test_sim_goalkeeper.py`,
  `test_sim_match.py`, `test_sim_turns.py`, `OFFSHOOT.md`, `AI_SEEDS.md`; in the main folder
  `IMPROVEMENT_PLAN.md`, `AI_QUERIES.md` and this file. `USER_NOTES.md` was edited by the user
  only; its three items are all answered (Q124, Q126, and the season timing under Q70).

Session on 2026-12-24 (LAPTOP, versions unchanged; no outside code, HEAD `2cfd12f`):
start-of-session runs matched both baselines exactly: offshoot 532 tests and 8 goals,
original 469 tests and 7 goals. No new answers in `AI_QUERIES.md`; nothing new in
`USER_NOTES.md`. Phase 5, "getting back" and the jam (Q131 A), started. Scratchpad:
`C:\Users\peers\AppData\Local\Temp\claude\s\997918425905\scratchpad` (`trace_back.py`
records every reply's board, `back.jsonl` holds seeds 8 to 19 as full matches,
`ana_back.py` reads it, `cmp.py` compares full matches with last session's).
- **Looked first** (12 full matches): 49 goals with nobody goal-side. The deepest defender
  was usually 55 to 153 mm beyond the ball at the last reply, and the usual reply got a
  piece goal-side once in 47. Cause: a closing move aims for the nearest point of the shot
  line, which for a passed piece is beside the ball.
- Last session's `g_on.jsonl` came from an older script that measured the ball from the
  other end, so `full_matches.py show` prints a wrong "flicks" column for it. Its goals (96
  of 193 with nobody back) are right. Properly counted, flicks from the area score 5.9%
  with nobody back and 4.2% with one back.
- **Jam cured** (built): new `offshoot/sim_ai_recovery.py`, `plan_approach_move`; used by
  `sim_turns._plan_stuck_move` when there is no block to make. On the 07:06 board Away, Home
  and Away each bring a piece up, then Home has a shot. Tests in `test_sim_ai_recovery.py`.
  32 full matches, before / after: goals 8.7 / 7.6 (difference 1.1, give or take 0.45), stuck
  18.2 (11.5 without seed 21) / 12.5, saves 7.2 / 7.2 (`f_jam.jsonl`). 120 short matches: goals
  96 / 96, saves 93 / 90, stuck 181 / 187, goalless 53 / 54 (`s_jam.jsonl`). Typical goal 794
  mm/s.
- **Getting back built, off** (`plan_get_back`, `GETTING_BACK` = 0.0, `WANTED_BACK_NEAR` 1,
  `WANTED_BACK_FAR` 2, `COVER_SHARE` 0.4). Always on, against the jam cure alone, 32 full
  matches (`f_far2.jsonl`): goals 7.6 to 8.2 (give or take 0.6), with nobody back 3.8 to 2.5,
  with one back 3.0 to 4.9. Two back near goal as well (`f_two.jsonl`, 16 matches): 8.0 to
  8.4. A full shot-line block was made to rank above getting back after `f_far2.jsonl`, so that
  exact combination is not measured. No dial was added to `use_skill`, since it is off.
- `play_on.py` (scratchpad) plays recorded boards on with two settings; full matches turned
  out to be the better test for the time they take.
- **Q132 answered (session): keep the jam cure.** Getting back stays in the code, off. All
  fourteen baselines rerun (the ten scenario runs, the quick check and live play against the
  plan are unchanged); `offshoot/AI_SEEDS.md`, `offshoot/OFFSHOOT.md` and
  `IMPROVEMENT_PLAN.md` refreshed. 538 tests pass. Not linted (no pyflakes).
- **The user asked whether 11-a-side would leave more defenders back anyway.** Scratch
  `eleven.py`, offshoot, six matches of 5-minute halves each (60 minutes), 5-a-side line / 11
  in the 10-piece line / 11 in the 4-4-2: flicks from the shooting area with nobody goal-side
  39 / 37 / 29%, with one 48 / 42 / 46%; goals 16 / 16 / 11, saves 18 / 9 / 11, stuck 38 / 3 / 8,
  32 / 83 / 92 s a match on one job. So barely more cover, probably because the line starts 300
  mm from its goal and the shooting area begins at 280 mm: the ball in the area has passed the
  whole line. Stuck attacks nearly vanish. Goals too few to compare.

- **Pass strength started (user: "Yes, start on the pass strength").** Measured with scratch
  `lengths.py` / `show_lengths.py` (seeds 0 to 15): a planned 60 mm advance went 73, 80 or 95
  mm with the piece under 60, 60 to 200 or over 200 mm away. `PLANNED_STRENGTH_MARGIN` (1.02)
  is now a named setting. Ratio 1.4251 with the margin: misses of planned flicks 2.0 to 1.3%,
  flicks that work 94.4 to 95.1%. Ratio corrected and no margin: accurate, but 10.7% of
  advances from over 200 mm miss (2.6% overall). Margin 1.04: no better (1.35%).
- 120 short matches with 1.4251 (`s_v1.jsonl`): goals 96 to 110, missed 120 to 127, fouls 82 to
  76, stuck 187 to 167, last resort 443 to 352, saves 90 to 79, goalless 54 to 46. 32 full
  matches (`f_v1.jsonl`): goals 7.6 to 8.8 (give or take 0.7).
- **A second jam** turned up there (full match, seed 19, from 21:10, 242 stuck attacks): the
  first jam cure drove at the back of a crowd and stopped. `plan_approach_move` now heads for
  the nearest **open spot** (one with a clear way to the ball) and goes round. Both real jams end
  in 3 moves. Scratch `jam_stress.py` (variants of the two jams, with flick error): 49 of 1,200
  boards jammed at first, all free within 27 turns, most within 5; with the move switched off
  nearly all stay jammed. This changes matches, so every figure above from before it
  (`f_jam`, `s_jam`, the baselines) is for the first version of the cure.
- **In the working copy:** ratio 1.4251 and the new cure, not yet kept. Tests that rely on a
  seed scoring early (`EARLY_GOAL_SEED`, `test_demo_match` replay) and three chance-shot boards
  need new seeds or boards.

- **Measured on the final code:** 32 full matches each, old / corrected pass strength
  (`g_old.jsonl`, `g_v1.jsonl`): goals 8.2 / 8.4 (difference 0.3, give or take 0.5; 0.7, give or
  take 0.45, over both sets of 32), missed 8.2 / 6.6, fouls 3.8 / 5.2, blocked 13.7 / 11.6, saves
  6.2 / 6.5, shots 14.8 / 16.5, stuck 11.1 / 10.1. No jam: never more than two stuck attacks in a
  row. Asked **Q133**. The user then ended the session with nothing further to be started, so
  the 11 tests were left for next time.
- **Session ended with "EXECUTE ORDER 66"** (with the documents to be updated): the offshoot's
  suite (539 tests, 11 failing as listed), all ten scenario runs, the match harness (10 goals),
  the quick check, live play and the seed listing were run after the last code change and are
  the baselines in "Next task". `check_live_vs_plan.py` first reported one flick 480 mm off: it
  was struck just before half time and the ball was already back on the centre spot, so the
  script now skips those. The original's code is the same as the last commit; its suite (469)
  and match harness (7 goals) matched at the start of the session, and its `AI_SEEDS.md` is
  current. The rules and `MODULES.md` describe the original and need no change; `CLAUDE.md` and
  `.github/copilot-instructions.md` unchanged. Not linted (no pyflakes). None of the day's
  changes has been seen in a window by the user.
- **Files changed on 2026-12-24:** in `offshoot/`: new `sim_ai_recovery.py` and
  `test_sim_ai_recovery.py`; changed `sim_turns.py`, `sim_ai_brain.py`, `test_sim_turns.py`,
  `test_sim_ai_brain.py`, `prototype/check_live_vs_plan.py`, `AI_SEEDS.md`, `OFFSHOOT.md`; in
  the main folder `IMPROVEMENT_PLAN.md`,
  `AI_QUERIES.md` and this file. `USER_NOTES.md` was not changed.

Second session on 2026-12-24 (LAPTOP, versions unchanged; no outside code, HEAD `2cfd12f`, the
first session's work uncommitted): both versions matched their baselines (offshoot 539 tests with
the 11 expected failures and 10 goals; original 469 tests and 7 goals).
- **Q133 answered A (session): both kept.** Only tests changed after that, so the scenario runs,
  the match harness, the quick check and the seed listing from the first session still stand.
- **The 11 tests repaired:** `EARLY_GOAL_SEED` 57 to 34 (Home at about 15 s), the replay test's
  seed 6 to 42 (Away at 15.9 s of a 20 s half), a new Away board in `test_sim_ai_chances` (seed 40:
  the better flick leads to a goal 93% of the time, the usual one never), and a new
  good-chance board in `test_sim_ai_verify`. Finders in the scratchpad: `find_seeds.py`,
  `grab_boards.py`, `pick_away.py`, `pick_good.py`; `moments.py` lists the smarter blocks and the
  stuck teams moving up.
- **120 short matches** (`s_final.jsonl`), against the first jam cure with the old pass strength
  (`s_jam.jsonl`): goals 96 to 102 (within chance), saves 90 to 79, blocked 242 to 226, missed 120
  to 119, fouls 82 to 76, stuck 187 to 173. So the rise in fouls over full matches did not repeat.
- `compare_ball.py show` merges files whose settings text is the same; total them separately.
- **Both versions over 32 full matches** (new `offshoot/prototype/compare_versions.py`;
  `v_original.jsonl`, `v_offshoot.jsonl` for seeds 0 to 7, `g_v1.jsonl`): original 6.1 goals each
  (give or take 0.4), 49 s a match with four jobs; offshoot 8.4 (0.4), 25 s. The original
  **jams in seed 14 from 16:43 to full time** (359 stuck attacks; ball at 34.1, 354.5 in front of
  Home's goal, Home's four pieces, two of Away's and the goalkeeper round it). Left alone: the
  original is frozen. The figures are in Q134.
- Slow goals in the offshoot's full matches: 3 of 62 under 400 mm/s (seeds 0 at 10:54, 1 at 25:37
  and 5 at 27:33). The first two were shots from 32 to 35 mm out, struck as hard as still scores.
- **Q134 answered A: the offshoot.** Converted the same day, after the user had committed
  (`96651ab`): the original's code and tests to `archive/original/`, with copies of its rules, module
  guide and seed list; the offshoot's to the main folder; its check scripts to `prototype/`, the
  first prototypes to `archive/prototype/`, and its guide to `archive/OFFSHOOT.md`. Code changes: font
  paths and window titles only. **Checked:** both suites pass (539 and 469), eight matches of each
  version are identical event for event before and after (`pre_*.jsonl`, `post_*.jsonl`), and the
  seed listing matches on all 20, and every baseline above was rerun from the main folder with the
  same results. Rules, `MODULES.md`, `AI_SEEDS.md`, `CLAUDE.md`, the Copilot
  instructions and `IMPROVEMENT_PLAN.md` updated at the user's request.
- Two ideas in the plan for phase 5 were not built as written, and the plan now says so: one
  score for each position, and accepting a perfect-aim shot that goes in off the goalkeeper.
- **Q115 raised again** with the current figures, and answered E: left out for now.
- **Q135 answered C: traits first**, seasons long term. New `TRAITS_PLAN.md`; Q136 and Q137 asked.
  Seeds with both teams weak or expert (scratch `levels.py`): weak seed 6 is 3-1 (00:22, 00:40, 01:53,
  03:52) and expert seed 3 is 0-2 (00:25, 03:53). Over seeds 0 to 7, weak teams scored 11 and experts 7.
- **Q136 answered A and Q137 answered B.** Recorded in `TRAITS_PLAN.md` and the traits log. The rules
  and `MODULES.md` now point to the plan.
- **Session ended with "EXECUTE ORDER 66"** (the user's request, with outdated documents to be
  updated). No code has changed since both suites (539 and 469) and every baseline were run after the
  move, so those are the baselines above, and `AI_SEEDS.md` is for the final code. Not linted (no
  pyflakes). **The move was not yet committed when the session ended** (HEAD `96651ab`), so the next
  session should check that it has been.
- **Files changed in this second session:** everything moved by the conversion (above); tests
  `test_sim_match.py`, `test_demo_match.py`, `test_sim_ai_chances.py` and `test_sim_ai_verify.py`; new
  `prototype/compare_versions.py` and `TRAITS_PLAN.md`; and all the documents except `NOTES.md`,
  `SCENARIO_TEMPLATE.md`, `USER_NOTES.md` and the expert's goalkeeper spec.

Session on 2026-12-27 (LAPTOP, versions unchanged; no outside code, HEAD `75c2dfb`, so the move to the
main folder is committed): suite (539) and match harness (10 goals) matched the baselines. No new
answers in `AI_QUERIES.md` and nothing new in `USER_NOTES.md`.
- **Traits, step 2: each team has its own ratings.** New `sim_traits.py`: `TeamRatings` (accuracy,
  attack, judgement, defence, goalkeeping, 0 to 100, 50 average; `overall` is their average),
  `AVERAGE_TEAM`, `parse_ratings`. It turns them into figures: error 1.5 / 1 / 0.5 times average, each
  thinking skill never / half / always, goalkeeper 0.35 / 0.25 / 0.15 s.
- The module settings `CHANCE_SPOTTING`, `ODDS_JUDGING` and `DANGER_READING` are **gone**. The planners take
  a `ratings` argument instead (`plan_chance_flick`, `plan_odds_flick`, `plan_danger_block`,
  `_decide_attack`, `_decide_block`), so `module.NAME=VALUE` in the measuring scripts no longer reaches them:
  use `pairing.py`. `CREATE_CHANCES`, `PLAY_THE_ODDS` and `READ_DANGER` still switch each skill off.
- `TurnController(ratings=)` and `Match(home_ratings=, away_ratings=)`. `_vary` takes the flicking team.
  `PhysicsWorld.goalkeeper_reactions` holds each team's reaction time and is copied by `clone()`.
- As the plan says, a player allows for its own accuracy and knows the opposing goalkeeper's reaction. It
  expects an average opponent otherwise: the defender, for example, tries the attack's shots with average error.
- `--home` and `--away` in `demo_match.py` and `sim_match_harness.py`. The match view shows `RATED 80 v 40`
  beside the half label, only when a team is not average (`ReplayFrame.ratings` added). `--skill` stays as
  a shorthand (attack, judgement and defence at 20, 50 or 100) and cannot be mixed with them.
- **Checked:** with both teams at 50, 12 matches (seeds 0 to 11) are identical to the committed code
  event for event at full float precision; `--skill weak` and `expert` play as before (three short matches
  each); all thirteen baseline commands above match, and 554 tests pass (469 in the archive, with the new
  `run_suite.sh`). Matches between average teams are unchanged, so `AI_SEEDS.md` stands. Pyflakes clean
  apart from the old `demo_physics.py` import. The rating label has not been seen in a window by the user.
- **First look, not a measurement:** 80 against 40, seeds 0 to 9 both ways, 2-minute halves: won 12, drew 6,
  lost 2, 1.1 goals to 0.4 a match, shots 1.5 to 0.4, missed flicks 0.3 to 0.8.
- Seeds to watch, 2-minute halves: `--home 80 --away 40` seed 2 (2-0: 00:45, 02:48) and seed 4 (2-1: 01:00,
  03:28, 03:59); `--home 40 --away 80` seed 8 (0-3: 00:54, 02:42, 03:44).
- New `prototype/pairing.py` (one set of ratings against another, both ways round). `run_suite.sh` now runs
  one process per test file, four at a time: about 38 s against 60.
- Trap: a test that draws the score bug must call `start_pygame()` in `test_demo_match.py`. Fonts cached
  before a `pygame.quit()` can crash the whole run without an "OK" or "FAILED" line.
- Line endings: `sim_replay.py` is CRLF; the other modules edited today are LF.
- **Documents updated at the user's request the same day:** the rules (new "Team ratings" section; flick
  accuracy, the goalkeeper's reaction, thinking skills, the match view, choosing a pairing, "Not yet
  implemented"), `MODULES.md` (`sim_traits.py`, the `ratings` arguments, imports, tests, `pairing.py`) and
  `TRAITS_PLAN.md` (step 2 done). The rules now say a defender never skips its block-flick whatever its
  ratings, which is what the code does (skipping is in no rating, Q136).
- The user is watching seeds before step 3 starts: **wait for their feedback or go-ahead.**
- **User feedback:** seed 8, Home 100 v Away 10, 2-minute halves, finished only 1-0, and "attacks seem to get
  clogged a lot". Traced: from 01:32 to 01:58 up to seven pieces crowd beside Away's post, three of them
  Away's, and Home is stuck at 01:35. Home's only goal (03:15) took 14 flicks from 02:27.
- Over seeds 0 to 9 both ways (20 short matches), 100 beat 10 in 18, drew 2, lost 0, 31 goals to 0.
- **Cause: a weak defence is not weak.** The Defence rating only sets how often a player looks for the most
  dangerous shot. Every team still makes the usual block after every flick, at full skill. Ball within 380 mm
  of goal, seeds 0 to 7 both ways, 16 short matches each (scratch `clog.py`; small samples):

  | Attack v defence | Shot line blocked by a piece | Flicks a spell near goal | Spells that score | Goals |
  |---|---|---|---|---|
  | 50 v 50 | 59% | 5.0 | 20% | 9 |
  | 50 v defence 0 | 59% | 4.0 | 27% | 14 |
  | 50 v defence 100 | 61% | 4.6 | 11% | 5 |
  | 100 v 10 | 57% | 3.7 | 45% | 25 |
  | 100 v 10, trial: B leaves out half its blocks | 25% | 3.0 | 56% | 35 |
  | 100 v 10, trial: B makes a random legal block half the time | 43% | 3.0 | 60% | 34 |

- **Full matches** (seeds 8 and 9 both ways, four each): 100 v 10 won all four, 14-1 (the user's seed 8), 9-0,
  16-1, 13-0; 80 v 40 won all four, 10-3, 6-3, 6-4, 8-1. So the ratings look **too strong** for Q137 already
  (a gap of 40 should give roughly 80% of the points). Judge strength only over full matches.
- Asked **Q138** (suggested A: below 50, a defence sometimes leaves its block out; tune Defence first).
  **Answered A.** Built: `TeamRatings.block_missing` (`BLOCKS_MISSED_AT_ZERO`, falling evenly from 0 to never at
  50), used by `sim_turns._misses_block`, seeded from the board. It is reported as `block_none` with the reason
  `missed` (`MISSED_BLOCK`), and the match view says "Away miss their block". The goalkeeper still moves.
  12 average matches still identical to the committed code.
- **Defence measured** against an average team, 64 full matches each (seeds 0 to 31 both ways; `def0.jsonl`,
  `def100.jsonl` in the scratchpad `C:\Users\peers\AppData\Local\Temp\claude\s\602860967243\scratchpad`):

  | Defence | Won / drew / lost | Points | Margin | Conceded | Scored |
  |---|---|---|---|---|---|
  | 0 (missing half its blocks) | 1 / 5 / 58 | 5% | -4.89 (0.39) | 8.8 | 3.9 |
  | 100 | 41 / 13 / 10 | 74% | +1.38 (0.24) | 2.6 | 4.0 |

  So the weak end is over three times too strong next to the top end. For Q137, each rating alone should be worth
  only about half a goal at 100 (85% needs a margin of roughly 2.3 to 2.5, shared by five ratings), so even
  the top end will need toning down in step 4.
- Clogging (`clog.py`, 100 v 10, 16 short matches each) by the share missed at 0: none 57% of shots with a piece
  in the way and 45% of spells scoring; 0.1 44% and 54%; 0.2 41% and 56%; 0.5 31% and 68%.
- **Missed blocks set to a tenth at 0** (`BLOCKS_MISSED_AT_ZERO` = 0.1). `defence=0` against 50, seeds 0 to 15 both
  ways: 0.1 gave -2.19 (4 / 6 / 22, 6.2 conceded), 0.2 gave -2.28 (5 / 3 / 24, 6.5 conceded). A line through all
  three shares puts goals conceded at 5.35 + 6.8 times the share, against about 4 for an average team. So a 0
  that never missed would already mirror the top end (-1.4). `pairing.py` now takes `module.NAME=VALUE` as its
  last argument.
- Looks right: typical goal 836 to 842 mm/s; the one slow goal in 40 (270 mm/s) was struck at full strength.
- **A permanent jam found and cured** (seed 8, Away `defence=0`, from 03:46): the ball boxed in by Home's
  goalkeeper and three of Home's pieces, nobody with a block, an open spot or a gap to go through. It does not
  depend on ratings. New `sim_ai_recovery.plan_make_way`, tried last in `sim_turns._plan_stuck_move`: a piece
  within 100 mm of the ball moves off, the gentlest move that gives somebody a clear way first. Scratch
  `stress.py`, 120 variants of the three known jams with flick error: 9 never came free before, none now, at
  most 4 turns. The 200 full matches played today had no such jam (at most 26 stuck attacks in a match).
  **Average play is unchanged:** 120 short matches (seeds 0 to 119) are the same as `s_final.jsonl` of 2026-12-24 in
  every figure, and the four defender scenario runs match, so the baselines and `AI_SEEDS.md` stand. 559 tests.
- **Defence is ready for the user's review.** Seeds, 15-minute halves: `--away defence=0` seed 1 (10-1: 01:46, 03:07,
  03:58), `--home defence=100` seed 2 (5-0: 03:05, 03:56), `--away defence=100` seed 6 (0-4: 02:01, 03:46). 2-minute
  halves, `--home 100 --away 10`: seed 0 (3-0: 00:15, 01:16, 03:39; misses 01:05, 03:11, 03:28) and seed 2 (2-0: 00:40, 01:43,
  the first straight after a miss at 00:38). The user's seed 8 is now 0-0.
- **Next: Attack**, the same way, in the next session.
- **Documents updated again at the user's request** (rules, `MODULES.md`, `TRAITS_PLAN.md`) for the missed blocks,
  the Defence results and `plan_make_way`.
- **Ratings on the setup screen (user's request, at the end of the session):** `demo_match.py` now has a row of bars
  for each team: OVERALL, which sets all five, and one for each rating. Click or drag for steps of 5; the mouse
  wheel moves 1. START, REPLAY, UNSEEDED, RESTART and REMATCH all use them, and they stay set on returning to the
  menu. `--home`, `--away` and `--skill` set what the screen opens with. The window title follows the ratings.
  Formation and half length now share one row, so everything still fits at 640 x 480. New functions:
  `rating_bar_at`, `rating_from_bar`, `with_rating`, `window_title`, `_draw_ratings`, `_rating_change`. Six tests; one
  drives the real window loop with scripted mouse events. Drawn at 1280 x 900 and 640 x 480, but **not yet seen in a
  window by the user**.
- `prototype/pairing.py show` now reports goal speeds and the longest run of stuck attacks, so the next rating needs
  no scratch scripts. It still reads the older result files.
- **Session ended with "EXECUTE ORDER 66".** The suite, all ten scenario runs, the match harness, the quick check and
  live play against the plan were run after the last change to the simulator, and all match the baselines above. The
  setup screen came after that and changes only the match view, so only the suite was run again (565 tests, 23
  files). Average matches are unchanged, so `AI_SEEDS.md`'s listing stands. Pyflakes clean on the files changed last.
- **Documents updated for the setup screen at the user's request, after the session's close:** the rules ("Match view",
  "Choosing a pairing", "Trial options" and "Replay viewer"), `MODULES.md` (the `demo_match.py`, `test_demo_match.py`
  and `pairing.py` rows) and `TRAITS_PLAN.md`. All are up to date. At the user's request a checklist, "THINGS TO CHECK",
  was added to `USER_NOTES.md`: the setup screen, a weak and a strong defence, clogging, and the lighter pieces,
  goalposts and sliding goalkeeper. Its seeds and times were confirmed on this code. **Read the ticks and notes there
  first next session.**
- **Nothing from this session was committed when it ended** (HEAD `75c2dfb`), so the next session should check that it
  has been.
- **Files changed on 2026-12-27:** new `sim_traits.py`, `test_sim_traits.py` and `prototype/pairing.py`; changed
  `sim_ai_chances.py`, `sim_ai_danger.py`, `sim_ai_odds.py`, `sim_ai_recovery.py`, `sim_match.py`,
  `sim_match_harness.py`, `sim_physics.py`, `sim_replay.py`, `sim_turns.py`, `demo_match.py`,
  `prototype/run_suite.sh` and six test files; the rules, `MODULES.md`, `TRAITS_PLAN.md`, `AI_QUERIES.md` (Q138),
  `AI_SEEDS.md`, `USER_NOTES.md` (the checklist) and this file.

Session on 2026-12-29 (LAPTOP, versions unchanged; no outside code, HEAD `5e57243`, so the 2026-12-27 work is
committed): suite (565 tests, 23 files) and match harness (10 goals, every figure) matched the baselines. No
new answers in `AI_QUERIES.md`. The user filled in "THINGS TO CHECK" in `USER_NOTES.md`: **every box ticked**, and
the matches were "very entertaining". They like that section, so offer a new one with each batch of changes. Scratch scripts are in
`C:\Users\peers\AppData\Local\Temp\claude\s\704518575362\scratchpad` (`trace.py` prints a rated match with, for each
defending reply, what an average and a 100 defence would have done; `watch.py` lists the moments the Q139 fix changes).
- **Live matches can be replayed headlessly:** `trace_live.py` (no coin toss) gave the user's seed 20472 goal for
  goal, about 10 seconds apart on the clock. Seed 25565 matched only at first, so a setting must have differed.
- **Seed 1, Away `defence=0`:** at 01:43 and 03:04 a 100 defence would have used the nearest piece, as the user
  thought. But the far piece played is the usual move at any rating: `_shot_line_first` ranks closing in on the
  shot line, however far off, above a pass-lane block. `farpiece.py`, six full average matches, 1,262 replies near
  goal: 19 such moves still ended over 300 mm from the ball, 8 of them with a nearer block going. Asked **Q139** (below).
  At 07:38 all four Away pieces were upfield from their own attack; the two misses then cost them the way back.
- **Seed 0, 100 v 10, second goal:** 439 mm/s (typical 840), struck at full strength, but after a 401 mm run-up
  (218 mm out). home-1 had used its touches, so nobody nearer could play it. The first was 487 mm/s after 418 mm.
- **Seed 2, 100 v 10:** at 00:23 Away miss the ball; at 00:38 they miss their *block*. The checklist did not say
  which, and the user could not follow it.
- **Seed 5, 00:54 (average):** the ball came back off the goal line to away-4. The flick was not planned as a bank
  pass; the wall rebound was simply part of the simulated result.
- **Accuracy against judgement** (the user's seed 20472, 75/25 against 25/75): accuracy looked worth more. One
  match, but keep it in mind for step 4, where ten points should be worth the same in every rating.
- **For Attack:** look at splitting two defenders with a pass (the user's 06:50 note), and at using the
  better-placed of two pieces near the ball (their 13:30 note). **For the Risk style:** longer flicks on a counter-attack;
  today's 100 and 200 mm limits hold every team back (their 09:15 note).
- **Match statistics** (the user's request): drafts `stats_wide.png` and `stats_break.png` in the scratchpad
  (`mock.py`). Side panels need a wide window: 273 pixels each side at 1920 x 1017, 36 at 1280 x 900. Asked **Q140**.
- **Dummy flicks out to the side** (the user's 02:45 note, seed 20472): measured with `dummy.py`, twelve full average
  matches, 46 dummy flicks. None led to a goal against within 30 seconds. The ball was lost within 10 seconds after
  10 of the 35 that stopped 60 to 195 mm off centre, and after none of the 9 central or 2 wide ones. No reason to
  change it; recommended leaving it.
- **Q139 built and kept: `sim_ai_defence.NEARER_BLOCK_BEYOND_MM` = 300.0** (`_nearer_than()`). Two versions were measured
  over 32 full matches each, today / narrow (300) / wide (0.0, a nearer block always first): goals 8.4 / 8.3 / 8.7, saves
  6.5 / 6.9 / 7.0, stuck 10.1 / 10.7 / 11.6, blocked 11.6 / 13.3 / 13.7, missed 6.6 / 6.4 / 7.9, goals from under 100 mm 1.3 /
  1.2 / 1.8, longest stuck run 2 / 2 / 4. The user wanted only the "odd looking clearly pointless moves" changed. The
  ten scenario runs, the quick check and live play against the plan are identical; in seeds 0 to 19 only 1, 7 and 8
  changed. The Defence rating was measured before this (note in `TRAITS_PLAN.md`).
- **Q140 built: match statistics.** New `sim_stats.py` (headless; `Match.stats`, updated at the end of `Match.update`, whose
  work moved to `_advance`) and `sim_stats_panel.py` (drawing). Replay frames carry them (`ReplayFrame.stats`). The
  break panels are taller, to hold the table. Drawing the panels' text cost 17 ms a frame on a busy machine, so
  each panel is cached as a picture (about 1 ms). Drawn at 1920 x 1017, 1280 x 900 and 640 x 480, but not
  yet seen in a window by the user. Player names are left out until players have them.
- Tests 565 to 577: two in `test_sim_ai_defence.py`, ten in the new `test_sim_stats.py`. No test needed a new seed.
  Pyflakes clean on every file changed.
- **Documents updated at the user's request:** the rules ("No pointless fetching", "Match statistics rendering standard",
  the implementation status), `MODULES.md`, `TRAITS_PLAN.md`, `AI_SEEDS.md` and `AI_QUERIES.md`. At the user's request the old
  checklists in `USER_NOTES.md` were cleared and a new one added (the far-piece fix, the side panels, the table).
  **Read its ticks and notes first next time.** Their old notes are summed up in this entry.
- **After the user's second look:** a player name line under each team name on the side panels (`demo_match.PLAYER_NAMES`,
  both "Player name" for now, as they asked). The statistics cost little: counting is about 0.3% of the time a headless match takes, and
  drawing under 1 ms a frame. Two full matches (`defflicks.py`) showed that adding defensive flicks would make both
  teams' totals nearly equal, so asked **Q141**, answered B: an **Attacks stopped** row (save, block or stuck). Its label needs
  wider panels, so they now appear from 218 clear pixels a side. Tests 579. The rules and `MODULES.md` are updated.
- **Attack started:** `attack=100` and `attack=0` against 50, seeds 0 to 31 both ways (`att100.jsonl`, `att0.jsonl` in the
  scratchpad; code frozen in `attack/`). **100: 66% of the points, +0.86 (0.28), 4.9 goals a match. 0: 40%, -0.84 (0.24), 2.5
  goals.** Even at both ends, unlike Defence. Planned shots 8.8 against 7.2, goals per planned shot 0.56 against 0.35. Total goals a match
  9.0 and 5.9. Goals under 200 mm/s: 17 of 945; the two traced (seed 0 at 29:40, seed 2 at 03:18, rated team away) were tap-ins
  from about 30 mm. Longest stuck run 10 (seed 19, rated team at home, 29:13): a loose ball at 23, 551, over 500 mm from every piece.
- **The user's two attacking notes** (`notes2.py`, `nearer.py`; first halves of seeds 0 to 3, Attack 100 both sides): finer
  aims (13 instead of 5) found a clearly better next shot in 27 of 199 near-goal decisions, 5 of them through a gap
  between two defenders; the average next-shot chance within 480 mm rose from 5 to 9.5%. A further piece was used while a nearer
  one had a clear way in 87 of 452 decisions; the nearer was clearly better in 19, and in 10 of 464 with Judgement 100. Asked **Q142**
  and the user chose A: keep Attack, go on to Judgement, hold finer aims for step 4. `TRAITS_PLAN.md` is updated.
- **Judgement started:** `judgement=100` and `judgement=0` against 50, seeds 0 to 31 both ways (`jud100.jsonl`, `jud0.jsonl`; code
  frozen in `judge/`). **100: 60% of the points, +0.58 (0.30). 0: 48%, -0.17 (0.32), so the weak end is too gentle.** Attacks blocked 5.3 and
  7.9 a match (average opponent 6.5 in both), fouls 2.0 and 3.2 (2.5, 2.4), missed flicks 3.1 and 3.9 (3.4, 4.3). Longest stuck run
  7 (seed 31, rated team away, 08:44): a crowd that freed itself. Asked **Q143** (suggested: below 50 it sometimes rushes, playing a flick
  without weighing it; share to be measured).
- **Checklist:** the user ticked every box about the far-piece fix, the side panels and the table, so those sections were removed from
  `USER_NOTES.md` at their request (they are in commit `607757c`). The Attack section stays (seed 29, and seed 13 twice).
  The checklist now covers Attack, Judgement (seeds 10, 6 and 10 again), Goalkeeping (26, 14), Accuracy (3, 18) and the loose ball (14).
- The user committed the day's code up to then (`607757c`). What follows is not committed.
- **Q143 answered A (session):** build the rushing and measure it. The user has reviewed nothing yet and **will review everything
  in bulk later on 2026-12-29, once it is all built**, so go on through Goalkeeping and Accuracy without stopping, and give them one checklist.
- **Rushing built and kept (the approved kind):** `sim_ai_odds.plan_rushed_flick`, `TeamRatings.rushing`, `sim_traits.FLICKS_RUSHED_AT_ZERO` =
  0.05. A rushing player plays a random flick that would keep the ball with perfect aim. `judgement=0` against 50, by share: 0 -0.17
  (0.32, 64 matches), **0.05 -1.14 (0.31, 64, final code, `f_jud0.jsonl`),** 0.07 -0.92 (0.30, 64), 0.2 -1.44 (0.38, 32), against +0.58 at 100. Another kind,
  any legal flick forward, gave -1.66 at 0.1 and was dropped. The slow goals (16 and 143 mm/s) were not rushed flicks.
- **The attack expects an average goalkeeper (user, 2026-12-29):** they pointed out that an attack that holds off shooting looks wrong, and
  that it should try and be saved. `_decide_attack` now plans on a copy with `goalkeeper_reactions` cleared. Before this, `goalkeeping=100`
  gave +1.25 (0.31), with 3.1 saves a match, no more than the average goalkeeper, and only 6.2 planned shots against it (`gk100.jsonl`).
  Average matches are identical; 588 tests pass. Measured again, code frozen in `gk/`, 64 matches each: **100 (0.15 s) +2.25 (0.21), 87% of
  the points, 6.6 saves against 3.7, facing 9.2 shots; 0 (0.35 s) +0.39 (0.26), so a slow reaction alone costs nothing** (`gkb100.jsonl`,
  `gkb0.jsonl`): the attack takes only shots that beat an average goalkeeper. 32 matches each: 100 at
  0.20 s +0.44 (0.54), 4.9 saves against 3.2 (`gkr20.jsonl`); 0 stopping short by up to its whole slide -1.66 (0.42), 1.8 saves against 3.3
  (`gks10.jsonl`).
- **Goalkeeping set:** 0.20 s at 100 (`GOALKEEPER_SOONER_AT_BEST_S` = 0.05), 0.35 s at 0 (`GOALKEEPER_LATER_AT_ZERO_S` = 0.10), and at 0 it stops short of
  its place by up to half its slide (`GOALKEEPER_SHORT_AT_ZERO` = 0.5, about -0.7 by a line; `sim_turns._goalkeeper_falls_short`,
  `TeamRatings.goalkeeper_short`; the user's idea, T11). **Measured, 64 matches each: 100 +0.58 (0.36), 4.4 saves against 3.4; 0 -0.95 (0.32),
  2.8 saves against 3.6** (`f_gk100_all.jsonl`, `f_gk0.jsonl`).
- **Accuracy was far too strong:** at 0.5 and 1.5 times the average error, 100 gave +3.81 (0.40), 88% of the points, 1.6 missed flicks against
  3.5, and 0 gave -2.22 (0.30), 7.8 missed flicks against 4.4 (`acc100.jsonl`, `acc0.jsonl`). `ACCURACY_ERROR_RANGE` is now 0.15 (0.85 and 1.15
  times). **Measured from the final code, frozen in `fin2/`: 100 +1.16 (0.27), 0 -1.06 (0.35)** (`f_acc100.jsonl`, `f_acc0.jsonl`).
- **A loose ball nobody fetches (Q144, open):** `f_acc100.jsonl`, seed 14 with Home's Accuracy at 100, 21:04 to 21:41: 12 stuck attacks. The ball
  lay at 34, 723 with every piece over 600 mm away; `plan_stuck_attacker_move` blocked far-off routes before `plan_approach_move` was tried. 5 of
  768 measured full matches had a run over 3. Suggested: block only routes an opponent within flick range could use. Changes average play.
- **Finished with** 589 tests, all fourteen baselines, goal speeds and 120 short matches identical to the morning's (after Q139), and pyflakes
  clean. **Documents updated at the user's request:** the rules, `MODULES.md` and `TRAITS_PLAN.md`. New `REPORT_2026-12-29.md`: a summary of the
  day, asked for by the user to review that evening. It is a one-off, so do not keep it up to date. Nothing since `607757c` is committed.
- **Files changed since `607757c`:** `sim_ai_odds.py`, `sim_traits.py`, `sim_turns.py`, their tests and `test_sim_goalkeeper.py`; the rules,
  `MODULES.md`, `TRAITS_PLAN.md`, `AI_QUERIES.md`, `AI_SEEDS.md` (one line: average matches are unchanged), `USER_NOTES.md` (the
  checklist) and this file; new `REPORT_2026-12-29.md`.
- **Session ended with "EXECUTE ORDER 66"** (the user's request). The suite was run again at the end (589), on the same code that every
  baseline was run on. All documents are up to date; `CLAUDE.md`, `.github/copilot-instructions.md` and `IMPROVEMENT_PLAN.md` are unchanged.
  **Nothing since `607757c` was committed when the session ended,** so the next session should check that it has been. The user had not
  started the evening review: no ticks or notes yet.
- **Files changed:** new `sim_stats.py`, `sim_stats_panel.py` and `test_sim_stats.py`; changed `sim_ai_defence.py`,
  `sim_match.py`, `sim_replay.py`, `demo_match.py`, `test_sim_ai_defence.py` and the documents above.

Session on 2026-12-30 (LAPTOP, versions unchanged; no outside code, HEAD `48a2c90`, so the 2026-12-29 work is committed):
suite (589 tests, 24 files) and match harness (10 goals, every figure) matched the baselines. The user had filled in the checklist in
`USER_NOTES.md`: every box ticked but the weak Judgement one, which has approving notes. Scratch scripts are in
`C:\Users\peers\AppData\Local\Temp\claude\s\444082195356\scratchpad` (`whole.py`: a rated match, one line for each lost ball and the
statistics; `spy.py`: rushed flicks, post hits, and each piece's distance and touches at a moment; `loose.py`: switches the Q144 fix on
part-way through a match).
- **Their live match, seed 69940** (15 MIN, Home attack and accuracy 100, Away defence and goalkeeping 100): `whole.py` without a coin toss
  gave the same half time (0-1) and nearly the same statistics as `Screenshots/20261229_MatchStats.png`. It ends **1-4** (15:56, 21:38 and 26:36 Away,
  22:24 Home). Headless, so the second half they never watched could have gone differently. The great defence did win.
  - 04:45, "a different piece with a worse angle": home-3, 40 mm from the ball, had used its three touches. home-4 had the better angle, but
    away-2 had just been block-flicked into its path. So home-2 was the only one left.
  - 12:14, "looks to hit the post": it did. A ball that comes back off a post counts as touching the goal line, so possession changes.
  - 08:43 (about 09:00 on their clock), the near-trickle: taken from inside the shooting area, so it would have counted. It stopped on the goal line
    22 mm outside the post.
  - The wasted two-on-ones (03:15, 06:22, 13:46): short safe advances. For the Risk style, with their note of 2026-12-29.
- **Seed 13, Attack 100, 14:22 (396 mm/s):** full strength and nothing touched, but home-3 had to send the ball off at 56 degrees to its own run.
  It arrived at 985 mm/s, and the ball left at 505. The finer the cut, the slower the ball.
- **Seed 10, Judgement 100, before the 01:00 goal:** away-1 stood 94 mm from the ball on the wrong side, so it could not get in front of the shot, and the
  usual move fetched away-3 instead. A Defence of 100 would have put away-1 across home-1's way to the ball, and home-1 scored. So yes,
  Defence decides which piece is used: an average one looks for that only half the time.
- **Seed 10, Judgement 0, before Away's second goal (11:20):** the miss at 10:59 was not a rushed flick, just flick error. Its rushed flicks in the first
  eleven minutes were at 03:23 and 03:39.
- **Q144 answered A and built:** `sim_ai_defence.STUCK_BLOCKS_IN_REACH_ONLY` (on) and `FLICK_REACH_MM` (600). On the two known loose balls (seed 14 with
  `accuracy=100`, seed 19 with `attack=100`, both at Home), switched on at that moment: played after about 6 s instead of 32 and 27.
  32 full matches, before / after (`narrow.jsonl`, `q144_full.jsonl`): goals 8.3 / 8.0 (give or take 0.3), saves 6.9 / 7.5 (0.4), stuck 10.7 / 10.5 (0.5),
  blocked 13.3 / 13.8, missed 6.4 / 7.4 (0.5), goals from under 100 mm 1.2 / 1.6 (0.2), longest stuck run 2 / 3; 24 of 32 changed.
  120 short matches: goals 102 / 98, missed 119 / 127, stuck 171 / 168, 29 changed. All within chance, the missed flicks only just. A true loose ball never came up
  in 12 full average matches (`scan.py`), so most changes are ordinary stuck moments (`stuckmoves.py`): with the near ways to the ball already covered,
  a piece used to block an opponent 624 to 905 mm away. Now it goes towards the ball.
- **Match view, at the user's request:** a RANDOM button for each team (`random_team`: each rating 0 to 100 in steps of 5) and **HIDE RATINGS**, for their wish to
  judge without knowing the ratings: the bars show "?", the upper frame says RATINGS HIDDEN, the window title says so too, and all is
  revealed at full time or with SHOW RATINGS. RANDOM works while hidden; the bars do not. **Possession on show changes once a minute**
  (`sim_stats.MatchStats.show_possession`, `shown_seconds`; also at the end of each half; "-" until 01:00). Replay frames record the shown figure.
  Drawn at 1280 x 900 and 640 x 480, not yet seen in a window by the user.
- **Their follow-up questions** (same day): the near-trickle was heading 21 mm wide of the post, so the goalkeeper rightly ignored it (it only goes for a ball
  whose course and speed would take it into the mouth or onto a post). On the seed 10 board, a Defence of 80 or more makes the nearest-piece block and 75 or
  less does not (`rating.py`), so nothing needs changing.
- **START and REPLAY differed in the kick-off** until Q146, below: START never tossed a coin and REPLAY did, so a live match's seed could replay as a different match (69940
  does). `whole.py` with TOSS 0 repeats a live one. To repeat a match from before Q144, also set `STUCK_BLOCKS_IN_REACH_ONLY` to False.
- **Statistics and replay viewer, at their request:** the Attacks stopped row is gone (panels from 192 clear pixels a side, `MIN_PANEL_WIDTH` 160).
  **BACK 10S** (`ReplayPlayer.back`, LEFT ARROW; Q145 A) takes the place of the NEXT FLICK button, which they rarely used; RIGHT ARROW still does it.
  View only, so no baseline changes. In windows of about 900 pixels or less, the replay viewer's message and seed text run over the last button, as they did
  before.
- **Q146 answered A and built:** START tosses a coin (`_new_match`), so a seed starts the same way in START, REPLAY and the harness. A live match still drifts from
  its replay (real time). `whole.py` needs TOSS 1 for matches started from now on. Logged **T15** (their idea: risk when behind late, park the bus when ahead).
- `SCENARIO_TEMPLATE.md` (they asked): a form for describing a position in the AI tester by hand. Nothing uses it, so it can go if they like.
- Tests 589 to 598; pyflakes clean on every file changed; all fourteen baselines rerun and `AI_SEEDS.md` refreshed (six seeds changed, no scores).
- **Documents updated at the user's request:** the rules, `MODULES.md` and `TRAITS_PLAN.md`, for everything above.
- **Step 4 started (approved in session), stage (a):** whole teams rated 100, 0 and 75 against 50, seeds 0 to 15 both ways (`team100.jsonl`, `team0.jsonl`,
  `team75.jsonl`; code frozen in `bal/`). **100: 32 / 0 / 0, +4.3 (0.3). 75: 19 / 4 / 9, 66%, +1.3 (0.35). 0: 0 / 0 / 32, -5.0 (0.3).** So the ratings do add up (+4.7 and -6.2
  one at a time), 75 is on the Q137 target (70%), and only the ends are too strong. Play looks right: at most 3 stuck attacks in a row, typical goal 827 to 857 mm/s.
  Asked **Q147** (suggested: keep the strength, only even out the five). The user
  asked whether a 75 should thrash a 50 (seed 7, 0-8): 75 won by 5 or more in 4 of 32 and lost by 5 in one; 50 v 50 did so in 1 of 64. They may think of 75 as only slightly
  above average, so settle what 75 means first. 60 against 50 (`team60.jsonl`, 64 matches): 30 / 11 / 23, 55% (target 57%), +0.2 (0.3), won by 5 or more twice
  and lost by 5 once, so a 60 is only slightly better, as meant.
  **What an upset is (user):** something like a 20 beating an 80. A 50 beating a 60 is not one; in a league they would share a division. So measure 80 against 20 in the final
  check too. **They leaned towards A,** and want the better player to win most matches but not all, with upsets from luck, not skill. Suggested A with a 100 brought down to about
  95% of the points (it won 32 of 32). **Confirmed.**
- **Balanced (`bal2/`, then `bal3/`):** Defence's ends toned down (`DANGER_READ_AT_ZERO` 0.3, `DANGER_READ_AT_BEST` 0.85, `BLOCKS_MISSED_AT_ZERO` 0.05): +0.7 (0.3) and -1.1
  (0.3), from +1.4 and -2.2. `ACCURACY_ERROR_RANGE` at 0.11 gave only +0.3 and +0.2, so it went back to 0.15; pooled, 0.15 is worth about 0.7. Files `n_*.jsonl`.
  Whole teams, 32 full matches each (`f*.jsonl`): 100 v 50 29 / 3 / 0 (95%, +4.4), 75 v 50 20 / 2 / 10 (66%, +1.4), 80 v 20 30 / 1 / 1 (95%, +4.6), 0 v 50 0 / 1 / 31 (2%,
  -4.7). The 100's margin did not fall (it was +4.3), so its three draws may be partly luck. 80 v 80, 16 matches: 8.2 goals each, 5 to 13, none
  won by more than three. 20 v 20: 8.1 goals, 3 to 12. 75 Accuracy with 25 Judgement against the reverse, 32 matches: 16 / 5 / 11, +0.7 (0.36), so near enough even
  (`acc_v_jud.jsonl`).
- **Risk planned** (user: "write the Risk plan and add the checklist"), nothing built. Scratch `breaks.py` and `why.py` (that day's scratchpad), 12 full average matches: 21 breaks a match
  (at most one defender goal-side, two attackers within 350 mm, ball outside the shooting area), 46 of 99 goals from them, 4.3 flicks to reach the area. Reach doubled for both teams (200 mm, overhit
  at 300): 4.1 flicks, 9.3 goals a match against 8.2. With `SAFE_REACH_MM` at 250 too: 3.5 flicks, 10.4 goals, planned shots 15.8 to 20.7, missed 7.3 to 9.8, stuck 11.1 to 13.2. In 157 break positions a longer flick
  kept the ball in 95 and ranked first in 3; 78 lost on `SAFE_REACH_MM`. Quick breaks scored no more often than slow ones (22 to 28% whatever the number of flicks), so bold need not mean better.
- **Q148 answered A (session); Risk built.** `sim_ai_brain.FlickLimits` (advance, safe reach, overhit; `BALANCED_LIMITS`) replaces `SAFE_REACH_MM` and `CONTROLLED_TRAVEL_MM` and is passed through the
  planner, the verifier and `sim_ai_odds`. `sim_traits`: `TeamRatings.risk` (a style: left out of `items()` and `overall`), `flick_limits`, `shot_daring`, and the constants `CAUTIOUS_*` and `BOLD_*`. `sim_ai_chances.plan_daring_shot`:
  a bold team takes a shot that scores at least one time in four. Balanced teams play exactly the same matches (`same.py`: 10 short and 2 rated ones, event for event).
  **First measurement** (`risk1/`, 32 full matches each): bold +0.72 (0.36), cautious -0.50 (0.39). Bold: 33% of flicks over 150 mm (14% balanced, 12% cautious), breaks reach the area in 3.4 flicks (4.4, 5.4), 199 flicks a match (282).
  Its flicks work as often as anybody's (95%), and few shots are worth daring (`dare.py`: 21 at 1 in 8 or better in three full matches), so neither gave a cost. **Prices added** (`risk2/`): a bold team ignores the defender's reply
  (`reply_forgetting`, `sim_turns._foresees_reply`), and a cautious one weighs up half the flicks its judgement would let pass (`odds_judging`).
  **Cautious is level:** 29 / 12 / 23 over 64 (55%, +0.1; `s2_caut.json`, `r5_caut.jsonl`). **Bold, by how often it forgets the reply:** always -0.12 and -0.81 (58 matches), 0.6 -0.34 and -0.59 (64), **0.3: 24 / 16 / 24, -0.02 (0.25), kept**
  (`r6_bold.jsonl`, `risk6/`). Bold has about 200 flicks a match to 280, and nearly a third of them go over 150 mm (one in seven for a balanced team). Goals in matches with a bold team 9.0, a cautious one about 8.
  `style.py` (that day's scratchpad) gives a style's figures as well as its margin. The label in the upper frame says BOLD or CAUTIOUS (`demo_match._rated`), or leaves it out where there is no room (640 x 480).
- **A jam found and cured** (seed 29, Home `risk=100`, from 03:00): the ball pinned between a post and Away's goalkeeper, at 1191.3, 454.6. Every dummy flick that "kept" it left it exactly there, so Away played one after another for the rest of the
  match. It has nothing to do with Risk: Away was average. `plan_goalkeeper_play_out` and `plan_dummy_play_out` now drop a play-out that keeps the ball without moving it (`PINNED_MM` 1.0, `_goes_nowhere`), so the ball
  changes hands. A first, wider cure dropped any that ended within 8 mm of an earlier stop. It changed four of 32 average full matches for no reason, so it was narrowed (`risk7/` is the final code). The style figures above were measured with it, or
  before it, which can hardly matter. `pairing.py` cannot see such a jam (it counts only stuck attacks): it shows as one worker still busy long after the others.
  **Average play is unchanged:** 120 short matches, all fourteen baselines and 31 of the 32 full matches (seed 16 had the same fault, and still ends 5-3). `AI_SEEDS.md` stands.
- **Report:** `REPORT_2026-12-30.md`, asked for by the user. A one-off, like the last: do not keep it up to date.
- **Documents updated at the user's request:** the rules (new "Styles" and "Risk" sections), `MODULES.md` and `TRAITS_PLAN.md`, for Risk and the pinned-ball cure. All three are up to date.
- **Checklist** for the day added to `USER_NOTES.md`, above the finished one of 2026-12-29, which holds their notes (offered to clear it). Every match and time in it was checked on this code.
- **How RANDOM and HIDE RATINGS work** (they asked): explained in the session. Hide first, then press RANDOM for each team.
- **Session ended with "EXECUTE ORDER 66"** (the user's request; they planned to review that evening, and might be away for a few days). On the final code: 613 tests, all ten scenario runs, the match harness, the quick check,
  live play against the plan, both goal-speed runs and the seed listing were run, and all match the baselines above (only timings differ). `AI_SEEDS.md` is for the final code. The rules, `MODULES.md`, `TRAITS_PLAN.md` and
  `AI_QUERIES.md` are up to date; `CLAUDE.md`, `.github/copilot-instructions.md` and `IMPROVEMENT_PLAN.md` are unchanged. **Nothing from this day had been committed.**
- **Files changed on 2026-12-30:** `demo_match.py`, `sim_ai_brain.py`, `sim_ai_chances.py`, `sim_ai_defence.py`, `sim_ai_odds.py`, `sim_ai_play_out.py`, `sim_ai_verify.py`, `sim_match.py`, `sim_match_harness.py`,
  `sim_replay.py`, `sim_stats.py`, `sim_stats_panel.py`, `sim_traits.py`, `sim_turns.py` and ten test files; the rules, `MODULES.md`, `TRAITS_PLAN.md`, `AI_QUERIES.md`, `AI_SEEDS.md`, `USER_NOTES.md` (the checklist) and
  this file; new `REPORT_2026-12-30.md`.

Decisions on 2026-12-03 (recorded by the user in `AI_QUERIES.md` and
`USER_NOTES.md` before the session):

- **Q46 answered A:** the match harness clock is simulated movement time
  plus a fixed allowance per decision (0.2 s attacking, 0.05 s defender,
  to start), so seeded matches repeat; the match view uses real time.
- **Q47 answered:** keep SANDBOX, MOVEMENT and ATTACK VS DEFENCE; the
  match is a separate view.
- **Q48 answered:** full match: a seeded coin toss decides who kicks off
  the first half and which end it attacks; the other team kicks off the
  second half. Demo match: home kicks off attacking left to right. Both:
  the conceding team kicks off after a goal; ends change at half time.
- **Q11 answered (in session, after an explanation):** the goalkeeper's
  collision rectangle is 8 mm deep (along the pitch) by 21 mm wide,
  matching the drawing; for step 5.5. At the user's request the rules
  were updated: a goalkeeper footprint row (21 Ã— 8 mm) in the
  specifications table, the collision paragraph under "Pitch and
  physical specifications", and the goalkeeper bullet of the "Match
  setup piece rendering standard".
- **Q20 closed:** after an explanation (a numeric rule is only needed if
  a rule must tell a setup pass apart, which none does), the user asked
  to close it. No numeric rule.
- **Rules updated at the user's request (2026-12-03)** for Q48:
  "Kick-off and restarts" now has the coin toss, second-half kick-off,
  kick-off after a goal, changing ends and the demo match exception;
  "Coordinates" notes that `X = 0` is always the goal a team defends in
  the current half. `MODULES.md` needs nothing yet.
- `USER_NOTES.md` (new items): (1) remove the redundant "-" and "+"
  buttons at the bottom left of ATTACK VS DEFENCE (the dimmed FIGURE
  touch-count steppers from `_draw_training_touch_controls`, which do
  nothing with the ball on); (2) add a MENU button to SANDBOX for
  consistency (ESC already works); (3) later: an agent could propose
  alternative UI colour schemes, as demonstrations only, without touching
  the existing design code. The user likes the current scheme.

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
  added. **Clarified by the user on 2026-12-05:** 2 to 8 goals is a
  guide, not a standard requirement; do not restrict the game (no
  rule, cap or handicap) to reach it. Tune for realistic play and use
  scorelines as one sign of realism. At the user's request the rules
  ("Scenario harness", "Full match") and `MODULES.md` (planned modules)
  were reworded the same day to call it a guide.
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
polish) and 4.8 (tuning). Next free question number: Q61 (Q42 to Q48
asked 2026-12-01, Q49 to Q56 on 2026-12-03, Q57 to Q60 on 2026-12-04).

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
  Results (before, with the closing move â†’ after): 3 v 2 90% â†’ 95%, 10 â†’
  5 stuck, 6.1 â†’ 6.4 flicks per goal; 4 v 2 95% â†’ 98%, 5 â†’ 2; 4 v 4 83% â†’
  90%, 17 â†’ 10; decision times unchanged; standard runs unchanged.
  Static `--blockers` are opposing field pieces, so the check runs
  against them too (they never respond): 559 â†’ 556 and 577 â†’ 578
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
attacker makes a block-flick move then loses possession (Q21). Goalkeeper
collision thickness: **8 mm** (Q11, answered 2026-12-03).

**Status at the end of 2026-12-03:** 5.0, 5.1 and 5.3 done, plus the
line defence (Q54) and the kick-off routine (Q55, Q56); 5.2 moved into
5.6; next 5.4, then 5.5 and 5.6 (variation, match harness, tuning). The
first-match formation is now the 4-0 line defence (Q54), not the 2-2 of
Q23. Details of each piece of work are in the entries below.

**Plan updated 2026-12-01 (step 4 closed; approved in stages on
2026-12-03).** Order: 5.1 to 5.4 build a playable match with equal AI
players and no goalkeeper; 5.5 adds the goalkeeper; 5.6 fine-tunes the
balance against Q45 (2 to 8 goals per 30-minute match); then stage 6,
traits. Each sub-step is followed by the tests and the standard harness
runs, and reported before the next.

- **Revisions proposed 2026-12-03 (with Q46 to Q48), awaiting approval:**
  - **5.0 Demo tidy** first (from `USER_NOTES.md`): hide the dimmed "-"
    and "+" steppers when the ball is on (ATTACK VS DEFENCE, and MOVEMENT
    with the ball, where they also do nothing), keeping the "FIGURE n/3"
    display; add a MENU button to SANDBOX in the same style as the other
    modes (ESC still works). Colour-scheme ideas stay for later, as
    separate demonstration files only.
  - **Changing ends without touching the engine.** The engine frame has
    home attacking toward increasing X (`attack_direction`, the goal
    handling in `sim_physics`). The rules are symmetric, so a change of
    ends is only a change of view: `sim_match` keeps the engine frame and
    records which screen side each team attacks; the match view flips X
    when drawing (at the rendering boundary). The coin toss (Q48) then
    sets that side and the first kick-off team; the demo match turns the
    toss off (home kicks off, attacking left to right). No change to
    physics, planner or controller, and the harness is unaffected.
  - **Clock (Q46):** `sim_match` advances the match clock by the time it
    steps plus `HARNESS_ATTACK_DECISION_S` = 0.2 and
    `HARNESS_DEFENCE_DECISION_S` = 0.05 per decision when run headless;
    the view passes real elapsed time instead.
- **5.0 done (2026-12-03, approved by the user).** `demo_ai_flick.py`:
  `_training_touch_control_rects(field, ball_enabled=False)` returns
  only `label` and `value` with the ball on (the value right after the
  label), and `_draw_training_touch_controls` draws "FIGURE n/3"
  without the steppers (their clicks were already ignored with the ball
  on); the status message starts after the last control. New
  `_sandbox_menu_rect`; `_distance_to_button_rect` now sits to its
  right; `_draw_hint(..., mouse_position)` draws MENU with the hover
  highlight; a click returns to the menu (as ESC). 2 tests in
  `test_demo_ai_flick.py` (`ControlLayoutTests`); 223 pass. Checked
  headlessly (scratch renders at 1280 Ã— 900 and 640 Ã— 480), not yet in
  a window by the user. Harness not rerun: no `sim_*` module changed.
- **5.1 done (2026-12-03, approved by the user).** New `sim_match.py`:
  `FormationLine`, `Formation`, `FORMATION_2_2`, `line_y_positions`,
  `formation_spots`, `kick_off_spot` (moves a spot inside the own
  shooting area to 280 + `KICK_OFF_AREA_MARGIN_MM` = 20 mm, keeping Y;
  provisional, **Q49**), `to_engine_frame` (away mirrored along X),
  `piece_id` (`home-1` â€¦ `away-4`, formation order), `kick_off_positions`,
  `build_match_world` (8 field pieces, no goalkeepers, ball on the centre
  spot), `kick_off_violations` (ball on the spot; every base wholly in
  its own half and outside both shooting areas; the non-kicking team
  wholly outside the centre circle), `CoinToss` and `coin_toss(seed)`
  (`Random(f"toss:{seed}")`: kick-off team, then home's end),
  `MatchGoal`, `MatchEvent` (`kick_off`, `goal`, `half_time`,
  `full_time`, `hand_over`, `turn` wrapping the controller's events),
  `Match` and `play_match`. `Match` drives one `TurnController`
  (`hand_over_on_loss=True`); on a goal it records the goal (own goal if
  the conceding team flicked last), lets the ball stop, waits
  `GOAL_RESTART_SECONDS` = 2.0 (provisional, on the clock), then the
  conceding team kicks off; a controller that stops without a goal
  (`no_plan`, `flick_failed`) hands the ball over in place. Clock:
  headless, simulated step + 0.2 s per attacking decision + 0.05 s per
  defender response (counted from the controller's `DecisionStats`), and
  the step is cut at the end of the half; with `wall_seconds`, the clock
  follows real time. A half ends as soon as the clock reaches
  `half_seconds` (default 900), mid-flick or not (provisional, **Q50**);
  at half time ends change and the other team kicks off. **Ends are
  drawing only**: the engine frame keeps home attacking +X;
  `Match.home_attacks_right` / `attacks_right(team)` tell the view (5.3)
  which way to draw. 19 tests in new `test_sim_match.py`; 242 pass;
  pyflakes clean (`sim_match.py`, `test_sim_match.py`, and the 5.0 demo
  files). Standard runs unchanged (100%, 5.4, 540 (486 / 54) and 540
  (499 / 41)).
- **Q49 answered A** (as built) and **Q50 answered with a new option
  C** (2026-12-03): when the clock reaches the end of a half it holds
  there (`time_up` event, phase `"time_up"`), no new flick or
  block-flick starts, the world steps until everything has stopped, and
  the scores are put back after every step so a ball that goes in does
  not count (`Match._call_time`, `_play_out`, `_end_half`); then
  `half_time` (and the second-half kick-off) or `full_time`. 2 new tests
  and one changed; 244 pass, lint clean. The rules need a line for Q49
  and Q50 when the user asks. Q51 (timer counting up through 30:00 or
  per half) asked for 5.3.
- **5.2 moved (proposed 2026-12-03, in answer to the user's question
  whether it is needed yet):** a match harness now would only measure
  the known no-goalkeeper result (a goal from every kick-off). Proposed
  order: 5.3 match view, 5.4 planning pause, 5.5 goalkeeper, then the
  match harness as the first part of 5.6 tuning, where its figures are
  needed. `play_match` and the 5.1 tests cover headless checks until
  then. Awaiting the user's confirmation.
- **Q51 answered A** (2026-12-03): the match view's timer counts up,
  00:00 to 15:00 then 15:00 to 30:00 (draw `(half - 1) * half_seconds
  + clock_seconds`).
- **User questions in `USER_NOTES.md` (2026-12-03), answered in
  session:** the match is 4 v 4 field pieces (5-a-side, 2-2, no
  goalkeeper yet), not 2 v 2; more pieces change which attack repeats
  but not the repetition, because the simulator is deterministic;
  seeded randomness keeps matches reproducible per seed while varying
  across seeds. Asked as **Q52** (seeded flick-execution variation:
  aim about Â±1Â°, strength about Â±3%, real flicks only, planner and
  simulation exact, scenario harness off by default; suggested A,
  first part of 5.6 before the match harness). If built, it goes where
  the controller applies the flick (`flick_toward_target` call in
  `TurnController._launch_next_flick`, and block-flicks in
  `apply_block_flick`), with a generator owned by `Match`.
- **Q52 answered A** (2026-12-03): seeded flick variation for both
  equal players is built after the goalkeeper, as the first part of
  5.6, then the match harness, then tuning. The user's `USER_NOTES.md`
  questions are now cleared (only the colour-scheme item remains).
  Order agreed in principle: 5.3 view, 5.4 planning pause, 5.5
  goalkeeper, 5.6 (variation, match harness, tuning). The user asked
  which doc or rule updates are due before approving 5.3; listed in
  session, and **made at the user's request** the same day.
  `SUBBUTEO_SIM_RULES.md`: "Match at a glance" new "Time up" bullet
  (Q50); "Score bug rendering standard" timer counts up 00:00 to 30:00
  and holds while play runs out (Q51); "First full match" defenders
  start each kick-off at 0.25 (Q49); "Kick-off and restarts" new
  "Formation spots inside the shooting area" bullet (Q49);
  "Implementation status": new "Match flow (headless)" item, "Demo"
  (MENU in every mode, touch count only with the ball), "Not yet
  implemented": the goalkeeper's decided 21 Ã— 8 mm footprint, "Match
  view and full match" (replacing "Match flow"), "Seeded flick
  variation (planned)" (Q52). `MODULES.md`: dependency diagram and
  imports, new `sim_match.py` section, demo row (MENU, steppers), tests
  table (`test_demo_ai_flick.py` layout, new `test_sim_match.py`), flick
  flow step 9 (the match), "Planned modules" (5.3 to 5.6 in the agreed
  order), "the match" in the design principles. Rules and
  `MODULES.md` are now up to date.
- **Q53 answered:** default (halves of 1, 2, 5 or 15 minutes, chosen
  before the match, default 2; real-time clock). The user likes being
  able to choose.
- **5.3 done (2026-12-03, approved by the user).** New `demo_match.py`:
  a setup screen (MATCH DEMO title, HALF LENGTH buttons 1 / 2 / 5 / 15
  MIN with the choice in yellow, START) and a match screen (pitch;
  pieces as 21 mm two-colour discs in the team colours of the rendering
  standard; the attacking team's piece to play with a thin yellow ring;
  the ball; the timer pill from `Match.match_clock_seconds`, counting up
  through the match (Q51); the score bug with "Home" and "Away"; 1ST
  HALF / 2ND HALF / FULL TIME at the top right; MENU, PAUSE / RESUME,
  RESTART and a message line in the lower frame). SPACE pauses; ESC
  returns to setup, and quits from setup. Demo match: no coin toss, home
  kicks off attacking right (Q48). Clock: `match.update(min(real,
  1/30), wall_seconds=real)`, so thinking time counts (Q18) and pieces
  do not jump (the planning pause remains, 5.4). **Changed ends are
  drawn by turning the picture half a turn** (`view_position`: X and Y
  both reversed when home attacks left), as if seen from the other side
  of the table. Messages (`event_message`): kick-offs (naming the half
  at its start), goals with the score and own goals, time up, half
  time, full time, hand-overs, possession changes and fouls by reason,
  illegal blocks; ordinary flicks and legal blocks keep the current
  message. New `Match.match_clock_seconds` in `sim_match.py` (1 test).
  New `test_demo_match.py` (10 tests). 255 pass; pyflakes clean.
  Checked headlessly (renders at 1280 Ã— 900 and 640 Ã— 480 of setup,
  first half, second half with ends changed, full time; and `main()`
  driven with scripted clicks and keys: length choice, START, pause and
  resume, ESC to setup, START again, ESC twice to quit); not yet seen
  in a window by the user. **Docs updated at the user's request the same
  day:** `MODULES.md` (dependency demo table, `sim_match` timer
  property, `demo_match.py` row, tests table with `test_demo_match.py`,
  flick flow step 8, planned modules now 5.4 to 5.6) and the rules
  ("Implementation status": new "Match view" item; "Not yet
  implemented" item renamed "Full match"). Both are up to date. The
  user is now testing the match view in a window and will report in
  `USER_NOTES.md`, then say when it is ready for review.
- **Match view feedback (2026-12-03, `USER_NOTES.md` "Match demo user
  notes"):** the user wants the pieces lined up in one line near their
  shooting line (the FISTF "line defence"), as the demo default, with
  the current 2-2 as the only other choice. Built the same day:
  `sim_match.line_defence(count)` (the rules' flat defensive wall:
  `X = 280 / L`, `Y` 0.15 to 0.85, or 0.10 to 0.90 for ten) and
  `FORMATION_LINE_DEFENCE` (moved to `X = 0.25` at kick-off by Q49);
  `demo_match.py` setup screen gains a FORMATION (BOTH TEAMS) row, LINE
  DEFENCE (default) or 2-2 (`FORMATION_CHOICES`,
  `DEFAULT_FORMATION_KEY`, `formation_for`), used by START and RESTART.
  A trial match (2 Ã— 120 s, both in the line): the kick-off taker runs
  about 300 mm to the ball and plays on; every kick-off still scores
  (no goalkeeper), 9-9. Tests 255 to 258; lint clean; renders checked.
  The user said "this will need to be added" to the rules: the flat
  wall was already there, so the rules now name it the **line
  defence** (with the FISTF context), add a "4-0 (line defence)" row to
  the 5-a-side lineups, describe the demo's two formations under "First
  full match", and mention the choice in "Implementation status"
  ("Match flow (headless)", "Match view"). `MODULES.md` updated
  (`sim_match` formations, demo row, both tests rows). The full match
  and `Match` still default to 2-2 (Q23); asked as **Q54** (suggested
  A: the line defence for the full match too).
- **Q54 answered (A and C, 2026-12-03):** the 4-0 line defence is the
  default for the full match too; `Match` and `build_match_world` now
  default to `FORMATION_LINE_DEFENCE` (match and demo tests pass); 2-2
  stays available; per-team formation choice later (T10). The user also
  said free placement anywhere in a team's own half is **not** wanted:
  teams use the established formation list. The user confirmed the line
  defence and setup screen in a window. Rules and `MODULES.md` were
  updated for it at the user's request (see the Q55 entry below).
- **Kick-off feedback (`USER_NOTES.md`, 2026-12-03):** the kicking
  player's designated piece flicks the ball from the centre spot
  completely over the halfway line into the opponent's half; the other
  pieces are adjusted to avoid gaps. This reverses the rules' "may be
  passed backward" kick-off line. Asked as **Q55** (taker nearest the
  ball, placed 2 mm behind it; its line re-spread with one fewer piece;
  the whole ball must end in the opponent's half; otherwise possession
  passes; first touch, then normal play; AI restricted to such flicks).
  Proposed to build it before 5.4, once answered. Sketch: `sim_match`
  kick-off placement for the taker and the re-spread line; a
  `kick_off_piece_id` passed by `Match` to the controller for the first
  flick; `TurnController` restricts the plan to that piece, passes a
  "ball must end in the opponent's half" requirement to
  `plan_verified_team_flick` (rejecting candidates that fail it), and
  after the real flick settles rules a new loss reason (for example
  `kick_off`) if the ball is not wholly over the line.
- **Q55 answered (all six defaults, 2026-12-03).** The user confirmed
  the kick-off routine is the official FISTF rule and the old rule (the
  ball may go backward on the kick-off) was a misreading. At the user's
  request the docs were brought in line the same day.
  `SUBBUTEO_SIM_RULES.md`: "Kick-off and restarts" replaces the old
  kick-off flick line with the routine (designated taker nearest the
  ball, 2 mm behind it inside the circle; its line re-spread with one
  fewer, line of three at 0.15 / 0.50 / 0.85, 2-2 forward to 0.50; the
  whole ball must end in the opponent's half; otherwise possession
  passes, no retake; first touch, then normal play; the AI plans only
  such flicks) and says formations come from the established list, no
  free placement, and that the defending team stays outside the circle;
  "First full match" now has the 4-0 line defence as the default (2-2
  available, per-team choice later); "Match flow (headless)" default
  corrected; "Not yet implemented" gains "Kick-off routine" (decided,
  not built). `MODULES.md`: `FORMATION_2_2` no longer marked default,
  `FORMATION_LINE_DEFENCE` the default (Q54), and the kick-off routine
  first under "Planned modules". `AI_QUERIES.md`: notes under Q54 and
  Q55, status table, T10 (per-team formation choice later; equal
  players use the line defence). **Next code change: build the
  kick-off routine (sketch in the kick-off feedback entry above), then
  5.4; wait for the user's approval.**
- **Kick-off routine built (2026-12-03, approved by the user).**
  `sim_match`: `KICK_OFF_TAKER_GAP_MM` = 2; `kick_off_taker_number`
  (formation piece nearest the centre spot after `kick_off_spot`, ties
  to the lower number: line defence 2, 2-2 3), `kick_off_taker_spot`
  (2 mm behind the ball on the centre line), `_respread` (taker's line
  with one fewer: even lines stay `k / (n + 1)`, explicit-Y lines keep
  their outer edges), `kicking_spots`, `_outside_centre_circle` (any
  non-taker of the kicking team inside the circle moves straight back
  to 2 mm outside it; only the 2-2's other forward, to about X 0.39,
  **Q56**), `kick_off_positions(..., kicking=)`, `kick_off_taker_id`;
  `kick_off_violations` also reports a second kicking piece inside the
  circle; `Match.formations` replaces `_kick_off_positions`, and
  `_kick_off` places the kicking team with `kicking=True` and calls
  `controller.reset(team, kick_off_piece_id=taker)`. `sim_ai_verify`:
  `ball_wholly_in_opponent_half(ball, team)` (centre one ball radius past
  the halfway line); `plan_verified_team_flick(..., kick_off_piece_id=)`
  limits candidates to the taker and adds that condition to one shared
  `accept` check for planned, bank and sampled flicks
  (`_best_sampled_flick(..., accept=)`). `sim_turns`: `reset(...,
  kick_off_piece_id=)`, public `kick_off_piece_id` (cleared when the
  kick-off is launched), `_kick_off_in_flight`, new loss reason
  `kick_off`, ruled after the other loss checks when the settled ball is
  not wholly in the opponent's half. `demo_match`: message for
  `kick_off`. Tests: 6 in `test_sim_match.py` (`KickOffRoutineTests`), 3
  in `test_sim_ai_verify.py` (`KickOffVerifyTests`), 3 in
  `test_sim_turns.py` (`KickOffControllerTests`), 1 message case in
  `test_demo_match.py`; 270 pass; pyflakes clean; all seven harness
  baselines unchanged (seeded figures identical). Trial matches (2 Ã—
  120 s, seed 0): line defence 5-5, every kick-off taken by home-2 /
  away-2 with an advance into the opponent's half, no failed kick-off,
  goals about 17 s after each kick-off (was 11); 2-2 11-11, taker
  home-3 / away-3, no failed kick-off. **Q56 answered A** (as built).
  **Docs updated at the user's request the same day:** rules ("Kick-off
  and restarts" closing-the-gap bullet with the move out of the circle;
  "Match flow (headless)" now includes the kick-off routine; "Turn
  controller" adds the `kick_off` loss and the taker; the "Kick-off
  routine" not-yet-implemented item removed) and `MODULES.md`
  (`sim_ai_verify` kick-off item, `sim_turns` kick-off item and loss
  reason, `sim_match` kick-off routine and `_kick_off`, tests rows for
  the four test files, flick flow step 9, the kick-off removed from
  "Planned modules"). Rules and `MODULES.md` are up to date.
- **Seen in 5.1 (input to 5.2 and 5.6):** every kick-off is the same
  board and the AI is deterministic, so every kick-off plays the same
  attack (mirrored for away) and scores in about 9 s of match time
  (about 4.6 flicks, with the defence block-flicking). Demo match seed 0
  with 60 s halves: 5-5, a goal from every kick-off, no possession lost.
  Without a goalkeeper a 30-minute match would give well over 100
  goals. Expect 5.5 (goalkeeper) and 5.6 (tuning) to address it; the
  lack of variety (identical kick-off plays) may need its own answer
  (for example traits, or small seeded variation in flick execution, T3
  and T4). A 2 Ã— 60 s match takes about 4 s on LAPTOP, so a full match
  about 2 minutes, mostly while play continues without a goal.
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
  **Plan proposed 2026-12-04 (Q11, Q57 to Q59 answered), awaiting
  approval:** (a) physics: optional rectangle half-extents on `Body`,
  circle-against-rectangle overlap and response (keeper immovable),
  circle worlds bit-identical; (b) match world: a keeper per team at
  22 mm, reset at each kick-off, ignored by the kick-off checks, drawn
  per the rendering standard; (c) `sim_ai_defence`:
  `goalkeeper_target`, `plan_goalkeeper_move` (path checked in 1 mm
  steps, stops short), `apply_goalkeeper_move`; the controller slides
  it at `GOALKEEPER_SPEED_MM_S` = 300 after the block-flick settles,
  event `goalkeeper_move`, next flick waits for it; the Q44 lookahead
  applies it too; (d) a ball touching the opposing keeper loses
  possession with reason `save`; keeper touch counts kept, reset by
  any other piece; (e) planner: the opposing keeper as a rectangle
  `Obstacle`; `has_next_contact` path check handles rectangles; (f)
  demo messages; optional harness `--goalkeeper` (off by default, so
  baselines stay). Expectation: with perfect aim the attacker shoots
  round a 21 mm keeper, so goals fall only partly until 5.6 adds flick
  error.
  **Approved and built 2026-12-04 (LAPTOP).**
  - `sim_physics`: `GOALKEEPER_*` constants; `Body.half_length_mm`,
    `half_width_mm`, `is_rectangle`; `goalkeeper_body(team, y=0.5)`
    (id `<team>-goalkeeper`, 21 x 8 mm, centre 22 mm from its goal
    line, `movable=False`, `kind="goalkeeper"`, `radius_mm` the
    half-diagonal for the broad-phase check); `_rectangle_contact`
    (nearest point; a centre inside is pushed out through the nearest
    face); `bodies_overlap`; `_resolve_rectangle_collision`
    (`PIECE_RESTITUTION`). Circle-only worlds unchanged: all seven
    baselines identical.
  - `sim_ai_defence`: `GoalkeeperMove` (`position_after`),
    `goalkeeper_of`, `goalkeeper_target_y` (ball-to-goal-centre line at
    the keeper's depth when `ball_near_shooting_area`, else the centre;
    clamped to +-109.5 mm), `plan_goalkeeper_move` (1 mm steps, stops
    short of anything), `apply_goalkeeper_move`.
  - `sim_turns`: after each response (block, closing move or no move),
    the keeper slides at `GOALKEEPER_SPEED_MM_S` = 300 (event
    `goalkeeper_move`, property `goalkeeper_moving`); the next flick
    waits for it. The first opposing body the ball touches is read from
    the contact log: a keeper gives loss reason `save` and adds to
    `saves[keeper_id]` (record only, Q59).
  - `sim_ai_brain.opposing_goalkeeper_obstacles` (rectangle `Obstacle`,
    no padding); `sim_ai_verify` adds them to the planning obstacles,
    `_path_is_blocked` handles rectangles exactly
    (`_segment_box_distance_mm`), and the Q44 lookahead plays the
    keeper move after the block.
  - `sim_match`: `build_match_world(..., goalkeepers=True)` and
    `Match(goalkeepers=True)`; keepers reset at each kick-off.
    `sim_scenarios`: `ScenarioSetup.goalkeeper`, `--goalkeeper` (off by
    default). `demo_match`: keepers drawn as rectangles with the 2.5 mm
    border; message for `save`.
  - Tests: new `test_sim_goalkeeper.py` (21); match tests adjusted (10
    bodies; one test shot moved 35 mm off centre); 304 pass. Lint clean
    apart from the old `radius_x` warning.
  - Harness with `--goalkeeper` (100 seeds, home): 3 pieces 98%, 5.5
    flicks per goal, 557 decisions (491 / 64, 2 no move), 2 `no_plan`
    (seeds 59, 68), 42 / 27 / 158 / 399 ms; 4 pieces 100%, 5.5, 555
    (508 / 47), 61 / 42 / 196 / 456 ms; 4 v 4 with keeper: 73%, 6.4, 688 (518 / 143, 27 no move), 27 `stuck` (was 90% and 10
    without the keeper; no saves), defender 588 responses: 353 / 230 /
    0 / 5; attacker 130 / 75 / 441 / 1234 ms (twice the time without
    the keeper). The keeper takes away routes rather than saving.
  - User checked the keepers in a window (2026-12-04): drawn fine, but
    with the ball close in and wide the keeper leaves the near post
    open (it uses the ball-to-goal-centre line, Q57). Asked **Q60**
    (angle bisector instead; suggested A). **Q60 answered A** in the
    session and built: `goalkeeper_target_y` uses the bisector of the
    ball's lines to the posts, taken `GOALKEEPER_POST_HALF_MM` = 49 mm
    either side of the goal centre; a ball no deeper than the keeper is
    still matched across; range and 380 mm trigger unchanged. Tests:
    the centre-line test replaced by a bisector (equal angles) test, a
    straight-on test and the window-check case (63 mm out, level with
    the near post: about 32 mm off centre, was 21); the slide distance
    no longer hard-coded; `test_goal_then_conceding_team_kicks_off` no
    longer assumes home scores first (away now does). 306 pass, lint
    clean.
    Results after Q60: standard runs unchanged (100%, 5.4, 540); the
    `--goalkeeper` runs without defenders unchanged (98% / 5.5 / 557
    and 100% / 5.5 / 555: with no defenders there is no response
    window, so the keeper stays central); 4 v 4 with keeper 73% -> 63%,
    6.4 flicks per goal, 774 decisions (559 / 178, 37 no move), 37
    `stuck`, defender 674 responses (390 / 273 / 0 / 11), attacker 114
    / 65 / 371 / 1856 ms. Trial matches (no coin toss): 60 s halves 1-1
    (was 2-2), 120 s halves 2-2 (was 5-5); still no saves, so fewer
    goals come from attacks ending stuck against the keeper.
  - Trial matches (no coin toss): 60 s halves 2-2 and 120 s halves 5-5,
    the same with or without keepers, and **no saves**: with perfect
    aim every shot goes round the keeper, as expected. Matches take
    about 1.8 times as long to compute with keepers. Seeded flick
    variation (5.6) is what will let the keeper save.
  - Seen in a window by the user (drawing fine; led to Q60).
  - **Docs updated at the user's request (2026-12-04)** for 5.5 and
    Q57 to Q60. Rules: "Goalkeeper" rewritten (footprint, saves, never
    plays the ball, touch count kept for the record, how and when it
    moves, the angle bisector); "Implementation status": "Physics"
    (rectangle keeper), "Attacking AI" (planner sees the keeper),
    "Defending" (keeper slide after each response, lookahead),
    "Turn controller" (saves), "Scenario harness" (`--goalkeeper`
    figures), "Match flow" and "Match view" (keepers); "Not yet
    implemented": the goalkeeper removed, "Full match" and "Seeded flick
    variation" brought up to date. `MODULES.md`: `sim_physics` (`Body`
    rectangles, goalkeeper), `sim_ai_brain`, `sim_ai_verify`,
    `sim_ai_defence` (goalkeeper item), `sim_turns` (goalkeeper item,
    `save`, `goalkeeper_move`), `sim_scenarios` (`--goalkeeper`),
    `sim_match`, the `demo_match` row, the tests table (new
    `test_sim_goalkeeper.py` row), the flick flow step 7, and 5.5
    removed from "Planned modules". Rules and `MODULES.md` are up to
    date.
- **5.6 part 1, seeded flick variation: built 2026-12-05 (LAPTOP; Q52,
  Q61 to Q64).**
  - New `sim_variation.py`: `FlickVariation(aim_limit_deg=1.0,
    strength_limit=0.03, spread=0.5)`, `EQUAL_PLAYER_VARIATION`,
    `FlickError(aim_deg, strength_factor)`, `NO_ERROR`,
    `draw_flick_error(variation, rng)` (normal, sigma = spread x limit,
    redrawn beyond the limit, at most `MAX_REDRAWS` = 20, then clamped),
    `apply_flick_error(origin, target, strength, error, max_strength)`
    (turns the target about the piece in mm; scales the strength, capped
    at `max_strength` and 1.0).
  - `sim_turns.TurnController(flick_variation=None, flick_rng=None)`
    (`Random(0)` if variation without a generator); `_vary()` draws one
    error per real flick on the controller's thread: the attacking flick
    in `_finish_attack_planning` (kick-off included) and every
    block-flick, closing move and stuck move in `_start_block`, capped
    at `block_flick_cap` of the piece's distance from the ball (or the
    planned strength if higher). `TurnEvent.error` on `flick`,
    `block_flick` and `stuck_move`. Goalkeeper slide and all simulated
    checks exact.
  - `sim_match.Match(flick_variation=EQUAL_PLAYER_VARIATION)`, generator
    `Random(f"flicks:{seed}")`; `Match.flick_variation`.
  - `sim_scenarios`: `run_scenario(flick_variation=, flick_rng=)`,
    `run_batch(flick_variation=)` (`Random(f"flicks:{seed}")` per
    scenario), `--variation`; off by default.
  - `demo_match`: `new_match_seed()` (SystemRandom, 1 to
    `MAX_MATCH_SEED` = 99 999) for every START, RESTART and REMATCH;
    `_new_match(..., seed=None)`; `seed_label` drawn at the right of the
    lower frame, the message line ends before it. Rendered headlessly at
    1280 x 900 and 640 x 480; not yet seen in a window by the user.
  - Tests: new `test_sim_variation.py` (16), 2 in `test_demo_match.py`
    (`MatchSeedTests`); 324 pass (28 s); pyflakes clean on all changed
    files. All ten harness baselines identical (variation off).
  - Measured (scratch `measure_variation.py` in the session
    scratchpad: matches with `use_coin_toss=False`, 120 s halves):
    exact (any seed) 2-2, 96 flicks, 0 saves, 4 stuck. With variation,
    seeds 1 to 10: 2-2, 1-1, 2-0, 2-1, 0-2, 2-0, 2-0, 0-0, 4-2, 1-1 (25
    goals in 40 minutes, about 19 per 30 minutes; target 2 to 8, Q45);
    saves 1, 2, 1, 3, 0, 1, 5, 2, 1, 0 (16); fouls 3 (2 teammate
    contact, 1 illegal contact); missed flicks 13; no short kick-off;
    no illegal block-flick; stuck 6, 4, 29, 2, 21, 21, 3, 62, 3, 91.
    Q64 count: stuck attacks with the ball in the shooting area where a
    planned shot (keeper not an obstacle) would be saved: exact match 4
    of 4; varied matches 5 of 74. Harness with `--variation`: 3 pieces
    73% (17 `possession_transfer`, mostly shots wide into the goal-line
    span, 6 missed, 3 teammate contact, 1 `no_plan`), 556 decisions;
    4 v 4 with keeper 32% (15 saves, 25 stuck, 10 blocked, 11 transfer,
    5 missed, 2 teammate contact).
  - **Found: deadlocked ball (Q65).** In seeds 3, 5, 6, 8, 10 most stuck
    attacks follow another (89 of 91 in seed 10): the ball rests boxed in
    by pieces of both teams within about 3 mm, every flick would drive it
    into an opponent, so both sides alternate stuck moves until time
    runs out (seed 10, second half: ball 332, 368 mm; home-2 332, 345;
    home-3 309, 376; away-1 354, 366; away-4 339, 389). Suggested A, a
    last-resort flick (shot first, else furthest forward) instead of the
    stuck move whenever some flick can legally touch the ball. Settle
    before the match harness (part 2).
  - Docs: updated at the user's request after Q65 (below).
- **Q65 last-resort flick: built 2026-12-05 (Q65 A, covers Q64 B).**
  - `sim_ai_verify`: `FlickOutcome.own_goal` (set in `_run_flick` from
    `trial.last_goal`), `FlickOutcome.is_legal_touch` (applied, ball
    touched, no foul, no smashing, no own goal);
    `MAX_LAST_RESORT_CANDIDATES = 48`; `plan_last_resort_flick(world,
    team, touch_counts, obstacles=None, *, kick_off_piece_id=None,
    max_candidates=)`: the planner's shots, planned without the opposing
    keeper as an obstacle, plus sampled flicks (usual and
    `LONG_SAMPLE_STRENGTHS`) chosen with the caller's obstacles only
    (no opposing circles or keeper, so a ball pinned against them can
    still be played; without this seed 5 kept 37 stuck attacks);
    ranked goal, planned shot, keeps possession, ball nearest the
    opponent goal, lower strength; `VerifiedFlick(source="last_resort")`
    or None.
  - `sim_turns`: `_decide_attack(..., last_resort=)` calls it when no
    verified flick exists and the defence is active (both in step and in
    the background); only if it returns None does the stuck move run.
    `DecisionStats.last_resort`. `sim_scenarios`: per-result and batch
    `last_resort_decisions`; report "Decisions: N (planned, sampled
    fallback, last resort, no move)".
  - Tests: 5 `LastResortTests` in `test_sim_ai_verify.py` (seed 10
    deadlock for both teams, seed 5 ball pinned behind the keeper, spent
    pieces and the kick-off taker, own goal not legal, shot first), 2 in
    `test_sim_turns.py` (last resort played; none without a defence; the
    two stuck tests now patch it to None), harness decision sum; **331
    pass**; pyflakes clean.
  - **Wedged ball (found when re-measuring):** seed 5 still had 35
    stuck attacks: the ball rested between the away keeper's back face
    and the goal line (ball 1193, 293 mm; keeper back face 1182 mm),
    and every sampled contact point (up to 14 mm off centre) clipped
    the keeper's corner first (by about 0.4 mm for home-4).
    `sample_flick_candidates(..., offsets_mm=)` (default
    `SAMPLE_CONTACT_OFFSETS_MM`, unchanged for normal sampling) and
    `LAST_RESORT_CONTACT_OFFSETS_MM` (+-18 mm added; contact needs less
    than 20.25 mm) used by the last resort. Seed 5 stuck 35 to 5. One
    test (`test_ball_wedged_behind_the_keeper_needs_a_grazing_contact`,
    fails with the old offsets); **332 pass**; lint clean. How the ball
    got 4 mm past the goal-line limit (squeezed between the immovable
    keeper and the wall) was not looked into: see "Known issues".
  - Final harness (100 seeds, home; the six runs without a responding
    defence are unchanged): 3 v 2 95% -> 98%, 6.6 flicks per goal, 660
    decisions (542 / 111 / 5 last resort / 2 no move), 2 stuck (seeds
    2, 78); 4 v 2 98% -> 99%, 6.2, 620 (551 / 67 / 2 / 0), 1
    `opponent_contact` (seed 7); 4 v 4 90% -> 93%, 6.0, 605 (509 / 84 /
    6 / 6), 6 stuck, 1 `opponent_contact`; 4 v 4 with keeper 63% -> 66%,
    6.5, 883 (597 / 226 / 49 / 11), 19 saves (all from last-resort
    flicks), 11 stuck, 2 `flick_limit`, decision time 138 / 70 / 386 /
    2449 ms. With `--variation`: 3 pieces 73%, 5.8, 556 (unchanged); 4 v
    4 with keeper 38%, 6.9, 703 (517 / 155 / 23 / 8): 22 saves, 12
    transfer, 11 blocked, 8 stuck, 6 missed, 3 fouls.
  - Matches (`use_coin_toss=False`, 120 s halves; scratch
    `measure_variation.py`): exact 2-2, 6 saves, 2 stuck. Varied seeds 1
    to 10: 1-1, 2-3, 3-3, 2-1, 3-0, 2-1, 2-0, 2-2, 6-2, 2-2 (40 goals in
    40 minutes, about 30 per 30 minutes against the 2 to 8 guide); 33
    saves; 9 fouls; 17 missed flicks; no short kick-off; no illegal
    block-flick; stuck 2, 1, 1, 0, 5, 5, 2, 1, 1, 2 (was 6, 4, 29, 2,
    21, 21, 3, 62, 3, 91 before Q65). No stuck attack had a saveable
    shot (Q64 count 0). Goals are far too frequent: tuning (part 3).
- **Goalkeeper plays the ball out (Q73, Q75): planned 2026-12-08, built
  2026-12-09 (with Q76: the dummy is tried when no knock keeps the ball;
  see the 2026-12-09 session entry for what was built).** Decided: C with A (a
  sideways knock by the rectangular keeper when it can reach the ball;
  otherwise a dummy goalkeeper flick); knock at the keeper's 300 mm/s
  first, faster only if needed; dummy flick up to full strength (the
  team's own move, no block-flick cap); look A: each team's dummy rests
  in the frame beside its own goal all match, slides in to its spot and
  back out. Plan:
  1. **Trigger:** the team in possession has no verified flick and no
     last-resort flick (it would make a stuck move), and the ball is at
     rest inside its own goal area (the 240 x 60 mm box, ball centre
     inside it, including a ball straddling the goal line in the mouth).
     Otherwise the stuck move as today.
  2. **Physics (`sim_physics`):** (a) a kinematic keeper knock: the
     keeper gets a velocity across the pitch for the knock, and
     `_resolve_rectangle_collision` uses the keeper's velocity in the
     ball's rebound (the keeper still cannot be pushed); the knock stops
     at the rod limit (49.5 mm, Q66) or on contact with a piece, and the
     keeper is not allowed to touch any piece other than the ball. (b)
     a `dummy_keeper` body kind: a circular piece (field-piece radius,
     9.25 mm) exempt from the goal-line wall for its own goal only, so it
     may stand in its own net; added for the flick and removed after
     play settles. Existing worlds unchanged (check the seeded baselines
     are bit-identical).
  3. **Planner (`sim_ai_defence`, new `plan_goalkeeper_play_out`):**
     first knocks: the keeper slides toward the ball from its side at
     300 mm/s (then, only if none works, 600 and 900 mm/s); then dummy
     flicks: the dummy placed in the net directly behind the ball (on
     the goal side, 2 mm gap, inside the net walls), aimed at several
     directions out of the goal area away from the goal (for example
     -60 to +60 degrees from straight out, every 15 degrees) at several
     strengths (for example 0.3, 0.5, 0.7, 1.0). Each simulated: legal
     if the ball is touched, the mover touches nothing else first, no
     own goal, and (dummy) the dummy touches only the ball. Ranked: keeps
     possession and leaves a next contact, then the ball ending out of
     the goal area, then nearest a teammate. At most a named number of
     simulations (for example 24).
  4. **Turn controller (`sim_turns`):** before the stuck move, try the
     play-out. New events `goalkeeper_knock` and `dummy_flick` (with the
     dummy's slide in and out as view timing only, about 0.5 s each way,
     on the match clock as the keeper's slide is); the keeper's touch
     count goes up (record only, Q59); the team keeps possession and its
     field pieces play on; flick error applies to the dummy flick (it is
     a flick, Q62) but not to the knock (rod, exact). Decision source
     `goalkeeper` in `DecisionStats`.
  5. **Match view (`demo_match`):** draw each team's dummy at rest in the
     frame beside its own goal (a 21 mm two-colour disc in team colours
     with a thin keeper ring; suggested spot: in the frame behind the
     goal line, beside the goal outline, clear of the dashed net, on
     the same side for both teams relative to their goal), slide it to
     its spot behind the ball and back; message "Away goalkeeper plays
     the ball out". The empty pitch design preview is unchanged.
  6. **Harness:** the match harness counts keeper play-outs (knocks and
     dummy flicks).
  7. **Tests:** the seed 15 deadlock board (dummy flick plays it out, no
     own goal), a ball level with the keeper (knock), no play-out when a
     legal flick exists or the ball is outside the goal area, the dummy
     removed after settle, existing worlds unchanged; view test for the
     dummy's resting spot. Then the full suite, all ten scenario runs
     (expected unchanged) and the match harness, and 20 seeds compared
     with today (42 goals, 50 stuck, seeds 0 to 19).
  8. **Docs (only when asked):** rules "Goalkeeper" (playing the ball
     out), "Stuck attacker", the match setup piece rendering standard
     (the dummy in the frame), "Implementation status"; `MODULES.md`.
- **5.6 Fine-tuning** for realistic play, with Q45's 2 to 8 goals as a
  guide only (user, 2026-12-05: not a requirement; do not restrict the
  game to reach it), with full teams and the goalkeeper:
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

### Later ideas (not scheduled)

- **A 3D view** (user, 2026-12-18; long term). Pygame is 2D only. Options
  discussed: (1) 2.5D in plain pygame: an angled broadcast-style camera,
  pitch points through a perspective projection, pieces as depth-scaled
  sprites drawn back to front with shadows (cheapest; suggested first);
  (2) pygame with OpenGL (PyOpenGL or ModernGL): real 3D, built from
  scratch, UI drawn as an overlay; (3) a Python 3D engine for the view
  (Ursina on Panda3D, or Panda3D): scene, camera and lighting built in;
  (4) export replay frames (JSON) to a web (three.js) or game-engine
  viewer. The sim is headless in pitch coordinates, so any is a new
  renderer only. The physics is 2D (no lofted ball, no lifted keeper).
  Options 3 and 4 would change the `CLAUDE.md` Pygame rule (user's call);
  fonts and the score-bug standard would carry over.

- **Team logos and a logo studio** (user, 2026-12-12, Q91: for once the
  simulator is built and teams are developed). Four draft templates were
  rendered in pygame from team colours and names (roundel, shield crest,
  varsity letter, hexagon; scratch `logo_templates.py` and
  `logo_templates.png` in the 2026-12-12 scratchpad, which may be
  cleared; easy to redraw). Proposed phases: (1) a versioned JSON logo
  spec and a headless `sim_logos.py` renderer (layered: shape, pattern,
  border rings, text slots, emblem; the drafts as presets); (2) a
  pygame studio `demo_logo_studio.py` (live preview at full and
  score-bug size, legibility warning, save/load, randomise); (3)
  exports (JSON, PNGs, a spec sheet, perhaps SVG) so an agent or code
  can recreate a logo; (4) team files used by the setup screen, the
  break panels, later the score bug (a design standard change) and a
  league. To settle then: pygame or web studio (suggested pygame),
  layered builder or templates (suggested layered). Fictional clubs
  only.

- **Built 2026-12-12 (Q89, option D counting down); kept for history.**
  **Score bug touch-count indicator** (user, 2026-12-04): show the
  touch count of the team in possession on the score bug, so spectators
  can follow the three-touch rule. Not an action now. Points to settle
  when it is taken up: whose count is shown (the active piece's, as
  the AI tester's FIGURE n/3), the form (for example three pips beside
  the attacking team's badge), and the rendering standard. It would
  change `sim_scorebug.py`, whose look is a design standard in the
  rules ("Score bug rendering standard"), so it needs the user's
  approval and a rules update; the match view reads the count from
  `controller.touch_counts` and `active_piece_id`.
- **League season** (user, `USER_NOTES.md`, 2026-12-08): the ultimate
  aim is to run many matches across a season, for example 10 teams of
  4 AI players each, home and away (90 events). Matches per event is
  **Q70** (4 paired, or 16 all against all: 360 or 1,440 a season).
  Measured on LAPTOP: four full 30-minute matches with `--jobs 4` in
  284 s (220 to 283 s each, about 71 s per match of throughput), so a
  season is about 7 or 28 hours there. Revised 2026-12-17 after the candidate 5
  exact speed-ups: the same four matches take 130 s with `--jobs 4`
  (111 to 130 s each, about 32.5 s per match of throughput; 248 s with
  the code from before the speed-ups), so a season is about 3.3 or 13
  hours on LAPTOP. Same scores (4-2, 5-7, 4-2, 4-3; 31 goals, 7.8 per
  30 minutes); attacker decisions mean 181 / p95 519 / max 1,694 ms
  (were 357 / 1,099 / 6,775 ms). Scratch `full_new.txt`, `full_base.txt`. Needs traits first (teams and
  players must differ). Speed levers if needed: more cores, a faster
  machine, cheaper attacker decisions (mean 279 ms, the main cost).
  Timed for the **offshoot** on 2026-12-23 (LAPTOP, same four seeds, `--jobs 4`, nothing
  else running): 43 s, about 11 s per match, so a season is about 65 minutes (360
  matches) or 4.3 hours (1,440). Scores 6-4, 5-3, 4-3, 2-3 (30 goals, 7.5 a match). With the three new
  thinking skills later the same day, four matches took 86 s (about 21 s each), so a season is
  about 2.2 or 8.6 hours.
- **Dummy goalkeeper** (user, Q59, 2026-12-04): in real Subbuteo a
  separate goalkeeper figure beside the goal flicks the ball for the
  keeper, usually from goal kicks. The simulation has no goal kicks (a
  goal-line contact in the goal-area span passes possession), so this
  would come with any change to restarts.
- Alternative UI colour schemes, as demonstration files only, without
  touching the design code (`USER_NOTES.md`).

### 6. Player traits (the current stage)

**The plan is `TRAITS_PLAN.md`** (agreed 2026-12-24, Q136 and Q137). What follows is the background.

Decided by the user on 2026-11-26: traits are a fine-tuning stage for realism
and depth, built only once a full match works with equal AI players. The
candidate list is the "Player traits (later stage)" section of
`AI_QUERIES.md` (G1 to G4 general questions, T1 to T13 traits). Start the
stage by going through that list with the user, keeping, changing or removing
each item. Decided so far: 0.0 to 1.0 in code, 0 to 100 on screen (Q25);
defender skip probability equal to intelligence, seeded (Q25); more bank
passes with higher intelligence (Q7; widen `BANK_ONLY_WHEN_NO_DIRECT`; no
bank shots, Q31); a `risk` trait (Q26; built 2026-12-30 as a style, `FlickLimits`).
Today's equal players are the **average** baseline (user, 2026-12-07):
traits move a team above or below it.

## Open questions for the user

`AI_QUERIES.md` is the single list of questions and the place where the user
records answers. Do not keep a second list here. Read it at the start of every
session, because the user may have answered questions since this file was
written, and an answer there overrides any default or assumption in this file.

Open as of 2026-12-30 (see the status table at the top of
`AI_QUERIES.md`):

| ID | Topic | Needed for |
|---|---|---|
| Q70 | League season: matches per event (asked 2026-12-08) | Later league work |

All others (Q1 to Q69, Q71 to Q148, and the traits log through Q136; Q111 parked, Q91 deferred to team development; Q20 closed with no rule) are answered and recorded
in "User decisions already made" above or in earlier sessions.

If a question comes up that is not in `AI_QUERIES.md`, add it there (next free
number, Q149 at the time of writing; trait ideas go in the traits log as T16
onward; suggested default; `**Your response: TBD**`
line; and a row in its status table), and also ask in the session if it blocks
the current task. Never change a response the user has written.

## Known issues and notes

- (2026-12-30) **A lull with the ball against the goalkeeper:** seed 22, Away `risk=0`, 18:28 to 18:47: seven stuck attacks. The ball rested against the front of Away's goalkeeper. Away may not play it off its own goalkeeper, and Home's nearest
  piece was 569 mm away and came up slowly, while Away's nearest moved a millimetre at a time to "block". It ended by itself. Rare, not looked into further.
- (2026-12-29) **Very slow goals:** about 1 goal in 90 (46 of 4,011 over the rated matches) crosses the line under 200 mm/s. Those traced
  were shots that got past the goalkeeper after a touch, or tap-ins from about 35 mm. None came from a rushed flick.

- (2026-12-16) **Goal-line deadlock beside the own keeper** (seed 52
  with the one-two lookahead on, from 03:01): the ball rests about
  10 mm from a team's own goal line, just outside the goal mouth but
  inside the goal-area span, boxed in by two of its own pieces and its
  keeper. The owning team has no legal touch (each would go off its
  own keeper, refused by Q96, or into its own goal), the keeper's knock
  and the dummy flick find no legal move (the dummy cannot stand
  behind a ball outside the mouth), and the other team cannot reach
  it, so both make stuck moves until the half ends. Not specific to
  the lookahead; candidate 6. Possible fixes to ask about: let the
  dummy flick a ball beside the mouth from the frame, or let the
  owning team's last resort play a small touch off its own keeper when
  nothing else exists.
  (2026-12-17) Resolved by Q99 (kept, Q102): on the rebuilt board the
  dummy now plays the ball out from the frame beside the net and keeps
  it.

- (2026-12-11) **Seed 11 loop** (harness settings, after Q88 C): from
  02:51 to full time Home is stuck, then Away's flick sends the ball
  onto its own goal line inside the goal-area span, possession passes
  back, and it repeats about every 4 s (14 stuck attacks, 12 goal-line
  transfers). Not traced; candidate 6. Possibly the ball rests where
  only Away can reach it and every Away flick touches its goal line.
  (2026-12-12) Gone from seed 11 after Q90 C (seed 11 plays another
  match); the cause may remain.
  (2026-12-18) **Closed** (user): it has not recurred since Q90 in any
  seed listing or trace (seeds 0 to 119 traced this session); reopen only
  if a similar loop appears.
- (2026-12-07, later session on LAPTOP) `claude_project_template/`
  (untracked; a generic copy of this project's working method for new
  projects) was updated at the user's request to include the standards
  adopted here: dated AI notes and in-session answers in the queries
  file, closed questions, guide-versus-requirement targets,
  `USER_NOTES.md` (new template file), the optional module guide,
  measure-before-keeping behind named settings, seeded reproducibility,
  scratchpad tracing, "not yet seen by the user", a per-session log with
  files changed, machine nicknames, `git show HEAD:` instead of `git
  stash`, `run_in_background`, line endings and the PowerShell and
  linting notes, and example code standards. No project code or rules
  changed; it does not affect the baselines.
- (2026-12-03) **Match scores:** with no goalkeeper and deterministic
  equal players, every kick-off plays the same attack and usually
  scores, so matches end far above the 2 to 8 goal target (60 s halves:
  2-2 with the line defence; 120 s halves: 5-5). Expected until 5.5 (goalkeeper) and 5.6
  (seeded flick variation, tuning). **Update 2026-12-04:** with the
  goalkeeper (5.5, Q60) 1-1 and 2-2, but the keeper makes no saves
  (perfect aim); the drop comes from attacks ending stuck. 5.6 part 1
  (flick variation) is next. **Update 2026-12-05:** with flick
  variation and the last-resort flick, matches vary by seed and the
  keeper saves, but scoring is now about 30 goals per 30 minutes
  (ten 4-minute matches: 40 goals). Tuning is 5.6 part 3.
  **Update 2026-12-07:** after Q68 (cap 30% to 70%) and Q69 (single-route
  lookahead), about 13.5 to 19.5 goals per 30 minutes; own goals were
  about a fifth of goals (fixed 2026-12-08: the verifier accepted flicks
  its own simulation showed as own goals; now 1 in 62 over seeds 0 to
  29, about 15.5 goals per 30 minutes), and 1 to 3 illegal block-flicks appear per 20
  matches (flick error with the higher cap). Tuning continues.
- (2026-12-05) **Ball squeezed past the goal line:** in a seed 5 match
  the ball came to rest 4 mm beyond the goal-line limit for its centre
  (x 1193 mm, limit 1189), wedged between the away keeper's back face
  (1182 mm) and the goal line, outside the goal mouth: an 18 mm gap
  for a 22 mm ball. The immovable keeper and the wall probably push it
  both ways. The last resort can now play it (grazing contacts), so it
  no longer jams the match. Not investigated; the physics may need to
  keep the ball out of that gap (for example by never letting the ball
  rest overlapping the keeper and a wall).
  (2026-12-18) Resolved: traced (29 times in 60 matches, 0.5 to 3.5 mm
  past the line; the goal line acted only on a ball moving toward it),
  fixed by Q103 (`GOAL_LINE_HOLDS_BALL`), and Q99 lets the dummy play
  such a ball out.
- (2026-12-04) The kick-off routine has now been checked in a window
  by the user ("Visual check confirms amendment implemented as
  expected", `USER_NOTES.md`).
- (2026-12-04) The match view no longer pauses while the AI decides
  (step 5.4, background thread). Frames slow to about 28 ms (worst
  about 90 ms) while it plans, with nothing moving; a process-based
  planner is the next option if that ever shows. The AI tester
  (`demo_ai_flick.py`) still plans in step and keeps its pause.
- (2026-12-03) A ball that enters the net from outside the shooting area
  (ineligible) stops just past the goal line and possession changes; the
  new attacker can flick it out. Not yet seen to cause trouble in a
  match; watch for it in the match harness (5.6).

- (2026-12-03, existing before 5.0) At the 640 Ã— 480 minimum window the
  ATTACK VS DEFENCE counter chips run past the pitch's right edge: the
  font stops shrinking at 9 px before the ten chips fit. Not fixed;
  raise with the user if they use small windows.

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
