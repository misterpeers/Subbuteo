# Offshoot seeds: which ones to watch

This lists what happens in the **offshoot's** matches for seeds 0 to 19. The
main [AI_SEEDS.md](../AI_SEEDS.md) explains what a seed is and what the words
below mean, and lists the original's matches. The same seed plays a different
match in each version.

To watch one, run this from the main folder, or type the seed on the setup
screen:

`python offshoot/demo_match.py --replay 18`

**Code state:** 2026-12-23, after the smarter defending (Q131). Half the time, the attacker
looks for flicks that set up a shot (Q129) and avoids flicks that seldom work (Q130), and the
defender looks for the block that leaves the worst shot (Q131). As before: a ball that slows
at 450 mm/s², round goalposts, 2.1 g pieces with a 1.5 g ball, and a goalkeeper that reacts
to shots in 0.25 seconds and gets back into place when the ball changes hands (Q126).
**Settings:** the harness defaults: 5-a-side, line defence, goalkeepers, coin
toss on, flick accuracy on, 2-minute halves.
**Totals:** 15 goals in 20 matches (no own goals), 15 saves, 9 dummy
goalkeeper flicks and 5 illegal block-flicks.

| Seed | Score (Home-Away) | Kicks off | Goals | Saves | Also |
|---|---|---|---|---|---|
| 0 | 1-0 | Home | 01:26 Home | 03:10 Away keeper, 03:36 Away keeper | 03:59 illegal block-flick by Home, undone; 3 stuck attacks |
| 1 | 0-0 | Away |  | 00:52 Home keeper | Foul by Home 02:11; 3 stuck attacks |
| 2 | 0-0 | Home |  | 03:29 Home keeper | Home dummy flick 01:36 |
| 3 | 1-1 | Away | 02:57 Home, 03:24 Away |  | 01:18 illegal block-flick by Away, undone; 3 stuck attacks |
| 4 | 0-0 | Home |  |  | Foul by Away 01:28; 5 attacks blocked; 2 stuck attacks |
| 5 | 1-0 | Home | 02:56 Home |  | Fouls by Away 02:15 and 03:15; 2 stuck attacks |
| 6 | 0-1 | Away | 00:18 Away |  | 03:15 illegal block-flick by Home, undone |
| 7 | 1-0 | Home | 01:32 Home |  | 03:55 illegal block-flick by Away, undone; 03:59 illegal block-flick by Away, undone; foul by Home 00:23 |
| 8 | 1-0 | Home | 03:20 Home | 01:40 Home keeper |  |
| 9 | 1-0 | Home | 03:08 Home | 01:43 Away keeper | Foul by Away 02:55 |
| 10 | 2-0 | Away | 01:38 Home, 03:08 Home | 03:46 Home keeper | Home dummy flicks 00:40 and 03:49; foul by Away 02:39; 2 stuck attacks |
| 11 | 0-0 | Away |  | 01:01 Away keeper, 01:39 Home keeper | Home dummy flicks 03:22 and 03:28; foul by Home 02:12; 4 attacks blocked; 2 stuck attacks |
| 12 | 1-1 | Away | 00:35 Away, 01:14 Home | 03:23 Home keeper |  |
| 13 | 0-0 | Home |  | 03:37 Home keeper | Foul by Away 02:19 |
| 14 | 0-2 | Home | 01:00 Away, 02:53 Away |  |  |
| 15 | 0-0 | Home |  | 03:35 Home keeper | Fouls by Home 03:05 and 03:55; 3 stuck attacks |
| 16 | 0-0 | Home |  |  | Foul by Home 02:44; 2 stuck attacks |
| 17 | 0-0 | Away |  | 03:09 Away keeper | Home dummy flick 00:59; Away dummy flick 03:12; 4 attacks blocked; 2 stuck attacks |
| 18 | 0-0 | Away |  | 00:36 Home keeper | Home dummy flicks 00:45 and 03:46; 3 stuck attacks |
| 19 | 0-1 | Home | 03:49 Away | 03:32 Home keeper | Foul by Home 03:06 |

## Good seeds to start with

| To see | Watch |
|---|---|
| Goals | 10 (01:38 and 03:08), 14 (01:00 and 02:53), 3 (02:57 and 03:24), 12 (00:35 and 01:14). Outside this list: 50 (01:08, 02:15 and 03:09) and 109 (00:38, 01:14 and 03:11) |
| A defender choosing the smarter block | Outside this list: 47 (02:12, Away stops a shot with a 67% chance), 71 (01:08, Away, 58%), 36 (03:27, Away, 54%) |
| Saves | 0 (03:10 and 03:36), 11 (01:01 and 01:39). Outside this list: 110 (three) |
| The goalkeeper playing the ball out | 10 (00:40 and 03:49), 18 (00:45 and 03:46), 11 (03:22 and 03:28), 17 (00:59 and 03:12) |
| Defenders blocking | 4 (five attacks), 11 and 17 (four each) |
| Fouls | 5 (02:15 and 03:15), 15 (03:05 and 03:55) |
| An illegal block-flick | 7 (03:55 and 03:59), 0 (03:59), 3 (01:18), 6 (03:15) |

## Keeping this up to date

Any change that alters the offshoot's matches makes this list out of date. The
AI then refreshes it with
`python offshoot/prototype/seed_catalogue.py 0 20 table` and updates the code
state line.
