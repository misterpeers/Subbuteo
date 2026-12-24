"""Prototype: measure how accurately a physics engine carries out a contact.

Prints the ball's direction error by cut angle and strength, and how far a
straight hit sends the ball::

    python proto_contact_check.py PROJECT_FOLDER
"""
import sys, statistics as st
from math import *
sys.path.insert(0, sys.argv[1])
import sim_physics as p
from sim_physics import *
from sim_ai_flick import flick_toward_target, distance_between_mm

def world(piece, ball):
    """Create a board with one piece and the ball, positions in mm."""
    b=Body("ball",Vector2(ball[0]/1200,ball[1]/800),BALL_RADIUS_MM,2.7,kind="ball",friction_mm_s2=BALL_FRICTION_MM_S2)
    a=Body("home-1",Vector2(piece[0]/1200,piece[1]/800),PIECE_RADIUS_MM,22.0,team=HOME)
    return PhysicsWorld([a],b)

def launch(piece, target, strength, step=1/60, fixed=None):
    """Return ball direction (deg) and speed just after first contact."""
    if fixed: p.FIXED_STEP_S=fixed
    w=world(piece,(600,400))
    flick_toward_target(w,"home-1",Vector2(target[0]/1200,target[1]/800),strength)
    for _ in range(600):
        w.step(step)
        v=w.ball.velocity
        if v.length>0: return degrees(atan2(v.y,v.x)), v.length, w
        if w.pieces[0].velocity.length==0: return None
def settle(w, step=1/60):
    """Step a board until both bodies stop."""
    for _ in range(2000):
        w.step(step)
        if w.ball.velocity.length==0 and w.pieces[0].velocity.length==0: break
    return w
R=20.25
print("== 1. ball direction error (deg) vs intended, ghost-ball aim, by cut angle and strength")
for fixed,name in ((1/120,"1/120 s (project)"),(1/960,"1/960 s"),(1/7680,"1/7680 s")):
    print(name)
    for cut in (0,15,30,45,60):
        row=[]
        for strength in (0.5,0.75,1.0):
            errs=[]
            for k in range(40):
                d=60+k*2.37            # distance from piece centre to ghost position
                # intended ball direction 0 deg; piece travels at angle `cut`
                gx,gy=600-R,400.0
                px,py=gx-d*cos(radians(cut)),gy-d*sin(radians(cut))
                r=launch((px,py),(gx,gy),strength,fixed=fixed)
                if r: errs.append(r[0])
            row.append(f"s={strength}: mean {st.mean(errs):+5.1f} max|{max(map(abs,errs)):4.1f}| sd {st.pstdev(errs):4.1f} (n{len(errs)})")
        print(f"  cut {cut:2d}: "+"  ".join(row))
print("== 2. ball/piece speed ratio on a straight hit; planner assumes 1.3")
p.FIXED_STEP_S=1/120
print("theory", 1.6*22/24.7)
print("== 3. straight hit from touching at strength s: ball travel mm (wide-open axis, long pitch emulated from x=100)")
for s in (0.3,0.5,0.7,0.85,1.0):
    b=Body("ball",Vector2(120/1200,0.5),11,2.7,kind="ball",friction_mm_s2=BALL_FRICTION_MM_S2)
    a=Body("home-1",Vector2((120-20.3)/1200,0.5),9.25,22.0,team=HOME)
    w=PhysicsWorld([a],b); flick_toward_target(w,"home-1",Vector2(1,0.5),s)
    mx=0
    for _ in range(3000):
        w.step(1/60); mx=max(mx,w.ball.position.x*1200)
        if w.ball.velocity.length==0 and w.pieces[0].velocity.length==0: break
    v=1.6*22/24.7*1200*s
    print(f"  s={s}: furthest {mx-120:.0f} mm, rests {w.ball.position.x*1200-120:.0f}, theory no wall {v*v/1800:.0f}, piece ends {w.pieces[0].position.x*1200-120:.0f}")
