"""Prototype: record every attacking decision of some harness matches.

Writes the boards the other prototypes read (557 for seeds 0 to 7)::

    python proto_boards.py PROJECT_FOLDER DATA_FOLDER/boards.pkl FIRST_SEED COUNT
"""
import sys, pickle
sys.path.insert(0, sys.argv[1])
import sim_turns, sim_match_harness as h
from sim_match import play_match
orig=sim_turns._decide_attack
rows=[]; cur=[0]
def wrap(world, team, tc, obs, stops, ko, *a, **k):
    """Plan as usual and keep a copy of the board and the choice."""
    r=orig(world, team, tc, obs, stops, ko, *a, **k)
    if r.plan is not None:
        rows.append((cur[0], world.clone(), team, dict(tc), list(stops), ko, r.plan, r.source))
    return r
sim_turns._decide_attack=wrap
for s in range(int(sys.argv[3]), int(sys.argv[3])+int(sys.argv[4])):
    cur[0]=s; play_match(h.build_match(s, h.MatchSettings()))
pickle.dump(rows, open(sys.argv[2],"wb")); print(len(rows))
