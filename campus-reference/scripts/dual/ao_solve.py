"""Local ambient visibility for static architecture. Embree cosine sampling, 2.5 m radius.
Quantize very low-frequency light in the portable vertex channel. Does not change any albedo map.
"""
from pathlib import Path
import sys,os,time,json
os.environ['OPENBLAS_NUM_THREADS']='1'
sys.path.insert(0,'.work/vref/fit')
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from scipy.stats.qmc import Halton
route=sys.argv[-1] in ('routes','evening')
root=Path('.work/evening/ambient' if sys.argv[-1]=='evening' else '.work/routes/ambient' if route else '.work/dual/ambient')
s=EmbreeScene()
world=np.load(root/'world.npz')
scene=TriangleMesh(s,world['vertices'],world['indices'])
jobs=json.loads((root/'jobs.json').read_bytes())
N=int(sys.argv[1])
u,v=Halton(2,scramble=True,seed=78).random(N).astype('f').T
p=np.stack([np.sqrt(u)*np.cos(v*2*np.pi),np.sqrt(u)*np.sin(v*2*np.pi),np.sqrt(1-u)],axis=1)
def solve(pts,normals):
    out=[]
    for i in range(0,len(pts),max(1,262144//N)):
        z=normals[i:i+262144//N]
        x=np.cross(z,[0.,0.,1.]).astype('f')
        x[np.abs(z[:,2])>.9999]=[1,0,0]
        x/=np.maximum(1e-6,np.linalg.norm(x,axis=-1,keepdims=True))
        y=np.cross(z,x)
        rot=np.stack([x,y,z],axis=1)
        d=(p@rot).reshape(-1,3)
        origin=np.repeat(pts[i:i+len(z)]+.007*z,N,axis=0)
        r=s.run(origin,d,output=1)['tfar'].reshape(-1,N)
        # Short radius for joinery. Falloff to avoid darkening entire facades or glass.
        occ=np.maximum(0,1-r/2.5)**1.35
        if route:occ=.56*occ+.44*np.maximum(0,1-r/15.)**1.09
        light=np.clip(1.-(.952 if route else .74)*np.mean(occ,axis=1),.17 if route else .35,1)
        light[~np.isfinite(light)]=1
        out.append(light)
    return np.concatenate(out)
start=time.time()
names=[];allvals=[]
for j,(name,mesh,loops,verts) in enumerate(jobs):
    job=np.load(root/f'{j}.npz')
    light=solve(job['probe'],job['normal'])
    assert len(light)==loops
    allvals.append(light)
    np.save(root/f'{j}.npy',np.round(light*255).astype(np.uint8))
    if j%10==0:print(j,name,loops,np.percentile(light,[5,50,95]).round(3),round(time.time()-start,1),flush=True)
print('Done',len(jobs),N,np.percentile(np.concatenate(allvals),[1,5,50,95]).round(3),round(time.time()-start,1))

