"""Ball roll from the tracked video: remove camera shake, turn pixels into mm, fit steady slowing (needs opencv).

Usage: python video_roll.py VIDEO   (run it in the folder holding track.json from video_track.py)
"""
import sys, cv2, json, numpy as np
v=cv2.VideoCapture(sys.argv[1]); tr={r[0]:r for r in json.load(open("track.json"))}; fr=[]
while True:
    ok,f=v.read()
    if not ok: break
    fr.append(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY))
ref=fr[-1]; mask=np.zeros_like(ref); mask[330:1250,60:1000]=255; cv2.circle(mask,(508,720),120,0,-1); cv2.circle(mask,(700,790),130,0,-1)
p0=cv2.goodFeaturesToTrack(ref,600,.01,12,mask=mask); H=[None]*len(fr); H[-1]=np.eye(3); pts=p0; cur=np.eye(3)
# frame -> last frame, chained backwards with a robust homography (the cloth is close to flat)
for k in range(len(fr)-2,-1,-1):
    a=cv2.goodFeaturesToTrack(fr[k],600,.01,12,mask=mask); b,s,_=cv2.calcOpticalFlowPyrLK(fr[k],fr[k+1],a,None,winSize=(31,31)); g=s.ravel()==1
    h,_=cv2.findHomography(a[g],b[g],cv2.RANSAC,1.5); H[k]=H[k+1]@h
P=[]; 
for k in sorted(tr):
    q=H[k]@np.array([tr[k][2],tr[k][3],1]); P.append((tr[k][1],*(q[:2]/q[2]),tr[k][6]))
P=np.array(P); d0=np.median(P[:9,3]); d1=np.median(P[36:,3]); still=P[:9,1:3].std(0); end=P[45:,1:3].std(0)
print("still-ball scatter px",still.round(1),end.round(1),"diameters",round(d0,1),round(d1,1))
for foc in (1350,1500,1650):
    # diameter shrinks linearly with image height on a flat cloth: use the line, not the noisy per-frame size
    y0=P[:9,2].mean(); y1=P[45:,2].mean(); diam=d1+(P[:,2]-y1)*(d0-d1)/(y0-y1); Z=foc*22/diam
    X=np.c_[(P[:,1]-540)*Z/foc,(P[:,2]-960)*Z/foc,Z]; D=np.linalg.norm(X-X[:9].mean(0),axis=1); t=P[:,0]
    use=(t>0.36)&(t<1.6); best=None
    for tc in np.arange(.30,.37,.002):
        for te in np.arange(.8,1.7,.01):
            s=np.clip((t[use]-tc)/(te-tc),0,1); m=2*s-s*s; L=(m@D[use])/(m@m); r=np.sqrt(np.mean((D[use]-L*m)**2))
            if best is None or r<best[0]: best=(r,tc,te,L)
    r,tc,te,L=best; T=te-tc; print(f"focal {foc}: rolled {L:.0f} mm in {T:.2f} s, start {2*L/T:.0f} mm/s, slowing {2*L/T**2:.0f} mm/s2, fit error {r:.1f} mm; measured end {D[45:].mean():.0f} mm")
print("distance by frame (mm):",[round(float(x)) for x in D[9:46]])
