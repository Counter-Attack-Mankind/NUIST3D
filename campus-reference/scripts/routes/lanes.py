"""Local obstructions on the legacy 5 m ribbons, R11.
Do not move buildings. Ease the centreline into the measured free space.
"""
from cuttings import *
from shapely.ops import substring
from scipy.ndimage import gaussian_filter1d
from levels import verge,smooth
# Way index: chainage in metres and signed realignment to local left.
profiles={
    21:[(3.1,0),(10,1.42),(15,1.54),(31,.82),(46,0)],
    42:[(92,0),(111,1.39),(120.4,2.39),(129,1.30),(143,0),(156,.27),(171,2.18),(176,2.37),(181,1.7),(197,0)],
    51:[(49,0),(61,-1.13),(73.7,-2.92),(77,-2.96),(87,-1.81),(106,0)],
    55:[(3.6,0),(11,-.43),(25,-.41),(52,0)],
    66:[(0,2.25),(7,2.36),(22,2.56),(32,.84),(45,0)],
    68:[(120,0),(132,.8),(141,2.16),(154,2.29),(162,1.74),(173,0)],
    73:[(1.2,-1.02),(8,-1.29),(25,-1.11),(41,0)],
    82:[(119,0),(135,1.02),(143,1.69),(154,1.77),(164,.54),(170,0)],
    89:[(207,0),(219,.86),(225,1.94),(232,2.04),(234.45,1.98)],
    129:[(71.3,0),(79,-1.19),(84,-1.45),(120,-1.76),(136,-1.97),(139,-1.76),(145,0)],
    145:[(133,0),(150,.85),(162,1.07),(206,1.43),(218,1.29),(233,0)],
}
CEN='Central · 草坪'
EAS='Campus589632384'
WES='West-lawn'
LABEL='校内支路 · '
def fix_path(i,marks=None):
    ax=axis(i)
    config=np.array(marks or profiles[i])
    t,d=config.T
    t[-1]=min(t[-1],ax.length)
    span=substring(ax,t[0],t[-1])
    # True endpoints with straight joins onto surviving faces.
    tt=np.linspace(t[0],t[-1],round((t[-1]-t[0])/.64)+1)
    pt=lambda u:sh.get_coordinates(sh.line_interpolate_point(ax,np.clip(u,0,ax.length)))
    v=pt(tt+.4)-pt(tt-.4)
    n=v[:,::-1]*[-1,1]/np.linalg.norm(v,axis=1)[:,None]
    pts=pt(tt)+n*PchipInterpolator(t,d)(tt)[:,None]
    if i==129:
        # Dormitory courtyard has tight radius corners at each end.
        pts=np.array([pts[0],[-886.37,210.21],[-886.84,207.82],[-888.26,205.63],
                      [-890.64,204.53],[-894.79,204.35],[-915.2,206.16],[-931.29,207.56],
                      [-943.67,208.74],[-946.49,209.15],[-948.18,210.26],pts[-1]])
        dv=np.gradient(pts,axis=0)
        t1,h,xx=knots(pts,.65,dv/np.linalg.norm(dv,axis=1)[:,None])
        pts=h(xx)
    filt=gaussian_filter1d(pts,2.62 if i not in [55,89,129] else 1.84,axis=0,mode='nearest')
    uu=smooth(np.minimum(np.arange(len(pts)),np.arange(len(pts))[::-1])/10.)
    points=pts+uu[:,None]*(filt-pts)
    line=LineString(points).simplify(.012)
    clip=span.buffer(6.4,cap_style='flat',join_style='round')
    # Cap faces perpendicular to the old axis. Smooth lane alignment, no height mask.
    start=LineString([np.array(line.coords[0])-.8*v[0],*line.coords,np.array(line.coords[-1])+.8*v[-1]])
    return start,clean(clip),line

