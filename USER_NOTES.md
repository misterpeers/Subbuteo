# USER NOTES
I like the 'things to check' section, it gives me a list of elements to check rather than relying on my blind checking. 

# VISUAL INSPECTION NOTES 


# GENERAL QUERIES
> I've built simulators before and one thing that always jumps out is team ratings etc. I sometimes find that teams of lower rating struggle to score/defend so they ultimately look poor. However, say I have a league structure that has 4 leagues, the bottom league is where the poor teams go, but they should still be able to have 'good' matches against each other. So I'm wondering if when it comes to leagues should team ratings be harmonised against fellow league teams, so whilst at a global level a team rated 40 is poor, at their individual league level they could still be a decent team when compared to felloe teams. Does that make sense? Obviously in a simple exhibition match this is less of a concern as the gulf in quality is representative. Please advise if all of this isn't a concern for this project as you have already considered it. I thought it worth mentioning.
> In the match view, as we have match statistics, it would be useful to list a player's skills/traits as a reminder. 
> I think we should revisit the pauses between flicks. In home at 20, away at 90, seed 11 the home's second goal looked stoppable by the away team if they used the closer defender. I understand this is down to how the defense plays (even a good defense can pick the wrong player) but I think we can make this look less obvious by having the attacker play quicker. I believe there is no specific rule around waiting, so in theory we could introduce quicker flicks to add an element of realness. In this example I wonder if we made it look like the attacker flicks quicker it could hide the fact the defender picked wrong and make it look less obvious. Just a thought, let me know your thoughts and how this could be implemented. It could be linked to a trait, or risk or other context/time driven style. You may have already factored this in and i also appreciate timings are already factored into decision making but I thought worth mentioning. I wouldn't want to ruin what we currently have so its something I'd want your opinion on or for it to be measured. Likewise the home's 4th goal seemed odd in that the away defender doesn't look to try to move back to defend, why is this? All of this could be moot once we have 11 players per team. 

# THINGS TO CHECK
Added 2026-12-30. Put an `x` in a box when it looks right, or write what you saw under **Notes** (the seed and a rough time are
enough). Start with `python demo_match.py` and maximise the window. Keep the LINE DEFENCE formation, and leave every bar at 50 unless
it says otherwise. The times are for the code as it is now.

To replay a seed, choose the half length, type the seed and press REPLAY. NEXT EVENT and SPEED help you reach the later moments.

## 1. A blind test of the ratings
You said you'd bet you could spot the better team without knowing the ratings.

- [x] Choose 15 MIN, press HIDE RATINGS, press RANDOM for both teams, then START. The bars show question marks.
- [x] Before full time, write down which team you think is better, and at what. The ratings are named at full time, or when you press
      SHOW RATINGS on the setup screen.
- [x] Try it a few times. How often were you right?

**Notes: 1st match tested, I've saved a screenshot of the final score. See 20261230_MatchStats_1 in folder. From watching the match it was clear both teams were lower rated as they weren't very effective and had a lot of screppy plays. Interesting they were cautious in style. That was clear too. **

## 2. The screen
- [x] **Possession** shows a dash until 01:00, then changes once a minute. Is that less distracting?
- [x] **Attacks stopped** is gone from the side panels and the half-time and full-time tables.
- [x] **BACK 10S** in the replay viewer (or the LEFT ARROW key). Try it on 2 MIN, seed 5: go back over the goals at 00:21, 00:54 and 01:24.
- [x] **NEXT FLICK** is gone from the replay viewer. The RIGHT ARROW key still does it.
- [x] **The coin toss:** press START a few times. The kick-off changes between teams, and the message line says who has it.

**Notes: Coin toss works. BACK10S works well too, very useful. All other checks completed.**

## 3. A loose ball is fetched
A team that can't play the ball now sends its nearest piece after it, unless an opponent is close enough to need blocking.

- [x] 2 MIN, seed 6 at 00:59. The ball runs loose near the bottom of the pitch, and Away send a piece about halfway to it. Home play it at 01:02.
      Does it look sensible?

