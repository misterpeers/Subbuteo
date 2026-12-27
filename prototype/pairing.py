"""Play one set of ratings against another, both ways round, and see who comes out better.

Usage:
    python pairing.py play OUT.jsonl RATINGS_A RATINGS_B FIRST COUNT JOBS [HALF_MINUTES [module.NAME=VALUE,...]]
    python pairing.py show OUT.jsonl [OUT2.jsonl ...]

RATINGS are as for ``--home`` in the match view: ``80``, or ``attack=80,defence=30``. Each
seed is played twice, once with A at home and once with A away, so an advantage to either
side cancels out. ``show`` gives A's share of the points (a draw counts half), the average
winning margin with its luck, and what happened at each end. It also shows whether play
looks right: the slowest goals (a typical one crosses at about 840 mm/s; one struck at full
strength may be slow), and the most stuck attacks in a row with nobody playing the ball,
which is a jam if it is more than a few. The default is full 15-minute
halves, about 25 seconds a match for each job; short halves understate scoring.
"""
import ast
import importlib
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare_ball import quiet_worker


def one(job):
    """Play one match; return A's and B's goals and how each one's attacks ended."""
    a, b, seed, a_home, half_minutes, spec = job
    import sim_match_harness as H
    from sim_traits import parse_ratings

    for item in filter(None, spec.split(",")):
        name, value = item.split("=")
        module, attribute = name.rsplit(".", 1)
        module = importlib.import_module(module)
        assert hasattr(module, attribute), name
        setattr(module, attribute, ast.literal_eval(value))
    home, away = (a, b) if a_home else (b, a)
    match = H.build_match(seed, H.MatchSettings(
        half_seconds=60.0 * half_minutes,
        home_ratings=parse_ratings(home), away_ratings=parse_ratings(away)))
    name = {"home": "A" if a_home else "B", "away": "B" if a_home else "A"}
    ends, goals = {"A": Counter(), "B": Counter()}, []
    strength, idle, jam = None, 0, (0, "")
    while match.phase != "full_time":
        for event in match.update(1 / 60):
            turn = event.turn
            at = int((event.half - 1) * match.half_seconds + event.clock_seconds)
            at = f"{at // 60:02d}:{at % 60:02d}"
            if turn is not None and turn.kind == "flick":
                strength, idle = round(turn.plan.strength, 2), 0
                if turn.plan.action == "shot":
                    ends[name[turn.team]]["shot"] += 1
            if turn is not None and turn.kind == "possession_lost":
                ends[name[turn.team]][turn.reason] += 1
                idle = idle + 1 if turn.reason == "stuck" else 0
                jam = max(jam, (idle, at))
            if event.kind == "goal":
                own = match.goals[-1].own_goal
                speed = round(match.world.last_goal.speed_mm_s)
                goals.append([at, name[event.team], own, speed, strength])
    score = {"home": match.home_score, "away": match.away_score}
    return {"a": a, "b": b, "seed": seed, "a_home": a_home, "half_minutes": half_minutes, "spec": spec,
            "score": [score["home" if a_home else "away"], score["away" if a_home else "home"]],
            "goals": goals, "ends": ends, "jam": jam}


def show(path):
    """Print the totals for one file."""
    rows = [json.loads(line) for line in open(path, encoding="utf-8")]
    n = len(rows)
    margins = [a - b for a, b in (row["score"] for row in rows)]
    mean = sum(margins) / n
    # The two matches of a seed share their luck, so they count as one.
    seeds = [[m for m, row in zip(margins, rows) if row["seed"] == s] for s in {row["seed"] for row in rows}]
    pairs = [sum(pair) / len(pair) for pair in seeds]
    luck = (sum((p - mean) ** 2 for p in pairs) / max(1, len(pairs) - 1) / len(pairs)) ** 0.5
    wins, draws = sum(m > 0 for m in margins), sum(m == 0 for m in margins)
    print(f"{path}: A = {rows[0]['a']}, B = {rows[0]['b']}, {n} matches, {rows[0]['half_minutes']:g}-minute halves {rows[0].get('spec', '')}")
    print(f"  A won {wins}, drew {draws}, lost {n - wins - draws}: {100 * (wins + draws / 2) / n:.0f}% of the points; "
          f"margin {mean:+.2f} goals (give or take {luck:.2f})")
    for index, name in enumerate("AB"):
        ends = Counter()
        for row in rows:
            ends.update(row["ends"][name])
        print(f"  {name}: {sum(row['score'][index] for row in rows) / n:.2f} goals a match;",
              ", ".join(f"{key} {value / n:.1f}" for key, value in ends.most_common()))
    if "jam" in rows[0]:
        speeds = sorted((g[3], r["seed"], "h" if r["a_home"] else "a", g[0], g[4]) for r in rows for g in r["goals"] if not g[2])
        if speeds:
            print(f"  goals cross the line at {speeds[len(speeds) // 2][0]} mm/s (middle one); slowest (speed, seed, time, strength):",
                  ", ".join(f"{v} {s}{side} {at} {hit}" for v, s, side, at, hit in speeds[:3]))
        most, at, seed, side = max((*r["jam"], r["seed"], "h" if r["a_home"] else "a") for r in rows)
        print(f"  most stuck attacks in a row with nobody playing the ball: {most} (seed {seed}{side}, {at})")
    print("  A's scores:", " ".join(f"{r['seed']}{'h' if r['a_home'] else 'a'}:{r['score'][0]}-{r['score'][1]}" for r in rows))


if __name__ == "__main__":
    if sys.argv[1] == "show":
        for name in sys.argv[2:]:
            show(name)
    else:
        a, b = sys.argv[3:5]
        first, count, jobs = map(int, sys.argv[5:8])
        half = float(sys.argv[8]) if len(sys.argv) > 8 else 15.0
        spec = sys.argv[9] if len(sys.argv) > 9 else ""
        work = [(a, b, seed, a_home, half, spec) for seed in range(first, first + count) for a_home in (True, False)]
        with ProcessPoolExecutor(jobs, initializer=quiet_worker) as pool, open(sys.argv[2], "a", encoding="utf-8") as out:
            for row in pool.map(one, work):
                out.write(json.dumps(row) + "\n")
                out.flush()
