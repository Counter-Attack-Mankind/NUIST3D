"""Build disjoint forecourt, five radial risers, planting beds and the service road.
Coordinates local to the NE glass corner, not to the historical bounding box centre."""
from siteplan import *
angle=97.524
shift=1.90
origin=np.array([-471.8743112,-379.65264676])+shift*np.array([-sin(radians(angle)),cos(radians(angle))])
top=.846
lane=.03612
# Check the road splice at x=2.2 in the source survey.
yd=-47.1663965-shift
yu=-42.1656592-shift
def edge(d):
    # One line and one tangent circular quadrant, then the short return.
    return [(-1.15+d,-9.28),*sweep(-9.85,-29.35,8.70+d,0,-90,36),(-20.8,-38.05-d)]
def ring(d):
    return clean(Polygon([*edge(d),(-20.8,-33.4),(-27.6,-33.4),(-27.6,-24.8),(-22.35,-24.8),(-22.35,-7.55),(-18.71,-7.55),(-18.71,0),(0,0),(0,-9.28)]))
def make():
    plan=Plan(origin,angle)
    src=json.loads((root/'base/surfaces.json').read_bytes())
    clip=Polygon([(-67,-52),(2.2,-52),(2.2,-41.55),(7.8,-41.55),(7.8,2),(-67,2)])
    parking=clean(Polygon([(2.5194,-48.3249),(18.0687,-48.1),(18.148,-53.75),(2.6,-53.975)]))
    court=clean(Polygon([(-5.78,-45.2),(.89,-48.2),(2.2,yd),(2.5291,-49.061),(2.5194,-48.3249),(2.6,-53.975),(3.1,-54.15),(3.17,-71.33),(-5.59,-71.3)]))
    clip=clean(clip|parking|court)
    plan.cut(src,clip,['R682188171_0 service','交通 · 中心黄线','交通 · 边缘白线','Central · 草坪'])
    deck=ring(0)
    outer=ring(1.48)
    # Stair joins the north bed. At the far end, follow the rounded corner into the approach.
    east=[(-54,-44.15),(-20.1,-44.14),(-7.2,-44.2),(-5.48,-44.43),(-2.32,-47.65),(2.2,yd)]
    inner=[(2.2,yu),(.08,-43.32),(-1.84,-41.86),(-2.5,-41.55)]
    street=clean(Polygon([*east,*inner,(3.17,-38.65),(6.8,-30.31),(6.8,-6.08),(0,-6.08),(0,-9.28),(-8,-15),(-18,-24),(-20.8,-33.4),(-54,-37.86)])) 
    street=clean(street-outer)
    pad=clean(box(-63.65,-24.8,-22.35,0)|box(-22.35,-7.55,-18.71,0)|box(-63.65,0,0,2))
    court=clean(court-street-parking)
    curb=clean(Polygon([(-2.63,-47.69),(.68,-48.92),(1.73,-49.57),(2.44,-54.2),(2.9,-59.2),(1.52,-58.55),(.61,-53.91)]))&court
    plan.surface('实验楼庭院',court-curb,'asphalt',lane)
    plan.surface('实验楼庭院',curb,'grass',.169,lane,'curb')
    stripes=clean(sh.union_all([LineString([(x,-48.55+(x-2.5)*.01445),(x+.074,-53.25+(x-2.5)*.01445)]).buffer(.049,cap_style=2)for x in np.linspace(2.83,17.84,7)]+[LineString([(2.83,-48.55),(17.84,-48.334)]).buffer(.049,cap_style=2)]))
    plan.surface('实验楼泊位',parking-stripes,'brick',lane)
    plan.surface('实验楼泊位',parking&stripes,'中苑 · chalk',lane)
    turf=clean(clip-outer-street-pad-parking-court)
    plan.surface('泳馆草地',turf,'中苑 · 春草',-.08)
    plan.surface('前庭基础',pad,'aggregate',.01)
    # Inlaid marking; steps start at the edge of the lower sidewalk.
    yellow=LineString(edge(1.81)).buffer(.051,cap_style=2)
    stripe=LineString([(5.68,-7.18),(5.68,-30.7),(4.32,-34.1)]).buffer(.055,cap_style=2)
    median=LineString([(2.2,-44.665-shift),(-1.4,-45.12),(-4.25,-43.18)]).buffer(.065)
    gold=clean(street&(yellow|median))
    white=clean(street&stripe)
    plan.surface('泳馆街道',clean(street-gold-white),'asphalt',lane)
    plan.surface('泳馆街道',gold,'Yellow11',lane)
    plan.surface('泳馆街道',white,'中苑 · chalk',lane)
    for a,b in sides(street):
        if abs(a[0]-2.2)<.0005 and abs(b[0]-2.2)<.0005:continue
        if LineString([a,b]).intersection(outer.boundary).length<.0001:plan.wall('泳馆街道',[a,b],'asphalt',-.18,lane)
    # Bed walls, inset coping and soil are disjoint. The raised section has two curved seating recesses.
    north=Polygon([(-15.54,0),(-15.54,-6.55),(-10.76,-7.4),*sweep(-9.08,-9.26,2.5,132,62,11),*sweep(-6.32,-7.24,1.54,175,20,10),(-3.9,-8.23),(0,-9.28),(0,0)])
    south=Polygon([(-27.6,-33.4),(-27.6,-24.8),(-22.35,-24.8),(-22.35,-20.22),(-19.9,-20.43),(-17.9,-21.37),
        *sweep(-15.2,-23.5,2.82,139,233,13),*sweep(-13.55,-27.61,2.68,149,233,14),(-14.59,-33.4)])
    sign=disc(-7.84,-33.27,4.75,2.03,-35)|disc(-6.22,-32.42,2.63,1.62,14)
    sign=clean(sign&deck.buffer(-.81))
    space=deck
    for region in (north,south):
        q=clean(space&clean(region))
        soil=clean(q.buffer(-.235,join_style=2))
        plan.surface('泳馆种植池',q-soil,'curb',top+.445)
        plan.surface('泳馆种植池',soil,'grass',top+.396)
        for a,b in sides(q):
            z=lane if abs(a[0])<.001 and abs(b[0])<.001 else top
            plan.wall('泳馆种植池',[a,b],'aggregate',z,top+.445)
        for a,b in sides(soil):plan.wall('泳馆种植池',[b,a],'curb',top+.396,top+.445)
        space=clean(space-q)
    plan.surface('泳馆种植池',sign,'grass',top+.052,top,'soil')
    space=clean(space-sign)
    # Circular brick insets visible in both travel directions.
    circles=clean(sh.union_all([disc(x,y,r,r)for x,y,r in [(-17.8,-13.95,3.04),(-12.1,-16.05,3.64),(-12.1,-23.15,4.04),(-16.45,-18,2.72)]]))
    circle=clean(circles&space)
    front=clean(space-circle)
    plan.surface('泳馆前庭',front,'walk',top)
    inset=clean(circle.buffer(-.125))
    plan.surface('泳馆铺砖',inset,'block',top)
    plan.surface('泳馆前庭',circle-inset,'curb',top)
    for a,b in sides(deck):
        if LineString([a,b]).distance(LineString(edge(0)))<.0002 and LineString([a,b]).intersection(LineString(edge(0)).buffer(.001)).length>dist(a,b)*.99:continue
        plan.wall('泳馆前庭',[a,b],'aggregate',-.18,top)
    step=(top-lane)/5
    for j in range(5):
        d=j*.37;z=top-j*step
        line=edge(d)
        if j>0:plan.surface('泳馆踏步',clean(ring(d)-ring(d-.37)),'curb',z)
        plan.wall('泳馆踏步',line[::-1],'tile',z-.052,z)
        plan.wall('泳馆踏步',line[::-1],'basalt',z-step,z-.052)
        if j:
            for end in (0,-1):
                a,b=edge(d-.37)[end],line[end]
                plan.wall('泳馆踏步',[a,b],'aggregate',lane,z)
    assert all(q.is_valid for q in [deck,outer,street,turf,front])
    print('Areas',np.round([p.area for p in (outer,street,turf,pad,front,circle)],2),'gap',clip.area-sum(p.area for p in (outer,street,turf,pad,parking,court)))
    plan.save('court')
if __name__=='__main__':make()

