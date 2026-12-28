"""Local QA only. Constrain a relative-depth fit by map anchors and forward optical flow.
Usage: alignment.py fov | fit [samples]. Render with rays.py after making a candidate.
All weights and bounds regularise an estimate, they do not recover metric GPS fixes.
"""
from pathlib import Path
import os,sys,math,json,time
os.environ['OPENBLAS_NUM_THREADS']='1'
sys.path.insert(0,'.work/vref/fit')
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.stats.qmc import Halton
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from math import radians,degrees
work=Path('.work/vref')
track=json.loads(Path('.work/vref/coarse.json').read_bytes())
mesh=np.load(work/'rays.npz')
sc=EmbreeScene()
tr=TriangleMesh(sc,mesh['vertices'],mesh['indices'])
D2R=np.pi/180.
flow=np.asarray([[i/30,x-360,268-y,c] for i,n,v,m in json.loads((work/'flow.json').read_bytes())
                 if v and v[2]>.54 for x,y,c,r in [v]])
poses=np.array([i['pose'] for i in track])
east,up,minusnorth,yaw,pitch=poses.T
yaw=np.unwrap(yaw)
speed=np.gradient(east)+1j*np.gradient(-minusnorth)
direction=np.unwrap(np.angle(speed)-np.pi*.5)
def wrap(a):
    return (a+np.pi)%(np.pi*2)-np.pi
def prior(fov):
    # Direction of optical expansion on straight segments corresponds to the ground tangent.
    focal=270/math.tan(radians(fov)/2)
    a=[]
    for t in range(len(poses)):
        tracks=flow[abs(flow[:,0]-t)<.47]
        vx,vy=np.median(tracks[:,1:3],axis=0) if len(tracks)>=7 else (37,13)
        pan=np.arctan(np.clip(vx,-12,80)/focal)
        tilt=-np.arctan(np.clip(vy,-35,45)/focal)
        align=np.clip(1-abs(wrap(direction[t]-yaw[t]))/radians(15),0,1)
        if abs(speed[t])<1.7 or len(tracks)<7:align=0
        a.append([east[t],-minusnorth[t],up[t],yaw[t]+pan*align,tilt])
    return np.array(a)
def points(dx):
    r,c=np.mgrid[3:118:dx,3:158:dx]
    ok=(r<99)|(c<127)
    return r[ok],c[ok]
def render(poses,fov,r,c):
    x,y,z,yaw,tilt=poses.T
    u=((c+.5-80)/60*math.tan(radians(fov/2))).astype('f')
    v=((59.5-r)/60*math.tan(radians(fov/2))).astype('f')
    # Camera axes in Blender coordinates, forward to +Y.
    ca,sa=np.cos(yaw),np.sin(yaw)
    cp,sp=np.cos(tilt),np.sin(tilt)
    rot=np.array([[ca,sa,np.zeros_like(ca)],[sa*sp,-ca*sp,cp],[-sa*cp,ca*cp,sp]],'f').transpose(2,0,1)
    d=np.stack([u,v,np.ones_like(u)],1)@rot
    origins=np.repeat(poses[:,:3].astype('f'),len(u),0)
    tfar=sc.run(origins,d.reshape(-1,3),output=1)['tfar'].reshape(-1,len(u))
    return 1/np.clip(tfar,1.85,120)
def correlation(a,b,w):
    w=w/w.sum()
    a=a-(a*w).sum(-1,keepdims=True)
    b=b-(b*w).sum(-1,keepdims=True)
    return (a*b*w).sum(-1)/np.sqrt((a*a*w).sum(-1)*(b*b*w).sum(-1)+1e-12)
def compare(t,ps,fov,step=3):
    r,c=points(step)
    real=np.load(work/'depth-real'/f'{t}.npy')[r,c]
    mask=np.ones_like(real)
    if 45<=t<=52 or 66<=t<=86 or 165<=t<=170 or 275<=t<=285 or 305<=t<=328:
        mask[(r>52)&(r<87)]=.26
    if 362<=t<=368 or t>388:mask[(c>67)&(r>13)&(r<86)]=.17
    if 127<=t<=132 or 220<=t<=231:mask[(r<60)&(c>74)]=.35
    full=[]
    for n in range(0,len(ps),32):
        sim=render(ps[n:n+32],fov,r,c)
        # Balance lateral structure against the strong floor-to-sky gradient.
        overall=correlation(sim,real,mask)
        top=correlation(sim,real,mask*(r<71))
        sides=correlation(sim,real,mask*(np.abs(c-80)>29)*(r>32)*(r<92))
        full.append(overall*.45+top*.25+sides*.30)
    return np.concatenate(full)
def fit(t,ps,fov,q):
    p=ps[t]
    tangent=direction[t]
    # Limit along-track and lateral displacement. Slowdowns and turns allow less travel.
    meters=min(5,max(1.,abs(speed[t])*.84))
    lateral=.74 if t>=43 else 1.2
    unit=np.array([[-np.sin(tangent)*meters,np.cos(tangent)*meters,0,0,0],
                   [np.cos(tangent)*lateral,np.sin(tangent)*lateral,0,0,0],
                   [0,0,0,radians(13),0],[0,0,0,0,radians(7)]])
    penalty=np.array([.022,.022,.057,.053])
    def test(x,step):
        sims=compare(t,p+x@unit,fov,step)
        rank=sims-(x**2*penalty).sum(1)
        return sims,rank
    sims,rank=test(q,4)
    # Multi-start small steps around the best candidates, followed by denser verification.
    seeds=q[np.argsort(-rank)[:5]]
    refine=np.clip(seeds[:,None,:]+q[None,1:41,:]*.258,-1,1).reshape(-1,4)
    y=np.vstack((seeds,refine))
    s,v=test(y,3)
    pool=np.vstack((q[:1],y[np.argsort(-v)[:12]]))
    s,v=test(pool,2)
    i=np.argmax(v)
    return dict(t=t,prior=p.tolist(),pose=(p+pool[i]@unit).tolist(),offset=pool[i].tolist(),
                initial=float(s[0]),best=float(s[i]),gain=float(v[i]-v[0]))
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='fov':
        # Global focal-length sensitivity. Use a separate uniform sample of the straight sections.
        out=[]
        for fov in range(55,94,3):
            ps=prior(fov)
            scores=[float(compare(t,ps[t:t+1],fov,2)[0]) for t in range(1,392,4)]
            out.append([fov,scores])
            print(fov,round(np.mean(scores),4),round(np.median(scores),4),flush=True)
        (work/'fov.json').write_text(json.dumps(out))
    elif cmd=='fit':
        fov=float(sys.argv[2]);samples=int(sys.argv[3]) if len(sys.argv)>3 else 192
        ps=prior(fov)
        q=np.vstack([np.zeros((1,4)),Halton(4,seed=516).random(samples)*2-1])
        start=time.time()
        with (work/'alignment.jsonl').open('w') as f:
            for t in range(392):
                row=fit(t,ps,fov,q)
                print(json.dumps(row),file=f,flush=True)
                if t%10==0:print(t,round(row['best'],3),round(time.time()-start,1),flush=True)

