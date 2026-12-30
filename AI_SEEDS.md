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
| **Normal match view** (START on the setup screen) | The coin toss and the flick errors of the match you are watching; shown at the bottom right as "Seed 48213" | No: its clock is real time, so the AI's thinking time changes when things happen, and the match drifts away from any replay |
| **Scenario harness** (`sim_scenarios.py`) | A random starting position for one attack (pieces and ball placed at random) | No: it is a single attack, not a match. Watch similar situations in the AI tester (`demo_ai_flick.py`) |

## How to replay a match seed

- **From the setup screen:** leave the formation on LINE DEFENCE, the
  half length on 2 MIN and every rating at 50 (the harness settings), type
  the seed number and press REPLAY (or ENTER).
- **From the command line:** `python demo_match.py --replay 18`.

In the replay, NEXT EVENT jumps to just before the play that leads to the
next goal, save, foul or change of possession. BACK 10S (or LEFT ARROW) goes ten
seconds back. SPEED goes from 0.5x to 4x.

If a report names other settings (for example 1-minute halves, the 2-2 or
teams with other ratings), choose the same ones before pressing REPLAY, or
it will be a different match.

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

**Code state:** 2026-12-30. A stuck team no longer blocks an opponent too far away to play the ball; it brings a
piece towards the ball instead (Q144). Only seeds 0, 2, 6, 16, 17 and 18 changed, and no score did. Both teams are average. Half the time, the attacker looks for flicks that set up a shot (Q129)
and avoids flicks that seldom work (Q130), and the defender looks for the block that leaves
the worst shot (Q131). The ball slows at 450 mm/s², the goalposts are round, pieces weigh
2.1 g and the ball 1.5 g, and the goalkeeper reacts to shots in 0.25 seconds. The archived
original plays different matches; its own list is in `archive/original/AI_SEEDS.md`.
**Settings:** the harness defaults: 5-a-side, line defence, goalkeepers, coin
toss on, flick accuracy on, 2-minute halves.
**Totals:** 18 goals in 20 matches (no own goals), 13 saves, 9 dummy
goalkeeper flicks and 2 illegal block-flicks.

| Seed | Score (Home-Away) | Kicks off | Goals | Saves | Also |
|---|---|---|---|---|---|
| 0 | 1-0 | Home | 01:42 Home |  | 3 stuck attacks |
| 1 | 0-0 | Away |  | 01:54 Away keeper |  |
| 2 | 0-0 | Home |  |  | 2 stuck attacks |
| 3 | 1-0 | Away | 03:51 Home |  | 02:22 illegal block-flick by Home, undone; 4 attacks blocked |
| 4 | 0-1 | Home | 02:43 Away | 01:08 Away keeper | Foul by Away 03:55 |
| 5 | 3-2 | Home | 00:21 Home, 00:54 Away, 01:24 Home, 02:54 Home, 03:22 Away |  | Foul by Away 02:15 |
| 6 | 1-0 | Away | 01:24 Home | 00:46 Away keeper | Foul by Home 02:14; 2 stuck attacks |
| 7 | 0-0 | Home |  |  | Away dummy flick 01:04; 6 attacks blocked |
| 8 | 0-0 | Home |  |  | 5 attacks blocked |
| 9 | 1-0 | Home | 00:25 Home | 03:40 Away keeper | 2 stuck attacks |
| 10 | 2-0 | Away | 01:00 Home, 01:53 Home |  | Away dummy flick 02:42; foul by Home 02:39; 4 attacks blocked |
| 11 | 0-0 | Away |  | 01:17 Home keeper | 03:31 illegal block-flick by Home, undone; foul by Home 02:08; 3 missed flicks |
| 12 | 0-0 | Away |  |  | Away dummy flick 01:21; 4 stuck attacks |
| 13 | 1-0 | Home | 00:55 Home | 02:33 Home keeper | Home dummy flick 02:36 |
| 14 | 2-2 | Home | 00:39 Home, 02:25 Away, 02:53 Home, 03:40 Away |  |  |
| 15 | 0-0 | Home |  | 02:47 Home keeper | Home dummy flick 02:55; foul by Away 03:09; 4 attacks blocked; 2 stuck attacks |
| 16 | 0-0 | Home |  | 03:22 Home keeper, 03:30 Home keeper, 03:35 Home keeper, 03:40 Home keeper | Home dummy flick 03:56; 5 stuck attacks |
| 17 | 0-0 | Away |  |  | Foul by Away 01:25; 3 missed flicks |
| 18 | 0-0 | Away |  | 02:36 Away keeper | Away dummy flicks 02:39, 02:42 and 03:26; foul by Home 00:25; 3 missed flicks; 3 stuck attacks |
| 19 | 1-0 | Home | 00:25 Home | 01:44 Away keeper |  |

### Good seeds to start with

| To see | Watch |
|---|---|
| Goals | 5 (3-2: 00:21, 00:54, 01:24, 02:54 and 03:22), 14 (2-2: 00:39, 02:25, 02:53 and 03:40), 10 (01:00 and 01:53) |
| Saves | 16 (four, from 03:22 to 03:40) |
| The goalkeeper playing the ball out | 18 (02:39, 02:42 and 03:26), 7 (01:04), 12 (01:21) |
| Defenders blocking | 7 (six attacks), 8 (five), 3, 10 and 15 (four each) |
| Fouls | 5 (02:15), 10 (02:39), 11 (02:08) |
| An illegal block-flick | 3 (02:22), 11 (03:31) |
| A nearer piece blocking a pass, instead of one being fetched from far away | 7 (03:11) |
| A defender choosing the smarter block | 4 (01:35), 2 (03:51), 13 (00:42): after the usual block the attack would have scored about nine times in ten; after this one, never in the AI's tries |
| A stuck team bringing a piece round to reach the ball | 12 (00:11, 01:17 and 02:49), 6 (00:21), 18 (01:36 and 03:23) |
| A stuck team bringing a piece up, instead of blocking someone too far away to matter | 6 (00:59), 17 (00:49) |

## Keeping this file up to date

Any change to the rules, the AI or the physics changes which match each
seed plays, so after such a change the listing above is out of date until
it is refreshed. The AI refreshes it after each change that alters matches,
with `python prototype/seed_catalogue.py 0 20 table`, and updates the code
state line. When a report recommends seeds to watch, they refer to the code
at the time of the report.
