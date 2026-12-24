"""Run recorded flicks through the ORIGINAL physics at a very fine step.

Usage: python check_reference.py ORIGINAL_FOLDER boards.pkl out.json STEPS_PER_SECOND EVERY OFFSET
(boards.pkl from proto_boards.py; 7680 steps per second was used; EVERY and OFFSET split the work, e.g. 4 0 to 4 3)
"""
import sys, pickle, json, time
sys.path.insert(0, sys.argv[1])
import sim_physics as p, sim_ai_verify as v
from sim_ai_flick import flick_toward_target
rows=pickle.load(open(sys.argv[2],"rb"))[int(sys.argv[6])::int(sys.argv[5])]
den=int(sys.argv[4]); p.FIXED_STEP_S=1/den
out=[]
def body(b): return dict(id=b.body_id,x=b.position.x,y=b.position.y,vx=b.velocity.x,vy=b.velocity.y,r=b.radius_mm,m=b.mass,team=b.team,mov=b.movable,kind=b.kind,fr=b.friction_mm_s2,hx=b.half_length_mm,hy=b.half_width_mm)
t0=time.perf_counter()
for r in rows:
    w,plan=r[1].clone(),r[6]
    if plan.flicking_piece_id not in {b.body_id for b in w.pieces}: continue
    flick_toward_target(w,plan.flicking_piece_id,plan.piece_target,plan.strength)
    start=dict(pieces=[body(b) for b in w.pieces],ball=body(w.ball),poss=w.possession,last=w.last_flick_team,shot=w._shot_start_x,net=w.ball_in_net)
    contacts=[]; goal=None
    for _ in range(900):
        w.step(1/60)
        for c in w.contact_log:
            k=(c.first_id,c.second_id)
            if not contacts or contacts[-1][:2]!=list(k): contacts.append([*k,c.time_s])
        if w.last_goal: goal=w.last_goal.scoring_team; break
        if all(b.velocity.length==0 for b in (*w.pieces,w.ball)): break
    out.append(dict(start=start,end={b.body_id:(b.position.x*1200,b.position.y*800) for b in (*w.pieces,w.ball)},goal=goal,poss=w.possession,net=w.ball_in_net,contacts=contacts))
json.dump(out,open(sys.argv[3],"w")); print(len(out),"flicks",round((time.perf_counter()-t0)/len(out)*1000,2),"ms each at 1 /",den)
