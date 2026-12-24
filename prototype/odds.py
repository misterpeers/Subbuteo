"""How often do the AI's flicks work once real flick error is added? (Phase 5)

Usage:
    python odds.py play OUT.jsonl FIRST COUNT JOBS [SAMPLES]
    python odds.py show OUT.jsonl

``play`` runs harness matches unchanged. For every attacking decision it takes the
chosen flick, and every other flick the AI tried that keeps the ball or scores
with perfect aim, and plays each SAMPLES times (default 24) with an error drawn
as for a real flick. With the ball in the shooting area it also tries every shot,
including those planned as if the goalkeeper were not there. The defender's reply
is not included. The best of the other flicks is measured again with fresh tries,
because the luckiest of many estimates looks better than it is. ``show`` prints the
summary.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from compare_ball import quiet_worker  # noqa: E402


def one(job):
    """Play one match and return a dictionary for each attacking decision."""
    seed, samples = job
    import sim_ai_verify as V, sim_match_harness as H, sim_turns as T
    from sim_ai_brain import opposing_piece_circles, plan_team_flick_candidates
    from sim_ai_flick import distance_between_mm
    from sim_physics import attack_direction
    from sim_variation import (
        EQUAL_PLAYER_VARIATION, apply_flick_error, close_range_aim_factor, draw_flick_error)

    rows, tried, rng = [], [], Random(f"odds:{seed}")
    simulate, decide = V._simulate_candidate, T._decide_attack

    def odds(world, plan, touches):
        """Return the shares of tries that keep the ball or score, and that score."""
        piece = next(p for p in world.pieces if p.body_id == plan.flicking_piece_id)
        near = close_range_aim_factor(
            EQUAL_PLAYER_VARIATION, distance_between_mm(piece.position, world.ball.position))
        works = goals = 0
        for _ in range(samples):
            error = draw_flick_error(EQUAL_PLAYER_VARIATION, rng)
            error = replace(error, aim_deg=error.aim_deg * near)
            aim, strength = apply_flick_error(piece.position, plan.piece_target, plan.strength, error)
            result, _ = V._run_flick(
                world, piece.body_id, aim, strength, touches, is_shot=plan.action == "shot")
            goals += result.goal
            works += result.goal or (result.keeps_possession and result.next_contact_available)
        return works / samples, goals / samples

    def noted(world, plan, touches, checker):
        outcome = simulate(world, plan, touches, checker)
        tried.append((world, plan, outcome))
        return outcome

    def decided(world, team, touches, *rest):
        tried.clear()
        decision = decide(world, team, touches, *rest)
        plan = decision.plan
        if plan is None or plan.flicking_piece_id is None:
            return decision
        usable = [p for w, p, o in tried if w is world and p != plan
                  and (o.goal or (o.keeps_possession and o.next_contact_available))]
        works, goals = odds(world, plan, touches)
        others = [(*odds(world, p, touches), p) for p in usable]

        def again(options, index, own):
            """Return the best option's share from fresh tries, or the chosen flick's own."""
            best = max(options, key=lambda o: o[index], default=None)
            return own if best is None or best[index] <= own else odds(world, best[2], touches)[index]

        row = {"seed": seed, "source": decision.source, "action": plan.action, "works": works,
               "goals": goals, "strength": plan.strength, "others": len(others),
               "best_works": again(others, 0, works),
               "area": V._in_shooting_area(world.ball.position, team)}
        if row["area"]:
            free = plan_team_flick_candidates(
                [(p.body_id, p.position, touches.get(p.body_id, 0)) for p in world.pieces
                 if p.team == team and p.movable and p.kind == "piece" and touches.get(p.body_id, 0) < 3],
                world.ball.position, opposing_piece_circles(world.pieces, team),
                attack_direction=attack_direction(team))
            shots = V._with_strong_shots([p for p in free if p.action == "shot"])
            row["shots"] = len(shots)
            row["best_goal"] = again([*others, *((*odds(world, p, touches), p) for p in shots)], 1, goals)
        rows.append(row)
        return decision

    V._simulate_candidate, T._decide_attack = noted, decided
    try:
        result = H.run_match(seed, H.MatchSettings())
    finally:
        V._simulate_candidate, T._decide_attack = simulate, decide
    return seed, [result.home_score, result.away_score], rows


def show(path):
    """Print the summary of a results file."""
    rows = [json.loads(line) for line in open(path, encoding="utf-8")]
    mean = lambda values: sum(values) / len(values) if values else float("nan")
    print(f"{len(rows)} decisions")
    for name, pick in (
        ("planned", lambda r: r["source"] == "planned"), ("  advance", lambda r: r["source"] == "planned" and r["action"] == "advance"),
        ("  pass", lambda r: r["source"] == "planned" and r["action"] == "pass"), ("  setup", lambda r: r["source"] == "planned" and r["action"] == "setup"),
        ("  shot (keeps or scores)", lambda r: r["source"] == "planned" and r["action"] == "shot"),
        ("exploratory", lambda r: r["source"] == "sampled"), ("last resort", lambda r: r["source"] == "last_resort")):
        some = [r for r in rows if pick(r)]
        print(f"{name:26s} {len(some):5d}  works {mean([r['works'] for r in some]):4.0%}  under half {mean([r['works'] < .5 for r in some]):4.0%}"
              f"  best on offer {mean([r['best_works'] for r in some]):4.0%}  scores {mean([r['goals'] for r in some]):4.0%}")
    risky = [r for r in rows if r["source"] in ("planned", "sampled") and r["works"] < .75 and r["action"] != "shot"]
    print(f"chosen flick (not a shot) works under 75%: {len(risky)}; of those, another tried flick works 90% or more: {sum(r['best_works'] >= .9 for r in risky)}")
    area = [r for r in rows if r["area"]]
    print(f"ball in the shooting area: {len(area)} decisions; shot {sum(r['action'] == 'shot' for r in area)}; no shot to try {sum(r['shots'] == 0 for r in area)}")
    for least in (.25, .5, .75):
        some = [r for r in area if r["best_goal"] >= least]
        print(f"  a shot scoring {least:.0%} or more existed in {len(some)}; the AI's flick scored that often in {sum(r['goals'] >= least for r in some)}, any shot taken in {sum(r['action'] == 'shot' for r in some)}")


if __name__ == "__main__":
    if sys.argv[1] == "show":
        show(sys.argv[2])
    else:
        out, first, count, jobs = sys.argv[2], *map(int, sys.argv[3:6])
        samples = int(sys.argv[6]) if len(sys.argv) > 6 else 24
        with ProcessPoolExecutor(jobs, initializer=quiet_worker) as pool, open(out, "w", encoding="utf-8") as file:
            for seed, score, rows in pool.map(one, [(s, samples) for s in range(first, first + count)]):
                print(seed, *score, len(rows), flush=True)
                file.writelines(json.dumps(row) + "\n" for row in rows)
