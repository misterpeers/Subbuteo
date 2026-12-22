# Offshoot seeds: which ones to watch

This lists what happens in the **offshoot's** matches for seeds 0 to 19. The
main [AI_SEEDS.md](../AI_SEEDS.md) explains what a seed is and what the words
below mean, and lists the original's matches. The same seed plays a different
match in each version.

To watch one, run this from the main folder, or type the seed on the setup
screen:

`python offshoot/demo_match.py --replay 18`

**Code state:** 2026-12-22, after phase 4b (a ball that slows at 450 mm/s², round
goalposts, 2.1 g pieces with a 1.5 g ball, and a goalkeeper that reacts to shots in
0.25 seconds).
**Settings:** the harness defaults: 5-a-side, line defence, goalkeepers, coin
toss on, flick accuracy on, 2-minute halves.
**Totals:** 16 goals in 20 matches (no own goals), 13 saves, 3 dummy
goalkeeper flicks and 2 illegal block-flicks.

| Seed | Score (Home-Away) | Kicks off | Goals | Saves | Also |
|---|---|---|---|---|---|
| 0 | 2-0 | Home | 01:30 Home, 03:54 Home |  | Foul by Away 01:57; 2 stuck attacks |
| 1 | 0-0 | Away |  | 02:26 Away keeper, 03:21 Home keeper | Fouls by Away 02:18 and 02:47; 3 missed flicks |
| 2 | 1-0 | Home | 03:46 Home | 03:41 Away keeper | 4 missed flicks |
| 3 | 0-1 | Away | 01:13 Away |  | 5 attacks blocked |
| 4 | 0-0 | Home |  | 01:22 Away keeper, 02:31 Home keeper |  |
| 5 | 0-0 | Home |  |  | Foul by Away 02:15; 3 stuck attacks |
| 6 | 0-1 | Away | 00:18 Away |  |  |
| 7 | 1-0 | Home | 00:36 Home |  | Foul by Home 01:33 |
| 8 | 1-1 | Home | 02:43 Away, 03:20 Home | 01:42 Home keeper, 01:54 Home keeper |  |
| 9 | 0-0 | Home |  | 01:15 Home keeper | Home dummy flick 01:21; foul by Away 02:11 |
| 10 | 0-1 | Away | 03:10 Away |  | 02:37 illegal block-flick by Home, undone; 5 attacks blocked |
| 11 | 0-1 | Away | 01:37 Away |  | Fouls by Home 02:27 and 02:43 |
| 12 | 0-0 | Away |  | 00:58 Home keeper | Home dummy flick 01:01; 5 attacks blocked; 2 stuck attacks |
| 13 | 1-1 | Home | 01:39 Away, 03:36 Home |  | 2 stuck attacks |
| 14 | 0-0 | Home |  | 03:45 Home keeper | Home dummy flick 02:38; 3 stuck attacks |
| 15 | 0-0 | Home |  | 03:01 Home keeper | Fouls by Away 00:17, 00:23 and 02:24; 2 stuck attacks |
| 16 | 0-1 | Home | 01:40 Away | 03:56 Away keeper | Foul by Away 02:42 |
| 17 | 1-0 | Away | 03:38 Home |  | Foul by Away 00:56 |
| 18 | 0-1 | Away | 00:28 Away | 01:28 Away keeper |  |
| 19 | 0-1 | Home | 03:42 Away |  | 03:32 illegal block-flick by Home, undone; 3 missed flicks |

## Good seeds to start with

| To see | Watch |
|---|---|
| Goals | 0 (01:30 and 03:54), 8 (02:43 and 03:20), 13 (01:39 and 03:36). Outside this list: 42 (02:27, 03:01 and 03:58) and 30 (00:28, 00:57 and 03:22) |
| The ball nudging a piece | 4 (00:47, 25 mm), 5 (01:12, 28 mm), 14 (01:51, 27 mm). Outside this list: 42 (00:33, 28 mm) |
| A hard hit sending a piece a long way | 4 (01:06, 169 mm), 3 (00:51, 143 mm), 18 (02:21, 137 mm) |
| A goal in off the post | 10 (03:10), 16 (01:40), 19 (03:42). Outside this list: 30 (00:28 and 00:57) and 79 (01:06 and 01:43) |
| The goalkeeper sliding to a save | 15 (03:01), 1 (03:21) |
| The goalkeeper getting a touch, but not enough | 0 (01:30), 17 (03:38) |
| Saves | 8 (01:42 and 01:54), 1 (02:26 and 03:21), 4 (01:22 and 02:31). Outside this list: 33 (01:47, 02:29 and 03:50) |
| The goalkeeper playing the ball out | 9 (01:21), 12 (01:01), 14 (02:38) |
| Defenders blocking | 3, 10 and 12 (five attacks each) |
| Missed flicks | 2 (four) |
| Fouls | 15 (three) |
| An illegal block-flick | 10 (02:37), 19 (03:32) |

## Keeping this up to date

Any change that alters the offshoot's matches makes this list out of date. The
AI then refreshes it with
`python offshoot/prototype/seed_catalogue.py 0 20 table` and updates the code
state line.
