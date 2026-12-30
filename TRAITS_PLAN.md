# Traits plan

Written on 2026-12-24. The aim is teams that differ in ways you can **see** while watching and
**measure** in the results, in the spirit of FIFA ratings. Seasons come later and will build on this.

**Status:** agreed on 2026-12-24 (Q136, Q137). Step 2 was built on 2026-12-27: each team has its own
ratings. Step 3 is finished: Defence was tuned the same day (Q138), the other four were measured on 2026-12-29, and
you have approved all five. Step 4, balancing them together, was done on 2026-12-30 (Q147). Step 5, the styles, has begun:
Risk was built the same day (Q148) and waits for your review. Passing is next.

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
| **Defence** (T6) | Blocks the shot that matters | How often it looks for the most dangerous shot | 30% / half the time / 85% |
| | A weak one leaves gaps | How often it misses its block (Q138) | One in twenty / never / never |
| **Goalkeeping** (T11) | More saves | How soon it reacts to a shot | 0.35 / 0.25 / 0.20 seconds |
| | A weak one is caught out of place | How far short of its place it may stop between flicks (your idea) | Up to half its slide / never / never |

### The styles

| Style | From / to | What it changes |
|---|---|---|
| **Risk** (T2, built) | Cautious / bold | How far it moves the ball in one go, and whether it takes a shot the goalkeeper may save |
| **Passing** (T9) | One piece runs / short passing / long ball | How it brings teammates into play |
| **Formation** (T10) | Line defence / 2-2 | Where the pieces start. The 2-2 scored 44% more in an older test |

### Left for later

- **Composure (T8), form (T12) and stamina (T13)** all make other ratings go up and down, so they
  need steady ratings underneath first.
- **Base weight (T14)** is a choice of equipment. It changes shots, nudges and the goalkeeper at once,
  so it is better tried once the ratings are balanced.
- **Context (T15, your idea of 2026-12-30):** more risk when behind late on, and parking the bus when ahead. It moves
  the styles, so it comes after step 5.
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
| Defence | 61% | +0.7 | 31% | -1.1 |
| Attack | 66% | +0.9 | 40% | -0.8 |
| Judgement | 60% | +0.6 | 30% | -1.1 |
| Goalkeeping | 59% | +0.6 | 31% | -0.95 |
| Accuracy | 66% | +1.2 | 33% | -1.1 |

Each is 64 matches.

- **Attack:** a weak attack shoots nearly as often as a strong one (7.2 planned shots a match against 8.8), but takes poorer
  chances (0.35 goals a shot against 0.56). Giving a strong attack finer aims was looked at and left out,
  because Attack is already worth as much as the others.
- **Defence** used to count for twice as much as the others (+1.4 and -2.2), so both ends were toned down in step 4.
- **Judgement:** a 0 that only stopped weighing its flicks was hardly worse than average (-0.2), so it now rushes 1 flick in 20
  as well.
- **Goalkeeping:** the attack used to know how quick the goalkeeper was and held back its shots. You pointed out that this
  looks wrong, so it now expects an average goalkeeper and finds out by shooting. A quick goalkeeper then
  makes more saves (4.4 a match against 3.4). At 0.15 seconds a 100 took 87% of the points, so it was set to 0.20.
- **Accuracy** was much too strong at first. At half and 1.5 times today's error it was worth +3.8 and -2.2 goals. The figures in
  the table were probably lucky: a slightly narrower range gave +0.3 and +0.2. Taken together, it is worth about 0.7 either way.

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
4. **Balance them together** (done, 2026-12-30). Ten points should be worth about the same in every rating and anywhere
   on the scale. (In a match you watched on 2026-12-29, 75 Accuracy and 25 Judgement clearly beat the
   reverse. Accuracy has been cut a lot since, so check those two against each other.) A loose ball nobody fetched (Q144)
   was fixed first, because it changes average play. Two strong teams, or two weak ones, should still give believable scores. A team
   that is better in every rating should take this share of the points, counting a draw as half (Q137). You raised the last one
   to 95% (Q147), so that the ratings stay easy to see:

   | Better by | Target | Measured |
   |---|---|---|
   | 10 points (60 against 50) | 57% | 55% |
   | 25 points (75 against 50) | 70% | 66% |
   | 50 points (100 against 50) | 95% | 95% |
   | 60 points (80 against 20), your idea of an upset | None set | 95%: the 20 won one and drew one of 32 |

   Two strong teams (80 against 80) and two weak ones (20 against 20) both average about 8 goals a match, and 75 Accuracy with 25 Judgement
   is now a fair match for the reverse (16 wins to 11, with 5 draws, over 32).
5. **Add the styles,** one at a time. **Risk is built** (2026-12-30), after your notes on two-against-one breaks wasted on short flicks:
   see "The Risk style" at the end. Passing comes next, then Formation. A style must not make a team win more, so each is measured and evened out
   like Risk.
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

## The Risk style (built on 2026-12-30, Q148)

Only bold teams break faster, as you chose. A balanced team plays exactly as every team did before.

- **Bold** plays fewer, longer flicks, so its breaks are quicker. It also takes a shot the goalkeeper may save.
- **Cautious** keeps the ball close to its own pieces and builds up slowly.
- **On the setup screen,** each team has a RISK bar, from cautious at 0 to bold at 100. It does not count towards OVERALL. RANDOM sets it and
  HIDE RATINGS hides it. On the command line it is `--home risk=100`.

### What it changes

| | Cautious | Balanced | Bold |
|---|---|---|---|
| How far the ball may stop from its nearest piece and still count as safe | 60 mm | 100 mm | 250 mm |
| The most ground a flick gets credit for | 60 mm | 100 mm | 200 mm |
| How far the ball may run before the flick counts as overhit | 120 mm | 200 mm | 300 mm |
| Shots | Only when it expects to score | The same | Also when it should score at least one time in four |
| Forgets that the defender's reply could cut it off | Never | Never | Three times in ten |
| Weighs up flicks its Judgement would have let pass | Half of them | None | None |

The last two rows were not in the plan. Playing the ball further made a bold team better by itself (+0.7 goals a match), and playing it shorter made a
cautious one worse (-0.5). The plan was to correct that by having bold teams shoot at worse odds, but such shots are too rare to matter.

### Measured

Against a balanced team, over 64 full matches each, give or take about 0.3 goals:

| | Won / drew / lost | Points | Average margin |
|---|---|---|---|
| Bold | 24 / 16 / 24 | 50% | 0.0 |
| Cautious | 29 / 12 / 23 | 55% | +0.1 |

A bold team makes about 200 flicks a match, where its opponent makes about 280, and its matches have about 9 goals.

### What held breaks back

A break here means at most one defender between the ball and the goal, and at least two attackers close to the ball. In 12 full average matches there
were about 21 a match, and nearly half of all goals came from them (46 of 99).

The cause was not mainly the limit on distance. The AI prefers a flick that leaves the ball within 100 mm of one of its own pieces, however much ground
another would gain. In 95 of 157 break positions a longer flick would have kept the ball, but it was the first choice in only 3.

### Seeds to watch

All 15 MIN. They are on your checklist in `USER_NOTES.md` too.

- **Bold (Home) against cautious (Away):** seed 7, 6-6. Home score from a break of three flicks at 05:29. Away take 18 for theirs at 17:39.
- **Bold on its own:** Home's RISK at 100, seed 4, 7-6.
- **Cautious on its own:** Home's RISK at 0, seed 9, 2-1.
