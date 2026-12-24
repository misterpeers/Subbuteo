# Improvement plan: the new physics engine

Written on 2026-12-22 after a review of the whole code base, and updated the
same day: you chose to take the new simulation idea forward as an **offshoot**,
keeping the original simulator as it is.

**Progress:** done. On 2026-12-24 you chose the offshoot (Q134). It is now the version in the main
folder, and the original is in `archive/original/`. The sections below are kept as a record, so
"the offshoot" means the current version and "the original" the archived one.

**What comes next:** the traits, in [TRAITS_PLAN.md](TRAITS_PLAN.md) (Q135).

| Phase | Status |
|---|---|
| 1. Set up the offshoot | Done, 2026-12-22 |
| 2. The new physics engine | Done, 2026-12-22 |
| 3. Ball feel | Done, 2026-12-22 |
| 4. A goalkeeper that reacts | Done, 2026-12-22 |
| 4b. Lighter pieces | Done, 2026-12-22 |
| 5. An AI that plays the odds | Done, 2026-12-24 |
| 6. Support for the lone attacker | Skipped for now, 2026-12-24 (Q115) |
| 7. You choose | Done, 2026-12-24: the offshoot (Q134) |

What differed in the offshoot, with its results, is in
[archive/OFFSHOOT.md](archive/OFFSHOOT.md).

It builds on the plan in [AI_NOTES.md](AI_NOTES.md). 11-a-side, the full
goalkeeper swap and player traits (Q111) still follow, on whichever version you
choose at the end.

## How the original is protected

- **The original stays where it is and is not changed.** Its files, tests,
  seeds, replay viewer and `AI_SEEDS.md` keep working exactly as today.
- **The offshoot lives in its own folder, `offshoot/`,** with its own copy of
  the code and tests. It never imports the original's code, so a change in one
  cannot affect the other.
- **The original is the yardstick.** Each phase is compared with it, and you can
  watch both.
- **You decide at the end** whether the offshoot takes over, stays separate or
  is dropped. Deleting `offshoot/` would leave the original untouched.
- **Rule changes apply to the offshoot only.** They are listed in
  [archive/OFFSHOOT.md](archive/OFFSHOOT.md), and join the rules file only if
  you choose the offshoot.

## The short version

The match rules, turn flow, tests and match view are in good shape. The two
weak spots are underneath them:

1. **Contacts are inaccurate.** The ball can leave a piece up to 26 degrees off
   the correct line, because of how the simulator steps through time.
2. **The AI plans as if every flick were perfect**, using a long list of
   preferences, and cannot afford to consider many options.

Both have the same cure: calculate the moment of each contact instead of
stepping toward it. A prototype was 13 to 17 times faster and far more
accurate. That speed then pays for a smarter AI and for 11-a-side.

## What the review found

This describes the original. Phase 2 has since fixed the wrong angles and the
difference between live and simulated play in the offshoot. Measured on LAPTOP with scratch copies. "Decisions" are 557 real attacking
decisions from seeds 0 to 7. Match runs are 60 matches each (seeds 0 to 59,
2-minute halves).

| Finding | Evidence |
|---|---|
| The ball leaves at the wrong angle on off-centre hits | At full strength on a 60 degree cut: 13 degrees off on average, 26 at worst. The deliberate flick error is at most 1.5 degrees. Pieces move up to 10 mm between checks, so they overlap the ball before the hit is noticed |
| Planned moves go too far | The ball travels a median 1.37 times the planned distance. The planner assumes the ball leaves at 1.3 times the piece's speed; the physics gives 1.43 |
| The live match does not play what the AI simulated | At 60 frames a second, the ball ends more than 20 mm from the simulated spot in 10% of flicks. 4 of about 14 goals changed. Replays and the harness are not affected |
| Good shots are missed | Ball in the shooting area, 119 decisions: a shot with at least a 50% chance existed in 17, and the AI shot in 8 of them. With at least 75%, 3 of 10 |
| Chances are rarely created | In 91 of those 119 decisions no scoring shot was found at all |
| Perfect-aim planning misleads the AI | Shots the AI expected to score went in about 41% of the time once flick error was added |
| The search is too small for 11-a-side | The list of exploratory flicks passed its limit of 40 in 76 to 86% of decisions in two short 11-a-side trials. The strongest flicks are the ones dropped |
| A figure in the rules is wrong | The rules say a full flick carries the ball about 680 mm. It carries it over 1,080 mm, to the far wall (about 1,600 mm in open space). The 700 mm pass-lane limit (Q90) rests on that figure |

