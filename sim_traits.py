"""Team ratings and styles: how good each AI player is, and how it likes to play (Q136).

Each AI player has five ratings that cover all of its pieces: accuracy, attack,
judgement, defence and goalkeeping. This module holds them and turns each one into the
figure the simulator uses, so the whole scale is set in one place:

| Rating | What it sets | 0 / 50 / 100 |
|---|---|---|
| Accuracy | The size of the error on every real flick | 1.15 / 1 / 0.85 times average |
| Attack | How often it looks for a flick that sets up a shot (``sim_ai_chances``) | 0 / 0.5 / 1 |
| Judgement | How often it weighs a flick's odds (``sim_ai_odds``) | 0 / 0.5 / 1 |
| Judgement | How often it rushes its flick (``sim_ai_odds``, Q143) | 0.05 / 0 / 0 |
| Defence | How often it looks for the most dangerous shot (``sim_ai_danger``) | 0.3 / 0.5 / 0.85 |
| Defence | How often it misses its block altogether (``sim_turns``, Q138) | 0.05 / 0 / 0 |
| Goalkeeping | The goalkeeper's reaction time (``sim_physics``) | 0.35 / 0.25 / 0.20 s |
| Goalkeeping | How far short of its place it may stop (``sim_turns``) | 0.5 / 0 / 0 |

A rating of 50 is today's average player (G2, Q129) and gives today's figures exactly.
The figures at 0 and 100 were tuned one rating at a time, then balanced together (Q147), so
that each rating is worth about the same: roughly 0.7 goals a full match at 100, and 1 at 0.

A team also has **styles**, which change how it plays, not how good it is. They do not count
towards its overall rating. The first is **risk** (Q148), also from 0 to 100: 0 is cautious, 50
is balanced and 100 is bold. A balanced team plays exactly as every team did before styles.

| Risk sets | 0 / 50 / 100 |
|---|---|
| How far from its nearest piece the ball may stop and still count as safe | 60 / 100 / 250 mm |
| The most ground a flick gets credit for | 60 / 100 / 200 mm |
| How far the ball may run before the flick counts as overhit | 120 / 200 / 300 mm |
| How often it takes a shot that may be saved (``sim_ai_chances``) | 0 / 0 / 1 |
| How often it forgets that the defender's reply could cut it off (``sim_turns``) | 0 / 0 / 0.3 |
| How many flicks it would have let pass it weighs up after all (``sim_ai_odds``) | 0.5 / 0 / 0 |

Passing and formation come later (TRAITS_PLAN.md). Everything here is headless and changes
nothing by itself.
"""

import argparse
from dataclasses import astuple, dataclass, fields, replace

import sim_physics
from sim_ai_brain import BALANCED_LIMITS, FlickLimits
from sim_variation import EQUAL_PLAYER_VARIATION, FlickVariation

AVERAGE_RATING = 50.0
MAX_RATING = 100.0
# How much of the average flick error a rating 50 points better takes away, or one 50
# points worse adds. Every flick depends on it, so a little goes a long way. Over 64 full
# matches each against an average team, 0.15 gave a team rated 100 +1.2 goals and one rated 0
# -1.1; 0.5 gave +3.8 and -2.2; but 0.11 gave +0.3 and +0.2, hardly any difference. Taken
# together, 0.15 is worth about 0.7.
ACCURACY_ERROR_RANGE = 0.15
# How often a defence rated 0 makes no block at all (Q138). It falls evenly to never at 50:
# otherwise even the weakest defence would make the usual block after every flick.
BLOCKS_MISSED_AT_ZERO = 0.05
# How often a defence rated 0, and one rated 100, looks for the most dangerous shot; an
# average one does half the time (Q147). With never and always, and 0.1 blocks missed, Defence
# counted for twice as much as the other ratings: -2.2 goals a match at 0 and +1.4 at 100.
# These give -1.1 and +0.7, over 64 full matches each against an average team.
DANGER_READ_AT_ZERO = 0.3
DANGER_READ_AT_BEST = 0.85
# How often a judgement rated 0 rushes: it plays any flick that looks playable instead of
# the best one (Q143). It falls evenly to never at 50. Over 32 to 64 full matches against an
# average team, 0, 0.05, 0.07 and 0.2 gave a judgement rated 0 an average margin of -0.2,
# -1.1, -0.9 and -1.4 goals (each give or take 0.3); one rated 100 had +0.6.
FLICKS_RUSHED_AT_ZERO = 0.05
# How much sooner (seconds) a goalkeeper rated 100 reacts, and how much later one rated 0
# does. Over 64 full matches each against an average team, 0.05 and 0.10 sooner gave +0.6 and
# +2.3 goals. A late reaction alone cost nothing (+0.4), because the attack takes only shots
# that would beat an average goalkeeper.
GOALKEEPER_SOONER_AT_BEST_S = 0.05
GOALKEEPER_LATER_AT_ZERO_S = 0.10
# The most of its slide into place between flicks that a goalkeeper rated 0 leaves out, as
# a share (T11). It falls evenly to none at 50. With 0.5 it lost by 0.9 goals on average, and
# with 1.0 by 1.7.
GOALKEEPER_SHORT_AT_ZERO = 0.5
# The Risk style (Q148): a cautious team's limits, at 0, and a bold one's, at 100. A balanced
# team's, at 50, are ``BALANCED_LIMITS``. What held breaks back was the safe reach: over 157
# break positions a longer flick would have kept the ball in 95 and was the first choice in 3.
CAUTIOUS_ADVANCE_MM = 60.0
CAUTIOUS_SAFE_REACH_MM = 60.0
CAUTIOUS_CONTROLLED_MM = 120.0
BOLD_ADVANCE_MM = 200.0
BOLD_SAFE_REACH_MM = 250.0
BOLD_CONTROLLED_MM = 300.0
# How often a team at 100 takes a shot that may be saved. It rises evenly from never at 50.
SHOT_DARING_AT_BOLD = 1.0
# What each end pays for its reach, so that a style does not make a team better. Playing the
# ball further, by itself, gave a bold team +0.7 goals a match against a balanced one, and
# playing it shorter gave a cautious one -0.5 (32 full matches each).
# How often a team at 100 forgets to ask whether the defender's reply could cut it off.
# Always and 0.6 were too dear: -0.4 and -0.5 (58 and 64 matches).
REPLY_FORGOTTEN_AT_BOLD = 0.3
# How many of the flicks that its judgement would let pass a team at 0 weighs up after all.
SECOND_THOUGHTS_AT_CAUTIOUS = 0.5
STYLES = ("risk",)
"""The fields of ``TeamRatings`` that are styles, not ratings."""


