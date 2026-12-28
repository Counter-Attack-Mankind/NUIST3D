"""Split the grassy forecourt into connected roads, parking strips, steps and lawn."""
from atlas import *
g=buildings['W862959375']
plan=Plan(g['centre'],g['angle_deg'])
def old(name):
    return sh.transform(outline(name),lambda v:(v-plan.origin)@plan.B)
a='R971602089_0 service';b='R971602087_0 service'
# Include the old T-shaped tiled plaza and the buried grass, keep sources outside the mask.
mask=box(-48,-115,52,-13)
labels=['West-lawn','Campus93553391',a,b,'WY-WALK','交通 · 边缘白线','交通 · 中心黄线']
plan.cut({k:source(k) for k in labels},mask,labels)
def fillet(g,r=1.35):
    return clean(g.buffer(r,quad_segs=6).buffer(-r,quad_segs=6))
def lane(coords,width=6.1):
    return LineString(coords).buffer(width/2,cap_style='flat',join_style='round',quad_segs=6)
def taper(a,b,axis='y'):
    # Join the actual outlines even where the old centreline was offset.
    return Polygon([*a,*b[::-1]])
def section(k,line):
    g=old(k)&LineString(line)
    return list(g.coords)
def ends(k,line):
    v=section(k,line)
    return [v[0],v[-1]]
# Through widths are measured across the v2025 model. Approach direction is from R1816.
w0=ends(b,[(-40,-115),(-10,-115)])
e0=ends(a,[(10,-115),(41,-115)])
n0=ends(a,[(-48,-70),(-48,-46)])
n1=ends('WY-WALK',[(52,-72),(52,-46)])
el=sh.union_all([taper(e0,[(23.09,-101),(30.05,-101)]),box(23.09,-101,30.05,-52)])
wl=sh.union_all([taper(w0,[(-26.6,-102),(-20.49,-102)]),box(-26.6,-102,-20.49,-52)])
link=sh.union_all([taper(n0,[(-32,-63.88),(-32,-57.73)]),box(-32,-63.88,36,-57.73),taper([(36,-63.88),(36,-57.73)],n1)])
# Gaps beside the entrance are visible in the approach. The road bends around the corners.
apron=Polygon([(-29.2,-58.13),(30.1,-58.13),(30.1,-43.4),(27.12,-39.51),
   (19.19,-40.75),(18.91,-37.9),(15.15,-37.95),(14.51,-35.2),(-14.51,-35.2),
   (-15.15,-37.95),(-18.91,-37.9),(-19.19,-40.75),(-27.12,-39.51),(-29.2,-43.4)])
def mouth(sign):
    # Transform each recess independently in the wing frame.
    start=(13.73,-23.14)
    pt=(np.array(g['footprint'][10 if sign==1 else 7])-plan.origin)@plan.B
    angle=math.atan2(pt[1]-start[1],abs(pt[0])-start[0])
    u,v=math.cos(angle),math.sin(angle)
    def q(x,y):return ((start[0]+x*u-y*v)*sign,start[1]+x*v+y*u)
    return Polygon([q(6.41,10.89),q(13.11,10.89),q(13.11,.02),(27.32*sign,-41.8),(19.28*sign,-42.49),q(6.41,.02)])
parking=box(30,-53.85,36,-41.86)
aisle=fillet(sh.union_all([el,wl,link,apron,parking]),1.8)
drive=clean(sh.union_all([aisle,mouth(1),mouth(-1)]))
court=clean(Polygon([(-13.86,-22.14),(13.86,-22.14),(13.86,-26.12),(19.24,-26.3),
 (19.24,-41.8),(27.03,-41.6),(29.52,-47.4),(-29.01,-47.4),(-27.11,-41.6),
 (-19.24,-41.8),(-19.24,-26.3),(-13.86,-26.12)]))
