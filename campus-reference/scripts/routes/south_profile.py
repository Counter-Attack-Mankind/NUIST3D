"""Wenchang. Road surface constrained by the realignment of the two paths in R 677–731."""
from cuttings import *
from levels import edge,smooth
W='文畅地下通道 · 纵坡与挡墙'
side='文畅 · 文德楼侧路'
shoulder='文畅 · 路边与坡沿'
# Existing stations retain approximate centre, service road stays at East grade.
p=np.array(read('data/central/relief.json')['crossings']['文畅']['profile'])
p[4:8,:2]+=[[0,-.26],[-.5,-.77],[-.9,-1.14],[-1.54,-1.8]]
p[8,:2]-=[.61,.48]
p[:,3]=[2.5,4.08,4.36,4.36,4.36,4.36,4.36,4.12,3.49,2.50]
p[:,2]=[.02968,-4.03,-8.14,-10.18,-11.08,-11.02,-10.95,-10.62,-10.14,-9.96402]
# Round the turn onto the south perimeter road. Its original approach and
# the branch had two separately bevelled ends and a missing triangular fillet.
u=np.subtract(axis(57).coords[-2],axis(57).coords[-1])
u/=np.linalg.norm(u)
junction=p[-1,:2].copy()
p[-1,3]=2.93
p=np.vstack([p,[*(junction+u*5.27),-9.96402,2.70],[*(junction+u*10.0),-9.96402,2.50]])
far=junction+u*10
v=u[::-1]*[-1,1]
link=clean(Polygon([far+u*a+v*b for a,b in [(0,-4),(0,3),(-13,3),(-13,-4)]]))
t,s,step=knots(p[:,:2],.81)
roof1,roof2=t[3]-.71,t[6]+5.42
grade=PchipInterpolator(t,p[:,2]);width=PchipInterpolator(t,p[:,3])
def station(u):
    d=s(u,1)
    n=d[:,::-1]*[-1,1]/np.linalg.norm(d,axis=1)[:,None]
    return s(u),n,grade(u),width(u)
def profile():
    ticks=np.unique(np.r_[step,roof1,roof2])
    xy,n,z,w=station(ticks)
    cfg=np.c_[ticks,xy,z,w,n]
    return cfg,clean(Polygon(np.vstack([xy-w[:,None]*n,(xy+w[:,None]*n)[::-1]])))
def walkline():
    a,b=axis(124).coords[1:3]
    start=np.array(b)+.101*(np.array(a)-b)
    a,b=axis(124).coords[5:7]
    end=np.array(a)+.087*(np.array(b)-a)
    q=np.array([start,[448.3,-23.15],[444.6,-22.10],[439.4,-18.1],
        [433.68,-12.15],[425.20,-3.14],[418.18,4.39],[414.57,9.7],end])
    r=np.gradient(q,axis=0);r[0]=np.array(axis(124).coords[2])-np.array(axis(124).coords[1]);r[-1]=np.subtract(b,a)
    tt,h,ticks=knots(q,1,r/np.linalg.norm(r,axis=1)[:,None])
    return LineString(h(ticks))
def prep():
    cfg,g=profile()
    sc=Scene()
    patch=Modify(sc);plan=patch.plan
    path=walkline();line=LineString(cfg[:,1:3])
    triangles_,slots_=sc.tops(W)
    old=sh.union_all(sh.polygons(triangles_[slots_==0,:,:2]))
    oldside=sc.outline(sc.key(124))
    mask=box(402,-30.8,453.9,15.11)
    r=clean(path.buffer(2.5,join_style='mitre',cap_style='flat')&mask)
    # Preserve actual T-joints. Never fill the substrate below the open approaches.
    a=box(304,-49,460,35)
    start=sc.project(a,lambda k,o:k.startswith(('R11 · 场地','R11 · 沿路','Campus','Ground','Central · 草坪','Footways','R682188170','R586028697','R971606030')))
    empty=clean(a-sh.union_all(list(start.values()))-old-oldside)
    new=sh.union_all([q for q in pieces(empty) if q.area>.05 and q.distance(old)<1])
    reserve=clean(old|(oldside&mask)|new|(sc.outline(sc.key(57))&link))
    print('Missing',round(new.area,3),'span',round(reserve.area,2),'affected',[(k,round(q.intersection(g).area,2),round(q.intersection(r).area,2))for k,q in start.items()])
    print('Main',g.area,'extra',round((g-reserve).area,3),'secondary',r.area,'extra',round((r-reserve).area,3),'mutual',g.intersection(r).area,'distance',round(g.distance(r),3))
    for name,obj in [('main',g-reserve),('side',r-reserve)]:
        for q in pieces(obj):
            if q.area>.001:print(name,round(q.area,3),np.round(q.bounds,2))
    return sc,patch,cfg,g,r,path,mask,reserve


