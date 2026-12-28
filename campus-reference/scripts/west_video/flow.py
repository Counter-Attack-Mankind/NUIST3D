"""Track optical expansion and vanishing points in the lower half. Do not assume edited time equals walking speed."""
import sys,json,math
sys.path.insert(0,'.work/six/packages')
import cv2 as cv, numpy as np
from pathlib import Path
cv.setNumThreads(2)
work=Path('.work/vref')
cap=cv.VideoCapture('references/参考视频.mp4')
def grey(f):
    return cv.cvtColor(f[422:958,:720],cv.COLOR_BGR2GRAY)
def movement(a,b):
    corners=cv.goodFeaturesToTrack(a,380,.006,11,blockSize=5)
    if corners is None:return []
    p,ok,err=cv.calcOpticalFlowPyrLK(a,b,corners,None,winSize=(23,23),maxLevel=3)
    back,ok2,_=cv.calcOpticalFlowPyrLK(b,a,p,None,winSize=(23,23),maxLevel=3)
    fwd=p-corners
    mask=(ok&ok2)[:,0].astype(bool)&(np.linalg.norm((back-corners)[:,0],axis=1)<1.2)&(err[:,0]<22)
    x,y=corners[:,0].T
    mask&=((x>24)&(x<695)&(y<433)&(y>20))
    u,v=fwd[:,0].T
    mask&=(np.abs(u)+np.abs(v)>.75)
    if mask.sum()<15:return []
    q=np.column_stack([x,y,u,v])[mask]
    return q
def focus(q):
    # RANSAC intersection of expanding feature tracks. Rotation, captions, cyclists
    # and very distant texture lower consensus. Output diagnostic, not geodetic data.
    if len(q)<18:return None
    x,y,u,v=q.T
    r=np.hypot(u,v)
    du,dv=u/r,v/r
    ln=np.column_stack([dv,-du,-dv*x+du*y])
    rng=np.random.default_rng(int(x[0]*30))
    p=np.cross(ln[rng.integers(0,len(q),256)],ln[rng.integers(0,len(q),256)])
    p=p[np.abs(p[:,2])>.25]
    if len(p)==0:return None
    p/=p[:,2:]
    p=p[(abs(p[:,0]-360)<200)&(abs(p[:,1]-268)<90)]
    if len(p)==0:return None
    dist=np.abs(p@ln.T)
    th=np.clip(140/r,10,24)
    weights=np.maximum(0,1-(dist/th)**2)
    inward=(x-p[:,0:1])*du+(y-p[:,1:2])*dv
    weights[inward<1]=0
    j=weights.sum(axis=1).argmax()
    return [round(float(val),3) for val in [p[j,0],p[j,1],weights[j].sum()/len(ln),np.median(r)]]
a=grey(cap.read()[1]);rows=[]
for i in range(1,11752):
    ok,f=cap.read()
    if not ok:break
    b=grey(f)
    q=movement(a,b)
    rows.append([i,len(q),focus(q),[round(float(v),3) for v in np.median(q[:,2:],axis=0)] if len(q) else None])
    if i%900==0:print(i,flush=True)
    a=b
(work/'flow.json').write_text(json.dumps(rows))
print('Tracked pairs',len(rows),'consensus',sum(r[2] is not None and r[2][2]>.4 for r in rows))
