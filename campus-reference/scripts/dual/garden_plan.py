"""Local plan rectified from the 154.2–165.8 s track. Preserve other sides of the four halls."""
from siteplan import *
from scipy.interpolate import CubicSpline
angle=98.154
O=[-479.46603634,-265.90765135]
courts=[(-12.64,-18.74),(17.81,-17.07)]
def court(x,y):
    lines=[]
    for t in [-2.59,-2.29,2.29,2.59]:
        lines.append(box(x+t-.018,y-6.7,x+t+.018,y+6.7))
    for t in [-6.68,-5.94,-1.98,0,1.98,5.94,6.68]:
        lines.append(box(x-2.59,y+t-.018,x+2.59,y+t+.018))
    for a,b in [(-6.67,-1.98),(1.98,6.67)]:lines.append(box(x-.019,y+a,x+.019,y+b))
    return clean(sh.union_all(lines))
def walk(points,start=0,end=0):
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
    spline=CubicSpline(t,points)
    line=LineString(spline(np.linspace(0,t[-1],241)))
    v=np.linspace(start+.43,line.length-end-.43,round((line.length-start-end)/.88))
    for d in v:
        p=line.interpolate(d)
        a,b=line.interpolate(d-.21),line.interpolate(d+.21)
        yield translate(rotate(box(-.319,-.616,.319,.616),degrees(math.atan2(b.y-a.y,b.x-a.x))),p.x,p.y)
