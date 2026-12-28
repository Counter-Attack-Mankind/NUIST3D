"""East and central distributor roads. Measured in the existing campus metre frame."""
from busposes import *
from cuttings import *
from levels import smooth
from scipy.ndimage import gaussian_filter1d
from shapely.ops import nearest_points
from shapely import union_all
def unit(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
def normal(v):return v[...,::-1]*[-1,1]
def merge(geoms):return compact(union_all(geoms))
def safe(g):return compact(g.buffer(.002,quad_segs=1,join_style='mitre').buffer(-.002,quad_segs=1,join_style='mitre'))
def curve(g,shifts=None,smooth_length=1.83):
    t=np.linspace(0,g.length,math.ceil(g.length/.72)+1)
    xy=sh.get_coordinates(sh.line_interpolate_point(g,t))
    if shifts:
        knots,slide=np.array(shifts).T
        xy+=normal(unit(np.gradient(xy,axis=0)))*PchipInterpolator(knots,slide)(np.clip(t,min(knots),max(knots)))[:,None]
    sm=gaussian_filter1d(xy,smooth_length/.72,axis=0,mode='nearest') if smooth_length else xy
    return LineString(xy+(sm-xy)*smooth(np.minimum(t,g.length-t)/5.4)[:,None]).simplify(.008)
class Strip:
    def __init__(self,line,profile,walk=2.82):
        self.line=line
        p=np.array(line.coords)
        self.t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
        v=normal(unit(np.diff(p,axis=0)))
        n=np.vstack([v[0],(v[:-1]+v[1:])/2,v[-1]])
        self.n=n/np.sum(n*n,axis=1)[:,None]
        self.p=p
        self.walk=walk
        self.profile=np.array(profile)
        self.length=self.t[-1]
    def station(self,x,y):return sh.line_locate_point(self.line,sh.points(x,y))
    def width(self,u):
        v=np.interp(u,*self.profile.T)
        return v
    def frame(self,t):
        return (np.stack([np.interp(t,self.t,q)for q in self.p.T],axis=-1),
                np.stack([np.interp(t,self.t,q)for q in self.n.T],axis=-1))
    def point(self,t,d=0):
        a,n=self.frame(t)
        return a+n*np.asarray(d)[...,None]
    def samples(self,a,b):
        a=max(a,0);b=min(b,self.length)
        if b-a<.002:return None
        time=np.r_[self.t,self.profile[:,0]]
        return np.unique(np.r_[a,time[(time>a+.001)&(time<b-.001)],b])
    def patch(self,a,b,l,r):
        t=self.samples(a,b)
        if t is None:return Polygon()
        w=self.width(t)
        pts=[self.point(t,c(w) if callable(c) else c)for c in [l,r]]
        return clean(Polygon(np.vstack([pts[0],pts[1][::-1]])))
    def lane(self,a=0,b=5000,expand=0):
        return self.patch(a,b,lambda w:-w-expand,lambda w:w+expand)
    def mark(self,a,b,d,width=.138):
        return self.patch(a,b,lambda w:(d(w)if callable(d)else d)-width/2,lambda w:(d(w)if callable(d)else d)+width/2)
    def zebra(self,station,span=3.6,pitch=.96):
        w=self.width(station)-.34
        count=round(w*2/pitch)
        pitch=2*w/count
        return merge([self.patch(station-span/2,station+span/2,-w+i*pitch+.198*pitch,-w+i*pitch+.715*pitch)for i in range(count)])
    def local(self,t,along=1):
        u,v=self.frame(t);return Plan(u,degrees(math.atan2(-v[0],v[1]))+(180 if along<0 else 0))
    def arrow(self,t,sign,d=1.79,bend=False):
        ring=[(-2,-.092),(.78,-.092),(.6,-.382),(2,.0),(.6,.382),(.78,.092),(-2,.092)]
        if bend:
            ring=[(-2,-.10),(.6,-.1),(.6,-.28),(.309,-.185),(.722,-1.02),(1.129,-.185),(.81,-.28),(.81,.10),(-2,.10)]
        return clean(self.local(t,sign).apply(translate(Polygon(ring),0,-d)))

def add_layer(plan,key,g,m,fn,lo=None,edge='curb',regions=()):
    # Only add stations where the surface changes level. Split at all specified levels.
    if g.is_empty:return
    g=clean(g)
    if callable(fn):
        zfn=lambda x,y:np.broadcast_to(fn(x,y),np.shape(x))
        core=g
        for area,size in regions:
            if not core.intersects(area):continue
            part=core&area
            terrain(plan,key,part,m,zfn,size)
            core=core-area
        terrain(plan,key,core,m,zfn)
    else:plan.surface(key,g,m,fn)
    if lo is not None:skirts(plan,key,g,fn,lo,edge,regions)
def skirts(plan,key,g,fn,lo,m,regions=()):
    if g.is_empty:return
    pairs=np.array([[a,b]for a,b in sides(g)if dist(a,b)>.00045])
    if not len(pairs):return
    if regions:
        long=np.linalg.norm(pairs[:,1]-pairs[:,0],axis=1)>1.1
        near=sh.intersects(sh.linestrings(pairs),sh.union_all([area for area,s in regions]))
        split=long&near
        out=pairs[~split].tolist()
        for a,b in pairs[split]:
            v=np.linspace(a,b,math.ceil(dist(a,b)/1.1)+1)
            out.extend(zip(v,v[1:]))
        pairs=np.asarray(out)
    v=pairs.reshape(-1,2)
    z=fn(*v.T)if callable(fn)else fn
    h=lo(*v.T)if callable(lo)else lo
    vs=np.c_[v,np.broadcast_to(z,len(v))].reshape(-1,2,3)
    low=np.c_[v,np.minimum(h,np.broadcast_to(z,len(v))-.001)].reshape(-1,2,3)
    for a,b in zip(vs,low):plan.faces[key].append([m,[b[0].tolist(),b[1].tolist(),a[1].tolist(),a[0].tolist()]])
def stripe(plan,key,g,white,yellow,height,lo,regions=(),mat='NUIST_VTarmac'):
    chalk=compact(g&white)
    ochre=compact((g&yellow)-chalk)
    paved=compact(g-chalk-ochre)
    assert abs(g.area-chalk.area-ochre.area-paved.area)<.145,(key,g.area,paved.area,ochre.area,chalk.area)
    for q,m in [(paved,mat),(chalk,'中苑 · chalk'),(ochre,'Yellow11')]:
        add_layer(plan,key,q,m,height,regions=regions)
    skirts(plan,key,g,height,lo,'curb',regions)
def plantings(sc,bounds):
    for k,o in sc.objects(bounds):
        if o['users']<2 or o['size'][2]<1.3 or not o['mesh'].startswith(('Tevy','Kiln')):continue
        yield k,o,Point(o['pos'][:2])
def as_names(sc,keys):return [sc.key(k)if isinstance(k,int)else k for k in keys]
def transition(k,mask,sc):
    g=sc.outline(k)
    return compact(g&mask)
class Grid(Modify):
    def __init__(self,sc):
        super().__init__(sc)
        self.moves={};self.target={};self.specs={}
    def cut(self,mask,items):
        for k in as_names(self.sc,items):
            if not self.sc.has(k):raise ValueError(k)
            self.add(k,mask)
    def relocate(self,k,xy,z,why):
        self.moves[k]=[float(xy[0]),float(xy[1]),float(z),why]
    def complete(self,name):
        self.build(name,dict(trees=self.moves,targets=self.target,specs=self.specs))
def tree_near(a,xy):
    u=a.line.project(Point(xy));p,n=a.frame(u)
    return u,float((xy-p)@n/np.dot(n,n))
def openings(a,blocks,begin=0,end=9999):
    for s,w in sorted(blocks):
        if begin<s-w:yield begin,min(s-w,end)
        begin=max(begin,s+w)
        if begin>end:return
    if begin<end:yield begin,end
def linework(a,blocks,zebras,stop=9999,start=0,third=False,dash=False):
    y=[];w=[]
    cuts=blocks+[(s,2.12)for s in zebras]
    for u,v in openings(a,cuts,start,min(stop,a.length)):
        if v-u<.2:continue
        if dash:
            y.extend(a.mark(t,min(t+3.94,v),0)for t in np.arange(u,v,6.81))
        else:y.append(a.mark(u,v,0))
        for sign in [-1,1]:
            w.append(a.mark(u,v,lambda x:sign*(np.minimum(3.18,x-.42)if third else x-.31),.131))
    w.extend(a.zebra(z)for z in zebras)
    return w,y

