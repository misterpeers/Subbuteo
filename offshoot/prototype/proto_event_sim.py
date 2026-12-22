"""Prototype (2026-12-22): event-driven flick simulation.

Jumps from one contact to the next instead of taking small time steps. Works
in millimetres and seconds. Covers the ball, field pieces, goalkeepers, walls
and the goal mouth; it does NOT cover rebounds inside the net, the dummy
goalkeeper or the possession rules. A starting point for the offshoot's
engine (IMPROVEMENT_PLAN.md), not finished code.

Run ``proto_boards.py`` first, then compare speed and accuracy with::

    python proto_event_sim.py PROJECT_FOLDER DATA_FOLDER
"""
import sys, pickle, time, statistics as st
from math import sqrt, hypot, inf
sys.path.insert(0, sys.argv[1]); S=sys.argv[2]
import sim_physics as p, sim_ai_verify as v
from sim_ai_flick import flick_toward_target, distance_between_mm as D
L,W=1200.0,800.0; EW,EP=p.WALL_RESTITUTION,p.PIECE_RESTITUTION
EPS=1e-7
class B:
    """One body: position, velocity, radius, inverse mass, slowing, shape."""
    __slots__=("id","x","y","vx","vy","r","im","a","ball","rect")
def load(world):
    """Copy a PhysicsWorld's bodies into plain mm bodies, the ball last."""
    out=[]
    for b in (*world.pieces, world.ball):
        o=B(); o.id=b.body_id; o.x=b.position.x*L; o.y=b.position.y*W; o.vx=b.velocity.x; o.vy=b.velocity.y
        o.r=b.radius_mm; o.im=1/b.mass if b.movable else 0.0; o.a=b.friction_mm_s2; o.ball=b is world.ball
        o.rect=(b.half_length_mm,b.half_width_mm) if b.half_length_mm is not None else None
        out.append(o)
    return out
def time_for(dist,speed,a):
    """time to slide `dist` from `speed` with deceleration a, or inf"""
    disc=speed*speed-2*a*dist
    return inf if disc<0 else (speed-sqrt(disc))/a
def hit_circle(m,cx,cy,R):
    """distance along m's straight path until its centre is R from (cx,cy)"""
    s=hypot(m.vx,m.vy); ux,uy=m.vx/s,m.vy/s; dx,dy=cx-m.x,cy-m.y
    b=dx*ux+dy*uy
    if b<=0: return inf
    c=dx*dx+dy*dy-R*R
    disc=b*b-c
    if disc<=0: return inf
    return max(0.0,b-sqrt(disc))
def t_pair(m,o):
    """Return the time until two bodies touch, or infinity."""
    s1=hypot(m.vx,m.vy); s2=hypot(o.vx,o.vy)
    if o.rect:
        if s1==0: return inf
        hx,hy=o.rect; best=inf; ux,uy=m.vx/s1,m.vy/s1; r=m.r
        for ax in (-1,1):
            if ux*ax<0:
                d=(o.x+ax*(hx+r)-m.x)/ux
                if d>=-EPS and abs(m.y+uy*d-o.y)<=hy: best=min(best,max(0,d))
            if uy*ax<0:
                d=(o.y+ax*(hy+r)-m.y)/uy
                if d>=-EPS and abs(m.x+ux*d-o.x)<=hx: best=min(best,max(0,d))
            for ay in (-1,1): best=min(best,hit_circle(m,o.x+ax*hx,o.y+ay*hy,r))
        return time_for(best,s1,m.a) if best<inf else inf
    R=m.r+o.r
    if s2==0 and s1==0: return inf
    if s2==0: d=hit_circle(m,o.x,o.y,R); return time_for(d,s1,m.a) if d<inf else inf
    if s1==0: d=hit_circle(o,m.x,m.y,R); return time_for(d,s2,o.a) if d<inf else inf
    if (o.x-m.x)*(m.vx-o.vx)+(o.y-m.y)*(m.vy-o.vy)<=0 and hypot(o.x-m.x,o.y-m.y)<=R+1e-3: return inf
    T=min(s1/m.a,s2/o.a); t=0.0
    for _ in range(60):          # conservative advancement
        d1=(s1*t-m.a*t*t/2)/s1; d2=(s2*t-o.a*t*t/2)/s2
        gap=hypot(o.x+o.vx*d2-m.x-m.vx*d1,o.y+o.vy*d2-m.y-m.vy*d1)-R
        if gap<1e-5: return t
        t+=gap/((s1-m.a*t)+(s2-o.a*t)+1e-9)
        if t>=T: return inf       # one stops first: re-examined at that event
    return t
