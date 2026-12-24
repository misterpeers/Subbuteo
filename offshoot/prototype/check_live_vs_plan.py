"""Exact matches (no flick error) at awkward frame lengths: does each real flick end where the AI's simulation said?

Usage: python check_live_vs_plan.py PROJECT_FOLDER
"""
import sys, random; from math import hypot; sys.path.insert(0,sys.argv[1])
import sim_turns as T, sim_match as M
dec=T._decide_attack; cur=[None]
def wrap(*a,**k):
    r=dec(*a,**k); cur[0]=getattr(r,"verified",None) or getattr(r,"flick",None) or r; return r
T._decide_attack=wrap
import sim_ai_verify as V
plans=[]; pv=T.plan_verified_team_flick
def keep(*a,**k):
    r=pv(*a,**k); plans.append(r); return r
T.plan_verified_team_flick=keep
for label,frame in (("60 fps",lambda r:1/60),("25 fps",lambda r:1/25),("uneven",lambda r:r.uniform(.002,.08))):
    diffs=[]; rng=random.Random(1)
    m=M.Match(use_coin_toss=False,half_seconds=45,flick_variation=None); c=m.controller; pend=None; go=T.TurnController._finish_attack_planning
    while m.phase!="full_time":
        n=len(plans); ev=m.update(frame(rng))
        for e in ev:
            t=e.turn
            if t and t.kind=="flick" and plans and plans[-1] and plans[-1].plan is t.plan: pend=plans[-1].outcome
        if any(e.kind=="kick_off" for e in ev): pend=None  # the board has just been reset
        if pend and m.world.ball.velocity.length==0 and all(b.velocity.length==0 for b in m.world.pieces):
            if not pend.goal: q=m.world.ball.position; diffs.append(hypot((q.x-pend.ball_position.x)*1200,(q.y-pend.ball_position.y)*800))
            pend=None
        elif any(e.kind=="goal" for e in ev): pend=None
    print(f"{label}: {len(diffs)} flicks, exact {sum(d==0 for d in diffs)}, over 1 mm {sum(d>1 for d in diffs)}, over 20 mm {sum(d>20 for d in diffs)}, largest {max(diffs):.3g} mm; score {m.home_score}-{m.away_score}")
