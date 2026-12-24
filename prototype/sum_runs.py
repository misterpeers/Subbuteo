"""Total match-harness outputs side by side: sum_runs.py NAME=file+file ..."""
import sys, re
K=["goals","own goals","save","blocked by a defender","missed flick","foul: illegal contact","foul: teammate contact","foul: smashing","stuck","goal-line transfer","failed kick-off","time up","attacks","flicks","planned","sampled fallback","last resort","dummy goalkeeper flicks","blocks","closing in","illegal","no move","mean ms"]
cols={}
for a in sys.argv[1:]:
    n,fs=a.split("="); t=dict.fromkeys(K,0.0); fs=fs.split("+"); ms=[]
    for f in fs:
        s=open(f,encoding="utf-8",errors="replace").read()
        g=lambda p: (lambda m: float(m.group(1)) if m else 0.0)(re.search(p,s,re.M))
        t["goals"]+=g(r"^Goals: (\d+)"); t["own goals"]+=g(r"own goals (\d+)"); t["attacks"]+=g(r"^Attacks: (\d+)"); t["flicks"]+=g(r"flicks (\d+)")
        for k in K[2:12]: t[k]+=g(r"^  "+re.escape(k)+r": (\d+)")
        for k in ("planned","sampled fallback","last resort"): t[k]+=g(k+r" (\d+)")
        t["dummy goalkeeper flicks"]+=g(r"(\d+) dummy goalkeeper flicks")
        d=re.search(r"Defender responses: \d+ \(blocks (\d+), closing in (\d+), illegal (\d+), no move (\d+)\)",s)
        if d:
            for k,v in zip(("blocks","closing in","illegal","no move"),d.groups()): t[k]+=float(v)
        ms.append(g(r"Attacker decision ms: mean ([\d.]+)"))
    t["mean ms"]=sum(ms)/len(ms); cols[n]=t
print(" "*26+"".join(f"{n:>12}" for n in cols)); [print(f"{k:26}"+"".join(f"{c[k]:12.0f}" for c in cols.values())) for k in K]
