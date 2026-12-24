"""How fast the ball crosses the line for each goal, so that no change brings trickling goals back.

Usage:
    python goal_speeds.py FIRST COUNT JOBS [module.NAME=VALUE,...]

Plays the harness match (2-minute halves) for each seed. A typical goal crosses at about
800 mm/s. The slowest are listed with the seed, the time, the team, the speed, and the
flick's kind and strength.
"""
import ast
import importlib
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare_ball import quiet_worker


def one(job):
    """Play one match and return a row for each goal that is not an own goal."""
    seed, spec = job
    import sim_match_harness as H

    for item in filter(None, spec.split(",")):
        name, value = item.split("=")
        module, attribute = name.rsplit(".", 1)
        setattr(importlib.import_module(module), attribute, ast.literal_eval(value))
    match = H.build_match(seed, H.MatchSettings())
    rows, last = [], None
    while match.phase != "full_time":
        for event in match.update(1 / 60):
            if event.turn is not None and event.turn.kind == "flick":
                last = (event.turn.plan.action, round(event.turn.plan.strength, 2))
            if event.kind == "goal" and not match.goals[-1].own_goal:
                at = int((event.half - 1) * match.half_seconds + event.clock_seconds)
                speed = round(match.world.last_goal.speed_mm_s)
                rows.append((seed, f"{at // 60:02d}:{at % 60:02d}", event.team, speed, *last))
    return rows


if __name__ == "__main__":
    first, count, jobs = map(int, sys.argv[1:4])
    settings = sys.argv[4] if len(sys.argv) > 4 else ""
    with ProcessPoolExecutor(jobs, initializer=quiet_worker) as pool:
        seeds = [(seed, settings) for seed in range(first, first + count)]
        rows = [row for match in pool.map(one, seeds) for row in match]
    speeds = sorted(row[3] for row in rows)
    print(f"{len(speeds)} goals; middle speed {speeds[len(speeds) // 2] if speeds else 0} mm/s; "
          f"under 400: {sum(s < 400 for s in speeds)}, under 200: {sum(s < 200 for s in speeds)}")
    for row in sorted(rows, key=lambda row: row[3])[:6]:
        print("  slowest:", *row)
