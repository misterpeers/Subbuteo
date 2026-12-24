"""How far does the ball push a resting piece in real matches?

Usage:
    python ball_pushes.py FIRST COUNT JOBS [GRAMS]

Plays harness matches unchanged and notes every time the ball hits a piece at rest
(goalkeepers left out). It then estimates the push at other weights, assuming the ball
arrives at the same speed. With GRAMS it plays the matches with pieces of
that weight and a 1.5 g ball, and prints what really happens.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from compare_ball import quiet_worker  # noqa: E402

from sim_physics import BALL_MASS, PIECE_MASS  # noqa: E402

RATIO_NOW = PIECE_MASS / BALL_MASS
RATIOS = (RATIO_NOW, 2.8 / 1.5, 4.33, 22.0 / 2.7)


def one(job):
    """Play one match and return (ball speed, push in mm) for every hit."""
    seed, grams = job
    import sim_ai_brain, sim_match as X, sim_match_harness as H, sim_motion as M, sim_physics

    if grams is not None:
        for module in (sim_physics, sim_ai_brain, X):
            module.PIECE_MASS, module.BALL_MASS = grams, 1.5

    hits, live = [], {}
    meet, update = M.Motion._meet, X.Match.update

    def seen(self, first, second):
        world = live.get("world")
        ball = next((m for m in (first, second) if m.pocket is not None and m.pocket.is_goal), None)
        other = second if ball is first else first
        rest = ball is not None and world is not None and world._motion is self
        if rest:
            ball.anchor(self.now)
            other.anchor(self.now)
            rest = other.inverse_mass > 0 and other.speed == 0
            speed = ball.speed
        result = meet(self, first, second)
        if rest:
            hits.append((speed, other.speed ** 2 / (2 * 1200.0)))
        return result

    def followed(self, *args, **kwargs):
        live["world"] = self.world
        return update(self, *args, **kwargs)

    M.Motion._meet, X.Match.update = seen, followed
    try:
        H.run_match(seed, H.MatchSettings())
    finally:
        M.Motion._meet, X.Match.update = meet, update
    return hits


def main():
    """Play the matches and print the pushes, now and at other weights."""
    first, count, jobs = map(int, sys.argv[1:4])
    grams = float(sys.argv[4]) if len(sys.argv) > 4 else None
    with ProcessPoolExecutor(jobs, initializer=quiet_worker) as pool:
        hits = [hit for match in pool.map(one, [(s, grams) for s in range(first, first + count)]) for hit in match]
    at = lambda values, share: sorted(values)[int(share * len(values))]
    speeds = [speed for speed, _ in hits]
    print(f"{len(hits)} hits on a resting piece in {count} matches; ball speed 25/50/75/90%:",
          [round(at(speeds, share)) for share in (0.25, 0.5, 0.75, 0.9)])
    if grams is not None:
        pushes = [push for _, push in hits]
        print(f"pieces of {grams:g} g: pushed", [round(at(pushes, share), 1) for share in (0.25, 0.5, 0.75, 0.9)],
              f"mm; under 1 mm {sum(p < 1 for p in pushes) / len(pushes):.0%}; 5 mm or more {sum(p >= 5 for p in pushes) / len(pushes):.0%}")
        return
    for ratio in RATIOS:
        scale = ((1 + RATIO_NOW) / (1 + ratio)) ** 2
        pushes = [push * scale for _, push in hits]
        print(f"a piece weighing {ratio:.1f} balls: pushed {at(pushes, .5):.1f} mm (median), {at(pushes, .75):.1f} (75%), "
              f"{at(pushes, .9):.1f} (90%); under 1 mm {sum(p < 1 for p in pushes) / len(pushes):.0%}; "
              f"the ball leaves a square hit at {1.6 * ratio / (1 + ratio):.2f} times the piece's speed")


if __name__ == "__main__":
    main()
