# USER NOTES
> Presumably the counters are to allow me to track the decision making for the player pieces?
> This might be because its only 2 defenders but very rarely do they make block flicks. Seemingly only when I move them more centrally. 
> I'd be interested to know the defenders primary aim, is it to purely get between player and ball, or will it also try to get between ball and goal (i.e. block shot attempts.) 

## AI responses (2026-12-01)

### 1. What the counters are for

Partly. They count **outcomes**, not individual decisions:

- How each attack ended: GOALS, BLOCKED (the ball hit a defender), MISSED,
  FOULS, STUCK, OTHER. These six add up to the number of attacks you have
  run since RESET.
- How the defender responded after each attacking flick: BLOCK-FLICKS
  (moved a piece), NO BLOCK (no legal block was found, so it stayed
  still), ILLEGAL (a block-flick touched the ball or an attacker and was
  undone).

So over several STARTs they show the balance between attack and defence,
for example "the defender found no block 9 times out of 10". Each single
decision (which piece, which action, what strength) is shown in the
message line at the bottom as it happens, but it is not kept. If you
would like to follow individual decisions, I could add a short scrolling
log of the last few events, or write a per-flick log to a file. Say if
that would help.

# USER RESPONSE - Scrolling log or flick log not required.

### 2. Why the defenders so rarely block-flick

Your reading is right: it is where they stand, combined with the strength
cap. I measured the default drill (D1 and D2 at X 0.80, Y 0.33 and 0.67).
The defender responded three times and found no legal block each time:

| Ball (mm from the attackers' own goal line) | Defender to ball | Cap | Reach | Distance to shot line | Distance to pass lanes |
|---|---|---|---|---|---|
| 707 mm | 287 mm | 45% | 121 mm | 136 mm | 287 mm |
| 841 mm | 180 mm | 31% | 57 mm | 136 mm | 180 mm |
| 935 mm | 94 to 183 mm | 20 to 31% | 24 to 58 mm | 94 to 174 mm | 94 to 183 mm |

Two things stop them:

- **The shot line is just out of reach, and gets further out of reach.**
  On the 2-2 spots each defender is 136 mm to the side of the line from
  the ball to the goal centre. Early in the attack it can slide about
  121 mm, just short. As the ball comes closer, the cap shrinks (it grows
  with distance from the ball, Q22), so the closer the attack gets, the
  less the defender can move: 57 mm, then 24 mm. The cap works against
  shot blocking exactly when it matters most.
- **Pass lanes are behind the ball.** The attackers are behind the ball
  and the defenders in front of it, so the nearest point of every pass
  lane is the ball itself. A defender cannot get across those lanes
  without going near or into the ball, which would be illegal.

Moving them more centrally works because it puts them within reach of
the shot line. With four defenders (two further up the pitch) blocks
happen in about 60% of responses; with two deep defenders, about 25%.

# USER RESPONSE: Am I interpretting this correctly, if we had more defenders (like in a full match) we would see more blocks made? Therefore we're seeing lower blocks now purely because there are fewer defenders?

#### AI response (2026-12-01)

Partly: more blocks, yes; purely the number, no. It is mostly **where**
the extra defenders stand. I counted who made each block over the same
100 test attacks (4 attackers; defenders on the 2-2 spots with a little
random variation):

| | Blocks per response | By the 2 deep defenders (X 0.80) | By the 2 forward defenders (X 0.55) |
|---|---|---|---|
| 4 v 2 | 28% (130 of 470) | 130: 85 shot line, 45 pass lane | none on the pitch |
| 4 v 4 (a 5-a-side team) | 62% (291 of 470) | 84: 65 shot line, 19 pass lane | 207: 205 pass lane, 2 shot line |

- The two forward defenders make 70% of the blocks, almost all on pass
  lanes. They stand in midfield, close to where the ball is for most of
  an attack, so their routes are within reach.
- The deep pair blocks **less** with four defenders (84 against 130),
  because a forward piece nearer the ball often takes the block first.
  Their part, and shot-line blocking in general, stays small either way
  (65 to 85 shot-line blocks in 470 responses).

So in a full 5-a-side match (four field pieces in a 2-2) you would see
blocks in roughly 60% of responses, but mostly midfield pieces cutting
pass lanes. The deep pieces near goal would still rarely block a shot,
for the reasons above (out of reach of the shot line, and the cap
shrinking as the ball nears). That is the gap Q42 (answered B) is meant
to close. The harness attacks also start from random positions, some
with attackers ahead of the ball, so pass lanes are reachable there more
often than in the demo's default drill, where all three attackers start
behind the ball.

### 3. The defender's primary aim

Both, in an order that depends on where the ball is (rules, "Defender",
Q38 and Q39):

- **Ball within 380 mm of the defended goal line** (the 280 mm shooting
  area plus 100 mm): first the **shot line**, from the ball to the centre
  of the goal mouth; then the pass lanes.
- **Ball further away:** first the **pass lanes**, from the ball to each
  attacking piece except the one that last touched it, nearest first;
  then the shot line.

It takes the first route in that list that some piece can reach legally
within its cap, and moves the piece closest to the ball that can do it.
A route that a piece already blocks is skipped (that piece stays put)
and the next route is used. If no piece can reach any route, it does not
move at all, which is what you are seeing.

It does not yet "half block": if it cannot reach the shot line this turn,
it does not move part of the way so that it can reach it next turn. I
think that is the main gap, and I have asked about it as **Q42** in
`AI_QUERIES.md`, with options. It also feeds into step 4.8 (tuning).

# USER RESPONSE: I will review the queries.
