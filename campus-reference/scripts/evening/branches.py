"""Cross-street joins and connective paths in the annotated oblique views."""
from paving_plan import *

def qinyuan(p):
    sc=p.sc
    oldD='D10 · 沁园路口 · 路面'
    oldS='D10 · 沁园路口 · 行道与转角'
    a=roadpos(12)
    ts=np.linspace(554,586,69)
    lower=CubicHermiteSpline([554,574,586],[-6.044,-3.64,-3.292],[.19,.009,.099])(ts)
    upper=CubicHermiteSpline([554,574,586],[5.984,3.66,4.247],[-.19,.003,.116])(ts)
    road=clean(Polygon(np.vstack([a.point(ts,lower),a.point(ts,upper)[::-1]])))
    # Preserve the outer limits against the building; bring the path across the seam.
    zone=a.patch(554,586,-8.84,9.55)
    prior=merge([sc.outline(k)&zone for k in [oldD,oldS,AV,SW]])
    new=compact(prior | road | ((sc.outline(C)&a.patch(563,580,-6.94,6.91))))
    for k in [C,oldD,oldS,AV,SW]:p.add(k,new)
    def strip(mid,width):
        return clean(Polygon(np.vstack([a.point(ts,mid-width/2),a.point(ts,mid+width/2)[::-1]])))
    white=[strip(lower+.311,.131),strip(upper-.312,.131)]
    yellow=[strip((lower+upper)/2,.138)]
    def z(x,y):return .031+.002*smooth((a.station(x,y)-554)/32)
    roadsheet(p,'沁园路口 · 连续变宽段',road,z,white,yellow)
    foot=new-road
    curb=road.buffer(.178)&foot
    # Model tree pits in the remaining sidewalk. Do not let trunks emerge through paving.
    soil=[]
    for k in ['Tree 0.065','Tree 0.066','Tree 1.065','Tree 1.066']:
        x,y,z0=sc.db[k]['pos']
        t,d=tree_near(a,(x,y))
        if k=='Tree 0.065':
            x,y=a.point(t,-6.86)
            p.relocate(k,(x,y),-.053,'旧路口略移至扩大后的行道边缘')
        pit=Plan((x,y),degrees(math.atan2(*a.frame(t)[1]))*-1).apply(box(-.64,-.623,.64,.623))
        soil.append(pit)
    pits=compact(merge(soil)&foot)
    paving(p,'沁园路口 · 双侧步道',pits,'soil',-.017)
    paving(p,'沁园路口 · 双侧步道',curb,'curb',.162)
    paving(p,'沁园路口 · 双侧步道',foot-curb-pits,'walk',.161)
    print('Qinyuan taper',round(road.area,2),round(foot.area,2))

def jijiapath(p):
    # Mark 16. The ends are fixed by the open south curb and the abandoned
    # stub on the south side of the Changwang tower lane. Retain door clearances.
    sc=p.sc
    start=(184.799,171.58)
    end=(174.330,228.621)
    pts=[start,(184.01,177.1),(182.73,184.74),(181.42,194.82),(179.1,205.66),(176.12,218.67),end]
    tt,h,ts=knots(pts,.746)
    g=LineString(h(ts))
    a=Strip(g,[(0,2.22),(7,2.26),(14,2.27),(22,2.23),(g.length,2.314)])
    raw=a.lane(0,g.length).union(Plan(end,9.48).apply(box(-2.318,-1.03,2.317,.156)))
    # Soften shoulders at the T and open across the two south apron edges.
    plaza=clean(Polygon([(178.52,178.64),(191.82,180.79),(191.43,182.92),(187.37,183.61),
        (185.43,185.19),(180.22,184.78),(177.72,183.66)]))
    raw=round_in(raw|plaza,1.289)
    g0=clean(sc.outline(C));side=clean(sc.outline(SW))
    available=fuse(g0|side)
    route=compact(raw&available)
    verge=compact((a.lane(0,a.length,expand=.63)&available)-route)
    ring='D10 · 长望塔周边 · 环路'
    apron=clean(sc.outline(ring))
    print('JiJia join',route.area,route.distance(apron),route.distance(sc.outline(AV)))
    # Do not clip the planted tree sockets of the older avenue.
    for k in [C,SW]:p.add(k,route|verge)
    p.markings(route)
    def z(x,y):return .033+.0069*smooth((a.station(x,y)-3)/22.)
    roadsheet(p,'基嘉楼至明德楼 · 楼间支路',route,z)
    paving(p,'基嘉楼至明德楼 · 收边',verge,'walk',.069)
    # Smooth the connection to the narrow aprons rather than filling in the lawn.
    for k in ['Tree 0.939','中苑 · 林带.179','中苑 · 行道.011','Tree 0.021']:
        o=sc.db[k];xy=np.array(o['pos'][:2])
        t,d=tree_near(a,xy)
        if k=='中苑 · 行道.011':
            p.relocate(k,[179.77,173.66],.247,'保留中苑树池，避开人行接点')
        elif k=='Tree 0.021':
            p.relocate(k,[188.09,176.43],.005,'接点两侧行道树')
        elif route.distance(Point(xy))<1.08:p.relocate(k,a.point(t,3.66 if d>0 else -3.66),o['pos'][2],'楼间支路净空')
    # Keep both tree roots and their living verge outside the service lane.
    for k in ('Tree 0.939','中苑 · 林带.179'):
        if k in p.moves:print('verge',k,p.moves[k][:2])
