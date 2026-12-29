# USER NOTES
I like the 'things to check' section, it gives me a list of elements to check rather than relying on my blind checking. 

# VISUAL INSPECTION NOTES



# GENERAL QUERIES

# THINGS TO CHECK
Added 2026-12-29 at your request. Put an `x` in a box when it looks right, or write what you saw under
**Notes** (the seed and a rough time are enough). Start with `python demo_match.py` and maximise the window.
Keep the LINE DEFENCE formation, and leave every bar at 50 unless it says otherwise. The times are for the code
as it is now, so they will change if the simulator does.

To replay a seed, choose the half length, type the seed and press REPLAY. NEXT EVENT and SPEED help you reach
the later moments.

## 1. The Attack rating
Added 2026-12-29. Choose 15 MIN and change only the bar shown; leave the rest at 50. Shots are the full-time figures
on the side panels.

- [ ] **A strong attack, away from home:** Away's ATTACK at 100, seed 29. Away win 8-2, with 10 shots to 6. Watch the
      build-up to the goals at 00:47, 03:54 and 04:59. Do Away set up a good shot, or force it?
- [ ] **A strong attack at home:** Home's ATTACK at 100, seed 13. Home win 6-2, with 12 shots to 7. Goals at 00:55,
      10:09 and 14:22.
- [ ] **A weak attack:** Away's ATTACK at 0, seed 13. Home win 5-0, and Away manage 2 shots to Home's 9. Away still
      get the ball forward (52% possession), but seldom turn it into a chance.
- [ ] You could tell which team has the better attack without seeing the ratings.
- [ ] The goals look firm, apart from two slower ones. At 25:50 in the weak-attack match, the ball squeezes in off the
      goalkeeper from very close. At 14:22 in the match before it, the ball crosses at about half the usual speed.
      Say if either bothers you.

**Notes:**

## 2. The Judgement rating
Added 2026-12-29. Same again: 15 MIN, change only the JUDGEMENT bar shown, and leave the rest at 50. This rating decides how
often a player weighs up the risk before a flick. It shows in attacks lost to blocks and fouls more than in shots.
On the side panels, a team's **Blocks** are the attacks it stopped, so look at the other team's figure.

- [ ] **A strong Judgement at home:** Home's JUDGEMENT at 100, seed 10. Home win 4-0. Away block only 2 of Home's attacks,
      while Home block 7 of Away's. Home give away no fouls. Goals at 01:00, 10:50, 21:02 and 25:22.
- [ ] **A strong Judgement, away from home:** Away's JUDGEMENT at 100, seed 6. Away win 6-2, with 14 shots to 7. Home block only
      1 of Away's attacks. Watch the first three goals, at 02:01, 03:46 and 05:46.
- [ ] **A weak Judgement:** Away's JUDGEMENT at 0, seed 10. Home win 6-3, and have 6 attacks blocked to Away's 15. A weak player
      now rushes a flick now and then, without weighing it up. Away do it 8 times here. Most look harmless, but at 11:36 a rushed
      flick runs straight into a defender.
- [ ] You could tell which team has the better Judgement without seeing the ratings.
- [ ] The goals look firm. The two slowest are Home's at 10:50 in the first match (about half the usual speed) and at 01:53 in
      the weak Judgement match (a little slower still).

**Notes:**

## 3. The Goalkeeping rating
Added 2026-12-29. Same again: 15 MIN, change only the GOALKEEPING bar shown. The attack no longer knows how quick the goalkeeper is, so
it shoots and the goalkeeper has to make the save.

- [ ] **A strong goalkeeper:** Away's GOALKEEPING at 100, seed 26. Away win 5-2, although Home have 11 shots to 8. Away make 8 saves to
      Home's 2, with three in the first two minutes (00:53, 01:00 and 01:49).
- [ ] **A weak goalkeeper:** Home's GOALKEEPING at 0, seed 14. Home have 15 shots to 7 but lose 5-2. A weak goalkeeper reacts late, and
      often stops short of its place between flicks. Watch it from 15:40: it doesn't get far enough across, and Away score past
      it at 15:42.
- [ ] The attack shoots as often as you'd expect, whoever is in goal.
- [ ] You could tell which team has the better goalkeeper without seeing the ratings.

**Notes:**

## 4. The Accuracy rating
Added 2026-12-29. Same again: 15 MIN, change only the ACCURACY bar shown. This was far too strong at first, so the gap between 0 and 100 is
now much smaller. Look at the missed flicks.

- [ ] **A strong Accuracy:** Home's ACCURACY at 100, seed 3. Home win 5-2, with 1 missed flick to Away's 4. Goals at 15:18, 21:27, 24:44,
      26:45 and 28:19.
- [ ] **A weak Accuracy:** Away's ACCURACY at 0, seed 18. Home win 5-2. Away miss the ball 6 times and Home never do.
- [ ] You could tell which team is more accurate. If it's too hard to see, say so, and I can widen the gap again when the ratings are
      balanced.

**Notes:**

## 5. A loose ball nobody fetches
Not a rating, and rare: 5 of 768 full matches had a long run of stuck attacks, and at least two of those were this. This is Q144 in `AI_QUERIES.md`, and I haven't changed anything yet.

- [ ] 15 MIN, Home's ACCURACY at 100, seed 14, from 21:04 to 21:41. The ball runs into a corner, and the pieces shuffle about at the far
      end for half a minute before one goes to fetch it. Should I fix this?

**Notes:**

## What to ignore for now
- One-sided scores, and one rating mattering more than another. The next step is to balance all five together.
- No table at half time in a replay. Replays don't stop at half time, so it only appears at full time.
