"""Check the round goalposts against a separate simulation that knows only the solid shapes.

Usage: python check_posts.py SHOTS JOBS

Each shot is a ball alone, aimed at or near a post, from the pitch or from inside
the net. The reference moves it in small steps, measures its gap to the goal line,
the two posts and the net, closes in on the moment a gap reaches zero, and rebounds
along the direction in which the gap grows. It shares no code with the engine.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from math import hypot
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
R, POST, SLOW, WALL, NET = 11.0, 2.0, 450.0, 0.65, 0.3


def gaps(x, y):
    """Return (gap, share of speed kept) from the ball to each solid; X is 0 at the goal line, positive behind it."""
    out = []
    for side in (60.0 + POST, -60.0 - POST):
        out.append((hypot(x - POST, y - side) - R - POST, WALL))
        beyond = y * (1 if side > 0 else -1)
        if beyond >= 60.0 + POST:
            out.append((-x - R, WALL))                          # flat goal line
        if x >= POST:
            out.append((60.0 - beyond - R, NET if x > 0 else WALL))  # side of the net
    out.append((60.0 - x - R, NET))                             # back of the net
    return out


def reference(x, y, vx, vy):
    """Return where the ball stops."""
    step = 2e-4
    for _ in range(60000):
        speed = hypot(vx, vy)
        if x < -1189.0 or abs(y) > 389.0:
            return None  # it reached a boundary that is not modelled here
        if speed == 0.0:
            return x, y
        def at(t):
            t = min(t, speed / SLOW)
            run = speed * t - SLOW * t * t / 2
            return x + vx / speed * run, y + vy / speed * run, max(0.0, speed - SLOW * t)
        nx, ny, left = at(step)
        if min(g for g, _ in gaps(nx, ny)) < 0.0:
            low, high = 0.0, step
            for _ in range(50):
                mid = (low + high) / 2
                px, py, _ = at(mid)
                low, high = (low, mid) if min(g for g, _ in gaps(px, py)) < 0.0 else (mid, high)
            nx, ny, left = at(low)
            gap, keep = min(gaps(nx, ny))
            e = 1e-5
            f = lambda a, b: min(gaps(a, b))[0]
            gx, gy = f(nx + e, ny) - f(nx - e, ny), f(nx, ny + e) - f(nx, ny - e)
            size = hypot(gx, gy); gx, gy = gx / size, gy / size
            ux, uy = vx / speed * left, vy / speed * left
            closing = -(ux * gx + uy * gy)
            flat = abs(gx) > 0.999999 or abs(gy) > 0.999999
            push = closing if flat and closing <= 5.0 else closing + (keep * closing if flat else max(keep * closing, 3.0))
            if closing > 0.0:
                ux, uy = ux + push * gx, uy + push * gy
            x, y, vx, vy = nx, ny, ux, uy
            continue
        x, y, vx, vy = nx, ny, vx / speed * left, vy / speed * left
    raise RuntimeError("never stops")


def one(seed):
    """Play one random shot both ways; return the difference in mm and what happened."""
    import sim_physics as P
    P.ROUND_GOALPOSTS = True
    rng = Random(seed)
    inside, side = rng.random() < 0.25, rng.choice((1, -1))
    x, y = (rng.uniform(8, 45), rng.uniform(-45, 45)) if inside else (rng.uniform(-150, -20), side * rng.uniform(20, 95))
    aim_x, aim_y = 0.0, side * rng.uniform(44, 66)
    speed = rng.uniform(100, 1700)
    away = hypot(aim_x - x, aim_y - y)
    vx, vy = speed * (aim_x - x) / away, speed * (aim_y - y) / away
    ball = P.Body("ball", P.Vector2((1200 + x) / 1200, (400 + y) / 800), 11.0, 2.7, kind="ball", friction_mm_s2=SLOW, velocity=P.Vector2(vx, vy))
    world = P.PhysicsWorld([], ball)
    world.last_flick_team, world._shot_start_x, world._goal_this_flick = P.HOME, 0.9, inside
    world.possession, world.ball_in_net = P.HOME, P.AWAY if inside else None
    while not world.run_until_settled():
        pass
    ex, ey = world.ball.position.x * 1200 - 1200, world.ball.position.y * 800 - 400
    stop = reference(x, y, vx, vy)
    if stop is None:
        return None
    rx, ry = stop
    return hypot(ex - rx, ey - ry), seed, round(ex, 2), round(ey, 2), round(rx, 2), round(ry, 2), world.home_score, world.possession == P.AWAY


if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[2])) as pool:
        rows = sorted((r for r in pool.map(one, range(int(sys.argv[1])), chunksize=20) if r), key=lambda r: -r[0])
    print(len(rows), "shots compared; difference in mm: middle", round(rows[len(rows) // 2][0], 5), "| 99% within", round(rows[len(rows) // 100][0], 4), "| largest", round(rows[0][0], 3))
    print("goals", sum(r[6] for r in rows), "| possession changed", sum(r[7] for r in rows))
    for r in rows[:6]:
        print("  ", r)
