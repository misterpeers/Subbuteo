"""Seeded variation in how real flicks are carried out (step 5.6, Q52).

A real player's flick is never perfect. This module turns a planned flick into
the flick actually played: the aim is turned by a small angle about the
flicking piece and the strength is scaled by a small factor. The AI still
plans as if its flicks were perfect, and its simulated checks stay exact;
only the real flick on the pitch varies.

Decided so far:

- **Q61 A:** the error is bell-shaped. Each part is drawn from a normal
  distribution with a standard deviation of ``spread`` times its limit (half
  the limit by default) and is never beyond the limit: a draw outside it is
  drawn again. The starting limits were 1 degree of aim and 3% of strength;
  since Q77 A (2026-12-10) they are 1.5 degrees and 4.5%, the same for both
  equal players (``EQUAL_PLAYER_VARIATION``).
- **Q62:** attacking flicks (the kick-off included), defensive block-flicks,
  closing moves and the stuck attacker's move all vary; a block-flick's
  varied strength never exceeds its cap. The goalkeeper's slide is exact.
- **Q63:** a match owns one seeded generator, so a seed replays the match.
- **Q88 C (2026-12-11):** a flick meant to strike the ball (an attacking
  flick, the kick-off, the dummy goalkeeper's flick) has a smaller aim
  error when the piece is close to the ball: within ``close_range_mm`` of
  the ball (centre to centre) the drawn angle is scaled by the distance
  over ``close_range_mm`` (``close_range_aim_factor``), so a piece touching
  the ball has about a fifth of the error. The draws are unchanged.

Everything here is headless; positions are normalized and the arithmetic is
done in millimetres.
"""

from dataclasses import dataclass
from math import cos, radians, sin
from random import Random

from sim_physics import PITCH_LENGTH_MM, PITCH_WIDTH_MM, Vector2

MAX_REDRAWS = 20


@dataclass(frozen=True)
class FlickVariation:
    """The size of the random error on every real flick.

    Attributes:
        aim_limit_deg: The largest aim error, in degrees either way.
        strength_limit: The largest strength error, as a fraction of the
            planned strength either way (0.045 is 4.5%).
        spread: The standard deviation of each error as a fraction of its
            limit (Q61: 0.5).
        close_range_mm: Within this distance of the ball (centre to
            centre) a flick meant to strike the ball has its aim error
            scaled down in proportion to the distance (Q88 C); 0 turns the
            scaling off.
    """

    aim_limit_deg: float = 1.5
    strength_limit: float = 0.045
    spread: float = 0.5
    close_range_mm: float = 100.0

    def __post_init__(self) -> None:
        """Check the settings.

        Raises:
            ValueError: If a limit or the spread is negative, or the strength
                limit is 1.0 or more (the flick could vanish).
        """
        if min(
            self.aim_limit_deg,
            self.strength_limit,
            self.spread,
            self.close_range_mm,
        ) < 0.0:
            raise ValueError(
                "Variation limits, spread and close range must not be negative."
            )
        if self.strength_limit >= 1.0:
            raise ValueError("The strength limit must be below 100%.")


EQUAL_PLAYER_VARIATION = FlickVariation()
"""The variation for both equal AI players (Q52, Q61; limits from Q77)."""


@dataclass(frozen=True)
class FlickError:
    """The error drawn for one real flick.

    Attributes:
        aim_deg: Angle the aim is turned by, anticlockwise in the pitch's
            millimetre frame (X along the length, Y across the width).
        strength_factor: Factor applied to the planned strength.
    """

    aim_deg: float = 0.0
    strength_factor: float = 1.0


NO_ERROR = FlickError()


def _bounded_normal(rng: Random, limit: float, spread: float) -> float:
    """Draw from a normal distribution, redrawing values beyond the limit.

    Exactly one draw is used when the limit or spread is zero, so the
    generator's sequence does not depend on the settings being zero.

    Args:
        rng: The seeded generator.
        limit: The largest value either way.
        spread: The standard deviation as a fraction of the limit.

    Returns:
        float: A value in ``[-limit, limit]``.
    """
    sigma = limit * spread
    value = rng.gauss(0.0, 1.0) * sigma
    redraws = 0
    while abs(value) > limit and redraws < MAX_REDRAWS:
        value = rng.gauss(0.0, 1.0) * sigma
        redraws += 1
    return max(-limit, min(limit, value))


def draw_flick_error(variation: FlickVariation, rng: Random) -> FlickError:
    """Draw the error for one real flick.

    Args:
        variation: The error sizes.
        rng: The match's seeded generator; it is advanced.

    Returns:
        FlickError: The aim angle and strength factor to apply.
    """
    aim = _bounded_normal(rng, variation.aim_limit_deg, variation.spread)
    strength = _bounded_normal(rng, variation.strength_limit, variation.spread)
    return FlickError(aim, 1.0 + strength)


def close_range_aim_factor(
    variation: FlickVariation, ball_distance_mm: float
) -> float:
    """Return the factor on the aim error for a flick at the ball (Q88 C).

    A short flick from close to the ball is more precise than its angle
    alone gives: within ``close_range_mm`` the aim error shrinks in
    proportion to the distance, reaching the full error at
    ``close_range_mm`` and beyond.

    Args:
        variation: The error sizes, with ``close_range_mm``.
        ball_distance_mm: Distance from the flicking piece's centre to the
            ball's centre.

    Returns:
        float: A factor from 0.0 to 1.0 for the aim angle.
    """
    if variation.close_range_mm <= 0.0:
        return 1.0
    return max(0.0, min(1.0, ball_distance_mm / variation.close_range_mm))


def apply_flick_error(
    origin: Vector2,
    target: Vector2,
    strength: float,
    error: FlickError,
    max_strength: float = 1.0,
) -> tuple[Vector2, float]:
    """Return the target and strength of a flick as actually played.

    The target is turned about the flicking piece by the aim error, keeping
    its distance; the strength is scaled and capped.

    Args:
        origin: The flicking piece's position (normalized).
        target: The planned target (normalized).
        strength: The planned strength, 0.0 to 1.0.
        error: The drawn error.
        max_strength: The highest strength allowed, such as a block-flick
            cap (Q62); never above 1.0.

    Returns:
        tuple[Vector2, float]: The varied target and strength.
    """
    dx = (target.x - origin.x) * PITCH_LENGTH_MM
    dy = (target.y - origin.y) * PITCH_WIDTH_MM
    angle = radians(error.aim_deg)
    turned_x = dx * cos(angle) - dy * sin(angle)
    turned_y = dx * sin(angle) + dy * cos(angle)
    varied_target = Vector2(
        origin.x + turned_x / PITCH_LENGTH_MM,
        origin.y + turned_y / PITCH_WIDTH_MM,
    )
    cap = min(1.0, max_strength)
    varied_strength = max(0.0, min(cap, strength * error.strength_factor))
    return varied_target, varied_strength