def make():
    src=json.loads((root/'base/surfaces.json').read_bytes())
    plan=Plan(O,angle)
    site=clean(Polygon([(-36.89,0),(-36.89,-33.034),(4.7,-32.752),(38.89,-32.692),(38.89,0)]))
    plan.cut(src,site,['Central · 草坪','Central · 见山园庭院通路'])
    roads=box(-40,-6.8,42,-2.6)
    for x,y in courts:
        roads=roads|box(x-2.78,-35,x+2.78,-4)
    roads=roads|box(-19.54,-4,-13.58,0)|box(13.52,-4,19.62,0)
    greens=clean(site-roads)
    # Inside rounded corners are present at all four approaches.
    holes=[]
    for q in pieces(greens):
        if q.bounds[3]>-6:holes.append(q);continue
        back=sh.intersection(q,box(-37,-37,40,-19))
        holes.append(clean(q.buffer(-2.16,join_style=2).buffer(2.16,quad_segs=10)|back))
    green=clean(sh.union_all(holes))
    trim=clean(green.buffer(.139,join_style=2)&site-green)
    walkways=clean(site-green-trim)
    white=clean(sh.union_all([court(x,y)for x,y in courts]))
    assert (white-walkways).area<.01
    plan.surface('见山园 · 白色界线',white,'中苑 · chalk',.024)
    plan.surface('见山园 · 交叉步道',walkways-white,'asphalt',.024)
    plan.surface('见山园 · 平缘石',trim,'curb',.024)
    for a,b in sides(green):
        if LineString([a,b]).distance(site.boundary)<.0001 and abs(a[1]-b[1])<.001:continue
        plan.wall('见山园 · 平缘石',[b,a],'curb',-.08,.024)
    beds=clean(green&box(-36.89,-2.6,38.89,0))
    plan.surface('见山园 · 花境',beds,'grass',-.008,-.08,'soil')
    paths=[
        [(-9.8,-14.01),(-4.3,-13.16),(-.9,-14.1),(2.3,-18.16),(4.78,-19.72),(8.98,-19.44),(12.58,-17.18),(15,-16.17)],
        [(-2.42,-7.14),(-2.1,-10.1),(1.12,-12.82),(4.61,-12.11),(7.87,-11.23),(9.63,-12.05),(10.31,-15.22),(11.59,-17.46)],
        [(1.44,-12.72),(-.25,-14.93)],
        [(4.36,-20.12),(5.25,-23.0),(5.92,-25.8)],
        [(-15.47,-15.51),(-20.17,-16.56),(-24.83,-18.93),(-30.08,-22.21),(-36.84,-24.02)],
        [(20.51,-16.76),(25.31,-17.04),(29.6,-14.48),(31.18,-10.66),(30.22,-7.0)],
        [(24.98,-6.85),(25.51,-8.64),(27.71,-10.17),(31.46,-10.5),(35.31,-9.55),(37.6,-7.04)]]
    # Position and height of the white plinths. Occluded sides are short, straight returns.
    platforms=[
        (.398,[(.88,-17.75),(6.63,-17.75),(6.63,-16.1),(8.37,-16.1),(8.37,-13.4),(5.51,-13.4),(5.51,-14.19),(.88,-14.19)]),
        (.426,[(-7.45,-17.95),(-3.43,-17.95),(-3.43,-19.28),(-1.37,-19.28),(-1.37,-21.56),(-3.81,-21.56),(-3.81,-23.28),(-6.29,-23.28),(-6.29,-21.4),(-7.45,-21.4)]),
        (.256,[(11.33,-15.32),(14.48,-15.32),(14.48,-13.62),(11.33,-13.62)]),
        (.417,[(10.58,-13.44),(13.15,-13.44),(13.15,-11.14),(10.58,-11.14)]),
        (.375,[(10.7,-11.1),(14.46,-11.1),(14.46,-8.96),(10.7,-8.96)]),
        (.354,[(4.74,-10.91),(8.56,-10.91),(8.56,-10.52),(10.4,-10.52),(10.4,-8.0),(4.74,-8.0)]),
        (.484,[(-23.71,-24.84),(-19.5,-24.84),(-19.5,-21.38),(-23.71,-21.38)]),
        (.538,[(-30.1,-16.61),(-25,-16.61),(-25,-12.4),(-30.1,-12.4)]),
        (.431,[(21.41,-14.33),(23.99,-14.33),(23.99,-10.9),(22.83,-10.9),(22.83,-8.59),(21.41,-8.59)]),
        (.325,[(-5.48,-12.29),(1,-12.29),(1,-10.65),(-2.37,-10.65),(-2.37,-9.41),(-5.48,-9.41)]),
        (.196,[(1.67,-9.08),(4.69,-9.08),(4.69,-10.85),(7.16,-10.85),(7.16,-8.28),(4.66,-8.28),(4.66,-7.5),(1.67,-7.5)]),
        (.315,[(6.31,-22.99),(8.48,-22.99),(8.48,-24.06),(10.56,-24.06),(10.56,-21.44),(13.39,-21.44),(13.39,-20.01),(8.49,-20.01),(8.49,-19.56),(6.31,-19.56)]),
        (.258,[(-33.51,-12.35),(-25.28,-12.35),(-25.28,-9.39),(-27.12,-9.39),(-27.12,-10.23),(-33.51,-10.23)]),
        (.265,[(-26.93,-18.35),(-22.3,-18.35),(-22.3,-16.82),(-26.93,-16.82)])]
    field=green-beds
    cut=Polygon()
    for i,(h,points) in enumerate(platforms):
        model=clean((Polygon(points)&field)-cut)
        if i<9:assert model.area>2.8
        plan.surface('见山园 · 组合石台',model,'wall',h,-.08,'aggregate')
        cut=clean(cut|model)
    pavers=[]
    for path in paths:
        for p in walk(path):
            if (field-p).area>=field.area-.09:continue
            if p.intersection(cut).area>.032:continue
            if any(p.intersection(q).area>.037 for q in pavers):continue
            pavers.append(p)
    tiles=clean((sh.union_all(pavers)&field)-cut)
    plan.surface('见山园 · 弧形汀步',tiles,'paving',.004,-.08,'curb')
    plan.surface('见山园 · 雕塑草坪',clean(field-cut-tiles),'中苑 · 春草',-.08)
    print('pavers',len(pavers),'area',tiles.area,'lawn',field.area,'platform',cut.area)
    plan.save('garden')
if __name__=='__main__':make()

