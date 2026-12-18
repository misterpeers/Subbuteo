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
| Play-out | The ball rested in a team's own goal area (or behind its keeper) and its dummy goalkeeper played it out with a **dummy flick** from behind the goal line (in the net or beside it). Before Q104 (2026-12-18) the rod keeper could also **knock** it out sideways. |
| Illegal block-flick | A defender's block-flick touched the ball or an attacker; it is undone. |

## Match harness seeds 0 to 19

**Code state:** 2026-12-18, after Q106 A and B (progress is measured
toward the centre of the goal mouth everywhere, so play comes in from the
wings; an advance or exploratory flick sending the ball more than 200 mm
ranks below a controlled one), Q104 (no keeper knock; every play-out is a
dummy goalkeeper flick) and Q103 (the goal lines hold the ball outside the
goal mouth). Q106 changes how the attack chooses its flicks, so every
match below plays differently from the earlier listing.
**Settings:** the harness defaults: 5-a-side, line defence, goalkeepers,
coin toss on, flick accuracy on, 2-minute halves.
**Totals:** 13 goals in 20 matches (no own goals), 18 saves, 9
goalkeeper play-outs (all dummy flicks), 1 illegal block-flick.

| Seed | Score (Home-Away) | Kicks off | Goals | Saves | Also |
|---|---|---|---|---|---|
| 0 | 0-0 | Home | | 02:49 Away keeper | 6 attacks blocked; 3 missed flicks; 2 stuck attacks; 01:27 foul by Away |
| 1 | 0-0 | Away | | 01:26 Home keeper | 4 attacks blocked; 3 missed flicks; 00:30 foul by Home |
| 2 | 0-1 | Home | 02:25 Away | 00:56 Away keeper | Fouls by Away 00:25 and 03:17 |
| 3 | 0-0 | Away | | 01:36 Home keeper | 01:01 illegal block-flick by Away, undone; 03:40 Away dummy flick; 4 attacks blocked |
| 4 | 0-1 | Home | 01:14 Away | 00:24, 03:54 Away keeper; 02:51 Home keeper | Away dummy flicks 00:30, 00:37 and 03:56; 4 missed flicks |
| 5 | 0-0 | Home | | | |
| 6 | 1-2 | Away | 01:20 Away, 03:03 Away, 03:41 Home | | 3 fouls |
| 7 | 0-0 | Home | | 00:57 Home keeper; 01:43 Away keeper | 01:46 Away dummy flick |
| 8 | 0-1 | Home | 01:45 Away | | 00:18 Away dummy flick; 5 attacks blocked; fouls by Away 00:53 and Home 03:13 |
| 9 | 0-0 | Home | | 00:37, 01:12, 03:29 Away keeper | Fouls by Away 00:58 and 02:33 |
| 10 | 1-1 | Away | 01:32 Away, 02:22 Home | 03:16 Home keeper | 03:19 Home dummy flick; 01:50 foul by Home |
| 11 | 0-1 | Away | 01:44 Away | 03:05, 03:10 Away keeper | 03:13 Away dummy flick; 3 fouls |
| 12 | 0-0 | Away | | 02:52 Away keeper | 02:55 Away dummy flick; 5 attacks blocked; 3 missed flicks |
| 13 | 1-1 | Home | 03:30 Home, 03:58 Away | | Fouls by Away 01:32 and 02:21 |
| 14 | 0-0 | Home | | 02:43 Away keeper | Fouls 00:14 (Home) and 02:11 (Away) |
| 15 | 0-0 | Home | | | 3 missed flicks; 02:44 foul by Home |
| 16 | 0-1 | Home | 02:26 Away | 03:18 Home keeper | 3 fouls; 4 missed flicks |
| 17 | 0-0 | Away | | | 5 fouls; 4 attacks blocked |
| 18 | 0-1 | Away | 03:57 Away | | 00:14 foul by Away |
| 19 | 0-0 | Home | | | 03:52 foul by Away |

### Good seeds to start with

| To see | Watch |
|---|---|
| Goals | 6 (three: 01:20, 03:03, 03:41), 10 (01:32 and 02:22), 13 (03:30 and 03:58, two late goals) |
| Saves | 9 (three, all by the Away keeper), 4 (three, then a dummy play-out at 03:56), 11 (two in five seconds, 03:05 and 03:10) |
| The goalkeeper playing the ball out | 4 (Away dummy at 00:30 and 00:37), 12 (a save at 02:52, then the dummy at 02:55), 10 (a save at 03:16, then the dummy at 03:19) |
| Play brought in from the wing (Q106) | any attack; compare with your earlier notes on seeds 20 and 23, which now play differently |
| Missed flicks | 4 and 16 (four each), 0, 1, 12 and 15 (three each) |
| Defenders blocking | 0 (six attacks blocked), 8 and 12 (five) |
| Fouls | 17 (five), 6, 11 and 16 (three) |
| Illegal block-flicks | 3 (01:01) |
| A goalless match | 5 (nothing but attacks and blocks) |

## Keeping this file up to date

Any change to the rules, the AI or the physics changes which match each
seed plays, so after such a change the listing above is out of date until
it is refreshed. The AI refreshes it after each change that alters matches
(it plays seeds 0 to 19 with the harness settings), and updates the code
state line. When a report recommends seeds to watch, they refer to the code
at the time of the report.
