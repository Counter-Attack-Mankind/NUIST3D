"""Triangulate repeated observations on the estimated camera trajectory.
All distances inherit model-scale uncertainty. This is an inspection aid, not a survey.
"""
from verticals import *

def rays(s,obs):
    t,x,y=np.array(obs).T
    ix=[s.index(tt) for tt in t]
    p=s.track3[ix]
    d=(np.stack([x,y],axis=1)-[360,270])/s.lens[0]
    d/=1+s.lens[3]*np.sum(d**2,axis=1,keepdims=True)
    r=unit(np.einsum('ij,ijk->ik',np.c_[d,np.ones(len(d))],s.R[ix]))
    return p,r

def point(s,obs):
    p,r=rays(s,obs)
    m=np.eye(3)-r[:,None,:]*r[:,:,None]
    q=np.linalg.solve(m.sum(axis=0),np.einsum('ijk,ik->j',m,p))
    z=np.linalg.norm(q-p,axis=1)
    err=np.linalg.norm(unit(q-p)-r,axis=1)*s.lens[0]
    return q,err
def inspect(s,t0,t1,obs,scale=1):
    k=s.index(t0)
    left=unit(s.xyz_at(t1)[:2]-s.xyz_at(t0)[:2])
    R=np.array([left,[-left[1],left[0]]]).T
    def local(p):
        d=(p-s.xyz_at(t0))*scale
        return np.r_[d[:2]@R,d[2]]
    for label,view in obs.items():
        q,e=point(s,view)
        print(label,local(q).round(2),'error px',round(float(np.median(e)),2),round(float(e.max()),2))
    return local
stairs={
    'bottom east':[(13,203,300),(14,159,305),(14.6,120,309),(15,86,313),(15.6,16,319)],
    'bottom west':[(13,251,294),(14,219,295),(14.6,193,298),(15,166,301),(15.6,148,301)],
    'top east':[(13,176,265),(14,108,256),(14.6,68,255),(15,38,254)],
    'top west':[(13,197,275),(14,141,259),(14.6,120,257),(15,99,256)],
    'column NW':[(13,262,233),(14,233,202),(14.6,209,187),(15,185,177)],
    'plane':[(13,252,294),(14,228,295),(14.6,201,297),(15,168,299),(15.6,113,301)],
    'banner':[(13,315,289),(14,293,289),(14.6,273,293),(15,256,294),(15.6,219,299)]}
if __name__=='__main__':
    s=next(segments())
    s=align(s,dict(np.load(work/'verticals.npz')))
    loc=inspect(s,15,19,stairs,1.07/1.201)
    for t in (13,15,20,21,22,23,24,25,26):
        print(t,loc(s.xyz_at(t)).round(2))