**Notes: Yes, it looks fine. If you hadn't told me it was a loose ball I wouldn't have noticed.**

## 4. The balanced ratings
Defence was worth about twice as much as the others, so it has been toned down. Choose 15 MIN.

- [ ] **A strong Defence:** Away's DEFENCE at 100, seed 14. Away win 4-1, although Home have 10 shots to 6.
- [ ] **A weak Defence:** Away's DEFENCE at 0, seed 13. Home win 6-1, with 14 shots to 6.
- [ ] You can still see which team defends better. If it's now too hard, say so.
- [ ] **A strong Accuracy** (you didn't watch these last time): Home's ACCURACY at 100, seed 9. Home win 6-3, with 10 shots to 7.
- [ ] **A weak Accuracy:** Away's ACCURACY at 0, seed 18. Home win 6-3. Away miss the ball 6 times, and Home never do.
- [ ] The gap between a strong and a weak Accuracy is still small. Can you see it? If not, say so, and I can look at widening it.

**Notes:**

## 5. Better teams and upsets
Set OVERALL, which moves all five bars together. Choose 15 MIN.

- [x] **A real upset:** Home at 20, Away at 80, seed 11. Home win 4-2, although Away have 15 shots to 7. The 20 won only this one of 32, and
      drew one. Does it look like luck on the day?
- [x] **A favourite held:** Away at 100, seed 8. It ends 7-7, with the equaliser at 29:28.
- [x] **A slightly better team:** Home at 60, seed 23. Home lose 8-7. They draw level three times but never lead, so a small edge
      is no guarantee.

**Notes: Home at 20, away at 80, seed 11. An interesting match, the first half was frustrating from the away's perspective, they couldn't find a move. Both keepers make great saves in the 9th minute. Then both score in the 14th. Very interesting to see play out. I wouldn't be able to tell away is an 80, they seem to be having an off day. I've added additional comments under 'GENERAL QUERIES' above but overall it was a interesting match, the higher rated away definitely had a off day combined with good inspired plays by the home team. Away at 100 'favourite held' I wasn't sure what value to set home so I assumed 20 but the score was 8-0 so it must be a different seed setting. However, having watched the match it was clear the away was far superior. A slighty better team, I've set home to 60 and away at 100, seed 23. Home's second goal is worth a review, initial shot stops on the line, then a goal line scramble results in the goal, where really you'd expect the dummy keeper to come into play and clear it but it flicks it against the rod keeper resulting in it staying where it is. The game finished 6-3 to away so I'm not sure I set it correctly. But it was clear home looked a marked improvment over a 10 rating.**

## 6. The Risk style
New. Each team has a RISK bar on the setup screen, from 0 (cautious) through 50 (as before) to 100 (bold). It changes how a team plays, not how good
it is, so it doesn't count towards OVERALL. Choose 15 MIN.

- [ ] **Bold against cautious:** Home's RISK at 100, Away's at 0, seed 7. It ends 6-6. Home make 153 flicks to Away's 339, and have the ball for
      only a third of the match. Compare two goals: Home's at 05:29 comes from a break of three flicks, and Away's at 17:39 takes 18.
- [ ] **Bold on its own:** Home's RISK at 100, seed 4. Home win 7-6. Watch the breaks that end in goals at 01:36 and 16:37. The
      second starts deep in their own half and takes six flicks.
- [ ] **Cautious on its own:** Home's RISK at 0, seed 9. Home win 2-1 with 294 flicks to 205.
- [ ] Could you tell bold, cautious and balanced apart without seeing the bar?
- [ ] **The RISK bar** fills from the middle, because neither end is better. RANDOM sets it too, and HIDE RATINGS hides it. During a match, the upper frame
      says BOLD or CAUTIOUS after a team's rating.

**Notes:**

## What to ignore for now
- Balanced and cautious teams still waste some breaks on short flicks. You chose that only bold teams should break faster.

# FINISHED: THE 2026-12-29 LIST
All answered on 2026-12-30. I've left it here because it has your notes in it. The matches have changed since, so its times
may be out. Tell me if you'd like it cleared.

Added 2026-12-29 at your request. Put an `x` in a box when it looks right, or write what you saw under
**Notes** (the seed and a rough time are enough). Start with `python demo_match.py` and maximise the window.
Keep the LINE DEFENCE formation, and leave every bar at 50 unless it says otherwise. The times are for the code
as it is now, so they will change if the simulator does.

To replay a seed, choose the half length, type the seed and press REPLAY. NEXT EVENT and SPEED help you reach
the later moments.

## 1. The Attack rating
Added 2026-12-29. Choose 15 MIN and change only the bar shown; leave the rest at 50. Shots are the full-time figures
on the side panels.

- [x] **A strong attack, away from home:** Away's ATTACK at 100, seed 29. Away win 8-2, with 10 shots to 6. Watch the
      build-up to the goals at 00:47, 03:54 and 04:59. Do Away set up a good shot, or force it?
- [x] **A strong attack at home:** Home's ATTACK at 100, seed 13. Home win 6-2, with 12 shots to 7. Goals at 00:55,
      10:09 and 14:22.
- [x] **A weak attack:** Away's ATTACK at 0, seed 13. Home win 5-0, and Away manage 2 shots to Home's 9. Away still
      get the ball forward (52% possession), but seldom turn it into a chance.
- [x] You could tell which team has the better attack without seeing the ratings.
- [x] The goals look firm, apart from two slower ones. At 25:50 in the weak-attack match, the ball squeezes in off the
      goalkeeper from very close. At 14:22 in the match before it, the ball crosses at about half the usual speed.
      Say if either bothers you.

**Notes: Seed 29 away attack 100, goal 00:47 looks natural, nice goal from a wide angle. 03:54, build up looked clumsy for a 100, almost like they should have done it in fewer attacks given the defenders positions, but I appreciate introducing styles of play may change this. 04:59, well worked goal. Seed 13 home attack 100, goal at 00:55 did well to score that goal given the chance looked spent. 10:09, another good goal considering the build up, at one point home kicks it back into their own half but still manage to ressurect the attack move. 14:22, the banked shots against the sideline helped here, well worked. Seed 13 away attack 0, the away attack was noticibly poorer, I watched the first 5 mins and they had twice as many attacking flicks but couldn't carve out a chance the way I'd seen in teams with attacking level 100.  Its hard to genuinely say if I knew who had the better attack as I set it up so I was biased in my thinking. I would need some random hidden setting matches set up. The weak attack goal at 25:50 would only bother me if it were a common occurence, but I presume its not and if anything adds an element of individualness. Seed 13 home attack 100, the goal at 14:22 does look slow, but again I am happy to compromise if it provides unique match moments, not all goals should be identical though I'd be interested to know why it was slower.**

## 2. The Judgement rating
Added 2026-12-29. Same again: 15 MIN, change only the JUDGEMENT bar shown, and leave the rest at 50. This rating decides how
often a player weighs up the risk before a flick. It shows in attacks lost to blocks and fouls more than in shots.
On the side panels, a team's **Blocks** are the attacks it stopped, so look at the other team's figure.

- [x] **A strong Judgement at home:** Home's JUDGEMENT at 100, seed 10. Home win 4-0. Away block only 2 of Home's attacks,
      while Home block 7 of Away's. Home give away no fouls. Goals at 01:00, 10:50, 21:02 and 25:22.
- [x] **A strong Judgement, away from home:** Away's JUDGEMENT at 100, seed 6. Away win 6-2, with 14 shots to 7. Home block only
      1 of Away's attacks. Watch the first three goals, at 02:01, 03:46 and 05:46.
- [ ] **A weak Judgement:** Away's JUDGEMENT at 0, seed 10. Home win 6-3, and have 6 attacks blocked to Away's 15. A weak player
      now rushes a flick now and then, without weighing it up. Away do it 8 times here. Most look harmless, but at 11:36 a rushed
      flick runs straight into a defender.
- [x] You could tell which team has the better Judgement without seeing the ratings.
- [x] The goals look firm. The two slowest are Home's at 10:50 in the first match (about half the usual speed) and at 01:53 in
      the weak Judgement match (a little slower still).

**Notes: What is the difference between 'blocks' and 'attacks stopped' in the statistics? Home judgement 100 seed 10, just before the first goal why does the away defender closest to the ball not move to block? Which trait determines which defender is used, defense? The goal itself is well worked. I didn't watch the strong judgement away at 100, seed 6 as I assume the result would be similar to the home, just switched. The weak judgement away at 0 seed 10, I agree the rushed flick at 11:36 results in a foul, which would make sense if they rushed their move without thinking. I also noticed just prior to away's second goal they missed it, again was this because they rushed their thinking, but in this case managed to recover (makes sense given the other traits are average). Again its hard without bias to blindly spot team differences, though from watching the matches the traits do come across in the plays. The 'slow' goal at 10:50 in the first match looked fine, a nice goal. The goal at 01:53 in the weakest also looked fine as it takes deflections as it goes in which looks different and interesting.**

## 3. The Goalkeeping rating
Added 2026-12-29. Same again: 15 MIN, change only the GOALKEEPING bar shown. The attack no longer knows how quick the goalkeeper is, so
it shoots and the goalkeeper has to make the save.

- [x] **A strong goalkeeper:** Away's GOALKEEPING at 100, seed 26. Away win 5-2, although Home have 11 shots to 8. Away make 8 saves to
      Home's 2, with three in the first two minutes (00:53, 01:00 and 01:49).
- [x] **A weak goalkeeper:** Home's GOALKEEPING at 0, seed 14. Home have 15 shots to 7 but lose 5-2. A weak goalkeeper reacts late, and
      often stops short of its place between flicks. Watch it from 15:40: it doesn't get far enough across, and Away score past
      it at 15:42.
- [x] The attack shoots as often as you'd expect, whoever is in goal.
- [x] You could tell which team has the better goalkeeper without seeing the ratings.

**Notes: Strong goalkeeper, those 3 saves in the first 2 mins are great to watch. Clear to see the trait is working. The weak goalkeeper, especially at 15:40 is clearly not very effective, doesn't get back in time and doesn't move quick enough to save. Again very clear and obvious the goalkeeper is poor compared to the away team who at that point had made 4 saves. I bet in a blind match I would be able to identify the worse goalkeeper.**

## 4. The Accuracy rating
Added 2026-12-29. Same again: 15 MIN, change only the ACCURACY bar shown. This was far too strong at first, so the gap between 0 and 100 is
now much smaller. Look at the missed flicks.

- [x] **A strong Accuracy:** Home's ACCURACY at 100, seed 3. Home win 5-2, with 1 missed flick to Away's 4. Goals at 15:18, 21:27, 24:44,
      26:45 and 28:19.
- [x] **A weak Accuracy:** Away's ACCURACY at 0, seed 18. Home win 5-2. Away miss the ball 6 times and Home never do.
- [x] You could tell which team is more accurate. If it's too hard to see, say so, and I can widen the gap again when the ratings are
      balanced.

**Notes: I've not watched the matches but from your comments, home accuracy at 100 and away at 50 still allows some misses for the home team (as it should as no player is perfect) and the away gets more, or around average for a standard player. Away accuracy at 0, home at 50, away missing it 9 times seems logical given the low trait level, home not missing is interesting given the score of 50, where it was 100 before it still resulted in a miss. Again goes to show that even perfect players can miss and sometimes with a bit of luck an average player can have matches where they don't miss.**

## 5. A loose ball nobody fetches
Not a rating, and rare: 5 of 768 full matches had a long run of stuck attacks, and at least two of those were this. This is Q144 in `AI_QUERIES.md`, and I haven't changed anything yet.

- [x] 15 MIN, Home's ACCURACY at 100, seed 14, from 21:04 to 21:41. The ball runs into a corner, and the pieces shuffle about at the far
      end for half a minute before one goes to fetch it. Should I fix this?

**Notes: Yes, each team's closest players should aim to retrieve it.**

## What to ignore for now
- One-sided scores, and one rating mattering more than another. The next step is to balance all five together.
- No table at half time in a replay. Replays don't stop at half time, so it only appears at full time.
