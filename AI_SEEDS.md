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

**Code state:** 2026-12-11, after Q84 (2-second pause between flicks),
Q86 (5-second pause after a goal, once the ball has stopped) and Q88 C
(the aim error of a flick at the ball shrinks when the piece is within
100 mm of the ball, so a piece right next to the ball rarely misses).
Q88 C changes the flick errors, so most matches differ from the earlier
listing of the same day.
**Settings:** the harness defaults: 5-a-side, line defence, goalkeepers,
coin toss on, flick accuracy on, 2-minute halves.
**Totals:** 19 goals in 20 matches (2 own goals), 18 saves, 3
goalkeeper play-outs, 3 illegal block-flicks.

| Seed | Score (Home-Away) | Kicks off | Goals | Saves | Also |
|---|---|---|---|---|---|
| 0 | 0-1 | Home | 01:23 Away | 01:47 Away keeper | 02:32 foul by Home (teammate contact) |
| 1 | 0-0 | Away | | | Fouls 00:47 and 02:18 (Home), 03:34 (Away) |
| 2 | 0-2 | Home | 01:10 Away, 02:18 Away | | 6 attacks blocked; 00:54 foul by Home |
| 3 | 1-0 | Away | 01:45 Home | 01:07 Away, 03:09 Home keeper | 01:04 illegal block-flick by Away, undone |
| 4 | 0-0 | Home | | 02:51 Home keeper | 4 missed flicks; 00:15 foul by Home |
| 5 | 0-0 | Home | | 00:38 Away keeper | Only 5 attacks |
| 6 | 0-0 | Away | | 03:21, 03:27 Home keeper | 03:29 Home dummy flick; 02:53 illegal block-flick by Home; 5 fouls |
| 7 | 0-1 | Home | 02:32 Away | 02:27 Home keeper | 3 stuck attacks; a save then a goal 5 s later |
| 8 | 1-1 | Home | 00:21 Home, 02:30 Away | 01:36, 02:48 Away keeper | The earliest goal; 3 fouls by Home |
| 9 | 1-1 | Home | 01:56 Away, 03:29 Home | | 02:33 foul by Away (teammate contact) |
| 10 | 0-1 | Away | 03:25 Away | | 3 missed flicks |
| 11 | 1-0 | Away | 01:18 Home | | **A loop from 02:51 to the end**: Home stuck, then Away puts the ball on its goal line beside the goal, 14 stuck attacks and 12 goal-line transfers |
| 12 | 0-0 | Away | | | 6 attacks blocked |
| 13 | 1-1 | Home | 01:38 Away, 03:19 Home (Away own goal) | 03:06, 03:12, 03:16 Away keeper | Three Away saves in 10 seconds, then an own goal |
| 14 | 0-0 | Home | | | 5 attacks blocked; 00:14 foul by Home |
| 15 | 0-1 | Home | 01:55 Away | | 5 attacks blocked |
| 16 | 0-1 | Home | 02:25 Away | 01:10, 01:15, 02:49 Away keeper | 01:12 Away keeper knock, 01:21 Away dummy flick |
| 17 | 2-0 | Away | 01:25 Home, 03:10 Home (Away own goal) | 02:51 Away, 03:32 Home keeper | 02:48 illegal block-flick by Away |
| 18 | 1-0 | Away | 03:09 Home | | 00:14 foul by Away (teammate contact) |
| 19 | 0-1 | Home | 01:55 Away | | 02:11 foul by Away (teammate contact) |

### Good seeds to start with

| To see | Watch |
|---|---|
| Goals | 8 (a goal at 00:21, then 02:30), 2 and 9 (two each), 7 (a save at 02:27, a goal at 02:32) |
| Saves | 13 (three Away saves 03:06 to 03:16), 16 (three Away saves), 8 (01:36 and 02:48), 6 (03:21 and 03:27) |
| The goalkeeper playing the ball out | 16 (knock at 01:12, dummy flick at 01:21), 6 (dummy flick at 03:29) |
| Own goals | 13 (03:19), 17 (03:10) |
| Missed flicks | 4 (four), 10 (three) |
| Stuck attacks | 11 (the loop from 02:51), 7 (three) |
| Fouls | 6 (five), 1 (three) |
| Illegal block-flicks | 3 (01:04), 6 (02:53), 17 (02:48) |
| Defenders blocking | 2 and 12 (six attacks blocked), 14 and 15 (five each) |

## Keeping this file up to date

Any change to the rules, the AI or the physics changes which match each
seed plays, so after such a change the listing above is out of date until
it is refreshed. The AI refreshes it after each change that alters matches
(it plays seeds 0 to 19 with the harness settings), and updates the code
state line. When a report recommends seeds to watch, they refer to the code
at the time of the report.
