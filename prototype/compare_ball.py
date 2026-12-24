"""Compare ball frictions over whole matches: totals, and how the ball looks in play.

Usage:
    python compare_ball.py play OUT.jsonl FRICTIONS FIRST COUNT JOBS [module.NAME=VALUE,...]
    python compare_ball.py show OUT.jsonl [OUT2.jsonl ...]

``play`` runs the harness match for every seed and friction (for example
``600,450,270``) over one pool of processes and adds one line per match to OUT.
``show`` totals the lines, one column per friction. Results do not depend on
the number of jobs.
"""
import ast
import importlib
import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def quiet_worker():
    """Lower this worker's priority on Windows, so other programs stay responsive."""
    if sys.platform == "win32":
        import ctypes

        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass(ctypes.c_void_p(kernel.GetCurrentProcess()), 0x4000)


def one(job):
    """Play one match and return its totals, flicks and goals as a dictionary."""
    friction, seed, spec = job
    import sim_match as X, sim_match_harness as H, sim_motion as M

    for name in ("sim_physics", "sim_ai_brain", "sim_match"):
        importlib.import_module(name).BALL_FRICTION_MM_S2 = friction
    for item in filter(None, spec.split(",")):
        name, value = item.split("=")
        module, attribute = name.rsplit(".", 1)
        module = importlib.import_module(module)
        assert hasattr(module, attribute), name
        setattr(module, attribute, ast.literal_eval(value))

    flicks, goals, live = [], [], {}
    update, solo = X.Match.update, M.Motion._solo

    def counted_solo(self, mover, detail):
        ball = mover.pocket is not None and mover.pocket.is_goal
        if ball and live.get("world") is not None and live["world"]._motion is self:
            if detail in ("low_y", "high_y", M.LEFT, M.RIGHT) and flicks:
                flicks[-1]["walls"] += 1
            if detail in ("post", "side") and flicks and 0.0 < mover.x < 1200.0:
                flicks[-1]["posts"] += 1
        return solo(self, mover, detail)

    def followed_update(self, *args, **kwargs):
        live["world"] = self.world
        before = self.world.ball.position
        spots = {p.body_id: p.position for p in self.world.pieces}
        events = update(self, *args, **kwargs)
        for event in events:
            if event.kind == "goal":
                x = flicks[-1]["x"]
                goals.append({
                    "at": round((event.half - 1) * self.half_seconds + event.clock_seconds, 1),
                    "team": event.team, "own": self.goals[-1].own_goal,
                    "out": round(1200 - x if event.team == "home" else x),
                    "walls": flicks[-1]["walls"], "posts": flicks[-1]["posts"],
                })
            turn = event.turn
            if turn is not None and turn.kind == "flick":
                spot = spots[turn.piece_id]
                gap = (((spot.x - before.x) * 1200) ** 2 + ((spot.y - before.y) * 800) ** 2) ** 0.5 - 20.25
                hit = turn.plan.strength * (turn.error.strength_factor if turn.error else 1.0)
                flicks.append({"gap": gap, "short": (min(hit, 1.0) * 1200) ** 2 < 2400 * gap, "x": before.x * 1200, "strength": turn.plan.strength,
                               "action": turn.plan.action, "path": 0.0, "roll": 0.0, "walls": 0, "posts": 0})
        after = self.world.ball.position
        moved = (((after.x - before.x) * 1200) ** 2 + ((after.y - before.y) * 800) ** 2) ** 0.5
        if flicks and moved > 0.0 and not any(e.kind == "kick_off" for e in events):
            flicks[-1]["path"] += moved
            flicks[-1]["roll"] += 1 / 60
        return events

    X.Match.update, M.Motion._solo = followed_update, counted_solo
    try:
        result = H.run_match(seed, H.MatchSettings())
    finally:
        X.Match.update, M.Motion._solo = update, solo
    return {
        "friction": friction, "spec": spec, "seed": seed, "score": [result.home_score, result.away_score],
        "own": result.own_goals, "ends": result.attack_ends, "flicks": result.flicks,
        "sources": [result.planned_decisions, result.sampled_decisions, result.last_resort_decisions,
                    result.goalkeeper_decisions, result.no_move_decisions],
        "replies": [result.blocks, result.closing_moves, result.illegal_blocks, result.no_moves],
        "dummy": result.dummy_flicks, "ms": 1000 * sum(result.decision_seconds) / len(result.decision_seconds),
        "goals": goals,
        "ball": [[round(f["path"]), round(f["roll"], 2), f["walls"], round(f["strength"], 2), f["action"], round(f["gap"]), int(f["short"]), f["posts"]] for f in flicks],
    }


