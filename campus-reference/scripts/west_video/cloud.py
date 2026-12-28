"""Private geometric check from matched views. Never write source pixels or texture data.
Coordinates are approximate in the model frame. The ground scale depends on the camera height.
Only overlapping neighbourhoods of separate whole-second estimates are retained.
"""
from resection import *
from scipy.spatial import cKDTree
from collections import defaultdict
from math import sin,cos
out=work/'cloud'
out.mkdir(exist_ok=True)
poses=np.array([r['pose'] for r in json.loads(Path('data/reconstruction/west_video/track.json').read_bytes())])
origin=poses[:,[0,2,1]]*[1,-1,1]
prior=np.array([r['pose']for r in json.loads((work/'prior.json').read_bytes())])
def basis(t):
    a,p,r=poses[t,3:]
    u=np.array([cos(a),sin(a),0])
    h=np.array([sin(a)*sin(p),-cos(a)*sin(p),cos(p)])
    d=np.array([-sin(a)*cos(p),cos(a)*cos(p),sin(p)])
    return np.stack([u*cos(r)+h*sin(r),u*sin(r)-h*cos(r),d])
def solve():
    # Samples at corners and on sloped walls remain estimates. Reject distant extrapolation.
    rows=[]
    for folder in sorted((work/'stereo').glob('*/*/*')):
        if not folder.is_dir() or not any(folder.glob('*.npz')):continue
        key=folder.relative_to(work/'stereo')
        s=Segment(work/'sfm'/key.with_suffix('.npz'),prior)
        temp=[]
        for f in sorted(folder.glob('*.npz'),key=lambda p:int(p.stem)):
            t=int(f.stem)
            i=s.index(t)
            assert abs(s.t[i]-t)<.0001
            with np.load(f) as rec:
                pts=(rec['xyz']-s.track3[i])@s.R[i].T
                n=rec['n']
            rel=pts@basis(t)
            norm=np.linalg.norm(rel,axis=1)
            # Estimate ground in a narrow, forward-looking cone. Only use a well-supported peak.
            mask=(pts[:,2]>1)&(pts[:,2]<10)&(abs(pts[:,0])<1.45)&(rel[:,2]<-.4)&(rel[:,2]>-2.2)
            d=-rel[mask,2]
            factor=np.nan
            if len(d)>=28:
                hist,bins=np.histogram(d,bins=45,range=(.4,2.2))
                counts=np.convolve(hist,[1,1,1,1,1],mode='same')
                j=counts.argmax()
                hi=d[abs(d-bins[j]-.02)<.1]
                if len(hi)>=max(.36*len(d),24):
                    factor=1.075/np.median(hi)
            a,b=max(i-8,0),min(i+9,len(s.t))
            stride=np.linalg.norm(np.diff(s.track3[a:b],axis=0),axis=1).sum()
            arc=np.stack([np.interp(s.t[a:b],np.arange(len(origin)),p) for p in origin.T],axis=1)
            ratio=np.linalg.norm(np.diff(arc,axis=0),axis=1).sum()/max(.01,stride)
            keep=(n>=3)&(norm<55)&(pts[:,2]>1.1)
            temp.append([t,rel[keep].astype('f'),n[keep],factor,ratio])
        for t,rel,n,g,r in temp:
            local=[f for v,_,_,f,_ in temp if abs(v-t)<=3 and np.isfinite(f)]
            if local:
                scale=np.median(local)
                if np.isfinite(g) and abs(g/scale-1)<.19:scale=.55*scale+.45*g
            else:
                # Blank paving can lack texture. In those cases use the local baseline
                # of the fitted route only when several speed ratios agree. Mark these
                # as weaker scale estimates and require two matching other seconds.
                ratios=[q for v,_,_,_,q in temp if abs(v-t)<=2 and .5<q<2]
                if len(ratios)<3:continue
                scale=np.median(ratios)
                if np.median(abs(np.array(ratios)-scale))>.14*scale:continue
            if not .57<scale<1.85:continue
            p=origin[t]+rel*scale
            mask=(p[:,2]>-.45)&(p[:,2]<36.)&(np.linalg.norm(p-origin[t],axis=1)<32.)
            rows.append([t,key.as_posix(),len(p),int(mask.sum()),float(scale),float(r),len(local)])
            np.savez(out/(str(t)+'-'+key.as_posix().replace('/','_')+'.npz'),xyz=np.float32(p[mask]),n=n[mask],weak=int(not local))
    (out/'jobs.json').write_text(json.dumps(rows))
    print('Stereo batches',len(rows),'whole seconds',len(set(r[0] for r in rows)),'points',sum(r[3]for r in rows),
          'ground scale 5/50/95',np.percentile([r[4]for r in rows],[5,50,95]))
