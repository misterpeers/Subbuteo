"""Play offshoot harness seeds and list each match's goals, saves and other moments as JSON.

Usage: python offshoot/prototype/seed_catalogue.py FIRST LAST_PLUS_ONE [table]   (for example 0 20)

With ``table`` it prints the totals and rows for AI_SEEDS.md instead of JSON.
"""
import json, sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sim_match import DEFAULT_STEP_SECONDS, play_match
from sim_match_harness import MatchSettings, build_match, run_match
from sim_physics import HOME, AWAY, opposing_team

NAMES = {HOME: "Home", AWAY: "Away"}

def clock(event, half_seconds):
    t = (event.half - 1) * half_seconds + event.clock_seconds
    return f"{int(t // 60):02d}:{int(t % 60):02d}"

def one(seed):
    s = MatchSettings()
    r = run_match(seed, s)
    m = build_match(seed, s)
    events = play_match(m, DEFAULT_STEP_SECONDS)
    hs = s.half_seconds
    goals, saves, other = [], [], []
    for i, e in enumerate(events):
        if e.kind == "goal":
            og = any(g.own_goal for g in m.goals if abs(g.clock_seconds - e.clock_seconds) < 1e-6 and g.half == e.half) if hasattr(m.goals[0], "clock_seconds") else False
            goals.append(f"{clock(e, hs)} {NAMES[e.team]}" + (" (own goal)" if og else ""))
        t = e.turn
        if e.kind != "turn" or t is None:
            continue
        if t.kind == "possession_lost" and t.reason == "save":
            saves.append(f"{clock(e, hs)} {NAMES[opposing_team(t.team)]} keeper")
        elif t.kind in ("goalkeeper_knock", "dummy_flick"):
            other.append(f"{clock(e, hs)} {NAMES[t.team]} goalkeeper plays the ball out ({'knock' if t.kind == 'goalkeeper_knock' else 'dummy flick'})")
        elif t.kind == "block_illegal":
            other.append(f"{clock(e, hs)} illegal block-flick by {NAMES[t.team]}, undone")
        elif t.kind == "possession_lost" and t.reason == "kick_off":
            other.append(f"{clock(e, hs)} {NAMES[t.team]} kick-off falls short")
        elif t.kind == "possession_lost" and t.reason in ("illegal_contact", "teammate_contact", "smashing"):
            other.append(f"{clock(e, hs)} foul by {NAMES[t.team]} ({t.reason.replace('_', ' ')})")
    return dict(seed=seed, score=f"{r.home_score}-{r.away_score}", kick_off=NAMES[r.kick_off_team],
                attacks=sum(r.attack_ends.values()), ends=r.attack_ends, goals=goals, saves=saves, other=other)

def joined(items):
    """Return a list as text: "a", "a and b" or "a, b and c"."""
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def table(rows):
    """Print the totals line and one Markdown row per seed, as AI_SEEDS.md shows them."""
    text = lambda row: " ".join(row["other"])
    goals = [g for row in rows for g in row["goals"]]
    print(f"{len(goals)} goals ({sum('own goal' in g for g in goals)} own), {sum(len(r['saves']) for r in rows)} saves, "
          f"{sum(text(r).count('dummy flick') for r in rows)} dummy flicks, {sum(text(r).count('illegal block') for r in rows)} illegal block-flicks")
    for row in rows:
        notes = []
        for team in NAMES.values():
            times = [o[:5] for o in row["other"] if f"{team} goalkeeper plays" in o]
            if times:
                notes.append(f"{team} dummy flick{'s' if len(times) > 1 else ''} {joined(times)}")
        notes += [o for o in row["other"] if "illegal block-flick" in o or "falls short" in o]
        fouls = [f"by {team} {joined(times)}" for team in NAMES.values()
                 if (times := [o[:5] for o in row["other"] if f"foul by {team}" in o])]
        if fouls:
            many = sum("foul by" in o for o in row["other"]) > 1
            notes.append(("fouls " if many else "foul ") + ", ".join(fouls))
        for name, words, least in (("opponent_contact", "attacks blocked", 4), ("missed_flick", "missed flicks", 3), ("stuck", "stuck attacks", 2)):
            if row["ends"].get(name, 0) >= least:
                notes.append(f"{row['ends'][name]} {words}")
        note = "; ".join(notes)
        print(f"| {row['seed']} | {row['score']} | {row['kick_off']} | {', '.join(row['goals'])} | {', '.join(row['saves'])} | {note[:1].upper() + note[1:]} |")


if __name__ == "__main__":
    seeds = range(int(sys.argv[1]), int(sys.argv[2]))
    with ProcessPoolExecutor(4) as pool:
        out = list(pool.map(one, seeds))
    table(out) if sys.argv[3:] == ["table"] else print(json.dumps(out, indent=1))
