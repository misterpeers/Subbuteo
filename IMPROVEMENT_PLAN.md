# Improvement plan: the offshoot

Written on 2026-12-22 after a review of the whole code base, and updated the
same day: you chose to take the new simulation idea forward as an **offshoot**,
keeping the original simulator as it is.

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
- **Rule changes apply to the offshoot only.** They are listed below until you
  ask for the rules file to change.

Suggestion: commit today's files before the next session, so you have a clean
point to return to.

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

Measured on LAPTOP with scratch copies. "Decisions" are 557 real attacking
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

### Phase 1: Set up the offshoot (under half an hour)

- Copy the simulator's code and tests into `offshoot/`. It shares the fonts in
  `assets/`, so its font paths need to point there.
- **Done when** the copy passes the same 469 tests and plays the same matches
  as the original (seeds 0 to 9: 7 goals, same scores).

### Phase 2: The new physics engine (2 to 3 hours)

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

**Stop here for your review:** watch the same seeds in both versions.

### Phase 3: Ball feel (about 1 hour, plus your measurements)

The ball slows almost as quickly as a sliding piece (900 against 1,200 mm/s²),
so it stops as if it were sliding, not rolling. Set the real figures from your
own table (Q116), then fix them before any more tuning.

### Phase 4: A goalkeeper that reacts (about 1 hour)

Let the goalkeeper slide during a shot, after a short reaction time (Q114).
Shots take about 0.18 seconds to reach the goal line, so with a 0.10 second
reaction it could move about 25 mm: enough for a real save, not enough to shut
the goal. Hard shots would then beat it more often than soft ones.

### Phase 5: An AI that plays the odds (3 to 4 hours, over several reviews)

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

**Risk:** three related ideas were tried and dropped (Q87, Q98, Q107). They ran
on the inaccurate contacts and with few simulations, so they are worth another
try, but success is not certain. Your rule stands: do not weaken the attack.

### Phase 6: Support for the lone attacker (1 to 2 hours)

Your "lone wolf" note is still the main reason attacks end stuck. Five
AI-only fixes failed because teammates are too far away and may not move.
Allow a limited **support flick**, based on the official tick-flick (Q115).

### Phase 7: You choose

Compare the two versions side by side: matches to watch, scoring, saves, how
attacks end and speed. Then decide which one carries on to the existing plan:

1. 11-a-side (Q111 A), which needs the new engine's speed.
2. The full goalkeeper swap (Q111 B).
3. Player traits (Q111 C). Phase 5 gives them simple dials: accuracy, how far a
   player looks ahead, and how much risk it accepts.
4. Spin and curl, which fit the new engine but need their own design.

## Rule differences in the offshoot

| Rule | Original | Offshoot | Status |
|---|---|---|---|
| Goalkeeper during a shot | Stays still | May slide after a reaction time | Waiting on Q114 |
| Moving a piece off the ball | Not allowed | Limited support flick | Waiting on Q115 |
| How quickly the ball slows | 900 mm/s² | From your measurements | Waiting on Q116 |

## Where the prototypes are

In [offshoot/prototype/](offshoot/prototype/), each with instructions at the
top. They are rough test scripts, not finished code:

- `proto_boards.py` records real decisions for the others to use.
- `proto_event_sim.py` is the new engine idea.
- `proto_contact_check.py` measures contact accuracy.
- `proto_chances.py` finds scoring chances the AI missed.

## Housekeeping

- **Shorten the notes.** The three files loaded at the start of every session
  come to about 660 KB, mostly history. Moving finished sessions and answered
  questions into archive files would leave more room for the work itself.
- **Tidy the offshoot's code once phase 5 is kept.** Remove the switched-off experiments it
  replaces, one duplicated distance function in `sim_ai_verify.py`, and split
  the two longest functions (635 and 318 lines).

## What I would not change

- **The custom physics.** Pymunk also works in small time steps, so it would
  bring the same kind of contact error back.
- **Pygame and the 2D view.** They are not what limits the game.
- **Machine learning, for now.** It needs very large numbers of matches. The
  new engine could make it practical later, for tuning phase 5's score.

## Decisions needed

They are in [AI_QUERIES.md](AI_QUERIES.md). Phases 1 and 2 need nothing more
from you.

| Question | Needed for |
|---|---|
| Q116: measure your real ball and pieces | Phase 3 |
| Q114: may the goalkeeper move during a shot? | Phase 4 |
| Q115: allow a support flick? | Phase 6 |

## Sources

- [FISTF Sports Rules of Table Football, version 5.2](https://fistf.com/wp-content/uploads/2020/02/FISTF-Rules-V.-5.2.pdf)
- [FISTF Equipment Regulations Handbook 2024](https://fistf.com/wp-content/uploads/2024/01/FISTF-Equipment-Regulations-Handbook-2024-.pdf)
- Computer pool programs, which plan with shot error in the way phase 5
  describes: [PickPocket (AAAI 2006)](https://cdn.aaai.org/AAAI/2006/AAAI06-156.pdf)
  and [the analysis of CueCard (IJCAI 2009)](https://ijcai.org/proceedings/2009/231)
