# The offshoot: how the current version differed from the original

**Archived on 2026-12-24.** The offshoot was the second version of the simulator, with a new
physics engine. It was chosen that day (Q134) and is now the version in the main folder. The
original is in [original/](original/). This guide records how the two differed and how the new
one was measured. It is no longer updated: the main [rules](../SUBBUTEO_SIM_RULES.md) and
[module guide](../MODULES.md) describe the current version.

## Running them now

From the main folder:

| To do this | Current version (the offshoot) | Archived original |
|---|---|---|
| Watch a match | `python demo_match.py` | `python archive/original/demo_match.py` |
| Replay seed 18 | `python demo_match.py --replay 18` | `python archive/original/demo_match.py --replay 18` |
| Run all the tests | `bash prototype/run_suite.sh .` | `bash prototype/run_suite.sh archive/original` |

The same seed plays a **different match** in each version. They share only the fonts in
`assets/`.

## What differs in play

| | Original | Offshoot |
|---|---|---|
| Contacts | Pieces move in small time steps, and overlaps are noticed afterwards. The ball can leave at the wrong angle, by up to 26 degrees on a hard, thin cut | The exact moment of each contact is worked out, so the ball leaves along the true line |
| How quickly the ball slows | 900 mm/s² | 450 mm/s², so it rolls twice as far from the same speed (Q119) |
| Weights | A piece weighs 8.1 times as much as the ball, so it hardly moves when the ball hits it (0.5 mm in a typical hit) | A piece weighs 2.1 g and the ball 1.5 g, from the 1995 FISTF rules. A typical hit moves a resting piece about 8 mm, and a very hard one over 100 mm. The ball leaves a flick at 0.93 times the piece's speed, not 1.43, so the hardest shots are about a third slower. The flicked piece also follows through less (Q124, Q125) |
| Two things at almost the same moment | Ordered by time step (1/120 second) | Ordered by exact time. A defending touch still wins a true tie |
| The live match against the AI's plan | The ball can end somewhere else, because the live frame rate differs from the simulated one | With no flick error, every flick ends exactly where the AI simulated it, at any frame rate |
| Goalposts | None: the opening has a square edge, and a ball already in the mouth that drifts sideways is moved out past it | Round posts, 4 mm thick, with their fronts level with the goal line. The ball glances off them, and shots can go in off them. A ball that comes back out counts as touching the goal line. Only the ball can touch them (Q117, Q120) |
| The goalkeeper during a shot | Stays where it was | Slides along its rod toward where the ball will pass, at 300 mm/s, starting 0.25 seconds after the ball is struck. It never passes a post, and stops short of a piece in its way. If the ball is deflected, it reacts to the new course after another 0.25 seconds. The AI allows for this when it plans (Q114, Q122, Q125) |
| The goalkeeper when the ball changes hands | Stays where it last stopped until the new attackers have flicked once, so their first flick can meet it out of place | The goalkeeper of the team that lost the ball slides into place before the new attackers' first flick. It fits in the normal pause, so it takes no match time (Q126) |
| Setting up a shot | The attacker picks a safe flick and shoots only if a shot happens to be on | Near goal, the attacker looks for the flick that leads to the best shot after the defender's reply. An average player does so half the time (Q128, Q129) |
| Judging a flick | The AI plans as if every flick were perfect | Before a flick, the attacker tries it a dozen times with real flick error. If it works less than 90% of the time, it looks for a clearly better one, with progress still counting. An average player does so half the time (Q130) |
| Goals that trickle in | An ordinary flick that would score is played at the gentlest strength found | The firmest flick that scores is played instead. Planned shots were already the hardest that score |
| Choosing a block near goal | Fixed order: the shot line to the middle of the goal, then the pass lanes | The defender checks whether the attack could still score after its usual block. If so, it compares other legal blocks, including between an attacker and the ball, and plays the one that leaves the least danger. The strength limits are the same. An average player does so half the time (Q131) |
| A stuck team with no block to make | Does not move, so a ball neither team can reach can stay put until half time | Brings a piece round to the nearest open spot, one with a clear way to the ball, within the usual strength limits and touching neither the ball nor an opponent. Possession then changes, as for any stuck move (Q131 to Q133) |
| How far a planned move goes | Too far: a median 1.37 times the plan | Close to the plan from nearby. From far away the ball still runs long, because a 2% margin makes sure the piece reaches it (Q133) |
| The AI's planned clearance round the goalkeeper | 16.5 mm along the pitch, 11 mm across | 11 mm both ways |

