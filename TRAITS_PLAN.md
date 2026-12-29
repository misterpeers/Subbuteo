# Traits plan

Written on 2026-12-24. The aim is teams that differ in ways you can **see** while watching and
**measure** in the results, in the spirit of FIFA ratings. Seasons come later and will build on this.

**Status:** agreed on 2026-12-24 (Q136, Q137). Step 2 was built on 2026-12-27: each team has its own
ratings. Step 3 is finished: Defence was tuned the same day (Q138), and you approved it on 2026-12-29. The
other four were measured on 2026-12-29 and are waiting for your review, with matches to watch in `USER_NOTES.md`.
Step 4, balancing all five together, is next.

## The idea

- **Ratings run from 0 to 100, and 50 is today's average player.** Two teams at 50 play exactly the
  matches you watched before the ratings were built.
- **Ratings and styles are different things.** A higher rating makes a team better. A style makes it
  play differently, without winning much more or less.
- **Each AI player has one set,** covering all of its pieces (G1), plus an overall rating that is the
  average of its ratings (G2).

### The ratings

| Rating | What you would see | What it changes | At 0 / 50 / 100 |
|---|---|---|---|
| **Accuracy** (T3, T4) | Cleaner passes and shots, fewer misses | The size of the error on every real flick | 1.15 times today's error / today's / 0.85 times |
| **Attack** (T1) | Sets up shots instead of forcing them | How often it looks for the flick that creates a chance | Never / half the time / always |
| **Judgement** (T1, T7) | Fewer needless misses, fouls and lost balls | How often it weighs up a flick's odds first | Never / half the time / always |
| | A weak one rushes now and then | How often it plays any flick that looks playable (Q143) | One in twenty / never / never |
| **Defence** (T6) | Blocks the shot that matters | How often it looks for the most dangerous shot | Never / half the time / always |
| | A weak one leaves gaps | How often it misses its block (Q138) | One in ten / never / never |
| **Goalkeeping** (T11) | More saves | How soon it reacts to a shot | 0.35 / 0.25 / 0.20 seconds |
| | A weak one is caught out of place | How far short of its place it may stop between flicks (your idea) | Up to half its slide / never / never |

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

**Against** an average team, over full matches, with the figures now in use. The margins are in goals a match, give or
take about 0.3:

| Rating | Points at 100 | Margin at 100 | Points at 0 | Margin at 0 |
|---|---|---|---|---|
| Defence | 74% | +1.4 | 22% | -2.2 |
| Attack | 66% | +0.9 | 40% | -0.8 |
| Judgement | 60% | +0.6 | 30% | -1.1 |
| Goalkeeping | 59% | +0.6 | 31% | -0.95 |
| Accuracy | 66% | +1.2 | 33% | -1.1 |

Each is 64 matches, except Defence at 0, which is 32.

- **Attack:** a weak attack shoots nearly as often as a strong one (7.2 planned shots a match against 8.8), but takes poorer
  chances (0.35 goals a shot against 0.56). Giving a strong attack finer aims was looked at and held back for step 4,
  because Attack is already worth more than it should be.
- **Defence** was measured before 2026-12-29, when defenders stopped fetching far-off pieces for no purpose (Q139). That
  changes about one block a match at every rating, so it is not measured again until step 4.
- **Judgement:** a 0 that only stopped weighing its flicks was hardly worse than average (-0.2), so it now rushes 1 flick in 20
  as well.
- **Goalkeeping:** the attack used to know how quick the goalkeeper was and held back its shots. You pointed out that this
  looks wrong, so it now expects an average goalkeeper and finds out by shooting. A quick goalkeeper then
  makes more saves (4.4 a match against 3.4). At 0.15 seconds a 100 took 87% of the points, so it was set to 0.20.
- **Accuracy** was much too strong at first. At half and 1.5 times today's error it was worth +3.8 and -2.2 goals.

Added up, that is about twice what the target in step 4 needs. Each rating should be worth only about
half a goal at 100, so expect most of them to be toned down there. In four full matches each, 100 beat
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
3. **Tune one rating at a time** (done, 2026-12-29): Defence first, after you saw attacks clog against a team rated 10,
   then Attack, Judgement, Goalkeeping and Accuracy. For each, a
   strong and a weak team play an average one, and I check three things:
   - Does the better team win more, by a sensible amount?
   - Can you see the difference?
   - Does play still look right, with no trickling goals and no jams? (Checking Defence turned up a
     ball that could never have been played again. That is fixed, for every team.)
4. **Balance them together.** Ten points should be worth about the same in every rating and anywhere
   on the scale. (In a match you watched on 2026-12-29, 75 Accuracy and 25 Judgement clearly beat the
   reverse. Accuracy has been cut a lot since, so check those two against each other.) If you agree to Q144, a loose
   ball nobody fetches, fix it first, because it changes average play. Two strong teams, or two weak ones, should still give believable scores. A team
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
- **64 matches a test** (`prototype/pairing.py`), about 20 minutes on LAPTOP. That puts the average winning margin within about
  0.3 goals. Each rating needs at least two tests, so allow about 40 minutes of computer time for each.
- Average against average must stay exactly as it is today, or I report why.

## Smaller points, settled this way unless you object

- A player knows its own accuracy when it weighs up a flick, so an inaccurate one does not plan as if
  it were precise.
- A player expects average defending and an average goalkeeper, whoever it is playing (the goalkeeper part changed on
  2026-12-29, after your comment).