### How it compares with the official rules

From the FISTF rules (version 5.2, 2016; there may be a newer one) and the 2024
equipment handbook:

- **The goalkeeper may move during a shot**, anywhere in the goal area (rule
  8.2.1). Ours stays still while a shot is in flight.
- **An attacker may sometimes move a piece without playing the ball.** A
  "tick-flick" brings an offside figure back onside, up to three times per
  possession, touching nothing (rule 13.3). We have no offside, and we ruled
  out off-the-ball moves in Q17.
- **The ball weighs 1.5 g and is hollow.** Ours is 2.7 against 22 for a piece.
  The handbook gives no weight for the figures.

## The phases

All of this happens in `offshoot/`. Each phase is measured against the original
before it is kept. Times are rough estimates of my own working time, mostly
spent running matches. They leave out your reviews.

### Phase 1: Set up the offshoot (done)

- Copy the simulator's code and tests into `offshoot/`. It shares the fonts in
  `assets/`, so its font paths need to point there.
- **Done when** the copy passes the same 469 tests and plays the same matches
  as the original (seeds 0 to 9: 7 goals, same scores).
- **Result:** it did both.

### Phase 2: The new physics engine (done)

Replace small time steps with a jump from one contact to the next. This also
cures the wrong ball angles, and the live match then plays exactly what the AI
simulated, whatever the frame rate.

- **Evidence:** the prototype was 13 to 17 times faster a flick, and within
  about 0.1 mm of a very fine reference in 9 flicks out of 10 (557 decisions).
- **Still to add to the prototype:** rebounds inside the net, the dummy
  goalkeeper, possession changes at the goal line, and the ordered contact
  record that the foul rules read.
- **Also:** measure the 700 mm pass-lane limit again, and make the planner's
  clearance round the goalkeeper equal in both directions (today 16.5 mm along
  the pitch and 11 mm across).
- **Keep it if** it agrees with a very fine reference on recorded decisions.
  Matches will differ from the original's, because the contacts are now right.
- **Expect** slightly livelier play. A trial of accurate contacts alone took
  goals from 40 to 46, saves 43 to 52, fouls 68 to 50 and missed flicks 76 to
  67. Changes this size can be chance, so confirm on 120 seeds.

**Result:** all of the above is built.

- It is about 24 times faster a flick, and within 2.4 mm of the fine reference
  in 95% of 557 flicks.
- Live flicks end exactly where the AI simulated them.
- Over 120 seeds, goals went from 84 to 114, saves 89 to 103, fouls 134 to 120
  and missed flicks 129 to 167. The rise in missed flicks did not match the
  trial above.
- You watched the seeds on 2026-12-22 and liked them.

### Phase 3: Ball feel (done)

The ball slows almost as quickly as a sliding piece (900 against 1,200 mm/s²),
so it stops as if it were sliding, not rolling. The ball in your video slowed at
about 270 mm/s², from one gentle flick on a creased cloth (Q116).

- Try about 270, 450 and 600 mm/s² and report 120 seeds for each. You pick by
  watching.
- Look at the YouTube channel you suggested, to compare your cloth with a match
  pitch.
- Expect big changes: at 270 the same hit sends the ball more than three times
  as far. Full strength may need to come down to suit.
- Fix the figure before any more tuning. Then settle round goalposts (Q117).

**Result:** you chose 450 (Q119) and kept the round goalposts (Q120).

- Over 120 seeds goals went from 114 to 118, saves 103 to 68 and missed flicks 167
  to 297.
- Full strength was left alone: lowering it would shorten how far a piece slides.
- The YouTube channel could not be read (a consent page).
- Round goalposts took goals from 118 to 126, with 27 in off a post. The match
  view draws them.

### Phase 4: A goalkeeper that reacts (done)