def oufang(p):
    sc=p.sc
    # 173 stopped squarely in the grass by Mingde. Connect to the existing
    # paved apron, with the brick threshold before the coffee kiosk.
    a=roadpos(173)
    pts=[a.point(a.length-11),a.point(a.length-7),(248.77,236.76),(250.93,233.09),
         (252.44,230.71),(252.93,227.8),(253.29,223.35),(253.18,218.94),(252.81,215.77)]
    t,h,ts=knots(pts,.48)
    g=LineString(h(ts))
    r=Strip(g,[(0,2.50),(6,2.50),(10,2.39),(16,2.19),(21,2.28),(g.length,2.35)])
    west='D10 · 藕舫楼 · 西入口与南侧车行道'
    garden='Central · 南气园与藕舫园步道'
    roadk=sc.key(173)
    stop=a.length-10
    win=a.patch(stop,a.length,-4,4).union(box(239,212,261,237))
    old=compact(sc.outline(roadk)&win)
    around=compact(sc.outline(OLD)|sc.outline(garden)|sc.outline(C)|old)
    edge=compact(r.lane(expand=.585)&around&win)
    lane=compact(r.lane()&edge)
    zone=compact(fuse(old|edge))
    p.cut(zone,[roadk,OLD,garden,C])
    p.markings(zone.buffer(.002))
    def z(x,y):return .0522-.0342*smooth((r.station(x,y)-4)/21.)
    white=[r.mark(0,r.length-7.48,lambda w:(w-.37)*i,.115)for i in (-1,1)]
    # Stop lines die away before meeting open paving. A flush sett strip breaks the surface.
    band=r.patch(r.length-2.56,r.length+1,-6,6)
    roadsheet(p,'藕舫楼南 · 接向前庭的弯道',lane-band,z,white)
    paving(p,'藕舫楼南 · 石材过渡',lane&band,'block',z)
    paving(p,'藕舫楼南 · 石材过渡',zone-lane,'walk',lambda x,y:z(x,y)+.027)
    print('Oufang',lane.area,'clearance to wall',lane.distance(Polygon(buildings['W862952692']['footprint'])))
def lanjiang(p):
    sc=p.sc
    a=roadpos(51)
    # Existing forecourt stops 5–8 m short. Connect without removing the central row of trees.
    target='D10 · 揽江楼 · 北广场与停车带'
    wall=sc.outline(target)
    g=clean(a.patch(91.8,96.29,-14,-2.53))
    available=sc.outline(W)
    r=compact((g&available)-wall)
    print('Lanjiang',r.area,r.distance(wall),r.distance(sc.outline(SL)))
    p.add(W,r)
    paving(p,'揽江楼北 · 林荫连步道',r,'paving',.076)
    # A second unpaved interruption at the southern connecting passage, mark 5.
    branch=clean(a.patch(109.81,115.57,-11,-.85))
    r=compact((branch&available)-wall-sc.outline('WY-WALK'))
    p.add(W,r)
    paving(p,'揽江楼北 · 林荫连步道',r,'walk',.093)
    for k in ['T0127','T0128','T0129','T0665']:
        u=sc.db[k]['pos']
        if r.distance(Point(u[:2]))<.65:
            t,d=tree_near(a,np.array(u[:2]))
            p.relocate(k,a.point(117.52,d),u[2],'让出铺装')
def run(p):
    qinyuan(p);jijiapath(p);oufang(p);lanjiang(p)
