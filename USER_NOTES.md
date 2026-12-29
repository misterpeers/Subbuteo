# USER NOTES
I like the 'things to check' section, it gives me a list of elements to check rather than relying on my blind checking. 

# VISUAL INSPECTION NOTES
> Match 1 - Seed 69940. Overall 70 each, attack has 100 for attack and accuracy and away has 100 for defense and goalkeeper. All others at 50. The unstoppable force meets the unmoveable object. I expect a draw. First home attack around 00:15 is a save. Another chance at 01:25 fizzles out due to good defensive positioning. Continues for a further minute before away regains possession. At 03:15 away has a 2 on 1 advantage on goal, a better placed pass may have sent their teammate through on goal, but ultimately they go the other way and then eventually make a missed flick returning possession to the home team. Another home attack around 04:20 fizzles out around 04:30. At around 04:45 home has what looks to be a clear shot on goal but the player uses a different piece with a worse angle on goal. Poessesion eventually returns to away at 05:50, good defensive work by the away team, home couldn't find an angle (need to investigate that phase I mentioned earlier). 06:22 away has another 2 on 1 advantage, A good pass sets a player up but they use all of their flicks before they reach the scoring line, harder more precise flicks might have helped them get there sooner. Away then misses their flick at 06:41 and possession returns to home. Home also commits a missed flick, possession returns to away within the scoring line but they can't find an angle. Home back in possession, in attack between 07:00 and 08:00 but away has a piece back defending well despite being 2 against 1. 09:06 away get the ball back. Interestingly the ball almost trickles in from a home shot, I can't rewind to see if it was taken outside the scoring line, but it stops just beside the keeper. Around 12:20 home is on the attack again, 4 home pieces beyond the scoring line, away has 3. A shot but it looks to hit the post. Out of interest, what happens to possession when hitting the post? 12:29 dummy keeper flicks it back into the danger area, however away can clear to safety and a potential break is on...oh they miss their next flick. Similar scenario around 13:46, away makes small flicks where longer flicks might create a better counter attack (appreciate playing styles will fix). 14:00 another away break is on, clear on goal. Away scores! Match reaches half time where I stopped watching. I'd be interested to know the full time result. I've saved a copy of the half time stats for you in the screenshots folder, see 20261229_MatchStats. Overall a tense match that looked like a top of the table clash between a great attacking team versus a great defensive team, overall a great defensive trumped a great attack. 


# GENERAL QUERIES
> What is the 'SCENARIO_TEMPLATE' file in the working folder?
> I'm not sure I like how the possession statistic updates constantly, its a bit distracting. What about at minute interals?
> In addition to traits I'm thinking of adding 'context based' tactics, such as when being behind and late in the match a team may begin to take more risks to find goals. Whereas a team winning late in the game might begin to park the bus. 
> As noted throughout my comments below its hard without bias to blindly spot team differences as I know the inputs, but from watching the examples I bet I could spot them if I didn't know the scores as the traits are beginning to look noticable from plays. 
> On the setup screen it would be good to have 'Random' buttons for home/away that sets random based traits skills so I can test random matches without having to think about which traits to tweak. 
> I have a question about headless runs, say I ran a match headlessly, its presumably possibly from the fact I can watch them now, that I could could run a random match headlessly and then watch it back in the viewer later?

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
