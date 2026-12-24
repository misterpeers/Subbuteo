# The offshoot: what is different

This folder holds a second version of the simulator with a new physics engine.
The original, in the main folder, is unchanged and still works. This guide
covers **only the differences**. Where it says nothing, the main
[rules](../SUBBUTEO_SIM_RULES.md) and [module guide](../MODULES.md) apply to
both versions.

Last updated 2026-12-24, at the end of phase 5 of the
[improvement plan](../IMPROVEMENT_PLAN.md).

## Which document to use

| Document | Covers |
|---|---|
| This guide | How the offshoot differs: play, code, tests and results |
| [AI_SEEDS.md](AI_SEEDS.md) (this folder) | What happens in the offshoot's matches, seeds 0 to 19 |
| [IMPROVEMENT_PLAN.md](../IMPROVEMENT_PLAN.md) | The phases, and what comes next |
| [AI_NOTES.md](../AI_NOTES.md), [AI_QUERIES.md](../AI_QUERIES.md) | Shared by both versions: handover notes, baselines, questions |
| [Rules](../SUBBUTEO_SIM_RULES.md), [module guide](../MODULES.md), [original seeds](../AI_SEEDS.md) | The original version |

## Running it

From the main folder:

| To do this | Offshoot | Original |
|---|---|---|
| Watch a match | `python offshoot/demo_match.py` | `python demo_match.py` |
| Replay seed 18 | `python offshoot/demo_match.py --replay 18` | `python demo_match.py --replay 18` |
| Open the AI tester | `python offshoot/demo_ai_flick.py` | `python demo_ai_flick.py` |
| Watch with another ball figure | `python offshoot/demo_match.py --ball 270 --replay 18` | Not available |
| Watch weaker or sharper players (`weak`, `average` or `expert`, for both teams) | `python offshoot/demo_match.py --skill expert --replay 18` | Not available |
| Run all the tests | `bash offshoot/prototype/run_suite.sh offshoot` | `bash offshoot/prototype/run_suite.sh .` |

- The match view and the AI tester say "(offshoot)" in the window title.
- The same seed plays a **different match** in each version.
- Run the harness commands (`sim_scenarios.py`, `sim_match_harness.py`) from
  inside this folder. They take the same options as the original's.
- The two versions share only the fonts in `assets/`. Neither imports the
  other's code.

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

The current baselines are in "Next task" in [AI_NOTES.md](../AI_NOTES.md).

## Check scripts

In [prototype/](prototype/), each with its usage at the top:

| Script | What it does |
|---|---|
| `run_suite.sh` | Runs a whole test suite in four parallel parts |
| `seed_catalogue.py` | Lists what happens in each seed |
| `check_reference.py`, `check_engine.py` | Compare the engine with a very fine reference |
| `check_live_vs_plan.py` | Checks that live flicks end where the AI simulated them |
| `check_posts.py` | Compares the round goalposts with a separate simulation |
| `compare_ball.py` | Plays many matches at several ball figures, or with a setting changed, and shows the totals side by side |
| `odds.py` | Replays the AI's own choices with real flick error, to show how often they work and which shots it passes up |
| `ball_pushes.py` | Measures how far the ball pushes the resting pieces it hits, and estimates it at other weights |
| `full_matches.py` | Plays full 30-minute matches: goals a match, and how many defenders were behind the ball. Confirm changes to play here, because 2-minute halves understate scoring |
| `compare_versions.py` | Plays full matches in either version and shows the totals side by side, measured the same way |
| `goal_speeds.py` | Shows how fast the ball crosses the line for each goal, so that none trickle in |
| `goals_from.py` | Shows where goals begin, and which go in off a post |
| `try_set.py`, `sum_runs.py` | Try a setting over many matches, and total the results |
| `video_track.py`, `video_roll.py` | Measure the ball in a video (these need OpenCV) |
| `proto_*.py` | The first prototypes, kept for the record |

## When one version is chosen (phase 7)

**If the offshoot is chosen:**

1. Move its code and tests to the main folder, and point the font paths back at
   `assets/`.
2. Merge "What differs in play" into the rules, and "What differs in the code"
   into the module guide.
3. Replace the main `AI_SEEDS.md` with the one here.
4. Delete this guide.

**If the original is chosen:** delete this folder, and the lines in the main
documents that point to it.
