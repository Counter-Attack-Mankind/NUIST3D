"""Recover the park's pre-cut watercourse. Preserve every above-water bridge."""
from embankments import *
from shapely.ops import substring
from shapely.geometry import MultiPoint
env=read(Path('data/campus/environment.json'))['areas']
MAIN='天鹅湖与支流 · 分段草坡'
POND='人才公寓 · 曲岸'
POOL='藕舫园 · 池壁'
lake,stream,pond,pool=[clean(Polygon(env[k]))for k in ('Lake','Stream','Pond','Pool')]
WATER=-1.14
def skim(g):
    g=sh.set_precision(g,.0005)
    return compact(g.simplify(.008),.004)
def surface(plan,name,terrain,mat,top,h0,outer,inner,subdivide=0):
    # Grade the surface between actual nested contours. Narrow tips have a continuous
    # saddle rather than a spurious vertical cliff.
    if terrain.area<.00001:return
    if subdivide:terrain=terrain.segmentize(subdivide)
    tri=np.array(list(triangles(terrain)))
    if not tri.size:return
    xy,j=np.unique(tri.reshape(-1,2),axis=0,return_inverse=True)
    pts=sh.points(xy)
    a=sh.distance(pts,outer.boundary);b=sh.distance(pts,inner.boundary)
    h=top+(h0-top)*np.where(a<.00065,0.,np.where(b<.00065,1.,a/np.maximum(.0001,a+b)))
    f=np.c_[xy,h][j].reshape(-1,3,3)
    cast=f.astype(np.float32)
    ok=(np.linalg.norm(np.cross(cast[:,1]-cast[:,0],cast[:,2]-cast[:,0]),axis=1)>3e-7)
    plan.faces[name].extend([mat,q] for q in f[ok].tolist())
def basin(plan,name,outline,levels,section):
    previous=outline
    contours=[]
    for i,(d,h,m)in enumerate(levels):
        if i==0:
            before=h
            continue
        part=skim(section(d)&previous)
        assert part.is_valid and not part.is_empty
        band=compact(previous-part,1e-6)
        surface(plan,name,band,m,before,h,previous,part)
        before=h;previous=part
        contours.append((part,h))
    return contours
def channel_widths():
    # A 2.65 m slope on each side of the 6 m stream would leave less than a metre.
    # Ease from the narrower, steeper stream profile into the old P8 lake section.
    combined=skim(lake|stream)
    low=clean(lake&box(-710,-552,-500,160))
    main=skim((low|stream).buffer(-.015).buffer(.015))
    def section(d):
        r=d*2.65
        wide=main.buffer(-r,quad_segs=5)
        shallow=main.buffer(-1.28*d,quad_segs=5)
        streamside=stream.buffer(3.4)
        # Blend smaller channels and open water at the confluence.
        inner=merge([wide,shallow&streamside])
        # Smooth the polygonal corners. The outer contour still abuts all existing lawn edges.
        radius=2.32*d
        middle=inner.buffer(radius*.5,quad_segs=6).buffer(-radius*.5,quad_segs=6)
        fillet=middle.buffer(-radius,quad_segs=6).buffer(radius,quad_segs=6)
        part=merge([fillet,middle&streamside.buffer(1.27)])
        # Keep the small tapering branch north of the music stage.
        return compact((part | (middle&box(-626,21,-570,53)))&main)
    return combined,section
def western_basin(p):
    plan=p.plan;sc=p.sc
    removed=[i for i,m,v,u in sc.sources('P8 banks')if m<2]
    # Keep the P8 waterside walk, its individual kerbs and the entire road deck.
    p.plan.edits['P8 banks']=[removed,[]]
    g,inc=channel_widths()
    levels=[(0,-.068,''),(.18,-.109,'NUIST_Grass'),(.337,-.198,'NUIST_Grass'),
            (.537,-.396,'NUIST_Grass'),(.618,-.518,'NUIST_Grass'),
            (.794,-.832,'岸石'),(.922,-1.036,'岸石'),(1,WATER,'潮痕')]
    contours=basin(plan,MAIN,g,levels,inc)
    skirts(plan,MAIN,g,-.068,-.186,'soil')
    q=contours[-1][0]
    # Retain the source water object names. Put the one invisible join underneath the footbridge.
    mask=clean(Polygon([(-568,-74.5),(-422,-54.11),(-422,170),(-568,170)]))
    river=compact(q&mask)
    local=compact(q-mask)
    print('west',round(g.area),[(round(k.area),len(list(pieces(k))))for k,h in contours],len(plan.faces[MAIN]))
    for name,value in [('Stream',river),('Lake',local)]:
        plan.surface(name,value,'Water',WATER)
        p.target[name]=name
    p.specs['westWater']=sh.to_wkt(q,rounding_precision=4)
    p.specs['westRim']=sh.to_wkt(g,rounding_precision=4)
    return q,contours
def apartment(p):
    plan=p.plan
    # Approximate the curved banks within the source lawn boundary. The slightly
    # taller outer berm rolls down continuously through grass, soil and damp rock.
    def inner(u):
        new=pond.buffer(-u*2.44)
        r=8.19*min(u*2.1,1)
        return skim(new.buffer(-r,quad_segs=8).buffer(r,quad_segs=8))
    levels=[(0,-.08,''),(.14,-.061,'中苑 · 春草'),(.35,-.126,'中苑 · 春草'),
            (.51,-.241,'中苑 · 春草'),(.694,-.408,'中苑 · 春草'),
            (.782,-.51,'soil'),(.898,-.651,'岸石'),(1,-.758,'潮痕')]
    contours=basin(plan,POND,pond,levels,inner)
    q=contours[-1][0]
    plan.surface('Pond',q,'Water',-.758);p.target['Pond']='Pond'
    p.specs['pondWater']=sh.to_wkt(q,rounding_precision=4)
    print('apartment',round(pond.area),round(q.area),len(plan.faces[POND]))
    return q
def pavilion(p):
    # Straight retaining pond, coping on the existing axis of the rail posts.
    plan=p.plan
    levels=[(0,.014,''),(.065,.026,'E5 · 桥面细石'),(.165,.026,'E5 · 芝麻灰'),
            (.179,-.136,'桥拱灰石'),(.239,-.212,'潮痕')]
    q=basin(plan,POOL,pool,levels,lambda d:pool.buffer(-d,join_style='mitre'))[-1][0]
    plan.surface('Pool',q,'Water',-.212)
    p.target['Pool']='Pool'
    print('pavilion',round(pool.area),round(q.area))
def run():
    sc=Scene('mouth5');p=Grid(sc)
    q,sections=western_basin(p)
    small=apartment(p)
    pavilion(p)
    p.complete('lake_plan')
if __name__=='__main__':run()

