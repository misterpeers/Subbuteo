# Seeds: what they are and which ones to watch

**Archived on 2026-12-24.** This describes the simulator as it was before the new physics
engine. The current version is in the main folder.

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
- **From the command line:** `python archive/original/demo_match.py --replay 18`.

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

**Code state:** 2026-12-21, after Q95 D (on a last touch, an aimed long
pass that stops just short of a teammate replaces an unaimed hoof, an
exploratory flick sending the ball over 200 mm). Earlier: Q109 (the
"slow siege" stopped, and more open goal preferred near goal), Q106
(play brought in from the wings, controlled flicks), Q104 (every
play-out is a dummy goalkeeper flick) and Q103 (the goal lines hold the
ball). Q95 D changes only seeds 0, 8, 16 and 17 below; the rest play as
in the previous listing.
**Settings:** the harness defaults: 5-a-side, line defence, goalkeepers,
coin toss on, flick accuracy on, 2-minute halves.
**Totals:** 14 goals in 20 matches (no own goals), 12 saves, 8
goalkeeper play-outs (all dummy flicks), 3 illegal block-flicks, 6
aimed long passes.

| Seed | Score (Home-Away) | Kicks off | Goals | Saves | Also |
|---|---|---|---|---|---|
| 0 | 1-0 | Home | 01:08 Home | | 00:57 Away long pass; 5 attacks blocked; 4 stuck attacks; 03:37 Home dummy flick; 03:49 foul by Home |
| 1 | 0-0 | Away | | 01:26 Home keeper | 3 attacks blocked; 3 missed flicks; 00:30 foul by Home; 03:31 Home long pass |
| 2 | 0-1 | Home | 02:25 Away | 00:56 Away keeper | Fouls by Away 00:25 and 03:13, by Home 03:41 |
| 3 | 0-0 | Away | | 01:36 Home keeper | 01:01 illegal block-flick by Away, undone; 2 stuck attacks; 03:55 Home long pass |
| 4 | 0-1 | Home | 01:14 Away | 00:24 Away keeper; 02:51 Home keeper | Away dummy flicks 00:30 and 00:37; 4 missed flicks |
| 5 | 0-0 | Home | | | 02:45 illegal block-flick by Away, undone; 03:28 foul by Home |
| 6 | 0-2 | Away | 01:20 Away, 03:03 Away | | 3 fouls |
| 7 | 0-0 | Home | | 00:57, 02:32 Home keeper; 03:27 Away keeper | 3 missed flicks |
| 8 | 1-1 | Home | 01:45 Away, 03:25 Home | | 00:18 Away dummy flick; 02:33 Away long pass; fouls by Away 00:53 and 02:58 |
| 9 | 0-0 | Home | | | 3 attacks blocked; 03:48 foul by Away |
| 10 | 0-1 | Away | 01:30 Away | | 3 missed flicks; fouls by Home 02:14 and 03:20 |
| 11 | 0-1 | Away | 01:45 Away | | 4 fouls |
| 12 | 0-0 | Away | | | 5 attacks blocked |
| 13 | 1-1 | Home | 03:30 Home, 03:58 Away | | Fouls by Away 01:32 and 02:21 |
| 14 | 0-1 | Home | 01:38 Away | | 2 goal-line transfers; 00:14 foul by Home |
| 15 | 0-0 | Home | | | 2 stuck attacks; 02:44 foul by Home |
| 16 | 0-0 | Home | | 03:18 Home keeper | 00:46 Home long pass; 5 attacks blocked; 02:50 illegal block-flick by Home, undone; Home dummy flicks 03:21 and 03:24; fouls by Home 00:19 and 03:06 |
| 17 | 0-0 | Away | | | 01:11 Home long pass; 02:29 Away dummy flick; fouls by Away 01:02 and 03:04 |
| 18 | 1-0 | Away | 01:50 Home | 02:46 Away keeper; 03:57 Home keeper | 7 attacks blocked; 02:48 Away dummy flick |
| 19 | 0-1 | Home | 01:24 Away | 02:42 Away keeper | 02:11 foul by Away |

### Good seeds to start with

| To see | Watch |
|---|---|
| Goals | 6 (01:20 and 03:03), 13 (03:30 and 03:58, two late goals), 8 (01:45 and 03:25) |
| An aimed long pass on a last touch (Q95 D) | 8 (02:33, Away), 0 (00:57, Away), 16 (00:46, Home), 17 (01:11, Home) |
| Play near goal without the slow siege (Q109) | 18 (Home scores at 01:50; the Home keeper saves at 03:57) |
| Saves | 7 (three), 4 (00:24 and 02:51), 18 (02:46 and 03:57) |
| The goalkeeper playing the ball out | 16 (Home dummy at 03:21 and 03:24), 4 (Away dummy at 00:30 and 00:37), 18 (a save at 02:46, then the dummy at 02:48) |
| Missed flicks | 4 (four), 1, 7 and 10 (three each) |
| Defenders blocking | 18 (seven attacks blocked), 0, 12 and 16 (five) |
| Fouls | 11 (four), 2 and 6 (three) |
| Illegal block-flicks | 3 (01:01), 5 (02:45), 16 (02:50) |
| A goalless match | 12 (nothing but attacks and blocks) |

## Keeping this file up to date

Any change to the rules, the AI or the physics changes which match each
seed plays, so after such a change the listing above is out of date until
it is refreshed. The AI refreshes it after each change that alters matches
(it plays seeds 0 to 19 with the harness settings), and updates the code
state line. When a report recommends seeds to watch, they refer to the code
at the time of the report.
