"""Track the ball (pale disc on green) in every frame: centre and diameter in px (needs opencv).

Usage: python video_track.py VIDEO track.json crops.png
"""
import sys, cv2, numpy as np, json
v=cv2.VideoCapture(sys.argv[1]); out=[]; prev=None; i=0; crops=[]
while True:
    ok,f=v.read()
    if not ok: break
    t=v.get(cv2.CAP_PROP_POS_MSEC)/1000; hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV)
    # pale: low saturation and bright; search only the cloth, not wall or hand
    m=((hsv[...,1]<130)&(hsv[...,2]>120)&~((hsv[...,0]>40)&(hsv[...,0]<95)&(hsv[...,1]>70))).astype(np.uint8)
    m[:300]=0; m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8))
    k,lab,st,ce=cv2.connectedComponentsWithStats(m); best=None
    for j in range(1,k):
        x,y,w,h,a=st[j]
        if a<900 or a>9000 or not .7<w/h<1.4 or a/(w*h)<.6: continue
        c=ce[j]; d=0 if prev is None else np.hypot(*(c-prev))
        if prev is None and not 500<c[0]<720: continue
        if best is None or d<best[0]: best=(d,c,w,h,a,(x,y))
    if best and best[0]<260:
        _,c,w,h,a,(x,y)=best; prev=c; out.append((i,t,float(c[0]),float(c[1]),int(w),int(h),2*np.sqrt(a/np.pi)))
        if i in (0,9,10,11,12,14,18,24,30,40): crops.append(cv2.resize(f[max(0,int(c[1])-90):int(c[1])+90,max(0,int(c[0])-90):int(c[0])+90],(240,240)))
    i+=1
for r in out: print("%2d %.3f  %.1f %.1f  w%d h%d eq%.1f"%r)
json.dump(out,open(sys.argv[2],"w")); cv2.imwrite(sys.argv[3],np.hstack(crops[:10]))