def read(t,jobs):
    entries=[out/(str(t)+'-'+r[1].replace('/','_')+'.npz') for r in jobs if r[0]==t]
    if not entries:return np.empty((0,5),'f')
    rows=[]
    for path in entries:
        with np.load(path)as a:rows.append(np.column_stack((a['xyz'],a['n'],np.full(len(a['n']),a['weak'],dtype='u1'))))
    return np.vstack(rows)
def filter_points():
    frames={};trees={};results=[]
    jobs=json.loads((out/'jobs.json').read_bytes())
    for t in range(len(poses)):
        for j in range(max(0,t-3),min(t+4,len(poses))):
            if j not in frames:
                a=read(j,jobs);frames[j]=a
                trees[j]=cKDTree(a[:,:3])
        p=frames[t]
        xyz=p[:,:3]
        hits=np.zeros(len(xyz),'i')
        dist=np.linalg.norm(xyz-origin[t],axis=1)
        for j,tree in trees.items():
            # Do not count multiple camera solves at the same timestamp as separate views.
            if abs(t-j)>3 or np.linalg.norm(origin[t]-origin[j])<.72:continue
            near=tree.query(xyz,distance_upper_bound=.55)[0]
            hits+=near<np.minimum(.55,.12+.019*dist)
        frames.pop(t-3,None);trees.pop(t-3,None)
        keep=hits>=1+p[:,4]
        results.append(np.float32(np.column_stack((p[keep,:4],np.full(int(keep.sum()),t),hits[keep],p[keep,4]))))
    cloud=np.vstack(results)
    order=np.argsort(64*cloud[:,6]-cloud[:,5]*8-cloud[:,3],kind='stable')
    # Keep the best-supported match in each 5 cm voxel.
    xyz=np.int32(np.floor(cloud[order,:3]*20)).astype(np.int64)
    key=xyz[:,0]*2**34+xyz[:,1]*2**15+xyz[:,2]
    pick=np.unique(key,return_index=True)[1]
    points=cloud[order[pick]]
    np.save(out/'geometry.npy',points)
    print('Matched across time',len(cloud),'voxels',len(points),'seconds',len(np.unique(points[:,4])))
    with (work/'West-Check.ply').open('wb')as f:
        title=['ply','format binary_little_endian 1.0','comment approximate model metres, local QA only, no faces',
            'element vertex '+str(len(points)),'property float x','property float y','property float z',
            'property uchar votes','property ushort second','property uchar neighbours','property uchar path_scale','end_header','']
        f.write(('\n'.join(title)).encode())
        packed=np.empty(len(points),dtype='f4,f4,f4,u1,u2,u1,u1')
        for j,k in enumerate(packed.dtype.names):packed[k]=points[:,j]
        packed.tofile(f)
def slice_cloud():
    pts=np.load(out/'geometry.npy')
    tree=cKDTree(pts[:,:2])
    rows=[]
    for t in range(len(poses)):
        a=poses[t,3]
        indices=tree.query_ball_point(origin[t,:2],32.05)
        sub=pts[indices]
        x,y=(sub[:,:2]-origin[t,:2]).T
        u=x*cos(a)+y*sin(a)
        depth=y*cos(a)-x*sin(a)
        valid=(abs(depth)<.38)&(abs(u)<=32)
        pairs=np.stack((u[valid],sub[valid,2]),axis=1)
        # 5 cm plot bins. Keep the highest vertical resolution near the grade.
        pairs=np.unique(np.rint(pairs*20).astype('i'),axis=0)
        rows.append(pairs.ravel().tolist())
    print('Slice density 0/25/50/75/100',np.percentile([len(r)//2 for r in rows],[0,25,50,75,100]))
    (work/'support.js').write_text('const supports='+json.dumps(rows,separators=(',',':'))+';\n',encoding='utf8')
if __name__=='__main__':
    solve()
    filter_points()
    slice_cloud()
