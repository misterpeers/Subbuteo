# Offshoot seeds: which ones to watch

This lists what happens in the **offshoot's** matches for seeds 0 to 19. The
main [AI_SEEDS.md](../AI_SEEDS.md) explains what a seed is and what the words
below mean, and lists the original's matches. The same seed plays a different
match in each version.

To watch one, run this from the main folder, or type the seed on the setup
screen:

`python offshoot/demo_match.py --replay 18`

**Code state:** 2026-12-22, after phase 2 (the new physics engine).
**Settings:** the harness defaults: 5-a-side, line defence, goalkeepers, coin
toss on, flick accuracy on, 2-minute halves.
**Totals:** 21 goals in 20 matches (no own goals), 13 saves, 10 dummy
goalkeeper flicks and 2 illegal block-flicks.

| Seed | Score (Home-Away) | Kicks off | Goals | Saves | Also |
|---|---|---|---|---|---|
| 0 | 0-0 | Home |  |  | 4 attacks blocked; 2 stuck attacks |
| 1 | 1-0 | Away | 01:02 Home |  | Away dummy flick 02:31; foul by Home 02:48; 6 attacks blocked |
| 2 | 0-3 | Home | 01:33 Away, 02:11 Away, 03:32 Away | 03:50 Away keeper |  |
| 3 | 1-0 | Away | 03:07 Home | 01:53 Home keeper | Home dummy flick 01:56; 7 attacks blocked |
| 4 | 1-1 | Home | 01:23 Away, 01:43 Home | 01:00 Away keeper, 03:16 Away keeper | 4 attacks blocked |
| 5 | 0-1 | Home | 03:41 Away | 03:59 Away keeper | 01:23 illegal block-flick by Home, undone; 2 stuck attacks |
| 6 | 1-0 | Away | 02:25 Home |  | Fouls by Home 01:34 and 02:59 |
| 7 | 0-1 | Home | 00:53 Away |  | Fouls by Home 01:26 and 03:53 |
| 8 | 1-1 | Home | 01:53 Away, 03:01 Home | 01:13 Home keeper, 03:25 Home keeper | Home dummy flicks 01:16, 03:28 and 03:38; fouls by Home 03:42, by Away 02:14; 5 attacks blocked |
| 9 | 0-1 | Home | 01:20 Away |  | Foul by Away 01:50 |
| 10 | 0-0 | Away |  | 01:41 Home keeper | Home dummy flick 01:44; Away dummy flick 02:38; fouls by Home 01:23, by Away 01:03 and 03:28; 4 attacks blocked |
| 11 | 1-0 | Away | 02:28 Home |  | 4 attacks blocked; 2 stuck attacks |
| 12 | 0-0 | Away |  |  | Foul by Away 03:53; 4 attacks blocked |
| 13 | 0-0 | Home |  | 01:18 Home keeper | Home dummy flick 01:20; foul by Home 01:07; 3 missed flicks |
| 14 | 0-0 | Home |  | 01:11 Home keeper | Home dummy flick 01:14; foul by Home 01:54; 3 missed flicks |
| 15 | 0-0 | Home |  | 03:37 Home keeper | Fouls by Home 02:17, by Away 03:53; 3 missed flicks; 4 stuck attacks |
| 16 | 0-1 | Home | 01:19 Away | 03:18 Away keeper | 03:11 illegal block-flick by Away, undone; 2 stuck attacks |
| 17 | 1-0 | Away | 02:30 Home |  | 5 attacks blocked; 3 missed flicks |
| 18 | 3-0 | Away | 01:21 Home, 02:11 Home, 02:58 Home | 03:26 Home keeper | Home dummy flick 03:34; foul by Away 02:25 |
| 19 | 1-1 | Home | 01:21 Away, 01:52 Home |  | Fouls by Home 02:14 and 02:29; 6 attacks blocked; 4 missed flicks; 2 stuck attacks |

## Good seeds to start with

| To see | Watch |
|---|---|
| Goals | 18 (three for Home), 2 (three for Away), 4 (01:23 and 01:43) |
| A goal in off the inside of a post | 16 (01:19). Outside this list: 63 (01:28, from 243 mm out) and 60 (03:49) |
| Saves | 4 (01:00 and 03:16), 8 (01:13 and 03:25) |
| The goalkeeper playing the ball out | 8 (01:16, 03:28 and 03:38), 10 (01:44 and 02:38) |
| Defenders blocking | 3 (seven attacks), 1 and 19 (six) |
| Missed flicks | 19 (four), 13, 14, 15 and 17 (three each) |
| Fouls | 10 (three) |
| Illegal block-flicks | 5 (01:23), 16 (03:11) |

## Keeping this up to date

Any change that alters the offshoot's matches makes this list out of date. The
AI then refreshes it with `python offshoot/prototype/seed_catalogue.py 0 20`
and updates the code state line.
