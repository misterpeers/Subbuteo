"""Prototype: find scoring chances the AI did not take.

For each recorded board with the ball in the shooting area, estimates the best
chance of scoring of any legal shot, with real flick error, and compares it
with what the AI chose. Run ``proto_boards.py`` first::

    python proto_chances.py PROJECT_FOLDER DATA_FOLDER
"""
import sys,pickle,time,statistics as st
from random import Random
from math import *
import proto_event_sim as e
from sim_physics import *; from sim_variation import *
rows=pickle.load(open(sys.argv[2]+"/boards.pkl","rb")); rng=Random(7); V=EQUAL_PLAYER_VARIATION
def shoot(w,pid,ang,strength,team):
    """Return whether one flick scores, touching the ball first."""
    bs=e.load(w); m=next(b for b in bs if b.id==pid); m.vx=1200*strength*cos(ang); m.vy=1200*strength*sin(ang)
    k,g,c=e.run(bs)
    first=next((x for x in c if pid in x),None)
    return g is not None and first is not None and "ball" in first and g==(team==HOME)
res=[]
for seed,w,team,tc,stops,ko,plan,src in rows:
    bx=w.ball.position.x; inside=bx>1-280/1200 if team==HOME else bx<280/1200
    if not inside: continue
    best=(0,None,0,None)
    bxm,bym=w.ball.position.x*1200,w.ball.position.y*800
    for pc in w.pieces:
        if pc.team!=team or pc.kind!="piece" or tc.get(pc.body_id,0)>=3: continue
        dx,dy=bxm-pc.position.x*1200,bym-pc.position.y*800; d=hypot(dx,dy)
        if d>610 or (dx if team==HOME else -dx)<-15: continue
        base=atan2(dy,dx); f=close_range_aim_factor(V,d); need=sqrt(2400*max(0,d-20.25))/1200
        hits=[]
        for off in range(-19,20):
            for s in (0.4,0.6,0.8,1.0):
                if s<=need: continue
                a=base+asin(max(-1,min(1,off/d)))
                if shoot(w,pc.body_id,a,s,team): hits.append((a,s))
        rng2=Random(1); rng2.shuffle(hits)
        for a,s in hits[:25]:
            g=0
            for _ in range(20):
                er=draw_flick_error(V,rng); g+=shoot(w,pc.body_id,a+radians(er.aim_deg*f),min(1,s*er.strength_factor),team)
            if g/20>best[0]: best=(g/20,pc.body_id,s,(a,s))
    if best[1]:
        g=0; pid=best[1]; a,s=best[3]; pc=next(b for b in w.pieces if b.body_id==pid); f=close_range_aim_factor(V,hypot(bxm-pc.position.x*1200,bym-pc.position.y*800))
        for _ in range(100):
            er=draw_flick_error(V,rng); g+=shoot(w,pid,a+radians(er.aim_deg*f),min(1,s*er.strength_factor),team)
        best=(g/100,)+best[1:]
    res.append((best[0],plan.action,src,seed,tc.get(plan.flicking_piece_id,0)))
n=len(res); print("decisions in the shooting area:",n)
for lo in (0.25,0.5,0.75): print(f"a shot with >= {lo:.0%} real chance existed: {sum(r[0]>=lo for r in res)}; AI shot in {sum(r[0]>=lo and r[1]=='shot' for r in res)} of them")
print("AI shots:",sum(r[1]=="shot" for r in res)); print("no scoring shot at all:",sum(r[0]==0 for r in res))
