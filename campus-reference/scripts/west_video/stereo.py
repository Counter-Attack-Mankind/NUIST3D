"""Local, image-space stereo checks. Requires SfM and depth.py caches.
Use the monocular map only to seed search. Triangulate from optical flow in calibrated
neighbour views, excluding overlays and failed forward-backward checks. Do not export RGB.
"""
import sys,time
from resection import *
sys.path.insert(0,'.work/six/packages')
import cv2 as cv
from scipy.spatial import cKDTree
cv.setNumThreads(5)
def load(t):
    folder=work/'sfm'
    key='%05d.png'%round(t*30)
    if not (folder/'images'/key).exists():folder=folder/'extra'
    return cv.imread(str(folder/'images'/key),0),cv.imread(str(folder/'masks'/(key+'.png')),0)

def world_rays(s,p,i):
    uv=(p-[360,270])/s.lens[0]
    uv/=1+s.lens[3]*np.sum(uv**2,axis=1,keepdims=True)
    return np.c_[uv,np.ones(len(p))]@s.R[i]
def project(s,xyz,i):
    x=(xyz-s.track3[i])@s.R[i].T
    uv=x[:,:2]/np.maximum(.04,x[:,2:3])
    uv*=1+s.lens[3]*np.sum(uv*uv,axis=1,keepdims=True)
    return uv*s.lens[0]+[360,270],x[:,2]
def seed(s,i,px):
    ids=s.obs[s.obs[:,0]==i,1]
    pt=s.xyz[ids]
    uv,d=project(s,pt,i)
    ok=(d>1)&(d<108)&(s.error[ids]<1.3)
    uv,d=uv[ok],d[ok]
    if len(uv)<12:return np.full(len(px),14.)
    a=np.load(work/'depth-real'/(str(int(s.t[i]))+'.npy'))
    z=cv.resize(a,(720,540),interpolation=cv.INTER_LINEAR)
    def sample(q):return z[np.clip(q[:,1].astype(int),0,539),np.clip(q[:,0].astype(int),0,719)]
    Z=np.c_[sample(uv),np.ones(len(d))]
    w=1
    y=1/d
    for _ in range(6):
        m=np.linalg.lstsq(Z*w,(y[:,None])*w,rcond=None)[0][:,0]
        w=(1/(.008+abs(Z@m-y)))[:,None]**.75
    predicted=sample(px)*m[0]+m[1]
    # Edge-aware residuals from neighbouring verified keypoints.
    def expand(q):return np.c_[q,sample(q)*m[0]*370]
    distance,neighbour=cKDTree(expand(uv)).query(expand(px),k=4)
    coeff=1/(distance+2)**2
    residual=np.sum(coeff*(y-Z@m)[neighbour],axis=1)/(np.sum(coeff,axis=1)+.00053)
    return 1/np.clip(predicted+residual,.009,.78)
