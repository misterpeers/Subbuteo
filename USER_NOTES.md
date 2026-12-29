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

## 1. The nearer piece now blocks
Near goal, a defender should no longer fetch a piece from far away when a closer one could do something useful.

- [x] 15 MIN, seed 0, at 01:36 and 08:35: Away use the piece beside the ball.
- [x] 15 MIN, seed 5, at 04:48: Away use the nearer piece. Home still score at 04:54, so it isn't a cure-all.
- [x] 15 MIN, seed 1, with Away's DEFENCE at 0 (your earlier match): the old goal at 01:46 is gone, and Home's
      shot is saved at 01:54.
- [x] A piece still comes from further away when that makes sense, and it looks sensible.

**Notes: These changes look good.**

## 2. The side panels
Any match, in a maximised window.

- [x] Easy to read, and not distracting.
- [x] The pitch is the same size as before.
- [x] The figures match what you see. A shot is a flick planned as one, or any other that ends in a goal or a save.
      A pass is the team's next flick being made by a different piece.
- [x] The panels go away when you make the window smaller, and come back when you widen it.
- [x] The right statistics are there. Say if you want any added or taken out.

**Notes: Can we add player names now so they're there as a placeholder for later. Generic 'Player name' is fine for now. I've noticed that these only update when a player has possession, should we be incorporating defensive flicks or would that inflate the numbers beyond anything meaningful.**

## 3. The half-time and full-time table
Choose 1 MIN and press START.

- [x] The table is clear at half time, and CONTINUE works.
- [x] The table is clear at full time, and REMATCH and MENU work.
- [x] It also reads well in a small window.

**Notes: It looks great.**

## What to ignore for now
- Missed flicks, poor passing and slow goalkeepers. Those belong to ratings that aren't tuned yet.
- One-sided scores. The ratings will be toned down together once each one is tuned.
- No table at half time in a replay. Replays don't stop at half time, so it only appears at full time.
