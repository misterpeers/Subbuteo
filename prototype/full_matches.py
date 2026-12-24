"""Play full 30-minute matches: goals a match, and how they came about.

Usage:
    python full_matches.py play OUT.jsonl FIRST COUNT JOBS [module.NAME=VALUE,...]
    python full_matches.py show OUT.jsonl [OUT2.jsonl ...]

Two-minute halves (``compare_ball.py``) are quicker, but understate scoring: every half
starts from two spread-out lines, and goals are rarer in the first minute after a
kick-off. So confirm any change to attack or defence here. Allow about 25 seconds a match
for each job. ``show`` also counts the defending pieces behind the ball for each flick in
the shooting area, and each goal.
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
    """Play one full match and return its score, flicks, goals and lost balls."""
    seed, spec = job
    import sim_match_harness as H

    for item in filter(None, spec.split(",")):
        name, value = item.split("=")
        module, attribute = name.rsplit(".", 1)
        module = importlib.import_module(module)
        assert hasattr(module, attribute), name
        setattr(module, attribute, ast.literal_eval(value))
    match = H.build_match(seed, H.MatchSettings(half_seconds=900.0))
    log, last = [], None
    while match.phase != "full_time":
        for event in match.update(1 / 60):
            at, turn = round((event.half - 1) * 900 + event.clock_seconds, 1), event.turn
            if event.kind == "kick_off":
                log.append(("kick_off", at, event.team))
            if turn is not None and turn.kind == "flick":
                x, home = match.world.ball.position.x, turn.team == "home"
                behind = sum(
                    (p.position.x > x) if home else (p.position.x < x)
                    for p in match.world.pieces
                    if p.kind == "piece" and p.movable and p.team != turn.team
                )
                out = round(1200 * (1 - x if home else x))
                last = (turn.plan.action, round(turn.plan.strength, 2), out, behind)
                log.append(("flick", at, turn.team, *last))
            if turn is not None and turn.kind == "possession_lost":
                log.append(("lost", at, turn.team, turn.reason))
            if event.kind == "goal":
                log.append(("goal", at, event.team, match.goals[-1].own_goal, *last))
    return {"seed": seed, "score": [match.home_score, match.away_score], "log": log}


def show(path):
    """Print the totals for one file."""
    rows = [json.loads(line) for line in open(path, encoding="utf-8")]
    n = len(rows)
    totals = [sum(row["score"]) for row in rows]
    mean = sum(totals) / n
    luck = (sum((t - mean) ** 2 for t in totals) / max(1, n - 1) / n) ** 0.5
    events = [event for row in rows for event in row["log"]]
    print(f"{path}: {n} matches, {mean:.1f} goals each (give or take {luck:.1f}), "
          f"from {min(totals)} to {max(totals)}; over 8 in {sum(t > 8 for t in totals)}")
    print("  scores:", " ".join("-".join(map(str, row["score"])) for row in rows))
    print("  lost balls a match:", {k: round(v / n, 1) for k, v in Counter(e[3] for e in events if e[0] == "lost").most_common()})
    stuck = sorted(((sum(e[0] == "lost" and e[3] == "stuck" for e in row["log"]), row["seed"]) for row in rows), reverse=True)
    print("  most stuck attacks (count, seed):", stuck[:3])
    flicks = Counter(e[6] for e in events if e[0] == "flick" and e[5] < 280)
    goals = Counter(e[7] for e in events if e[0] == "goal" and not e[3])
    print("  defenders behind the ball -> goals / flicks in the area:", {k: f"{goals[k]}/{flicks[k]}" for k in sorted(flicks)})


if __name__ == "__main__":
    if sys.argv[1] == "show":
        for name in sys.argv[2:]:
            show(name)
    else:
        first, count, jobs = map(int, sys.argv[3:6])
        settings = sys.argv[6] if len(sys.argv) > 6 else ""
        with ProcessPoolExecutor(jobs, initializer=quiet_worker) as pool, open(sys.argv[2], "a", encoding="utf-8") as out:
            for row in pool.map(one, [(seed, settings) for seed in range(first, first + count)]):
                out.write(json.dumps(row) + "\n")
                out.flush()