Let the goalkeeper slide along its rod during a shot, after a 0.10 second
reaction time (agreed, Q114).
Shots take about 0.18 seconds to reach the goal line, so with a 0.10 second
reaction it could move about 25 mm: enough for a real save, not enough to shut
the goal. Hard shots would then beat it more often than soft ones.

**Result:** you chose 0.15 seconds from the moment the ball is struck (Q122).

- Over 120 seeds, goals went from 126 to 104 and saves from 70 to 86.
- The 0.10 seconds first agreed halved the scoring (63 goals), mostly because the
  AI stopped taking long shots.

### Phase 4b: Lighter pieces (done; added from your note)

You noticed that pieces don't seem to move when the ball ricochets off them. They move
less than 1 mm in 68% of hits, because each weighs 8.1 times as much as the ball. The
1995 FISTF rules allow at most 1.9 times (Q124 has the source).

- Give pieces a realistic weight. Try two or three figures over 120 seeds each, and pick
  by watching. Weighing your own pieces would help.
- Make the AI plan with the real weights. Today it assumes the ball leaves at 1.3 times
  the piece's speed, whatever they weigh.
- Expect softer shots, less follow-through by the flicked piece, and perhaps more
  smashing fouls, since a defender moved 5 mm counts.
- It comes before phase 5 because it changes how every flick behaves.

**Result:** you chose 2.1 g pieces with a 1.5 g ball, and a goalkeeper that reacts in
0.25 seconds (Q125).

- A typical hit now moves a resting piece about 8 mm, from 0.5 mm.
- Over 120 seeds, goals went from 104 to 96, saves 86 to 64 and missed flicks 284 to 164.
  Smashing fouls went from 1 to 2.
- Shots are about a third slower. At the old 0.15 seconds the goalkeeper covered every
  long shot, which is why its reaction changed too.
- A base weight per team is logged as a trait (T14).

### Phase 5: An AI that plays the odds (done, 2026-12-24)

| Step | Status |
|---|---|
| Create chances: look for the flick that sets up a shot (Q127 to Q129) | Built, 2026-12-23 |
| Play the odds: prefer flicks that work with real flick error (Q130) | Built, 2026-12-23 |
| Smarter defending: choose the block that leaves the worst shot (Q131) | Built, 2026-12-23 |
| The jam: a stuck team with no block to make brings a piece round to reach the ball (Q131 to Q133) | Built, 2026-12-24. Improved the same day, after a second kind of jam turned up |
| Getting back: bring a stranded defender behind the ball (Q131, Q132) | Built and measured, 2026-12-24. Switched off: the attack scores round it, so goals did not fall |
| Correct the pass strength (Q133) | Built, 2026-12-24 |

You also decided how skills work: each is built at its best, equal teams use it half the
time (average), and traits will move a team up or down, in the end as FIFA-style ratings.

**Results:** full 30-minute matches have about 8.4 goals, at the top of the 2 to 8 guide. They
had 10.3 before the smarter defending.

**Two ideas below were not built as written:**

- **One score for each position.** The ranked preferences are still there. Creating chances,
  playing the odds and the smarter defending work on top of them. Each could then be measured
  and kept on its own, without replacing everything at once.
- **Shots that go in off the goalkeeper.** They count when the AI works out a flick's chances
  with real error, but its first check, with perfect aim, still rejects them.

What the phase set out to do:

- Simulate each promising flick several times with real flick error, and choose
  by how often it works.
- Give each position one score, "how likely are we to score from here, against
  losing the ball", in place of about ten ranked preferences. Include the
  defender's reply.
- Count a shot that goes in off the goalkeeper as a goal when planning. The
  match counts it; the AI rejects it today.
- Correct the pass strength here, not earlier. Added on its own it raised
  missed flicks from 67 to 110 and fouls from 50 to 99, most likely because the
  extra strength had been hiding flicks that would otherwise fall short.

**Measured before starting** (20 matches, seeds 0 to 19, with the lighter pieces): the
AI's flicks keep the ball 94% of the time, against 97% for the safest flick it tried.
With the ball in the shooting area, it had no shot at all in 279 of 378 decisions, and it
took 21 of the 34 shots worth taking. So creating chances matters more than choosing shots, and Q123 plans
the phase around that.

