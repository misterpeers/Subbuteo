"""Where scoring flicks start, and whether the ball touched the post side or keeper on the way in.

Usage: python goals_from.py OFFSHOOT_FOLDER FIRST COUNT JOBS
"""
import sys; sys.path.insert(0,sys.argv[1]); from concurrent.futures import ProcessPoolExecutor
def one(seed):
    import sim_turns as T, sim_motion as M, sim_match as X, sim_match_harness as h
    st={}; ov=T.TurnController._vary; so=M.Motion._solo; live=[None]; ev=[]
    def vary(self,o,t,s,m=1.0,*,at_ball=False):
        if at_ball: b=self.world.ball.position; st.update(x=b.x*1200,y=b.y*800,post=0,w=self.world)
        return ov(self,o,t,s,m,at_ball=at_ball)
    def solo(self,mv,d):
        if d=="side" and st.get("w") is not None and st["w"]._motion is self and 0<mv.x<1200: st["post"]=1
        return so(self,mv,d)
    T.TurnController._vary=vary; M.Motion._solo=solo; out=[]
    m=h.build_match(seed,h.MatchSettings()); saves=0
    while m.phase!="full_time":
        for e in m.update(X.DEFAULT_STEP_SECONDS):
            if e.kind=="goal":
                d=(1200-st["x"]) if e.team=="home" else st["x"]; out.append((seed,round((e.half-1)*120+e.clock_seconds),e.team,round(d),round(abs(st["y"]-400)),st["post"]))
    T.TurnController._vary=ov; M.Motion._solo=so; return out
if __name__=="__main__":
    f,c,j=map(int,sys.argv[2:5])
    with ProcessPoolExecutor(j) as p: G=[g for x in p.map(one,range(f,f+c)) for g in x]
    n=len(G); print(n,"goals"); band=lambda a,b: sum(a<=g[3]<b for g in G)
    print("under 100 mm",band(-60,100),"| 100-200",band(100,200),"| 200-280",band(200,280),"| farther (own goals)",band(280,2000),"| goal area",sum(g[3]<60 and g[4]<=120 for g in G),"| off inside of post",sum(g[5] for g in G))
    print("close ones:",[g for g in G if g[3]<100]); print("post:",[g for g in G if g[5]])
