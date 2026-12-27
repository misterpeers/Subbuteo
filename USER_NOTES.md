# USER NOTES
> I'd be interested to know how long a season would take to run on the new prototype version.
> I weighed 10 player pieces from a real set and combined they weighed 20g. 

# VISUAL INSPECTION NOTES
> 1. Seed 9674. Around the 4 minute mark the home team performs a dummy goalkeeper kick but the rod keeper doesn't reset position leaving the goal mouth exposed. Potential flaw in the code to be investigated.


# GENERAL QUERIES

# THINGS TO CHECK
Added 2026-12-27 at your request. Put an `x` in a box when it looks right, or write what you saw under
**Notes** (the seed and a rough time are enough). Start with `python demo_match.py`. Bars not mentioned stay
at 50. The times are for the code as it is now, so they will change if the simulator does.

## 1. The setup screen
- [ ] The rating bars are easy to read and drag, and the mouse wheel moves them by 1.
- [ ] OVERALL sets all five bars.
- [ ] Your ratings are still there when you come back with MENU, and after REMATCH.

**Notes:**

## 2. A weak defence
Choose 15 MIN, set Away's DEFENCE to 0 and replay seed 1 (Home wins 10-1).

- [ ] It leaves believable gaps. Watch the 10 seconds before the goals at 01:46, 03:07 and 03:58.
- [ ] A missed block looks like a mistake, not a glitch. Away misses at 07:28 and 07:31 and concedes at 07:38, then
      misses at 08:23 and concedes at 08:29. The message line says "Away miss their block".
- [ ] It misses about as often as you'd expect of a very poor team (20 times in this match).

**Notes:**

## 3. A strong defence
Choose 15 MIN, set Home's DEFENCE to 100 and replay seed 2 (Home wins 5-0).

- [ ] Home steps across the shot in good time when the ball gets near its goal.
- [ ] Away runs out of options because it is well defended, not because pieces are in a heap: 12:55, 14:30, 16:00.
- [ ] Away still gets some shots, such as the one saved at 19:13. It isn't a wall.
- [ ] Home's pieces don't bunch up in front of their own goalkeeper.

**Notes:**

## 4. Clogging, and the gap between teams
Choose 2 MIN, set Home's OVERALL to 100 and Away's to 10. Replay seed 2 (2-0), then seed 0 (3-0).

- [ ] Crowds near goal break up within a few flicks.
- [ ] A miss gets punished: in seed 2, Away misses at 00:38 and Home scores at 00:40.
- [ ] You could tell which team is better without seeing the ratings.
- [ ] It is still worth watching.

**Notes:**

## 5. Earlier changes you haven't commented on yet
Choose 2 MIN, with every bar at 50.

- [ ] **Lighter pieces:** the ball nudges a piece it hits by a believable amount. Seed 0 at 00:15 is a small nudge
      (15 mm); seed 9 at 01:56 is a big one (98 mm).
- [ ] **Round goalposts:** goals go in off the post in seed 19 (00:25), seed 13 (00:55) and seed 10 (01:53). The ball
      hits a post and stays out in seed 2 (00:22).
- [ ] **Sliding goalkeeper:** it moves across during a shot at a believable speed. Watch seed 5 at 00:54 and 02:54.
      It is beaten both times.

**Notes:**

## What to ignore for now
- Missed flicks, poor passing and slow goalkeepers. Those belong to ratings that aren't tuned yet.
- One-sided scores. The ratings will be toned down together once each one is tuned.
- Midfield defending, which is the same at every rating apart from the missed blocks.