def delineate(plan,road,centre,w,height,key,colour='West asphalt',top='curb',center=True,side=True,baselevel=None):
    white=clean((narrowBand(centre,w-.315,.123)|narrowBand(centre,-w+.315,.123))) if side else Polygon()
    yellow=clean(narrowBand(centre,0,.13)) if center else Polygon()
    for g,m in [(road-yellow-white,colour),(road&yellow,'Yellow11'),(road&white,'中苑 · chalk')]:
        plan.surface(key,g,m,height)
    if top:
        for a,b in sides(road):
            def h(p):return height(*p) if callable(height) else height
            if dist(a,b)>.00035:
                z=baselevel if baselevel is not None else min(h(a),h(b))-.223
                plan.faces[key].append([top,[(*a,z),(*b,z),(*b,h(b)),(*a,h(a))]])
def fit(patch,i,details=False):
    sc=patch.sc;plan=patch.plan
    line,win,axis0=fix_path(i)
    k=sc.key(i);old=clean(sc.outline(k)&win)
    east=i in (55,66,145);west=i in (51,129)
    grass=EAS if east else WES if west else CEN
    z=float(sc.tops(k)[0][:,:,2].max())
    ground=-10.0801 if east else -.024 if west else -.08
    # For the northern end of the canteen the old approach retains a small crossfall.
    if i==145:
        def height(x,y):
            return -9.9517+max(0,358.1-x)*.000106
    else:height=z
    # Use only the selected ribbon and its grass margin. Other roads and building entrances are hard limits.
    w=2.5
    want=clean(line.buffer(w,join_style='round',cap_style='flat',quad_segs=5)&win)
    extras=[]
    if i==51:extras=['KERB-R682188164_0','PATH-R682188164_0']
    space=clean(sc.outline(grass)&win)
    if extras:space=clean(space|sh.union_all([sc.outline(q)&win for q in extras]))
    free=clean(space|old)
    # Small surveying cracks in the old pavement are narrower than the face tolerance.
    road=compact((free.buffer(.001,quad_segs=1).buffer(-.001,quad_segs=1))&want)
    if i in [68,55]:
        # Entry apron at Reading and the realigned Qinyuan junction keep their own surface.
        road=clean(road|(old&win.boundary.buffer(.14)))
    if details:
        print(i,k,'lost',round((want-road).area,2),'new surface',round((road-old).area,1),'trees',end=' ')
        for u,o in sc.objects(road.bounds):
            if o['users']<2 or o['size'][2]<1.3 or not o['mesh'].startswith(('Tevy','Kiln')):continue
            tree=Point(o['pos'][:2])
            if tree.distance(road)<.72:print(u,np.round(tree.coords[0],1),round(tree.distance(road),2),end=' ')
        print()
        for q in pieces(want-road):
            if q.area>.28:print('  missing',round(q.area,2),np.round(q.bounds,2))
    patch.add(k,win)
    patch.markings(clean(old.buffer(.029)))
    patch.add(grass,road)
    for q in extras:patch.add(q,win)
    key=LABEL+('西苑' if west else '东苑' if east else '中苑')
    delineate(plan,road,line,w,height,key)
    rest=compact(old-road)
    if i==51:
        # Keep the flanking pedestrian space. Continue the original western sidewalk around the wing.
        foot=clean((sc.outline(extras[1])&win)-road)
        kerbs=clean((sc.outline(extras[0])&win)-road)
        area=clean((foot|kerbs|rest|space)-road)
        for d in [-1,1]:
            guide=offsetPath(line,-d*w)
            walkzone=clean(area&guide.buffer(1.86,cap_style='flat',join_style='round'))
            if d>0:walkzone=clean(walkzone&(foot|kerbs))
            kerb=clean(walkzone&guide.buffer(.177,cap_style='flat',join_style='round'))
            walk=compact(walkzone-kerb)
            patch.add(grass,walkzone)
            plan.surface(key,kerb,'curb',.16,-.178)
            plan.surface(key,walk,'block',.103,-.18,'curb')
            if d<0:rest=clean(rest|foot|kerbs)
            rest=clean(rest-walkzone)
    mat={'Central · 草坪':'中苑 · 春草',EAS:'E5 · 地被',WES:'052 Grass52'}[grass]
    plan.surface(key+'边地',rest,mat,ground,ground-.105)
    return axis0,road
