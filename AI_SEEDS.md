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

**Code state:** 2026-12-10, after Q82 (near goal the defender blocks the
shot line first, with 10 points more cap) and the replay viewer.
**Settings:** the harness defaults: 5-a-side, line defence, goalkeepers,
coin toss on, flick accuracy on, 2-minute halves.
**Totals:** 26 goals in 20 matches (no own goals), 32 saves, 9
goalkeeper play-outs, 2 illegal block-flicks.

| Seed | Score (Home-Away) | Kicks off | Goals | Saves | Also |
|---|---|---|---|---|---|
| 0 | 1-1 | Home | 01:09 Home, 01:33 Away | 02:36 Away keeper | 02:59 foul by Home (teammate contact) |
| 1 | 1-0 | Away | 01:48 Home | | Fouls by Home 02:57 and Away 03:12 (teammate contact); 03:40 Home keeper knocks the ball out |
| 2 | 0-0 | Home | | 00:54, 02:57, 03:52 Home keeper | 37 attacks, 9 stuck; 03:58 Home dummy flick |
| 3 | 0-0 | Away | | 01:14 Home, 03:14 Away, 03:52 Home keeper | A quiet match: only 10 attacks |
| 4 | 0-0 | Home | | 01:08, 01:14 Home keeper | 01:18 Home dummy flick; fouls 00:11 (Home), 03:07 (Away) |
| 5 | 1-1 | Home | 02:10 Away, 03:20 Home | 03:18 Away keeper | Fouls by Away 03:02 and 03:31 |
| 6 | 0-0 | Away | | | Fouls 00:08 (Away), 03:23 (Home); 5 attacks blocked |
| 7 | 0-0 | Home | | 02:09 Home keeper | 8 attacks blocked by defenders |
| 8 | 0-1 | Home | 03:48 Away | 01:16 Home, 03:16 and 03:20 Away keeper | Late winner for Away after two Away saves |
| 9 | 0-1 | Home | 02:08 Away | 03:26 Home keeper | 00:43 Away keeper knock; two fouls by Away |
| 10 | 0-1 | Away | 01:14 Away | 03:21, 03:45 Home keeper | 9 attacks blocked |
| 11 | 1-1 | Away | 01:20 Away, 02:44 Home | 03:16 Home keeper | 01:02 Away keeper knock |
| 12 | 0-0 | Away | | 00:56, 00:59, 01:02, 01:12, 03:54 Away keeper | Four Away saves in 16 seconds; 01:10 Away keeper knock |
| 13 | 0-1 | Home | 02:35 Away | 00:53 Away, 01:56 Home keeper | 9 stuck attacks; illegal block-flicks by Home 01:38 and 03:36; 03:54 Home keeper knock |
| 14 | 0-1 | Home | 03:48 Away | 01:49 Away keeper | Three teammate-contact fouls |
| 15 | 1-2 | Home | 01:33 Away, 01:46 Home, 03:39 Away | | 4 missed flicks |
| 16 | 2-0 | Home | 01:13 Home, 02:59 Home | 01:24, 02:11 Home keeper | 02:53 Away keeper knock, then 02:55 Away dummy flick |
| 17 | 1-2 | Away | 01:32 Away, 02:11 Home, 03:47 Away | 02:22 Home keeper | Late winner |
| 18 | 3-2 | Away | 01:36 Home, 01:50 Away, 02:28 Home, 03:02 Away, 03:46 Home | 01:31 Away, 02:59 Home keeper | The highest-scoring match; late winner |
| 19 | 1-0 | Home | 00:28 Home | 03:48 Away keeper | The earliest goal |

### Good seeds to start with

| To see | Watch |
|---|---|
| Goals | 18 (five goals), 15 and 17 (three each), 19 (a goal at 00:28) |
| Saves | 12 (four Away saves between 00:56 and 01:12), 8 (two saves then a goal at the end), 2 (three Home saves) |
| The goalkeeper playing the ball out | 16 (a knock at 02:53, then a dummy flick at 02:55), 4 (dummy flick at 01:18), 2 (dummy flick at 03:58) |
| Illegal block-flicks (undone) | 13 (01:38 and 03:36) |
| Stuck attacks | 2 and 13 (9 each) |
| Fouls | 14 (three teammate-contact fouls), 6 (a foul at 00:08) |
| Defenders blocking | 10 and 7 (9 and 8 attacks blocked) |

## Keeping this file up to date

Any change to the rules, the AI or the physics changes which match each
seed plays, so after such a change the listing above is out of date until
it is refreshed. The AI refreshes it after each change that alters matches
(it plays seeds 0 to 19 with the harness settings), and updates the code
state line. When a report recommends seeds to watch, they refer to the code
at the time of the report.
