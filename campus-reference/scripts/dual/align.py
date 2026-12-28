import sys,os,json,math
from pathlib import Path
b=Path('.work/dual')
sys.path[:0]=['.work/vref/colmap','.work/six/packages','.work/vref/fit']
import numpy as np,cv2 as cv,pycolmap as pc

def unit(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-12)
def R(angle):
    a=np.deg2rad(angle);c,s=np.cos(a),np.sin(a)
    return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def plane(x,th=.05,tries=900):
    rng=np.random.default_rng(122)
    sample=x[rng.choice(len(x),min(6000,len(x)),replace=False)]
    weight=0
    for _ in range((tries+39)//40):
        a,u,v=sample[rng.integers(len(sample),size=(3,40))]
        normals=unit(np.cross(u-a,v-a))
        normals[np.linalg.norm(normals,axis=1)<.98]=[0,0,1]
        d=(normals*a).sum(1)
        score=(np.abs(sample@normals.T-d)<th).sum(0)
        if score.max()>weight:
            i=score.argmax();weight=score[i];n=normals[i];k=d[i]
    for step in range(4):
        hit=np.abs(x@n-k)<th
        y=x[hit]
        n=np.linalg.svd(y-y.mean(0),full_matrices=False)[2][-1];k=n@y.mean(0)
    return n,k,hit
class Model:
    def __init__(self,part='subset-pool/166.2-179/1',clip='a',verbose=False):
        self.root=b/('motion-'+clip)
        rec=pc.Reconstruction(self.root/part)
        self.frames={int(v.name[:-4]):v for v in rec.images.values() if v.has_pose}
        self.t=np.array(sorted(self.frames))
        self.projs=[self.frames[k].cam_from_world() for k in self.t]
        self.cams=np.array([p.rotation.matrix()for p in self.projs])
        self.centres=np.array([p.inverse().translation for p in self.projs])
        self.camera=next(iter(rec.cameras.values()))
        self.f,self.cx,self.cy,self.k=self.camera.params
        records=[p for p in rec.points3D.values()if p.error<=1.65]
        self.xyz=np.array([p.xyz for p in records])
        self.colors=np.array([p.color[::-1]for p in records])
        self.track=np.array([p.track.length()for p in records])
        self.scale=1.;self.A=np.eye(3);self.org=np.zeros(3)
        if verbose:print(len(self.frames),len(self.xyz),self.camera.params.round(3))
    def idx(self,t):return abs(self.t-t*30).argmin()
    def frame(self,t):return cv.imread(str(self.root/'images'/f'{self.t[self.idx(t)]:05d}.jpg'))
    def project(self,t,xyz=None):
        i=self.idx(t)
        if xyz is None:xyz=self.xyz
        p=(xyz-self.centres[i])@self.cams[i].T
        return self.camera.img_from_cam(p)
    def check(self,t,rects,threshold=0):
        uv=self.project(t)
        for x,y,X,Y in rects:
            mask=np.all((uv>=[x,y])&(uv<[X,Y]),axis=1)&(self.track>=threshold)
            pts=self.xyz[mask]
            if len(pts):print((x,y,X,Y),len(pts),np.percentile(pts,[10,50,90],axis=0).round(2).tolist())
        return uv
    def convert(self,P):
        return (P-self.org)@self.A.T*self.scale
    def transform(self,axis,org,s=1.):
        self.org+=self.A.T@org/self.scale
        self.A=axis@self.A
        self.scale*=s
        self.xyz=(self.xyz-org)@axis.T*s
        self.centres=(self.centres-org)@axis.T*s
        self.cams=self.cams@axis.T
        return self
    def planes(self,n=6,th=.05,keep=None):
        if keep is None:keep=self.track>=3
        else:keep=keep.copy()
        ps=[]
        for i in range(n):
            vec,d,hit=plane(self.xyz[keep],th)
            q=self.xyz[keep][hit]
            print(i,hit.sum(),vec.round(3),round(float(d),3),np.percentile(q,[3,97],axis=0).round(2).tolist())
            keep[np.flatnonzero(keep)[hit]]=False;ps.append([vec,d])
        return ps
    def cast(self,t,uv):
        i=self.idx(t)
        ray=self.camera.cam_from_img(np.atleast_2d(uv).astype(float))
        return self.centres[i],np.c_[ray,np.ones(len(ray))]@self.cams[i]
    def hit(self,t,uv,axis,z):
        p,d=self.cast(t,uv)
        return p+d*((z-p[axis])/d[:,axis])[:,None]
    def stereo(self,obs):
        P=[];A=[]
        for t,xy in obs.items():
            p,d=self.cast(t,xy);d=unit(d)
            P.append(p);A.append(np.eye(3)-d[:,:,None]*d[:,None,:])
        mat=np.array(A)
        y=(mat@np.array(P)[:,None,:,None]).sum(0)
        return np.linalg.solve(mat.sum(0),y)[:,:,0]
    def pose(self,t):
        from scipy.spatial.transform import Rotation
        i=self.idx(t)
        rot=self.cams[i].T@np.diag([1,-1,-1])
        yaw,pitch,roll=Rotation.from_matrix(rot).as_euler('ZXZ',degrees=True)
        return np.r_[self.centres[i],-yaw,pitch-90,roll,np.rad2deg(2*np.arctan(self.cy/self.f))].round(5).tolist()
    def draw(self,t,key='grid',grid=100):
        img=self.frame(t);h,w=img.shape[:2]
        for i in range(grid,w,grid):
            cv.line(img,(i,0),(i,h),(40,110,150))
            cv.putText(img,str(i),(i+3,18),0,.5,(0,210,252),1,cv.LINE_AA)
        for j in range(grid,h,grid):
            cv.line(img,(0,j),(w,j),(40,110,150))
            cv.putText(img,str(j),(3,j-3),0,.5,(0,210,252),1,cv.LINE_AA)
        cv.imwrite(str(b/(key+'.jpg')),img,[1,96])

