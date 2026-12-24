"""Play full matches in either version of the simulator, measured the same way (phase 7).

Usage, from the main folder:
    python offshoot/prototype/compare_versions.py play FOLDER OUT.jsonl FIRST COUNT JOBS [HALF_SECONDS]
    python offshoot/prototype/compare_versions.py show OUT.jsonl [OUT2.jsonl ...]

FOLDER is ``.`` for the original or ``offshoot``. ``play`` adds one line per 30-minute match
to OUT (the harness settings, 15-minute halves unless HALF_SECONDS says otherwise). It only reads the simulator, so the original
stays as it is. ``show`` prints the totals, one column per file. Allow about two minutes a
match for each job in the original, and under a minute in the offshoot.
"""
import json
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare_ball import middle, quiet_worker


def one(job):
    """Play one full match and return its score, events, timings and folder."""
    root, seed, half_seconds = job
    # ``compare_ball`` puts the offshoot on the path, so the chosen version goes first.
    sys.path.insert(0, root)
    import sim_match_harness as H

    assert Path(H.__file__).resolve().parent == Path(root), H.__file__
    match = H.build_match(seed, H.MatchSettings(half_seconds=half_seconds))
    log, started, before, speed = [], time.perf_counter(), match.world.ball.position, 0.0
    flick = None
    while match.phase != "full_time":
        events = match.update(1 / 60)
        ball = match.world.ball.position
        moved = (((ball.x - before.x) * 1200) ** 2 + ((ball.y - before.y) * 800) ** 2) ** 0.5
        reset = any(event.kind == "kick_off" for event in events)
        if flick is not None and not reset:
            flick[7] += moved
        for event in events:
            at, turn = round((event.half - 1) * half_seconds + event.clock_seconds, 1), event.turn
            if turn is not None and turn.kind == "flick":
                home = turn.team == "home"
                behind = sum(
                    (p.position.x > ball.x) if home else (p.position.x < ball.x)
                    for p in match.world.pieces
                    if p.kind == "piece" and p.movable and p.team != turn.team
                )
                out = round(1200 * (1 - ball.x if home else ball.x))
                flick = ["flick", at, turn.team, turn.plan.action, round(turn.plan.strength, 2),
                         out, behind, 0.0, turn.piece_id]
                log.append(flick)
            elif turn is not None and turn.kind == "possession_lost":
                log.append(["lost", at, turn.team, turn.reason])
            elif turn is not None and turn.kind in ("dummy_flick", "block_illegal"):
                log.append([turn.kind, at, turn.team])
            elif event.kind == "kick_off":
                log.append(["kick_off", at, event.team])
            elif event.kind == "goal":
                # The ball's speed over the last frame before it crossed the line.
                log.append(["goal", at, event.team, match.goals[-1].own_goal,
                            flick[5], flick[6], round((speed or moved) * 60)])
        before, speed = ball, 0.0 if reset else moved
    for event in log:
        if event[0] == "flick":
            event[7] = round(event[7])
    stats = match.controller.decision_stats
    return {"seed": seed, "score": [match.home_score, match.away_score], "log": log,
            "seconds": round(time.perf_counter() - started, 1),
            "ms": [round(1000 * s) for s in stats.durations_seconds]}