**Risk:** three related ideas were tried and dropped (Q87, Q98, Q107). They ran
on the inaccurate contacts and with few simulations, so they are worth another
try, but success is not certain. Your rule stands: do not weaken the attack.

### Phase 6: Support for the lone attacker (skipped for now)

You chose to leave this out on 2026-12-24 (Q115). In a short trial, stuck attacks nearly
vanished at 11-a-side, because a teammate is usually close enough. It can come back if they
still bother you there. The idea was:

Your "lone wolf" note is still the main reason attacks end stuck. Five
AI-only fixes failed because teammates are too far away and may not move.
Allow a limited **support flick**, based on the official tick-flick.

### Phase 7: You choose (done, 2026-12-24)

You chose the offshoot, with running whole seasons in bulk in mind. It is twice as fast over a
full match, does not jam, and has dials that can make teams different. The comparison is in Q134.
It now carries on to the existing plan, with the traits first (Q135):

1. Player traits (Q111 C), in [TRAITS_PLAN.md](TRAITS_PLAN.md).
2. 11-a-side (Q111 A), which needs the new engine's speed.
3. The full goalkeeper swap (Q111 B).
4. In the long term, a season: fixtures, a league table and saved results (Q70).
5. Spin and curl, which fit the new engine but need their own design.

## Rule differences in the offshoot

| Rule | Original | Offshoot | Status |
|---|---|---|---|
| A ball drifting sideways inside the goal mouth | Moved out past the post | Rebounds off the inside of the post | Built |
| How quickly the ball slows | 900 mm/s² | 450 mm/s² | Built (Q119) |
| Goalposts | Flat edge | Round, 4 mm thick | Built (Q120) |
| Goalkeeper during a shot | Stays still | Slides, 0.25 seconds after the ball is struck | Built (Q122, Q125) |
| Goalkeeper when the ball changes hands | Stays where it was until the next response | Slides into place before the new attackers' first flick | Built (Q126) |
| How much a piece weighs | 8.1 times the ball | 1.4 times the ball (2.1 g and 1.5 g), so the ball nudges it | Built (Q125) |
| A stuck team with no block to make | Does not move | Brings a piece round to where it can reach the ball | Built (Q132, Q133) |
| Moving a piece off the ball | Not allowed | Not allowed | Support flick left out for now (Q115) |

## Where the scripts are

The first prototypes and the check scripts are in
[prototype/](prototype/) and [archive/prototype/](archive/prototype/), each with its usage at the
top. [MODULES.md](MODULES.md) lists them.

## Housekeeping

- **Shorten the notes.** The three files loaded at the start of every session
  come to about 750 KB, mostly history. Moving finished sessions and answered
  questions into archive files would leave more room for the work itself.
- **Tidy the code, now that phase 5 is kept.** Remove the switched-off experiments it
  replaces, one duplicated distance function in `sim_ai_verify.py`, and split
  the two longest functions (635 and 318 lines).

## What I would not change

- **The custom physics.** Pymunk also works in small time steps, so it would
  bring the same kind of contact error back.
- **Pygame and the 2D view.** They are not what limits the game.
- **Machine learning, for now.** It needs very large numbers of matches. The
  new engine could make it practical later, for tuning phase 5's score.

## Decisions needed

They are in [AI_QUERIES.md](AI_QUERIES.md). The answered ones are there too.

| Question | Needed for |
|---|---|
| Q70: matches per event in a season | A season |

## Sources

- [Table soccer FAQ, 1996](https://ftp.lip6.fr/pub/doc/faqs/sports/table-soccer/subbuteo), which quotes the 1995 FISTF
  rules on weights
- [FISTF Sports Rules of Table Football, version 5.2](https://fistf.com/wp-content/uploads/2020/02/FISTF-Rules-V.-5.2.pdf)
- [FISTF Equipment Regulations Handbook 2024](https://fistf.com/wp-content/uploads/2024/01/FISTF-Equipment-Regulations-Handbook-2024-.pdf)
- Computer pool programs, which plan with shot error in the way phase 5
  describes: [PickPocket (AAAI 2006)](https://cdn.aaai.org/AAAI/2006/AAAI06-156.pdf)
  and [the analysis of CueCard (IJCAI 2009)](https://ijcai.org/proceedings/2009/231)