def middle(values, share):
    """Return the value that ``share`` of the list lies below."""
    return sorted(values)[int(share * (len(values) - 1))] if values else 0


def show(paths):
    """Print the totals, one column per friction (and settings)."""
    groups = defaultdict(dict)
    for path in paths:
        for line in open(path, encoding="utf-8"):
            row = json.loads(line)
            groups[(-row["friction"], row["spec"])][row["seed"]] = row
    table = defaultdict(list)
    marks = {spec: "*" * i for i, spec in enumerate(sorted({key[1] for key in groups}))}
    for spec, mark in marks.items():
        if mark:
            print(f"{mark:3} {spec}")
    for key in sorted(groups):
        rows = list(groups[key].values())
        n = len(rows)
        ends = defaultdict(int)
        for row in rows:
            for name, count in row["ends"].items():
                ends[name] += count
        ball = [b for row in rows for b in row["ball"]]
        goals = [g for row in rows for g in row["goals"] if not g["own"]]
        total = sum(sum(row["score"]) for row in rows)
        add = lambda name, value: table[name].append(value)
        add("ball slows at", f"{-key[0]:.0f}" + marks[key[1]])
        add("matches", n)
        add("goals", total)
        add("own goals", sum(row["own"] for row in rows))
        add("goals per 30 min", f"{total * 7.5 / n:.1f}")
        for name in ("save", "opponent_contact", "missed_flick", "illegal_contact", "teammate_contact", "smashing",
                     "stuck", "possession_transfer", "kick_off", "time_up"):
            add(name, ends[name])
        add("attacks", sum(ends.values()))
        add("flicks per match", f"{sum(row['flicks'] for row in rows) / n:.1f}")
        for i, name in enumerate(("planned", "exploratory", "last resort", "play-out", "no move")):
            add(name, sum(row["sources"][i] for row in rows))
        for i, name in enumerate(("blocks", "closing in", "illegal blocks", "no reply")):
            add(name, sum(row["replies"][i] for row in rows))
        add("planned shots", sum(b[4] == "shot" for b in ball))
        add("too weak to arrive", sum(b[6] for b in ball))
        add("roll, middle mm", middle([b[0] for b in ball], 0.5))
        add("roll, 90% under mm", middle([b[0] for b in ball], 0.9))
        add("roll time, middle s", f"{middle([b[1] for b in ball], 0.5):.2f}")
        add("roll time, 90% under s", f"{middle([b[1] for b in ball], 0.9):.2f}")
        add("rolls over 400 mm", f"{sum(b[0] > 400 for b in ball) / len(ball):.0%}")
        add("flicks hitting a wall", f"{sum(b[2] > 0 for b in ball) / len(ball):.0%}")
        add("two walls or more", f"{sum(b[2] > 1 for b in ball) / len(ball):.0%}")
        add("goals from under 100 mm", sum(g["out"] < 100 for g in goals))
        add("goals from 100 to 200", sum(100 <= g["out"] < 200 for g in goals))
        add("goals from 200 to 280", sum(200 <= g["out"] < 280 for g in goals))
        add("goals off a wall first", sum(g["walls"] > 0 for g in goals))
        add("goals in off a post", sum(g.get("posts", 0) > 0 for g in goals))
        add("flicks meeting a post", sum(b[7] > 0 for b in ball if len(b) > 7))
        add("decision ms", f"{sum(row['ms'] for row in rows) / n:.0f}")
    for name, values in table.items():
        print(f"{name:26}" + "".join(f"{value:>10}" for value in values))


if __name__ == "__main__":
    if sys.argv[1] == "show":
        show(sys.argv[2:])
    else:
        out, frictions, first, count, jobs = sys.argv[2:7]
        spec = sys.argv[7] if len(sys.argv) > 7 else ""
        work = [(float(f), seed, spec) for seed in range(int(first), int(first) + int(count)) for f in frictions.split(",")]
        with ProcessPoolExecutor(int(jobs), initializer=quiet_worker) as pool, open(out, "a", encoding="utf-8") as file:
            for row in pool.map(one, work):
                file.write(json.dumps(row) + "\n")
                file.flush()
        show([out])