def advance(bs,t):
    """Slide every moving body forward by t seconds, slowing it."""
    for b in bs:
        s=hypot(b.vx,b.vy)
        if s==0: continue
        n=s-b.a*t; d=(s*t-b.a*t*t/2)/s
        b.x+=b.vx*d; b.y+=b.vy*d
        if n<=1e-6: b.vx=b.vy=0.0
        else: b.vx*=n/s; b.vy*=n/s
def run(bs,limit=400):
    """returns (events, goal side or None, ball contacts)"""
    contacts=[]; ball=bs[-1]
    for k in range(limit):
        moving=[b for b in bs if b.vx or b.vy]
        if not moving: return k,None,contacts
        best=inf; what=None
        for m in moving:
            s=hypot(m.vx,m.vy); stop=s/m.a
            if stop<best: best,what=stop,None
            ux,uy=m.vx/s,m.vy/s
            for u,pos,size,axis in ((ux,m.x,L,"x"),(uy,m.y,W,"y")):
                if abs(u)*s<1e-9: continue
                d=((size-m.r-pos) if u>0 else (m.r-pos))/u
                if m.ball and axis=="x":
                    yy=m.y+uy*max(0,d)
                    if abs(yy-W/2)<=49.0:
                        d=((L-pos) if u>0 else -pos)/u; tt=time_for(max(0,d),s,m.a)
                        if tt<best: best,what=tt,("goal",u>0)
                        continue
                tt=time_for(max(0.0,d),s,m.a)
                if tt<best: best,what=tt,("wall",m,axis)
            for o in bs:
                if o is m or (o in moving and o.id<m.id): continue
                if o.im==0 and m.im==0: continue
                tt=t_pair(m,o)
                if tt<best: best,what=tt,("pair",m,o)
        advance(bs,best)
        if what is None: continue
        if what[0]=="goal": return k,what[1],contacts
        if what[0]=="wall":
            m=what[1]
            if what[2]=="x": m.vx*=-EW if abs(m.vx)>5 else 0.0
            else: m.vy*=-EW if abs(m.vy)>5 else 0.0
            continue
        _,m,o=what
        if o.rect:
            qx=max(o.x-o.rect[0],min(o.x+o.rect[0],m.x)); qy=max(o.y-o.rect[1],min(o.y+o.rect[1],m.y))
        else: qx,qy=o.x,o.y
        nx,ny=m.x-qx,m.y-qy; n=hypot(nx,ny) or 1.0; nx/=n; ny/=n
        vn=(m.vx-o.vx)*nx+(m.vy-o.vy)*ny
        if vn<0:
            tot=(-vn+3.0) if vn>-8.0 else -(1+EP)*vn   # resting contact: part gently
            j=tot/(m.im+o.im); m.vx+=j*m.im*nx; m.vy+=j*m.im*ny; o.vx-=j*o.im*nx; o.vy-=j*o.im*ny
        contacts.append((m.id,o.id))
    return limit,None,contacts
if __name__=="__main__":
    rows=pickle.load(open(S+"/boards.pkl","rb"))
    p.FIXED_STEP_S=1/7680
    diffs=[]; goals=0; te=ts=0; ev=[]; worlds=[]
    for r in rows:
        w,plan=r[1].clone(),r[6]; flick_toward_target(w,plan.flicking_piece_id,plan.piece_target,plan.strength); worlds.append(w)
    t0=time.perf_counter(); res=[]
    for w in worlds: bs=load(w); res.append((bs,)+run(bs))
    te=time.perf_counter()-t0
    p.FIXED_STEP_S=1/120; t0=time.perf_counter()
    for w in worlds:
        c=w.clone()
        for _ in range(600):
            c.step(1/60)
            if c.last_goal or v._everything_stopped(c): break
    ts=time.perf_counter()-t0
    print(f"time per flick: event-driven {te/len(rows)*1000:.2f} ms, project stepping {ts/len(rows)*1000:.2f} ms  (x{ts/te:.1f})")
    print("events per flick: median",st.median(x[1] for x in res),"max",max(x[1] for x in res))
    n=0
    for w,(bs,k,goal,con) in list(zip(worlds,res))[::4]:
        p.FIXED_STEP_S=1/7680; c=w.clone(); g=None
        for _ in range(600):
            c.step(1/60)
            if c.ball_in_net: g=c.ball_in_net=="away"; break
            if v._everything_stopped(c): break
        n+=1
        if (g is not None)!=(goal is not None): goals+=1; continue
        if g is None: diffs.append(hypot(c.ball.position.x*L-bs[-1].x,c.ball.position.y*W-bs[-1].y))
    diffs.sort(); print(f"vs very fine stepping on {n} flicks: ball end differs median {diffs[len(diffs)//2]:.2f} mm, p90 {diffs[int(.9*len(diffs))]:.2f}, >20 mm {sum(d>20 for d in diffs)}, goal disagreements {goals}")