def connect(patch,i):
    sc=patch.sc
    main='P8 road' if i==34 else 'V9 road'
    old=sc.key(i)
    seg=substring(axis(i),1.74 if i==34 else 1.17,11.5)
    g=clean(seg.buffer(2.5,cap_style='flat'))
    p,m=sc.tops(main)
    ref=seg.interpolate(.35)
    idx=np.argmin(sh.distance(sh.polygons(p[:,:,:2]),ref))
    vec=np.linalg.solve(np.c_[p[idx,:,:2],np.ones(3)],p[idx,:,2])
    assert abs(vec[0])<.04
    z=sc.tops(old)[0][:,:,2].max()
    def height(x,y):
        u=smooth((seg.project(Point(x,y))-2.85)/(seg.length-2.85))
        return (1-u)*(x*vec[0]+y*vec[1]+vec[2])+u*z
    patch.add(old,g)
    patch.markings(g)
    patch.add(main,g)
    keys=['V9 edge','V9 verge','V9 walk','WY-WALK',WES] if i==128 else [WES,'KERB-R682188144_0','PATH-R682188144_0','KERB-R971606036_0','PATH-R971606036_0']
    for k in keys:patch.add(k,g)
    # Inlay edge lines only on the branch, never through a crossing lane.
    paint=clean(sh.union_all([narrowBand(substring(seg,4.4,seg.length),sign*2.2,.115)for sign in (-1,1)]))
    mid=clean(narrowBand(substring(seg,5.28,seg.length),0,.13)) if i==34 else Polygon()
    bands=[(0,2.85),(2.85,4.32),(4.32,6.),(6.,7.75),(7.75,seg.length)]
    key=LABEL+'西苑'
    for a,b in bands:
        r=clean(substring(seg,a,b).buffer(2.5,cap_style='flat'))
        for q,mat in [(r-paint-mid,'NUIST_VTarmac'),(r&paint,'中苑 · chalk'),(r&mid,'Yellow11')]:
            patch.plan.surface(key,q,mat,height)
        for a,b in sides(r):
            if dist(a,b)<4.7:patch.plan.faces[key].append(['curb',[(*a,-.19),(*b,-.19),(*b,height(*b)),(*a,height(*a))]])
    # close exposed edges with station-specific top heights
def alley(patch):
    sc=patch.sc;g=axis(67)
    k=sc.key(67);clip=box(31,-209.8,42,-170.04)
    old=clean(sc.outline(k)&clip)
    # Tightest clear interval between the two existing facades. 0.15 m edging.
    wall=sh.union_all([Polygon(r['footprint']).buffer(.254,join_style='mitre')for r in buildings.values()if r['name']in ['1960街区 C/D 组团','沁园30栋']])
    limit=clean(clip&g.buffer(2.5,cap_style='flat')-wall)
    q=clean(old|limit)
    patch.add(k,clip);patch.add(CEN,q)
    key='1960街区 · 宅间路'
    edge=clean(q-q.buffer(-.157,join_style='round'))
    for part,mat in [(q-edge,'block'),(edge,'paving')]:patch.plan.surface(key,part,mat,.0374)
    for a,b in sides(q):patch.plan.wall(key,[a,b],'curb',-.18,.0374)
def run():
    sc=Scene('wd1')
    patch=Modify(sc)
    align={}
    for i in profiles:
        line,road=fit(patch,i,True)
        align[i]=list(line.coords)
    for i in [34,128]:connect(patch,i)
    alley(patch)
    if '--probe' not in sys.argv:patch.build('reset_lanes',dict(axes=align))
if __name__=='__main__':run()
