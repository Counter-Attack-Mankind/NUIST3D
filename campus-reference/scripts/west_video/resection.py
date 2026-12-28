"""Constrain individual COLMAP runs to model control segments, separating focal length,
relative terrain and metric control. The derived survey is neither GPS nor a local datum.
"""
import json,sys,os
os.environ['OPENBLAS_NUM_THREADS']='1'
sys.path[:0]=['.work/vref/fit']
import numpy as np
from pathlib import Path
from scipy.ndimage import gaussian_filter1d as smooth
from scipy.spatial.transform import Rotation
from math import degrees,atan2
work=Path('.work/vref')
def unit(p):return p/np.maximum(np.linalg.norm(p,axis=-1,keepdims=True),1e-12)
def axis(q,t,R):
    # Horizontal reference at the camera: least-squares fit to short flat motion,
    # regularized in the side axis by camera-up measurements.
    f=q-q.mean(axis=0)
    l=np.median(np.linalg.norm(f,axis=1))
    up=unit(np.median(-R[:,1],axis=0))
    m=f.T@f+(np.eye(3)-np.outer(up,up))*len(q)*(.023*l)**2
    v=np.linalg.eigh(m)[1][:,0]
    if v@up<0:v=-v
    if v@up<.952:
        a=np.linalg.eigh(m)[1][:,-1]
        v=unit(up-(up@a)*a)
    return v

class Segment:
    def __init__(self,path,track):
        self.file=path
        d=np.load(path)
        self.t=t=d['t']
        self.lens=d['lens']
        self.error=d['error']
        self.obs=d['obs']
        self.raw=d['centres']
        self.rawR=d['R']
        self.points=d['xyz']
        self.colors=d['color']
        self.track=d['track']
        self.target=np.column_stack([np.interp(t,np.arange(len(track)),a) for a in track.T])
        self.fit()
    def fit(self,up=None):
        c=self.raw
        loc=self.target
        if up is None:up=axis(c,self.t,self.rawR)
        e1=unit(np.cross(up,self.rawR[len(c)//2,0]))
        e2=np.cross(up,e1)
        self.B=np.stack([e1,e2,up]).T
        local=c@self.B
        x,y,h=local.T
        proj=x+1j*y
        ref=loc[:,0]-1j*loc[:,2]
        s=(ref-ref.mean())@np.conj(proj-proj.mean())/np.sum(abs(proj-proj.mean())**2)
        self.scale=abs(s)
        a=s/self.scale
        self.B=self.B@np.array([[a.real,a.imag,0],[-a.imag,a.real,0],[0,0,1.]])
        self.translation=np.array([ref.real.mean(),ref.imag.mean(),loc[:,1].mean()])-c.mean(axis=0)@self.B*self.scale
        self.track3=c@self.B*self.scale+self.translation
        self.xyz=self.points@self.B*self.scale+self.translation
        self.R=self.rawR@self.B
        self.fwd=self.R[:,2]
        self.angles=np.stack([np.unwrap(np.arctan2(-self.fwd[:,0],self.fwd[:,1])),
                np.arcsin(self.fwd[:,2]),np.arctan2(self.R[:,0,2],-self.R[:,1,2])],axis=1)
        self.plan_error=np.linalg.norm(self.track3[:,:2]-np.column_stack([loc[:,0],-loc[:,2]]),axis=1)
        self.height=self.track3[:,2]
    def index(self,t):return np.argmin(abs(self.t-t))
    def xyz_at(self,t):return self.track3[self.index(t)]
    def report(self):
        arc=np.linalg.norm(np.diff(self.track3,axis=0),axis=1).sum()
        f=self.lens[0]
        return dict(name=str(self.file.parent.name)+'/'+self.file.stem,first=float(self.t.min()),last=float(self.t.max()),
            frames=len(self.t),points=len(self.xyz),lens=self.lens.round(4).tolist(),
            fov=round(degrees(atan2(270,f))*2,3),arc=round(arc,2),
            plane90=round(float(np.percentile(self.plan_error,90)),2),
            zrange=np.percentile(self.height,[5,95]).round(2).tolist(),
            pitch=np.percentile(np.degrees(self.angles[:,1]),[5,50,95]).round(2).tolist(),
            err=round(float(np.mean(self.error)),3))
    def elevation(self,t):
        # Sparse ground votes under and immediately ahead of the camera, excluding
        # narrow objects at a different level such as parked bicycles.
        j=self.index(t)
        p=self.track3[j]
        heading=unit(self.fwd[j,:2])
        side=np.array([heading[1],-heading[0]])
        x=self.xyz-p
        along=x[:,:2]@heading
        across=x[:,:2]@side
        mask=(along>-5)&(along<8)&(abs(across)<1.51)&(x[:,2]<-.7)&(x[:,2]>-2.87)
        v=x[mask]
        if len(v)<10:return None
        peaks=np.arange(-2.87,-.7,.02)
        counts=(abs(v[:,2,None]-peaks)<.087).sum(axis=0)
        peak=peaks[np.argmax(counts)]
        close=v[abs(v[:,2]-peak)<.11]
        if len(close)<8:return None
        return [round(float(-np.median(close[:,2])),3),len(close)]
def segments(folder='sparse'):
    track=np.array([q['pose']for q in json.loads((work/'prior.json').read_bytes())])
    for path in sorted((work/'sfm'/folder).glob('*/*.npz')):
        yield Segment(path,track)
if __name__=='__main__':
    folder=sys.argv[1] if len(sys.argv)>1 else 'sparse'
    for segment in segments(folder):
        print(segment.report())
        if len(sys.argv)>2 and segment.file.parent.name==sys.argv[2]:
            for j in range(0,len(segment.t),10):
                print(segment.t[j],segment.track3[j].round(2),np.round(np.degrees(segment.angles[j]),1),segment.elevation(segment.t[j]))

