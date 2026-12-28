"""Metric section tools. Operations clip existing material groups in the staging scene."""
from stage import *
from scipy.interpolate import CubicHermiteSpline,PchipInterpolator
def compact(g,delta=.0006):
    return clean(sh.union_all([q for q in pieces(g) if q.area>delta]))
def shaded(z,p):
    return sum(p)/len(p)
def cells(bounds,steps=(2.5,2.5)):
    x0,y0,x1,y1=bounds
    xx=np.linspace(x0,x1,math.ceil((x1-x0)/steps[0])+1)
    yy=np.linspace(y0,y1,math.ceil((y1-y0)/steps[1])+1)
    grid=np.array(np.meshgrid(xx,yy)).transpose(1,2,0)
    return sh.set_precision(sh.box(*grid[:-1,:-1].reshape(-1,2).T,*grid[1:,1:].reshape(-1,2).T),.0005)
def terrain(plan,key,poly,mat,fn,spacing=None,side=None,edge=None,skip=None):
    # Surface with a triangulated grade, and skirts only on exterior edges.
    if poly.is_empty:return
    parts=([poly] if not spacing else sh.intersection(cells(poly.bounds,spacing),clean(poly)))
    tri=[t for part in parts for t in triangles(part)]
    if not tri:return
    p=np.array(tri)
    a=p.reshape(-1,2)
    z=fn(a[:,0],a[:,1])
    xyz=np.c_[a,z].reshape(-1,3,3)
    assert np.isfinite(xyz).all()
    normal=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
    good=(normal[:,2]>3e-7)
    for patch in xyz[good].tolist():plan.faces[key].append([mat,patch])
    if side is None:return
    e=np.concatenate([xyz[:,[j,(j+1)%3]] for j in range(3)])
    swap=(e[:,0,0]>e[:,1,0])|((e[:,0,0]==e[:,1,0])&(e[:,0,1]>e[:,1,1]))
    a=e.copy();a[swap]=a[swap,::-1]
    _,ind,num=np.unique(a[:,:,:2].reshape(-1,4),axis=0,return_index=True,return_counts=True)
    ext=e[ind[num==1]]
    use=sh.distance(sh.points(ext[:,:,:2].mean(1)),poly.boundary)<.0012
    if skip is not None:use&=sh.distance(sh.points(ext[:,:,:2].mean(1)),skip)>.0012
    for a,b in ext[use]:
        if dist(a[:2],b[:2])>.0006:
            h=side(a,b) if callable(side) else side
            if h is None:continue
            bottom=min(h,a[2]-.006,b[2]-.006)
            plan.faces[key].append([edge or mat,[[*a[:2],bottom],[*b[:2],bottom],b.tolist(),a.tolist()]])
def knots(pts,step=1.5,rates=None):
    p=np.array(pts)
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    v=np.gradient(p,t,axis=0) if rates is None else rates
    h=CubicHermiteSpline(t,p,v)
    return t,h,np.r_[0,np.concatenate([np.linspace(a,b,1+math.ceil((b-a)/step))[1:]for a,b in zip(t,t[1:])])]
def offsetPath(path,d):
    return path.offset_curve(-d,quad_segs=5,join_style='mitre')
def narrowBand(path,d,w):return offsetPath(path,d).buffer(w/2,join_style='mitre',cap_style='flat')

class Modify:
    def __init__(self,sc):
        self.sc=sc
        self.plan=Plan((0,0),0)
        self.cuts=defaultdict(list)
    def add(self,k,g):
        if not g.is_empty:self.cuts[k].append(g)
    def markings(self,g):
        for k in ['交通 · 中心黄线','交通 · 边缘白线']:self.add(k,g)
    def carve(self,k,g):
        # For non-flat source polygons, clip the projection and interpolate heights and UVs.
        sc=self.sc
        g=clean(g)
        xmin,ymin,xmax,ymax=g.bounds
        sh.prepare(g)
        ids=[];added=[]
        planar=[]
        for entry in sc.sources(k):
            i,slot,v,uv=entry
            if max(p[0]for p in v)<xmin or min(p[0]for p in v)>xmax or max(p[1]for p in v)<ymin or min(p[1]for p in v)>ymax:continue
            p=np.array(v);q=p[:,:2];poly=Polygon(q)
            if np.ptp(p[:,2])<.00008 or poly.area<.000001:
                planar.append(entry);continue
            a,b=max(((u,w)for u in q for w in q),key=lambda t:dist(*t))
            if poly.area<dist(a,b)*.00012:
                planar.append(entry);continue
            if not poly.is_valid:poly=poly.buffer(0)
            if not g.intersects(poly):continue
            remain=poly-g
            if poly.area-remain.area<1e-8:continue
            ids.append(i)
            ccw=sh.is_ccw(sh.LinearRing(q))
            for t in triangles(remain):
                z=np.array(t if ccw else t[::-1])
                if not Polygon(z.astype('f')).area>1e-7:continue
                weights=np.linalg.lstsq(np.c_[q-q[0],np.ones(len(q))].T,np.c_[z-q[0],np.ones(3)].T,rcond=1e-7)[0].T
                added.append((slot,np.c_[z,weights@p[:,2]].tolist(),(weights@uv).tolist() if uv else []))
        if planar:self.plan.cut({k:planar},g,[k])
        if ids:
            print('Graded',k,len(ids),len(added))
            ii,aa=self.plan.edits.setdefault(k,[[],[]])
            ii.extend(ids);aa.extend(added)
    def build(self,name,extra=None):
        for k,g in self.cuts.items():self.carve(k,sh.union_all(g))
        # Blender evaluates area in float32, with cyclic indexing. A world-space
        # submillimetre remnant may collapse when viewed from the opposite corner.
        for k,(_,added) in self.plan.edits.items():
            ids=[i for i,(_,v,_)in enumerate(added)if len(v)==3]
            if not ids:continue
            t=np.float32([added[i][1]for i in ids])
            smallest=np.minimum.reduce([np.linalg.norm(np.cross(t[:,i-1]-t[:,i],t[:,i-2]-t[:,i]),axis=1)for i in range(3)])
            thin=np.array(ids)[smallest<2e-10]
            if len(thin):
                print('Sliver',k,len(thin))
                for i in reversed(thin):added.pop(i)
        self.sc.export(self.plan,name,extra)