def crown(x,y):
    # Blend the surface towards the top of the cladding; preserve the plaza edges.
    d=x-edge(y)
    points=sh.points(x,y)
    d0=sh.line_locate_point(centre,points)
    off=np.maximum(sh.distance(points,centre)-width(d0),0)
    old=np.where(d<-.05,-.084,-10*smooth((d+.18)/1.6)-.08)
    f=smooth((d0-47)/(roof1-47))
    h=np.where(d0<=roof1,-.084-3.54*f,-3.624+3.54*smooth((d0-roof1)/4.35))
    east=np.where(d0<roof2,-.084-3.54*smooth((d0-roof2+6.3)/6.3),-3.624-6.456*smooth((d0-roof2)/27))
    f=smooth(off/np.where(d0<80,4.75,1.58))
    return old*f+(1-f)*np.where(d0<80,h,east)
def run():
    sc,patch,cfg,g,r,path,mask,reserve=prep()
    global centre
    centre=LineString(cfg[:,1:3])
    tops=[]
    for sign in [-1,1]:
        v=cfg[:,1:3]+cfg[:,5:7]*cfg[:,4,None]*sign
        tops.append(crown(*v.T))
    plan=patch.plan
    patch.add(sc.key(124),mask)
    patch.markings(mask|link)
    patch.add(sc.key(57),link)
    patch.add('Campus589632384',r|g)
    top=-9.9546
    # Exact colour cuts for lane and edge markings.
    marks=clean(narrowBand(path,0,.13))
    white=clean(narrowBand(path,2.19,.122)|narrowBand(path,-2.19,.122))
    for q,m in [(r-marks-white,'West asphalt'),(r&marks,'Yellow11'),(r&white,'中苑 · chalk')]:
        plan.surface(side,q,m,top)
    for a,b in sides(r):
        if Point(np.mean([a,b],axis=0)).distance(mask.boundary)>.001:plan.wall(side,[a,b],'curb',-10.21,top)
    # Road itself is generated as a station mesh in Blender.
    other=clean((reserve-g-r)-sh.union_all([sc.outline(k)for k in ('Central · 草坪','Campus589632384','R11 · 场地外缘')]))
    # Shape the landscaped cap above the dark soffit and trim to the crossing deck.
    cover=cfg[(cfg[:,0]>=roof1)&(cfg[:,0]<=roof2)]
    bands=cover[:,5:7]*(cover[:,4,None]+.114)
    cap=clean(Polygon(np.vstack([cover[:,1:3]+bands,(cover[:,1:3]-bands)[::-1]])))
    # Use the original deck as an exact plan boundary. No duplicate top faces.
    cap=clean(cap-sc.outline(sc.key(93)))
    terrain(plan,'文畅 · 过街上盖',cap,'grass',lambda x,y:crown(x,y)+.105,(.81,.81),-5.94,'tile')
    # Fill both sides with native turf. Sides reach down into the cut, but
    # only the actual slope exterior is solid, not the tunnel lane under the bridge.
    terrain(plan,shoulder,other,'grass',crown,(.83,.8),-11.46,'curb',g.boundary)
    print('Fill',other.area)
    patch.build('south_grade',dict(profile=np.c_[cfg,*tops].tolist(),roof=[roof1,roof2]))
if __name__=='__main__':run()
