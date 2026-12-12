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

**Code state:** 2026-12-12, after Q90 C (near goal, a defender guarding
a pass lane may leave it to block the open shot line; pass lanes count
only to attackers within 700 mm of the ball). It changes the defending,
so most matches differ from the listing of 2026-12-11.
**Settings:** the harness defaults: 5-a-side, line defence, goalkeepers,
coin toss on, flick accuracy on, 2-minute halves.
**Totals:** 16 goals in 20 matches (no own goals), 13 saves, 5
goalkeeper play-outs, 2 illegal block-flicks.

| Seed | Score (Home-Away) | Kicks off | Goals | Saves | Also |
|---|---|---|---|---|---|
| 0 | 1-0 | Home | 00:34 Home | 01:40, 01:54 Home keeper | 6 attacks blocked; teammate-contact fouls by Home 01:21 and 01:37 |
| 1 | 0-0 | Away | | | Only 7 attacks; 00:47 foul by Home |
| 2 | 1-0 | Home | 03:01 Home | | 3 stuck attacks; fouls by Home 00:54 and 03:48 |
| 3 | 1-1 | Away | 01:45 Home, 03:10 Away | 01:07 Away keeper | 01:04 illegal block-flick by Away, undone |
| 4 | 0-0 | Home | | 01:44, 02:51 Home keeper | 01:46 Home keeper knock; 3 missed flicks; 00:15 foul by Home |
| 5 | 0-0 | Home | | 02:36 Away keeper | 4 attacks blocked |
| 6 | 1-0 | Away | 03:06 Home | | 5 fouls; 5 attacks blocked |
| 7 | 0-0 | Home | | | 3 goal-line transfers; 3 fouls |
| 8 | 1-1 | Home | 00:21 Home, 02:41 Away | | The earliest goal; 3 missed flicks |
| 9 | 1-0 | Home | 03:39 Home | | A late winner |
| 10 | 1-0 | Away | 02:32 Home | | 5 attacks blocked |
| 11 | 1-0 | Away | 01:40 Home | 01:10, 01:21, 01:25 Away keeper | Three Away saves in 15 seconds, then a goal at 01:40; 10 attacks blocked (the 2026-12-11 loop no longer happens) |
| 12 | 0-0 | Away | | | 6 attacks blocked |
| 13 | 1-1 | Home | 00:34 Home, 00:55 Away | | Two goals in 21 seconds; 02:59 Home dummy flick |
| 14 | 0-0 | Home | | | 5 attacks blocked |
| 15 | 0-1 | Home | 01:13 Away | 03:19 Home keeper | 03:29 and 03:33 Home dummy flicks; 3 missed flicks |
| 16 | 0-0 | Home | | 03:27 Home keeper | 3 missed flicks |
| 17 | 0-1 | Away | 02:45 Away | | 03:02 foul by Home |
| 18 | 0-1 | Away | 03:42 Away | | A late winner |
| 19 | 0-1 | Home | 01:55 Away | 03:32, 03:40 Away keeper | 03:29 illegal block-flick by Away; 03:42 Away dummy flick |

### Good seeds to start with

| To see | Watch |
|---|---|
| Goals | 13 (two in 21 seconds from 00:34), 8 (00:21, then 02:41), 3 (01:45 and 03:10) |
| Saves | 11 (three Away saves 01:10 to 01:25, then a goal), 19 (03:32 and 03:40), 0 and 4 (two each) |
| The goalkeeper playing the ball out | 15 (dummy flicks at 03:29 and 03:33), 4 (knock at 01:46), 19 (dummy flick at 03:42), 13 (02:59) |
| Missed flicks | 4, 8, 15 and 16 (three each) |
| Stuck attacks | 2 and 11 (three each) |
| Fouls | 6 (five), 7 and 0 |
| Illegal block-flicks | 3 (01:04), 19 (03:29) |
| Defenders blocking | 11 (ten attacks blocked), 0, 12 (six), 6, 10, 14 (five) |

## Keeping this file up to date

Any change to the rules, the AI or the physics changes which match each
seed plays, so after such a change the listing above is out of date until
it is refreshed. The AI refreshes it after each change that alters matches
(it plays seeds 0 to 19 with the harness settings), and updates the code
state line. When a report recommends seeds to watch, they refer to the code
at the time of the report.