def solve(s,i,step):
    t=int(s.t[i])
    a,mask=load(t)
    y,x=np.mgrid[9:532:step,9:712:step]
    quality=cv.cornerMinEigenVal(a,5)
    strength=cv.dilate(quality,np.ones((5,5),np.uint8))
    ok=(mask[y,x]>0)&(strength[y,x]>.000035)
    p=np.float32(np.c_[x[ok],y[ok]])
    z=seed(s,i,p)
    r=world_rays(s,p,i);o=s.track3[i]
    init=o+z[:,None]*r
    votes=[];support=[]
    for j in (i-1,i+1,i-2,i+2,i-3,i+3):
        if j<0 or j>=len(s.t) or abs(s.t[j]-t)>.71:continue
        pred,d=project(s,init,j)
        take=(d>1)&(pred[:,0]>-12)&(pred[:,0]<732)&(pred[:,1]>-12)&(pred[:,1]<552)
        if take.sum()<25:continue
        b,m=load(s.t[j])
        lk=dict(winSize=(17,17),maxLevel=2,criteria=(cv.TERM_CRITERIA_COUNT|cv.TERM_CRITERIA_EPS,19,.025),flags=cv.OPTFLOW_USE_INITIAL_FLOW,minEigThreshold=.00007)
        q=np.float32(p[take])
        target,on,err=cv.calcOpticalFlowPyrLK(a,b,q,np.float32(pred[take]),**lk)
        u,v=np.rint(np.nan_to_num(target)).astype(int).T
        pass1=(on[:,0]==1)&(err[:,0]<18)&(u>=5)&(u<715)&(v>=5)&(v<535)&(m[np.clip(v,0,539),np.clip(u,0,719)]>0)
        if pass1.sum()<10:continue
        idx=np.flatnonzero(take)[pass1]
        back,on2,err2=cv.calcOpticalFlowPyrLK(b,a,target[pass1],q[pass1],**lk)
        conf=np.linalg.norm(p[idx]-back,axis=-1)
        ray=unit(world_rays(s,target[pass1],j))
        translation=s.track3[j]-o
        normal=np.cross(ray,r[idx])
        length=np.linalg.norm(normal,axis=-1)
        numer=np.einsum('ij,ij->i',np.cross(ray,translation),normal)
        depth=numer/np.maximum(1e-8,length**2)
        check,error=project(s,o+depth[:,None]*r[idx],j)
        epi=np.linalg.norm(check-target[pass1],axis=1)
        valid=(on2[:,0]>0)&(conf<.86)&(depth>1.08)&(depth<78)&(error>1)&(length>.012)&(epi<1.32)
        values=np.full(len(p),np.nan)
        values[idx[valid]]=depth[valid]
        votes.append(values)
        weights=np.zeros(len(p))
        weights[idx[valid]]=length[valid]/(.35+conf[valid]+epi[valid])
        support.append(weights)
    if len(votes)<2:return None
    import warnings
    votes=np.stack(votes)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        med=np.nanmedian(votes,axis=0)
    ok=abs(votes-med)<(.04+.031*med)
    wt=np.stack(support)*ok
    norm=np.sum(wt,axis=0)
    good=(ok.sum(axis=0)>=2)&(wt.max(axis=0)>.025)
    d=np.nansum(votes*wt,axis=0)/np.maximum(1e-8,norm)
    return np.float32(o+r[good]*d[good,None]),np.uint16(p[good]),np.uint8(ok[:,good].sum(axis=0))
def run(key,a,b,step):
    dest=work/'stereo'/key
    dest.mkdir(parents=True,exist_ok=True)
    s=Segment(work/'sfm'/(key+'.npz'),np.array([row['pose']for row in json.loads((work/'prior.json').read_bytes())]))
    start=time.time();count=0
    for t in range(a,b+1):
        i=s.index(t)
        if s.t[i]!=t:continue
        path=dest/f'{t}.npz'
        if path.is_file():continue
        result=solve(s,i,step)
        if result is None:continue
        xyz,uv,n=result
        np.savez_compressed(path,xyz=xyz,uv=uv,n=n)
        count+=len(xyz)
        if (t-a)%5==0:print(key,t,len(xyz),count,round(time.time()-start,1),flush=True)
jobs=[('fixed/177-204/0',177,204,3),('fixed/148-175/0',148,175,3),
      ('fixed/0-27/0',8,26,3),('sparse/120-163/1',120,151,3),('fixed/206-236/1',206,236,3),
      ('sparse/288-346/1',288,346,3),('fixed/57-102/0',57,101,4),
      ('fixed/252-302/0',252,294,4),('fixed/227-258/0',228,256,4),
      ('fixed/89-139/0',101,128,4),('fixed/16-50/0',24,47,4),('sparse/40-99/1',44,63,4),
      ('fixed/185-224/1',185,219,4),('sparse/337-391/0',337,390,4),
      ('fast/0-12/0',0,10,3),('fast/172-182/0',172,182,3),
      ('fast/374-391/0',374,391,3),('fast/88-109/0',88,109,3),
      ('fast/38-56/1',38,56,3)]
if __name__=='__main__':
    for j in jobs:run(*j)