def _above_average(rating: float) -> float:
    """Return a rating as -1.0 (at 0), 0.0 (average) to 1.0 (at 100)."""
    return (rating - AVERAGE_RATING) / AVERAGE_RATING


@dataclass(frozen=True)
class TeamRatings:
    """One AI player's ratings and styles, each from 0 to 100; 50 is average.

    Attributes:
        accuracy: How close its real flicks are to the planned ones.
        attack: How often it looks for the flick that creates a chance.
        judgement: How often it weighs up a flick's odds first and, below average, how
            often it rushes.
        defence: How often it looks for the most dangerous shot to block and, below
            average, how often it misses its block.
        goalkeeping: How soon its goalkeeper reacts to a shot and, below average, how
            far short of its place it may stop between flicks.
        risk: A style, not a rating: 0 is cautious, 50 balanced and 100 bold. It sets
            how far the team likes to play the ball, and whether it takes a shot
            that may be saved.
    """

    accuracy: float = AVERAGE_RATING
    attack: float = AVERAGE_RATING
    judgement: float = AVERAGE_RATING
    defence: float = AVERAGE_RATING
    goalkeeping: float = AVERAGE_RATING
    risk: float = AVERAGE_RATING

    def __post_init__(self) -> None:
        """Check the ratings and styles.

        Raises:
            ValueError: If one is not from 0 to 100.
        """
        for name, rating in (*self.items(), *self.styles()):
            if not 0.0 <= rating <= MAX_RATING:
                raise ValueError(f"{name} must be from 0 to 100, not {rating:g}.")

    @classmethod
    def level(cls, rating: float) -> "TeamRatings":
        """Return a team with the same rating in everything, and a balanced style.

        Args:
            rating: The rating, from 0 to 100.

        Returns:
            TeamRatings: The team.
        """
        return cls(**{name: rating for name, _ in cls().items()})

    def items(self) -> list[tuple[str, float]]:
        """Return each rating's name and value, in order; the styles are left out."""
        return [
            (field.name, getattr(self, field.name))
            for field in fields(self)
            if field.name not in STYLES
        ]

    def styles(self) -> list[tuple[str, float]]:
        """Return each style's name and value."""
        return [(name, getattr(self, name)) for name in STYLES]

    @property
    def overall(self) -> float:
        """Return the overall rating: the average of the five (G2)."""
        ratings = [rating for _, rating in self.items()]
        return sum(ratings) / len(ratings)

    @property
    def chance_spotting(self) -> float:
        """Return how often it looks for a chance near goal, from 0.0 to 1.0."""
        return self.attack / MAX_RATING

    @property
    def odds_judging(self) -> float:
        """Return how often it weighs a flick's odds, from 0.0 to 1.0.

        This is its judgement, but a cautious team thinks again about some of the flicks
        it would have let pass (Q148).
        """
        weighs = self.judgement / MAX_RATING
        caution = max(0.0, -_above_average(self.risk))
        return weighs + (1.0 - weighs) * SECOND_THOUGHTS_AT_CAUTIOUS * caution

    @property
    def rushing(self) -> float:
        """Return how often it rushes its flick: 0.0 from average upwards (Q143)."""
        return FLICKS_RUSHED_AT_ZERO * max(0.0, -_above_average(self.judgement))

    @property
    def danger_reading(self) -> float:
        """Return how often it looks for the most dangerous shot, from 0.0 to 1.0."""
        better = _above_average(self.defence)
        end = DANGER_READ_AT_BEST if better > 0.0 else DANGER_READ_AT_ZERO
        return 0.5 + abs(better) * (end - 0.5)

    @property
    def block_missing(self) -> float:
        """Return how often it misses its block: 0.0 from average upwards (Q138)."""
        return BLOCKS_MISSED_AT_ZERO * max(0.0, -_above_average(self.defence))

    @property
    def goalkeeper_reaction_s(self) -> float:
        """Return how long its goalkeeper takes to react to a shot, in seconds."""
        better = _above_average(self.goalkeeping)
        sooner = GOALKEEPER_SOONER_AT_BEST_S if better > 0.0 else GOALKEEPER_LATER_AT_ZERO_S
        return sim_physics.GOALKEEPER_REACTION_S - sooner * better

    @property
    def goalkeeper_short(self) -> float:
        """Return the most of its slide into place that its goalkeeper leaves out (T11)."""
        return GOALKEEPER_SHORT_AT_ZERO * max(0.0, -_above_average(self.goalkeeping))

    @property
    def flick_limits(self) -> FlickLimits:
        """Return how far the team likes to play the ball: its Risk style (Q148)."""
        bolder = _above_average(self.risk)
        if bolder == 0.0:
            return BALANCED_LIMITS
        end = (
            FlickLimits(BOLD_ADVANCE_MM, BOLD_SAFE_REACH_MM, BOLD_CONTROLLED_MM)
            if bolder > 0.0
            else FlickLimits(
                CAUTIOUS_ADVANCE_MM, CAUTIOUS_SAFE_REACH_MM, CAUTIOUS_CONTROLLED_MM
            )
        )
        return FlickLimits(
            *(
                usual + abs(bolder) * (most - usual)
                for usual, most in zip(astuple(BALANCED_LIMITS), astuple(end))
            )
        )

    @property
    def shot_daring(self) -> float:
        """Return how often it takes a shot that may be saved: 0.0 unless bold (Q148)."""
        return SHOT_DARING_AT_BOLD * max(0.0, _above_average(self.risk))

    @property
    def reply_forgetting(self) -> float:
        """Return how often it ignores the defender's reply: 0.0 unless bold (Q148)."""
        return REPLY_FORGOTTEN_AT_BOLD * max(0.0, _above_average(self.risk))

    def flick_variation(
        self, average: FlickVariation = EQUAL_PLAYER_VARIATION
    ) -> FlickVariation:
        """Return the size of the error on its real flicks.

        Args:
            average: An average player's error.

        Returns:
            FlickVariation: The same error with its aim and strength limits scaled by
                the accuracy; ``average`` itself for an average player.
        """
        share = 1.0 - ACCURACY_ERROR_RANGE * _above_average(self.accuracy)
        if share == 1.0:
            return average
        return replace(
            average,
            aim_limit_deg=average.aim_limit_deg * share,
            strength_limit=average.strength_limit * share,
        )

    def describe(self) -> str:
        """Return the ratings and styles in words.

        Returns:
            str: ``"80"`` if the ratings are all the same; otherwise the ones that are
                not average, for example ``"attack 80, defence 30"``. A style that is
                not balanced follows, as in ``"80, risk 100"``.
        """
        ratings, styles = self.items(), self.styles()
        words = []
        if len({rating for _, rating in ratings}) == 1:
            words, ratings = [f"{self.accuracy:g}"], []
        words += [
            f"{name} {value:g}"
            for name, value in (*ratings, *styles)
            if value != AVERAGE_RATING
        ]
        return ", ".join(words)


AVERAGE_TEAM = TeamRatings()
"""Today's average player, at 50 in everything, with a balanced style."""


def parse_ratings(text: str) -> TeamRatings:
    """Read a team's ratings from the command line.

    Args:
        text: One number for every rating (``"80"``), named ratings and styles with
            the rest average (``"attack=80,risk=100"``), or both (``"60,attack=80"``).

    Returns:
        TeamRatings: The team.

    Raises:
        argparse.ArgumentTypeError: If a part is not understood, or a rating is not
            from 0 to 100.
    """
    team = AVERAGE_TEAM
    names = [name for name, _ in (*team.items(), *team.styles())]
    try:
        for index, part in enumerate(text.split(",")):
            name, equals, value = part.strip().partition("=")
            if equals and name in names:
                team = replace(team, **{name: float(value)})
            elif not equals and index == 0:
                team = TeamRatings.level(float(name))
            else:
                raise ValueError(f"'{part}' is not one of {', '.join(names)}.")
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            f"{error} Use a number from 0 to 100, such as 80, or name the ratings, "
            "such as attack=80,defence=30."
        ) from error
    return team