The match view draws the posts, to scale, at the front corners of each goal.

A support flick, which would let an attacker move a piece off the ball, was left out for now
(Q115).

## How the new engine works

Between contacts, a body slides in a straight line and slows at a steady rate,
so its position at any moment is a formula. The engine works out when the next
contact, rebound or stop will happen, jumps straight there, applies it, and
looks for the next one. Drawing a frame only reads the formula, which is why
the frame rate cannot change the result.

## What differs in the code

| Module | Change |
|---|---|
| `sim_motion.py` (new) | The engine. `Motion` keeps the queue of coming events; `Mover` is one sliding body; `Pocket` is the space behind a goal line (the net for the ball, or the strip where a dummy goalkeeper may stand). It can also slide one body on command and tell the board when it is time to look at the ball again, which is how the goalkeeper reacts. It works in millimetres and seconds and knows nothing about teams or rules |
| `sim_physics.py` | Still holds the board, possession and goals, but hands movement to `sim_motion`. `step()` works as before; `run_until_settled()` is new and plays a whole flick at once. Each `ContactEvent` also records where the ball was. The goalkeeper's reaction is decided here (`GOALKEEPER_REACTS`, `GOALKEEPER_REACTION_S`), so live play and the AI's simulations share it. The weights are here too (`PIECE_MASS`, `BALL_MASS`), and every module uses them. The fixed time step, the old collision functions and `GOAL_LINE_HOLDS_BALL` are gone |
| `sim_ai_chances.py` (new) | Near goal, finds the flick that sets up the best next shot: it plays the flick, the defender's reply and the goalkeeper's move, then tries the shot with real error. `CHANCE_SPOTTING` sets how often a player looks. Also `firmest_goal()`, which keeps goals from trickling in |
| `sim_ai_odds.py` (new) | Tries the chosen flick with real error and swaps it for one that works more often. `ODDS_JUDGING` sets how often a player does so |
| `sim_ai_danger.py` (new) | Near its own goal, finds the block that leaves the attack the worst next shot. `DANGER_READING` sets how often a player looks. The attacker's own lookahead still expects the usual block |
| `sim_ai_recovery.py` (new) | `plan_approach_move()` is the stuck team's move round to where it can reach the ball. `plan_get_back()` brings a passed defender back in front of the goal; it is switched off (`GETTING_BACK`), because it did not lower the number of goals |
| `sim_ai_verify.py` | Simulates whole flicks with `run_until_settled()`. `pass_was_received()` is new: it judges a pass by where the ball was at the touch, not by which frame noticed it. `goal_speed()` is new: a quick check of whether a flick scores, and how fast |
| `sim_turns.py` | Uses the same `pass_was_received()` test, reading the contact record. The goalkeeper's move when the ball changes hands (`GOALKEEPER_RESETS_ON_TURNOVER`). The three new skills are called from `_decide_attack()` and `_decide_block()`, and the stuck team's move is chosen in `_plan_stuck_move()` |
| `sim_ai_defence.py`, `sim_ai_play_out.py` | Simulate whole flicks with `run_until_settled()`. The goalkeeper's speed and range moved from `sim_ai_defence.py` to `sim_physics.py` |
| `sim_ai_brain.py` | Equal clearance round the goalkeeper (`Obstacle.contains`). `same_travel_strength()` is new: the AI's exploratory flicks and the dummy goalkeeper's flicks have fixed strengths, and it adjusts them so the ball runs as far as it did at 900 mm/s² with the original weights. `launch_share()` gives how fast a flick sends the ball against the original weights; planned flicks use it too. `PLANNED_LAUNCH_RATIO` is corrected from 1.3 to 1.4251, and `PLANNED_STRENGTH_MARGIN` names the 2% margin (Q133) |
| `sim_match.py`, `sim_scenarios.py` | Take the weights from `sim_physics.py` |
| `demo_match.py`, `demo_ai_flick.py`, `sim_scorebug.py`, `sim_menu.py` | Font paths; window titles in the two demos; the trial `--ball` and `--skill` options and the drawn goalposts in `demo_match.py` |

Every other module is identical to the original.

The 700 mm limit on which pass lanes a defender guards was measured again over
120 matches: 114 goals with it and 128 without, with 103 and 105 saves. It
stays at 700 mm.

### Tests

