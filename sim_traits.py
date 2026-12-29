"""Team ratings: how good each AI player is, from 0 to 100 (Q136, TRAITS_PLAN.md).

Each AI player has five ratings that cover all of its pieces: accuracy, attack,
judgement, defence and goalkeeping. This module holds them and turns each one into the
figure the simulator uses, so the whole scale is set in one place:

| Rating | What it sets | 0 / 50 / 100 |
|---|---|---|
| Accuracy | The size of the error on every real flick | 1.15 / 1 / 0.85 times average |
| Attack | How often it looks for a flick that sets up a shot (``sim_ai_chances``) | 0 / 0.5 / 1 |
| Judgement | How often it weighs a flick's odds (``sim_ai_odds``) | 0 / 0.5 / 1 |
| Judgement | How often it rushes its flick (``sim_ai_odds``, Q143) | 0.05 / 0 / 0 |
| Defence | How often it looks for the most dangerous shot (``sim_ai_danger``) | 0 / 0.5 / 1 |
| Defence | How often it misses its block altogether (``sim_turns``, Q138) | 0.1 / 0 / 0 |
| Goalkeeping | The goalkeeper's reaction time (``sim_physics``) | 0.35 / 0.25 / 0.20 s |
| Goalkeeping | How far short of its place it may stop (``sim_turns``) | 0.5 / 0 / 0 |

A rating of 50 is today's average player (G2, Q129) and gives today's figures exactly.
The figures at 0 and 100 are being tuned one rating at a time, then balanced together.

Ratings are not yet the whole of a team: styles (risk, passing, formation) come later.
Everything here is headless and changes nothing by itself.
"""

import argparse
from dataclasses import dataclass, fields, replace

import sim_physics
from sim_variation import EQUAL_PLAYER_VARIATION, FlickVariation

AVERAGE_RATING = 50.0
MAX_RATING = 100.0
# How much of the average flick error a rating 50 points better takes away, or one 50
# points worse adds. Every flick depends on it, so a little goes a long way. Over 64 full
# matches each against an average team, 0.15 gave a team rated 100 +1.2 goals and one rated 0
# -1.1; 0.5 gave +3.8 and -2.2.
ACCURACY_ERROR_RANGE = 0.15
# How often a defence rated 0 makes no block at all (Q138). It falls evenly to never at 50:
# otherwise even the weakest defence would make the usual block after every flick. Over 32
# to 64 full matches against an average team, 0.1, 0.2 and 0.5 gave a defence rated 0 an
# average margin of -2.2, -2.3 and -4.9 goals; one rated 100 had +1.4.
BLOCKS_MISSED_AT_ZERO = 0.1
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


def _above_average(rating: float) -> float:
    """Return a rating as -1.0 (at 0), 0.0 (average) to 1.0 (at 100)."""
    return (rating - AVERAGE_RATING) / AVERAGE_RATING


@dataclass(frozen=True)
class TeamRatings:
    """One AI player's ratings, each from 0 to 100; 50 is average.

    Attributes:
        accuracy: How close its real flicks are to the planned ones.
        attack: How often it looks for the flick that creates a chance.
        judgement: How often it weighs up a flick's odds first and, below average, how
            often it rushes.
        defence: How often it looks for the most dangerous shot to block and, below
            average, how often it misses its block.
        goalkeeping: How soon its goalkeeper reacts to a shot and, below average, how
            far short of its place it may stop between flicks.
    """

    accuracy: float = AVERAGE_RATING
    attack: float = AVERAGE_RATING
    judgement: float = AVERAGE_RATING
    defence: float = AVERAGE_RATING
    goalkeeping: float = AVERAGE_RATING

    def __post_init__(self) -> None:
        """Check the ratings.

        Raises:
            ValueError: If a rating is not from 0 to 100.
        """
        for name, rating in self.items():
            if not 0.0 <= rating <= MAX_RATING:
                raise ValueError(f"{name} must be from 0 to 100, not {rating:g}.")

    @classmethod
    def level(cls, rating: float) -> "TeamRatings":
        """Return a team with the same rating in everything.

        Args:
            rating: The rating, from 0 to 100.

        Returns:
            TeamRatings: The team.
        """
        return cls(*[rating] * len(fields(cls)))

    def items(self) -> list[tuple[str, float]]:
        """Return each rating's name and value, in the order they are declared."""
        return [(field.name, getattr(self, field.name)) for field in fields(self)]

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
        """Return how often it weighs a flick's odds, from 0.0 to 1.0."""
        return self.judgement / MAX_RATING

    @property
    def rushing(self) -> float:
        """Return how often it rushes its flick: 0.0 from average upwards (Q143)."""
        return FLICKS_RUSHED_AT_ZERO * max(0.0, -_above_average(self.judgement))

    @property
    def danger_reading(self) -> float:
        """Return how often it looks for the most dangerous shot, from 0.0 to 1.0."""
        return self.defence / MAX_RATING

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
        """Return the ratings in words.

        Returns:
            str: ``"80"`` if they are all the same; otherwise the ones that are not
                average, for example ``"attack 80, defence 30"``.
        """
        ratings = self.items()
        if len({rating for _, rating in ratings}) == 1:
            return f"{self.accuracy:g}"
        return ", ".join(
            f"{name} {rating:g}" for name, rating in ratings if rating != AVERAGE_RATING
        )


AVERAGE_TEAM = TeamRatings()
"""Today's average player, at 50 in everything."""


def parse_ratings(text: str) -> TeamRatings:
    """Read a team's ratings from the command line.

    Args:
        text: One number for everything (``"80"``), named ratings with the rest
            average (``"attack=80,defence=30"``), or both (``"60,attack=80"``).

    Returns:
        TeamRatings: The team.

    Raises:
        argparse.ArgumentTypeError: If a part is not understood, or a rating is not
            from 0 to 100.
    """
    team = AVERAGE_TEAM
    names = [name for name, _ in team.items()]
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
