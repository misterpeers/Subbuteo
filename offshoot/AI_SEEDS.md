# Offshoot seeds: which ones to watch

This lists what happens in the **offshoot's** matches for seeds 0 to 19. The
main [AI_SEEDS.md](../AI_SEEDS.md) explains what a seed is and what the words
below mean, and lists the original's matches. The same seed plays a different
match in each version.

To watch one, run this from the main folder, or type the seed on the setup
screen:

`python offshoot/demo_match.py --replay 18`

**Code state:** 2026-12-24, end of phase 5, with the corrected pass strength and the better
jam cure (Q133, both kept). Half the time, the attacker
looks for flicks that set up a shot (Q129) and avoids flicks that seldom work (Q130), and the
defender looks for the block that leaves the worst shot (Q131). As before: a ball that slows
at 450 mm/s², round goalposts, 2.1 g pieces with a 1.5 g ball, and a goalkeeper that reacts
to shots in 0.25 seconds and gets back into place when the ball changes hands (Q126).
**Settings:** the harness defaults: 5-a-side, line defence, goalkeepers, coin
toss on, flick accuracy on, 2-minute halves.
**Totals:** 18 goals in 20 matches (no own goals), 13 saves, 11 dummy
goalkeeper flicks and 3 illegal block-flicks.

| Seed | Score (Home-Away) | Kicks off | Goals | Saves | Also |
|---|---|---|---|---|---|
| 0 | 1-0 | Home | 01:42 Home |  | 3 stuck attacks |
| 1 | 0-0 | Away |  |  |  |
| 2 | 0-0 | Home |  |  | 2 stuck attacks |
| 3 | 1-0 | Away | 03:51 Home |  | 02:22 illegal block-flick by Home, undone; 4 attacks blocked |
| 4 | 0-1 | Home | 02:43 Away | 01:08 Away keeper | Foul by Away 03:55 |
| 5 | 3-2 | Home | 00:21 Home, 00:54 Away, 01:24 Home, 02:54 Home, 03:22 Away |  | Foul by Away 02:15 |
| 6 | 1-0 | Away | 02:29 Home | 00:46 Away keeper | Away dummy flick 01:34; 4 stuck attacks |
| 7 | 0-0 | Home |  |  | Away dummy flick 01:04; 5 attacks blocked |
| 8 | 0-0 | Home |  |  | 03:41 illegal block-flick by Away, undone; 3 stuck attacks |
| 9 | 1-0 | Home | 00:25 Home | 03:40 Away keeper | 2 stuck attacks |
| 10 | 2-0 | Away | 01:00 Home, 01:53 Home |  | Away dummy flick 02:42; foul by Home 02:39; 4 attacks blocked |
| 11 | 0-0 | Away |  | 01:17 Home keeper | 03:31 illegal block-flick by Home, undone; foul by Home 02:08; 3 missed flicks |
| 12 | 0-0 | Away |  |  | Away dummy flick 01:21; 4 stuck attacks |
| 13 | 1-0 | Home | 00:55 Home | 02:33 Home keeper | Home dummy flick 02:36 |
| 14 | 2-2 | Home | 00:39 Home, 02:25 Away, 02:53 Home, 03:40 Away |  |  |
| 15 | 0-0 | Home |  | 02:47 Home keeper | Home dummy flick 02:55; foul by Away 03:09; 4 attacks blocked; 2 stuck attacks |
| 16 | 0-0 | Home |  | 03:22 Home keeper, 03:30 Home keeper, 03:35 Home keeper, 03:40 Home keeper | 5 stuck attacks |
| 17 | 0-0 | Away |  | 02:42 Away keeper | Away dummy flicks 02:45 and 03:47; foul by Away 00:59; 2 stuck attacks |
| 18 | 0-0 | Away |  | 02:36 Away keeper | Away dummy flicks 02:39, 02:42 and 03:26; foul by Home 00:25; 3 missed flicks; 4 stuck attacks |
| 19 | 1-0 | Home | 00:25 Home | 01:44 Away keeper |  |

## Good seeds to start with

| To see | Watch |
|---|---|
| Goals | 5 (3-2: 00:21, 00:54, 01:24, 02:54 and 03:22), 14 (2-2: 00:39, 02:25, 02:53 and 03:40), 10 (01:00 and 01:53) |
| Saves | 16 (four, from 03:22 to 03:40) |
| The goalkeeper playing the ball out | 18 (02:39, 02:42 and 03:26), 17 (02:45 and 03:47), 6 (01:34) |
| Defenders blocking | 7 (five attacks), 3, 10 and 15 (four each) |
| Fouls | 5 (02:15), 10 (02:39), 11 (02:08) |
| An illegal block-flick | 3 (02:22), 11 (03:31), 8 (03:41) |
| A defender choosing the smarter block | 4 (01:35), 2 (03:51), 1 (01:43): after the usual block the attack would have scored about nine times in ten; after this one, never in the AI's tries |
| A stuck team bringing a piece round to reach the ball | 12 (00:11, 01:17 and 02:49), 6 (00:21 and 03:32), 8 (01:12 and 03:11) |

## Keeping this up to date

Any change that alters the offshoot's matches makes this list out of date. The
AI then refreshes it with
`python offshoot/prototype/seed_catalogue.py 0 20 table` and updates the code
state line.