There are 539 tests (the original has 469), and all pass. `test_sim_motion.py` is new, and so
is one test file for each new AI module. Tests of the removed time-step code are gone, and a
few others use a new seed or board because the matches changed.

## Results so far

**Matches** (seeds 0 to 119, 2-minute halves, normal flick error):

| | Original | New engine only (phase 2) | Ball at 450, round posts (phase 3) | Reacting goalkeeper, 0.15 s (phase 4) | Lighter pieces, goalkeeper at 0.25 s (phase 4b) | Goalkeeper resets when the ball changes hands (Q126) | The AI creates chances (Q129) | It also plays the odds, and defends more smartly (Q130, Q131) | Stuck teams bring a piece up, and passes are the right strength (Q132, Q133) |
|---|---|---|---|---|---|---|---|---|---|
| Goals (own goals) | 84 (1) | 114 (1) | 126 (0) | 104 (0) | 96 (1) | 86 (1) | 126 (1) | 96 (1) | 102 (1) |
| Goals per 30 minutes | 5.3 | 7.1 | 7.9 | 6.5 | 6.0 | 5.4 | 7.9 | 6.0 | 6.4 |
| Saves | 89 | 103 | 70 | 86 | 64 | 69 | 86 | 93 | 79 |
| Attacks blocked by a defender | 369 | 358 | 405 | 403 | 309 | 309 | 299 | 226 | 226 |
| Missed flicks | 129 | 167 | 285 | 284 | 164 | 166 | 135 | 112 | 119 |
| Fouls | 134 | 120 | 102 | 114 | 108 | 107 | 89 | 84 | 76 |
| Stuck attacks | 134 | 140 | 176 | 166 | 154 | 152 | 144 | 181 | 173 |
| Ball over the goal line beside the goal | 81 | 62 | 69 | 62 | 20 | 23 | 34 | 40 | 40 |
| Attacks | 1,254 | 1,296 | 1,465 | 1,454 | 1,148 | 1,146 | 1,147 | 1,067 | 1,050 |

- **The table's last column is the current code.**
- **Full 30-minute matches score more than the table suggests.** Two-minute halves
  understate scoring, because goals are rarer just after a kick-off. Over 32 full matches
  the current code has 8.4 goals each, from 4 to 15. The original has 6.1, from 1 to 10. Q134
  compares the two versions in full.
- **The pass strength (Q133):** over the same 32 matches, the correction took missed flicks
  from 8.2 to 6.6 a match and planned shots from 14.8 to 16.5. Goals went from 8.2 to 8.4 and
  fouls from 3.8 to 5.2, which may be chance.
- **Jams (Q132, Q133):** none in 64 full matches with the better cure, and never more than two
  stuck attacks in a row with nobody playing the ball between them. The first version had missed one kind of jam.
- **Where its goals came from:** 17 began under 100 mm from the goal line, 49 from 100 to
  200 mm and 35 from 200 to 280 mm. 18 went in off a post. 49 of the 120
  matches had no goal.
- **Smarter defending (Q131):** it took full matches from 10.3 goals to 8.7, with about the
  same number of saves. With experts who always look, the 120 short matches had 69 goals.
  About half of all goals still come with no defender behind the ball.
- **Playing the odds (Q130):** missed flicks fell from 135 to 105, and attacks blocked by a
  defender from 299 to 233. Goals rose from 126 to 134.
- **Creating chances (Q128, Q129):** with players who never look for a setup there were 86
  goals, and with experts who always look, 152. Equal teams are average and look half the
  time.
- **The goalkeeper fix (Q126):** most of the goals it removed were from close in. Goals
  from under 100 mm fell from 17 to 11, and the rest from 78 to 74.
- **The goalkeeper:** its reaction time goes with the speed of the shots. With the
  lighter pieces and the old 0.15 seconds it covered every long shot, and there were
  67 goals (Q125).
- **Missed flicks:** they rose in phase 3 because a ball that rolls further needs a
  softer touch, and soft flicks can stop short of it. The lighter pieces brought them
  down again: the ball leaves more slowly, so the AI flicks harder to send it as far.
- **Missed flicks with the new engine alone:** on the same 557 boards, the flicks each version chooses
  miss about equally often (3.4% and 3.7%). So most of the rise probably comes
  from the matches going differently, not from riskier choices.

**Accuracy** (557 flicks recorded from real matches, against the original
engine run at 7,680 steps a second):

