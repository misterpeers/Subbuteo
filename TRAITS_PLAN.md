# Traits plan

Written on 2026-12-24. The aim is teams that differ in ways you can **see** while watching and
**measure** in the results, in the spirit of FIFA ratings. Seasons come later and will build on this.

**Status:** agreed on 2026-12-24 (Q136, Q137). Step 2 was built on 2026-12-27: each team has its own
ratings. In step 3, Defence was tuned the same day (Q138), and you approved it on 2026-12-29. Attack is next.

## The idea

- **Ratings run from 0 to 100, and 50 is today's average player.** Two teams at 50 play exactly the
  matches you watched before the ratings were built.
- **Ratings and styles are different things.** A higher rating makes a team better. A style makes it
  play differently, without winning much more or less.
- **Each AI player has one set,** covering all of its pieces (G1), plus an overall rating that is the
  average of its ratings (G2).

### The ratings

| Rating | What you would see | What it changes | At 0 / 50 / 100 (first guess) |
|---|---|---|---|
| **Accuracy** (T3, T4) | Cleaner passes and shots, fewer misses | The size of the error on every real flick | 1.5 times today's error / today's / half |
| **Attack** (T1) | Sets up shots instead of forcing them | How often it looks for the flick that creates a chance | Never / half the time / always |
| **Judgement** (T1, T7) | Fewer needless misses, fouls and lost balls | How often it weighs up a flick's odds first | Never / half the time / always |
| **Defence** (T6) | Blocks the shot that matters | How often it looks for the most dangerous shot | Never / half the time / always |
| | A weak one leaves gaps | How often it misses its block (Q138) | One in ten / never / never |
| **Goalkeeping** (T11) | Quicker saves, better placed | Reaction time, then how well it gets back into place (your idea, not built yet) | 0.35 / 0.25 / 0.15 seconds |

### The styles

| Style | From / to | What it changes |
|---|---|---|
| **Risk** (T2) | Cautious / bold | How far it moves the ball in one go, and whether it takes a shot the goalkeeper may save |
| **Passing** (T9) | One piece runs / short passing / long ball | How it brings teammates into play |
| **Formation** (T10) | Line defence / 2-2 | Where the pieces start. The 2-2 scored 44% more in an older test |

### Left for later

- **Composure (T8), form (T12) and stamina (T13)** all make other ratings go up and down, so they
  need steady ratings underneath first.
- **Base weight (T14)** is a choice of equipment. It changes shots, nudges and the goalkeeper at once,
  so it is better tried once the ratings are balanced.
- **Decision speed (T5)** is dropped. In bulk matches thinking time is a fixed allowance, and in the
  match view it depends on the computer.

## What we already know

These are for **both** teams changed together. The first three are over 120 short matches.

| Setting | Goals from weakest to sharpest | Reading |
|---|---|---|
| Attack: never / half / always | 86 / 126 / 152 | Strong |
| Defence: never / half / always | 134 / 96 / 69 | Strong |
| Judgement: never / half / always | 126 / 133 / 144 | Mild on goals, but missed flicks went 135 / 105 / 88 |
| Goalkeeper reacts in 0.25 / 0.20 / 0.15 seconds | 96 / 84 / 67 | Strong |
| Flick error 3 / 2 / 1.5 / 1 degrees (old engine, 20 matches) | 25 / 31 / 33 / 42 | Strong. Above 2 degrees play looked sloppy |

**Against** an average team, over full matches:

| Rating | Share of the points | Average margin | Matches |
|---|---|---|---|
| Defence 100 | 74% | +1.4 goals | 64 |
| Defence 0 | 22% | -2.2 goals | 32 |

These were played before 2026-12-29, when defenders stopped fetching far-off pieces for no purpose (Q139).
That changes about one block a match at every rating, so Defence is not measured again until step 4.

That is strong for a single rating. For the target in step 4, each one should be worth only about
half a goal at 100, so expect them all to be toned down there. In four full matches each, 100 beat
10 by 14-1, 9-0, 16-1 and 13-0, and 80 beat 40 by 10-3, 6-3, 6-4 and 8-1 (played before weak defences
missed any blocks).

## The steps

I stop for your review after every step, with seeds to watch.

1. **Agree the list and the target** (done, Q136 and Q137). Any feedback from the matches you're watching gets
   dealt with here too, because changing average play later would mean measuring everything again.
2. **Give each team its own ratings** (done, 2026-12-27). Two 50-rated teams played 12 matches identical
   to the old ones. You can watch any pairing: set the bars on the
   match setup screen, or use the command line, for example
   `python demo_match.py --home 80 --away 40 --replay 2`, or name the ratings:
   `--home attack=80,defence=30`.
3. **Tune one rating at a time:** Defence (done, 2026-12-27; moved to the front after you saw attacks
   clog against a team rated 10), then Attack, Judgement, Goalkeeping and Accuracy. For each, a
   strong and a weak team play an average one, and I check three things:
   - Does the better team win more, by a sensible amount?
   - Can you see the difference?
   - Does play still look right, with no trickling goals and no jams? (Checking Defence turned up a
     ball that could never have been played again. That is fixed, for every team.)
4. **Balance them together.** Ten points should be worth about the same in every rating and anywhere
   on the scale. (In a match you watched on 2026-12-29, 75 Accuracy and 25 Judgement clearly beat the
   reverse, so check those two against each other.) Two strong teams, or two weak ones, should still give believable scores. A team
   that is better in every rating should take this share of the points, counting a draw as half (Q137):

   | Better by | Share of the points |
   |---|---|
   | 10 points | 57% |
   | 25 points | 70% |
   | 50 points | 85% |
5. **Add the styles,** one at a time. Risk should cover how far a team plays the ball on a counter-attack,
   which today's limits hold back (your note of 2026-12-29).
6. **Make about six sample teams** (G4) and have them all play each other. If the final order roughly
   follows the ratings, the traits are ready. This is also a small rehearsal for a season.

## How I will measure

- **Full 30-minute matches,** because short ones understate scoring.
- **Each pairing is played both ways round,** so any advantage to Home or Away cancels out. I looked
  for one in the matches recorded so far and found none.
- **64 matches a test** (`prototype/pairing.py`), about 27 minutes on LAPTOP. That puts the average winning margin within about
  0.3 goals. Each rating needs at least two tests, so allow about an hour of computer time for each.
- Average against average must stay exactly as it is today, or I report why.

## Smaller points, settled this way unless you object

- A player knows its own accuracy when it weighs up a flick, so an inaccurate one does not plan as if
  it were precise.
- A player knows how quick the opposing goalkeeper is, but expects average defending.
