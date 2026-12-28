"""Estimate gravity from repeated building verticals. No EXIF, survey elevations or GPS assumed.
Reject short lines and lines near masks. Accumulate constraints in the local SfM reference frame.
"""
from resection import *
def detect():
    sys.path.insert(0,'.work/six/packages')
    import cv2
    cv2.setNumThreads(3)
    lsd=cv2.createLineSegmentDetector(cv2.LSD_REFINE_STD)
    lines={}
    for p in sorted((work/'sfm/images').glob('*.png')):
        v=cv2.imread(str(p),0)
        mask=cv2.imread(str(p.parent.parent/'masks'/(p.name+'.png')),0)
        q=lsd.detect(v)[0].reshape(-1,2,2)
        d=q[:,1]-q[:,0]
        x,y=np.int32(q.mean(axis=1)).T
        take=(abs(d[:,0])<abs(d[:,1])*.75)&(abs(d[:,1])>23)&(mask[y,x]>0)
        lines[p.stem]=q[take]
    np.savez_compressed(work/'verticals.npz',**lines)

def vertical(s,db):
    normals=[];weights=[]
    for t,R in zip(s.t,s.rawR):
        q=db.get('%05d'%round(t*30))
        if q is None:continue
        d=np.linalg.norm(q[:,1]-q[:,0],axis=-1)
        rays=(q-[360.,270.])/s.lens[0]
        rays/=1+s.lens[3]*np.sum(rays**2,axis=-1,keepdims=True)
        v=np.concatenate([rays,np.ones((*rays.shape[:2],1))],axis=-1)
        n=unit(np.cross(v[:,0,:],v[:,1,:]))
        normals.append(n@R)
        weights.append(np.minimum(120.,d)**1.6)
    n=np.concatenate(normals)
    w=np.concatenate(weights)
    prior=unit(np.median(-s.rawR[:,1],axis=0))
    up=prior
    for sigma in [.155]*4+[.066]*4+[.032]*5+[.016]*6+[.009]*8:
        inliers=w/(1+((n@up)/sigma)**2)**1.4
        A=(n.T*inliers)@n
        A+=(np.eye(3)-np.outer(prior,prior))*.000013*w.sum()
        up=np.linalg.eigh(A)[1][:,0]
        if up@prior<0:up=-up
    return up,(abs(n@up)<.018).sum(),len(n)
def align(s,db):
    up,n,lines=vertical(s,db)
    s.fit(up)
    s.support=int(n),lines
    return s
if __name__=='__main__':
    if not (work/'verticals.npz').exists() or 'detect' in sys.argv:detect()
    db=dict(np.load(work/'verticals.npz'))
    for folder in ['sparse','fixed']:
        for s in segments(folder):
            prev=s.angles[:,1:].mean(axis=0)
            align(s,db)
            print(s.file.parent.name,s.file.stem,*s.support,'pitch roll',np.rad2deg(prev).round(2),'to',np.rad2deg(np.median(s.angles[:,1:],axis=0)).round(2),'drift m',round(np.ptp(s.height),2),flush=True)