- The ball ends 0.07 mm from the reference at the median, and within 2.4 mm in
  95% of flicks.
- Of the 16 largest differences, two were bugs in the new engine, since fixed.
  Thirteen shrank as the reference got finer. The last is the goalpost rebound
  described above.

**Speed:** 0.31 ms a flick against 7.6 ms, about 24 times faster. Ten harness
matches take about 20 seconds, against about two minutes.


## Check scripts

They are in the main folder's `prototype/`, and the [module guide](../MODULES.md) lists them. The
first prototypes of the engine are in [prototype/](prototype/).

## The original's baselines

For the archived version, last run in full on 2026-12-21 (the suite and the match harness again on
2026-12-24, unchanged). Run the commands from inside `archive/original/`. The quick check gives 0-0.

| Command | Expected |
|---|---|
| `python -m unittest discover -p "test_*.py"` | 469 tests passing (about 80 to 220 s; 118 s on 2026-12-21 alongside the harness) |
| `python sim_scenarios.py --count 100 --seed 0 --team home` | 100% goals, 5.5 flicks per goal, 553 decisions (507 planned / 46 sampled), 0 `no_plan`, 0 `flick_limit` |
| `python sim_scenarios.py --count 100 --seed 0 --team home --pieces 4` | 100%, 5.6, 558 (512 / 46) |
| `python sim_scenarios.py --count 100 --seed 0 --team home --blockers 2` | 100%, 5.7, 574 (523 / 51) |
| `python sim_scenarios.py --count 100 --seed 0 --team home --pieces 4 --blockers 2` | 100%, 5.6, 557 (521 / 36) |
| `python sim_scenarios.py --count 100 --seed 0 --team home --defenders 2` | 80%, 9.4, 1038 (735 / 264 / 30 last resort, 9 no move), 7 `opponent_contact`, 9 `stuck`, 1 `possession_transfer`, 3 `flick_limit` (first seeds 3, 4, 8, 16, 20, 22, 24, 36, 39, 43); defender 938 responses: 508 blocks, 234 closing in, 0 illegal, 196 no move |
| `python sim_scenarios.py --count 100 --seed 0 --team home --pieces 4 --defenders 2` | 91%, 9.9, 1002 (759 / 210 / 28 last resort, 5 no move), 4 `opponent_contact`, 5 `stuck` (first seeds 16, 24, 28, 31, 39, 43, 44, 77, 93); 902 responses: 512 / 199 / 0 / 191 |
| `python sim_scenarios.py --count 100 --seed 0 --team home --pieces 4 --defenders 4` | 81%, 10.8, 1138 (799 / 298 / 34 last resort, 7 no move), 6 `opponent_contact`, 7 `stuck`, 2 `possession_transfer`, 4 `flick_limit` (first seeds 0, 4, 6, 7, 21, 31, 36, 38, 39, 43); 1038 responses: 687 / 238 / 0 / 113 |
| `python sim_scenarios.py --count 100 --seed 0 --team home --goalkeeper` | 100%, 5.7, 571 (518 / 53) |
| `python sim_scenarios.py --count 100 --seed 0 --team home --pieces 4 --goalkeeper` | 100%, 5.8, 579 (529 / 50) |
| `python sim_scenarios.py --count 100 --seed 0 --team home --pieces 4 --defenders 4 --goalkeeper` | 33%, 11.5, 1452 (875 / 454 / 98 last resort, 25 no move), 17 `save`, 25 `stuck`, 11 `opponent_contact`, 4 `possession_transfer`, 10 `flick_limit` (first seeds 0, 1, 2, 3, 4, 5, 6, 7, 9, 11); 1352 responses: 826 / 315 / 0 / 211 |
| `python sim_match_harness.py --count 10 --seed 0 --half-minutes 2` | 7 goals (home 2, away 5, no own goal), 0 to 2 a match, 5.2 per 30 min; scores 1-0, 0-0, 0-1, 0-0, 0-1, 0-0, 0-2, 0-0, 1-1, 0-0; 110 attacks, 694 flicks; ends: goal 7, save 8, blocked 28, missed 20, illegal contact 8, teammate contact 4, stuck 9, goal-line transfer 6, time up 20; saves home 5 / away 3; 707 decisions (planned 490 / sampled 176 / last resort 28 / goalkeeper 4 / no move 9); play-outs 0 knocks, 4 dummy flicks; 609 responses (355 / 211 / 2 / 41) (2026-12-21 after Q95 D) |