def show(paths):
    """Print the totals for each file side by side."""
    table = []
    for path in paths:
        rows = [json.loads(line) for line in open(path, encoding="utf-8")]
        n = len(rows)
        totals = [sum(row["score"]) for row in rows]
        mean = sum(totals) / n
        luck = (sum((t - mean) ** 2 for t in totals) / max(1, n - 1) / n) ** 0.5
        events = [event for row in rows for event in row["log"]]
        lost = Counter(e[3] for e in events if e[0] == "lost")
        flicks = [e for e in events if e[0] == "flick"]
        goals = [e for e in events if e[0] == "goal" and not e[3]]
        column = {"matches": n, "goals a match": f"{mean:.1f}", "give or take": f"{luck:.1f}",
                  "fewest / most": f"{min(totals)} / {max(totals)}",
                  "matches with 2 to 8": sum(2 <= t <= 8 for t in totals),
                  "matches over 8": sum(t > 8 for t in totals),
                  "decided by one or level": sum(abs(a - b) <= 1 for a, b in (r["score"] for r in rows)),
                  "own goals, all": sum(e[0] == "goal" and e[3] for e in events)}
        for reason in ("save", "opponent_contact", "missed_flick", "stuck", "possession_transfer"):
            column[reason + " a match"] = f"{lost[reason] / n:.1f}"
        fouls = sum(lost[r] for r in ("illegal_contact", "teammate_contact", "smashing"))
        column["fouls a match"] = f"{fouls / n:.1f}"
        column["flicks a match"] = f"{len(flicks) / n:.0f}"
        column["planned shots a match"] = f"{sum(e[3] == 'shot' for e in flicks) / n:.1f}"
        column["passes and setups"] = f"{sum(e[3] in ('pass', 'setup') for e in flicks) / len(flicks):.0%}"
        run = worst = 0
        third = 0
        for row in rows:
            run, pieces = 0, []
            for event in row["log"]:
                if event[0] == "lost":
                    run = run + 1 if event[3] == "stuck" else 0
                    worst = max(worst, run)
                if event[0] in ("lost", "goal", "kick_off"):
                    pieces = []
                if event[0] == "flick":
                    # A jam is a run of stuck attacks in which nobody plays the ball.
                    run = 0
                if event[0] == "flick" and len(event) > 8:
                    pieces.append(event[8])
                    third += len(pieces) > 2 and len(set(pieces[-3:])) == 1
        column["stuck in a row, most"] = worst
        if len(flicks[0]) > 8:
            column["third touch in a row"] = f"{third / len(flicks):.0%}"
            for kind in ("dummy_flick", "block_illegal"):
                column[kind + " a match"] = f"{sum(e[0] == kind for e in events) / n:.1f}"
            rolls = [e[7] for e in flicks]
            column["ball rolls, middle mm"] = middle(rolls, 0.5)
            column["ball rolls, 90% under mm"] = middle(rolls, 0.9)
            speeds = [e[6] for e in goals]
            column["goal speed, middle mm/s"] = middle(speeds, 0.5)
            column["goals under 400 mm/s"] = f"{sum(s < 400 for s in speeds) / len(speeds):.0%}"
            outs = [e[4] for e in goals]
        else:
            outs = [e[6] for e in goals]
        for low, high in ((0, 100), (100, 200), (200, 281)):
            column[f"goals from {low} to {min(high, 280)} mm"] = f"{sum(low <= o < high for o in outs) / len(outs):.0%}"
        if "seconds" in rows[0]:
            column["seconds a match, one job"] = f"{sum(row['seconds'] for row in rows) / n:.0f}"
            waits = [ms for row in rows for ms in row["ms"]]
            column["decision, average ms"] = round(sum(waits) / len(waits))
            column["decision, 95% under ms"] = middle(waits, 0.95)
        table.append(column)
    print(f"{'':28}" + "".join(f"{Path(path).stem:>14}" for path in paths))
    for name in dict.fromkeys(name for column in table for name in column):
        print(f"{name:28}" + "".join(f"{str(column.get(name, '-')):>14}" for column in table))


if __name__ == "__main__":
    if sys.argv[1] == "show":
        show(sys.argv[2:])
    else:
        folder, name, first, count, jobs = sys.argv[2:7]
        root = str(Path(folder).resolve())
        half = float(sys.argv[7]) if len(sys.argv) > 7 else 900.0
        work = [(root, seed, half) for seed in range(int(first), int(first) + int(count))]
        with ProcessPoolExecutor(int(jobs), initializer=quiet_worker) as pool, open(name, "a", encoding="utf-8") as out:
            for row in pool.map(one, work):
                out.write(json.dumps(row) + "\n")
                out.flush()
