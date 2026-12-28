"""Short footpaths and clearances after the campus-wide section survey."""
from corridors import *
from shapely.ops import substring
garden='Campus589632384'
tag='桥头和步道 · 接坡'
track='东苑田径场 1057168417'
def exits(sc,p):
    # R50 and J1 both end on the wrong side of an existing stone parapet.
    # Curve behind the rail and join its sidewalk on the dry abutment.
    for pts in [[(-641.192,79.521),(-639.0,79.495),(-633.54,79.119),(-632.52,78.85),(-632.22,77.11)],
                [(-475.26,62.88),(-474.91,64.28),(-473.62,65.33),(-470.94,65.67),(-464.16,66.37),(-463,66.96),(-462.71,70.68)]]:
        a=LineString(pts)
        x0,y0=pts[0];west=x0<-500
        extent=clean(a.buffer(1.017 if west else 1.173,quad_segs=6))
        g=compact(extent&sc.outline('Central · 草坪'))
        p.add('Central · 草坪',g)
        # Match grade of raised lakeside paving at the last metre.
        def dz(x,y):
            t=sh.line_locate_point(a,sh.points(x,y))
            return .039+.121*smooth((t-a.length+4.5)/3.55)
        print('exit',x0,g.area,round(extent.area,2))
        add_layer(p.plan,tag,g,'walk',dz,-.175,regions=[(extent.envelope,(.74,.67))])
def field(sc,p):
    # The old path was cut as a 19 m long spur across the running lanes.
    # Keep the already continuous white stripes. Fill only the former walk area.
    q=sc.outline(sc.key(41))
    rim=clean(sc.outline(track).convex_hull)
    plug=clean(q&rim)
    end=clean(q-rim)
    k='东苑跑道 · 南口'
    p.target[k]=sc.key(41)
    add_layer(p.plan,k,end,'walk',-9.9715,-10.186)
    v,m=sc.tops(track)
    for i,name,z in [(1,'Pitch',-9.98),(2,'Track',-9.99)]:
        ring=sh.union_all(sh.polygons(v[m==i,:,:2])).convex_hull
        fill=compact(plug&ring)
        print('track',name,fill.area)
        add_layer(p.plan,'东苑田径场 · 南弯道',fill,name,z,-10.186)
        plug=compact(plug-fill)
    assert plug.area<.01,plug.area
def cafe(sc,p):
    # The clear width has to follow the dorm wall and shop front, which are not parallel.
    a=Strip(axis(141),[(0,1.2)])
    edge=[(4,-1.56),(24,-2.44),(65,-2.42),(82,-1.948),(90,-1.521),(97,-1.219),(100,-1.203)]
    mask=clean(Polygon([*([a.point(t,v)for t,v in edge]),a.point(100,.48),a.point(4,.48)]))
    curb=merge([LineString([a.point(t,d)for t,d in edge]).buffer(.152,cap_style='flat')&mask])
    parts=merge([sc.outline(sc.key(141)),sc.outline(garden),sc.outline('East · 校门、楼前与庭院')])
    g=compact(mask&parts)
    p.cut(g,[141,garden,'East · 校门、楼前与庭院'])
    add_layer(p.plan,'东苑美食街 · 铺砖',g-curb,'block',-9.9575)
    add_layer(p.plan,'东苑美食街 · 铺砖',g&curb,'paving',-9.9575)
    skirts(p.plan,'东苑美食街 · 铺砖',g,-9.9575,-10.203,'curb')
def edges(sc,p):
    # Free width at the junction of the two diagonal paths with a cycle track.
    q=substring(axis(11),511,569.65).buffer(1.269,cap_style='round')
    for k in [garden,'R11 · 沿路土坡和中央绿带']:
        g=compact((q&sc.outline(k))-sc.outline(sc.key(11)))
        if g.is_empty:continue
        p.add(k,g)
        add_layer(p.plan,'东南角 · 步道',g,'walk',-9.9757,-10.196)
        print('south walk',k,g.area)
def run():
    sc=Scene('ave1');p=Grid(sc)
    exits(sc,p);field(sc,p);cafe(sc,p);edges(sc,p)
    p.complete('short_plan')
if __name__=='__main__':run()
