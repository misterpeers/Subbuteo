# Seeds: what they are and which ones to watch

This file explains what a seed is in this simulator. It also lists the
match harness seeds with what happens in each match, so you can pick one to
watch in the replay viewer. The listing is refreshed whenever a change to
the code changes the matches; the date and code state are given above it.

## What a seed is

A seed is the starting number for the simulator's random number generator.
In a match it decides two things:

- **The coin toss:** which team kicks off and which end it attacks first.
- **Every flick's small error:** each real flick turns its aim by up to
  1.5 degrees and its strength by up to 4.5% (the "Flick accuracy" rule).
  The seed fixes the whole sequence of those errors.

Everything else (the AI's choices, the physics) has no randomness. So the
same seed, with the same code and settings, always plays exactly the same
match. A different seed gives a different coin toss and different flick
errors, and the match goes its own way from there.

## Seeds are sample matches, not tests

A seed does not test anything and is not a scripted routine. Nobody chose
what happens in seed 12; it is just the twelfth sample match. The harness
plays many seeds and adds up the results (goals, saves, how attacks end),
and those totals are what tuning is judged by. The seeds are useful because
they are **repeatable**:

- **To see what the numbers mean:** when a report says "24 saves", you can
  watch the seeds where they happen.
- **To check a change:** after a change, the same seed plays a different
  match (it follows the old match until the first decision the change
  affects). Watching it before and after shows what the change does in
  play.
- **To trace a problem:** a seed where something odd happens (a deadlock,
  an own goal) can be replayed as often as needed.

Some unit tests also use particular seeds, usually with short halves,
because a seed happens to produce a situation the test needs (for example
a goal early in the match). Those are chosen to fit the test and are not
listed here.

## Three kinds of seed

| Where | What the seed gives | Can you watch it exactly? |
|---|---|---|
| **Match harness** (`sim_match_harness.py`) | A whole match: coin toss and every flick error | **Yes**, in the replay viewer. These are the seeds listed below. |
| **Normal match view** (START on the setup screen) | The flick errors of the match you are watching; shown at the bottom right as "Seed 48213" | No: its clock is real time, so the AI's thinking time changes when things happen, and the match drifts away from any replay |
| **Scenario harness** (`sim_scenarios.py`) | A random starting position for one attack (pieces and ball placed at random) | No: it is a single attack, not a match. Watch similar situations in the AI tester (`demo_ai_flick.py`) |

## How to replay a match seed

- **From the setup screen:** leave the formation on LINE DEFENCE and the
  half length on 2 MIN (the harness settings), type the seed number and
  press REPLAY (or ENTER).
- **From the command line:** `python demo_match.py --replay 18`.

In the replay, NEXT EVENT jumps to just before the play that leads to the
next goal, save, foul or change of possession. NEXT FLICK stops before the
next flick. SPEED goes from 0.5x to 4x.

If a report names other settings (for example 1-minute halves or the 2-2),
choose the same ones before pressing REPLAY, or it will be a different
match.

**Reading the times:** the timer counts up through the match, so with
2-minute halves the first half is 00:00 to 02:00 and the second half
02:00 to 04:00. The times below are the match timer at the moment of the
event.

## How attacks end (the words used below)

| Word | Meaning |
|---|---|
| Goal | The attacking team scored. |
| Save | The ball hit the defending goalkeeper; the defending team takes over. |
| Blocked | The ball hit a defending field piece. |
| Missed | The flicking piece missed the ball. |
| Foul | Illegal contact (hit an opponent before the ball), teammate contact (hit a teammate before the ball) or smashing (two or more defenders knocked out of place). |
| Stuck | No attacking piece could legally reach the ball, so the attacker made a blocking move and lost the ball. |
| Goal-line transfer | The ball touched the goal line beside the goal, within the goal-area width; the defending team takes over. |
| Time up | The half ended during the attack. |
| Play-out | The ball rested in a team's own goal area and its goalkeeper played it out: a sideways **knock** by the keeper, or a **dummy flick** by the dummy goalkeeper from inside the net. |
| Illegal block-flick | A defender's block-flick touched the ball or an attacker; it is undone. |

## Match harness seeds 0 to 19

**Code state:** 2026-12-16, after Q97 (shots are struck hard: among the
shots that score in the AI's simulation, the hardest is played) and a
physics fix (a hard shot that rebounded out of the net and back in was
counted twice; a flick now scores at most once). Compared with the
listing of 2026-12-15, three scores changed (seed 5 lost its goal, seed
7 gained two, seed 18 lost its goal) and seed 8's goals came at other
times; the other matches have the same goals, though saves and other
moments moved in several of them.
**Settings:** the harness defaults: 5-a-side, line defence, goalkeepers,
coin toss on, flick accuracy on, 2-minute halves.
**Totals:** 15 goals in 20 matches (no own goals), 15 saves, 4
goalkeeper play-outs (all dummy flicks), 1 illegal block-flick.

| Seed | Score (Home-Away) | Kicks off | Goals | Saves | Also |
|---|---|---|---|---|---|
| 0 | 0-0 | Home | | 00:31, 00:36 Away keeper | 02:15 foul by Away |
| 1 | 0-0 | Away | | 01:42 Home keeper | 4 attacks blocked; 00:47 foul by Home |
| 2 | 0-0 | Home | | | 3 stuck attacks; 5 attacks blocked; fouls by Home 00:54 and 02:32 |
| 3 | 1-0 | Away | 03:17 Home | 01:07 Away keeper | 01:04 illegal block-flick by Away, undone; 03:48 foul by Away |
| 4 | 0-0 | Home | | | Fouls by Away 00:39 and 02:11 |
| 5 | 0-0 | Home | | | 4 attacks blocked; 2 missed flicks |
| 6 | 0-1 | Away | 03:20 Away | | 4 fouls |
| 7 | 1-1 | Home | 02:47 Home, 03:48 Away | 01:00 Away keeper | 01:44 Away dummy flick; 3 missed flicks |
| 8 | 1-1 | Home | 01:42 Home, 03:27 Away | 02:47 Home keeper | Dummy flicks 00:32 (Away) and 03:02 (Home); 6 attacks blocked; 3 stuck |
| 9 | 1-0 | Home | 01:41 Home | 00:37 Away keeper | 4 attacks blocked |
| 10 | 0-1 | Away | 03:24 Away | | 3 missed flicks |
| 11 | 0-0 | Away | | 01:44 Home keeper | 3 fouls |
| 12 | 0-0 | Away | | | 6 attacks blocked |
| 13 | 0-1 | Home | 01:51 Away | 01:16 Home keeper | |
| 14 | 0-1 | Home | 03:06 Away | | 3 fouls by Home; the hard shot at 03:06 rebounds out of the net (it was counted twice before the fix) |
| 15 | 0-1 | Home | 01:36 Away | | 3 missed flicks |
| 16 | 1-1 | Home | 01:21 Home, 01:51 Away | | Two goals in 30 seconds |
| 17 | 0-1 | Away | 03:25 Away | 01:23, 01:34, 03:14, 03:19 Home keeper | 01:45 Home dummy flick; 3 goal-line transfers |
| 18 | 0-0 | Away | | | 4 attacks blocked |
| 19 | 0-1 | Home | 01:55 Away | 02:42, 03:28 Away keeper | 02:11 foul by Away |

### Good seeds to start with

| To see | Watch |
|---|---|
| Goals (hard shots, Q97) | 14 (03:06, the ball bounces back out of the net), 7 (02:47 and 03:48), 8 (01:42, then 03:27), 16 (01:21 and 01:51) |
| Saves | 17 (four), 0 (two in five seconds), 19 (two) |
| The goalkeeper playing the ball out | 8 (dummy flicks at 00:32 and 03:02), 7 (01:44), 17 (01:45) |
| Missed flicks | 7, 8, 10 and 15 (three each) |
| Stuck attacks | 2 and 8 (three each) |
| Fouls | 6 (four), 11 and 14 (three) |
| Illegal block-flicks | 3 (01:04) |
| Defenders blocking | 8 and 12 (six attacks blocked), 2 (five) |
| The GOAL! banner | 16 (01:21), 9 (01:41) |
| The Q96 change (no flick off the own keeper) | seed 6 with the 2-2 formation: the own goal at 01:50 no longer happens |

## Keeping this file up to date

Any change to the rules, the AI or the physics changes which match each
seed plays, so after such a change the listing above is out of date until
it is refreshed. The AI refreshes it after each change that alters matches
(it plays seeds 0 to 19 with the harness settings), and updates the code
state line. When a report recommends seeds to watch, they refer to the code
at the time of the report.
