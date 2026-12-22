"""Compare the offshoot engine with reference runs. 

Usage: python check_engine.py OFFSHOOT_FOLDER ref.json [ref2.json ...]   (ref files from check_reference.py)
"""
import sys, json, time, statistics as st
from math import hypot
sys.path.insert(0, sys.argv[1])
import sim_physics as p
from sim_physics import Body, PhysicsWorld, Vector2
def mk(d): return Body(d["id"],Vector2(d["x"],d["y"]),d["r"],d["m"],team=d["team"],velocity=Vector2(d["vx"],d["vy"]),movable=d["mov"],kind=d["kind"],friction_mm_s2=d["fr"],half_length_mm=d["hx"],half_width_mm=d["hy"])
def world(s):
    w=PhysicsWorld([mk(b) for b in s["pieces"]],mk(s["ball"])); w.possession=s["poss"]; w.last_flick_team=s["last"]; w._shot_start_x=s["shot"]; w.ball_in_net=s["net"]; return w
rows=[r for f in sys.argv[2:] for r in json.load(open(f))]
worlds=[world(r["start"]) for r in rows]
t0=time.perf_counter(); settled=[w.run_until_settled() for w in worlds]; dt=time.perf_counter()-t0
ball=[];piece=[];bad=[]
for i,(r,w) in enumerate(zip(rows,worlds)):
    g=w.last_goal.scoring_team if w.last_goal else None
    d=hypot(w.ball.position.x*1200-r["end"]["ball"][0],w.ball.position.y*800-r["end"]["ball"][1])
    q=max(hypot(b.position.x*1200-r["end"][b.body_id][0],b.position.y*800-r["end"][b.body_id][1]) for b in w.pieces)
    why=[]
    if g!=r["goal"]: why.append(f"goal {r['goal']}->{g}")
    if g is None and r["goal"] is None:
        ball.append(d); piece.append(q)
        if d>5 or q>5: why.append(f"ball {d:.1f} piece {q:.1f}")
        if w.possession!=r["poss"]: why.append(f"poss {r['poss']}->{w.possession}")
        if w.ball_in_net!=r["net"]: why.append(f"net {r['net']}->{w.ball_in_net}")
    if why: bad.append((i,"; ".join(why)))
q=lambda a,f: sorted(a)[min(len(a)-1,int(f*len(a)))]
print(f"{len(rows)} flicks, {dt/len(rows)*1000:.3f} ms each; all settled or goal: {sum(settled)} settled, {sum(1 for w in worlds if w.last_goal)} goals")
for n,a in (("ball end",ball),("worst piece end",piece)): print(f"{n}: median {st.median(a):.4f} p90 {q(a,.9):.3f} p95 {q(a,.95):.2f} max {max(a):.1f} mm; >1 mm {sum(x>1 for x in a)}, >5 mm {sum(x>5 for x in a)}, >20 mm {sum(x>20 for x in a)}")
print("disagreements:",len(bad)); [print("  ",*b) for b in bad[:40]]