# Paving has precedence only within the actual apron, leaving both bay entrances driveable.
court=clean(court-mouth(1)-mouth(-1))
drive=clean(drive-court)
grass=clean(mask-drive-court)
curb=clean(grass.intersection(drive.buffer(.155,quad_segs=4)))
green=clean(grass-curb)
# Existing road heights 38–39 mm. Only the planted beds and apron stand proud.
hard='滨江楼 · 环坪沥青车道'
tile='滨江楼 · 入口分缝花岗岩'
lip='滨江楼 · 白麻路缘与草坡收口'
lawn='滨江楼 · 升旗草坪与侧园'
def rise(x,y):
    a=np.clip((y+47.4)/11.0,0,1)
    return .039+.031*a
def elevation(x,y):
    if y< -108:return .039-.001*min(1,(-108-y)/7)
    return .039+min(.023,max(0,(x-39)*.023/13))
# Explicit boundaries for the ramps so tessellation cannot span a grade change.
for region in [box(-48,-115,52,-108),box(-48,-108,39,-13),box(39,-108,52,-13)]:
    plan.surface(hard,clean(drive&region),'asphalt',elevation)
for region in [box(-48,-108,52,-36.4),box(-48,-36.4,52,-13)]:
    plan.surface(tile,clean(court&region),'paving',rise)
plan.surface(lip,curb,'curb',.155)
# Only expose the outward curb face. No duplicated vertical skirt on the planted side.
for a1,b1 in sides(curb):
    c=Point((a1[0]+b1[0])/2,(a1[1]+b1[1])/2)
    if dist(a1,b1)<.0005:continue
    if green.distance(c)<.0007:continue
    za,zb=(rise(*a1),rise(*b1)) if court.distance(c)<.0007 else (elevation(*a1),elevation(*b1))
    plan.faces[lip].append(['curb',[(*a1,za),(*b1,zb),(*b1,.155),(*a1,.155)]])
# Grade several short shoulders into the lawn and retain the approach beyond the work area.
# Ground height at a seam is evaluated once, for both sides of that seam.
def ground(x,y):
    p=Point(x,y)
    edge=min(p.distance(mask.boundary)/2.1,1)
    d=drive.distance(p)
    if d<.19:return .155
    if -2.4<x<2.4 and -72.6<y<-67.5:return .217
    u=min(max((d-.15)/3.1,0),1)
    h=.155+u*(.062 if abs(x)<21 and y<-62 else .175)
    if court.distance(p)<2.3:h=rise(x,y)+(h-rise(x,y))*min(1,court.distance(p)/2.3)
    return -.024+edge*(h+.024)
# Constraint rings inside each grass polygon for a soft ramp, not a flat boundary fan.
inner=green
for depth in (1.35,1.75,4.6,6.3):
    reduced=clean(inner.buffer(-depth,quad_segs=4))
    if reduced.is_empty:break
    plan.surface(lawn,clean(inner-reduced),'Grass',ground)
    inner=reduced
plan.surface(lawn,inner,'Grass',ground)
# Markings are not a second road surface. They use a 5 mm paint offset.
paint='滨江楼 · 停车框与路侧标线'
def stripe(pts,w=.105):
    p=clean(lane(pts,w)&drive)
    plan.surface(paint,p,'中苑 · chalk',lambda x,y:elevation(x,y)+.005)
for x1,x2 in [(23.33,e0[0][0]+.28),(-20.77,w0[1][0]-.28),(-26.3,w0[0][0]+.28)]:
    stripe([(x1,-66),(x1,-101),(x2,-115)])
for i in range(5):
    y=-68.2-6.52*i
    stripe([(30,y),(27.38,y),(27.38,y-6.39),(30,y-6.39)],.093)
for i in range(6):
    y=-53.47+2.25*i
    stripe([(30.25,y),(35.7,y)],.085)
stripe([(35.7,-53.47),(35.7,-42.22)],.085)
stripe([(23.32,-68.26),(27.35,-68.26)],.172)
# Flag base sits just behind the curb and the lawn is level beneath it.
areas=[drive,court,curb,green]
print('Areas',[(round(v.area,2),v.geom_type)for v in areas])
print('Seam widths',w0,e0,n0,n1)
assert mask.symmetric_difference(sh.union_all(areas)).area<.002
assert sum(a.area for a in areas)-mask.area<.002
save(plan,'bin-site')

