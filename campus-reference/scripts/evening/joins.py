"""Measured tapers at legacy mesh boundaries. Never extend a pavement across an entrance."""
from paving_plan import *

def crown(p):
    # Old road 24 meets the low point at Fengyun. The south edge ends obliquely
    # at s=19.8 while the north edge continues a metre further.
    sc=p.sc
    a=roadpos(24)
    t=np.linspace(18.9,44.2,52)
    extent=PchipInterpolator([18.9,20.5,22,25,29,31,34,40,44.2],[8.79,8.61,8.12,6.64,4.74,4.43,4.36,3.73,2.5])(t)
    rim=compact(Polygon(np.vstack([a.point(t,-extent),a.point(t,extent)[::-1]])))
    # Preserve pits around all four existing trees. Preserve soil beneath the other trunks.
    pits=[]
    for k,o,g in plantings(sc,rim.bounds):
        if rim.distance(g)>.29:continue
        s,d=tree_near(a,np.array(g.coords[0]))
        pits.append(a.patch(s-.76,s+.76,d-.76,d+.76))
    win=compact((rim&sc.outline(C))-a.lane())
    p.add(C,win)
    hole=compact(win&merge(pits))
    def z(x,y):
        t=a.station(x,y)
        return .033+.118*smooth((44.2-t)/7)-np.maximum(20.5-t,0)*.014
    path=compact(win-hole)
    stone=compact(path&a.lane(expand=.168))
    paving(p,'风云剧场东 · 降坡树池与铺装收口',stone,'curb',z)
    paving(p,'风云剧场东 · 降坡树池与铺装收口',path-stone,'walk',z)
    paving(p,'风云剧场东 · 降坡树池与铺装收口',hole,'soil',-.028)
def dock(p):
    # South-east fork. Two narrow wedges between the ramp and old radial road.
    sc=p.sc
    a=roadpos(15)
    ramp='文达地下通道 · 纵坡与挡墙'
    pre=compact(sc.outline(C)&a.patch(275.8,a.length,-5.16,6.12))
    mouth=compact(pre&a.patch(281.8,a.length,-4.19,4.68))
    # Only small residual slivers touch the tunnel lip.
    lip=merge([g for g in pieces(mouth) if g.distance(sc.outline(ramp))<.006 and g.area<5.1])
    west=compact(pre&a.patch(275.8,a.length,1.4,5.35))
    stop=compact(west&a.patch(275.8,279.35,1.8,5.38))
    left=compact(west-stop)
    s=np.linspace(275.8,279.36,12)
    app=compact(Polygon(np.vstack([a.point(s,2.25),a.point(s,2.5+2.85*smooth((s-275.8)/3.55))[::-1]])))
    path=compact((left|(app&stop))-lip)
    p.add(C,path|lip)
    roadsheet(p,'文达西 · 分流楔口',lip,.0287)
    paving(p,'文达西 · 转角人行道',path,'walk',lambda x,y:.041+.083*smooth((a.station(x,y)-275.8)/2)*smooth((281.-a.station(x,y))/1.66))
    p.markings(a.patch(279.85,a.length,-3,3))
def soften(p,i,j,t,ground,name,r=1.68):
    # Retain centerline widths. Widen only the turning fillets into unpaved notches.
    sc=p.sc;a=roadpos(i)
    region=a.patch(t-9.5,t+9.5,-9.4,9.4)
    g=merge([sc.outline(sc.key(k))&region for k in (i,j)])
    rim=compact((round_in(g,r)-g)&sc.outline(ground))
    rim=compact(rim&a.patch(t-7.2,t+7.22,-7.1,7.1))
    p.add(ground,rim)
    roadsheet(p,name,rim,.036)
    p.markings(a.patch(t-4.19,t+4.21,-4.77,4.77))
def lanjiang(p):
    # Two sidewalks either side of the entrance were cut at the old road axis.
    sc=p.sc;a=roadpos(51)
    head=a.patch(125.09,134.9,-4.346,-2.441)
    tail=a.patch(121.53,139.47,2.443,4.349)
    joints=a.patch(105.87,120.4,-4.34,4.35)-a.lane(expand=-.069)
    region=compact((head|tail|joints)&sc.outline(W))
    # At the turning radius, create a swept kerb and allow a crossing on the opposite side.
    road=merge([sc.outline(sc.key(k))&a.patch(118,142,-8,14) for k in (51,77)])
    asphalt=compact(region&round_in(road,1.72))
    soil=compact(region-asphalt)
    p.add(W,region)
    roadsheet(p,'揽江楼北 · 转弯半径',asphalt,.035)
    paving(p,'揽江楼北 · 转角收口',soil,'walk',.094)
    p.markings(a.patch(124.86,133.19,-2.79,4.69))
def bridge(p):
    sc=p.sc;a=roadpos(58)
    k='V9 bridge approach'
    deck=material(sc,k,[AS,'V yellow','NUIST_Road_Marking'])
    road=compact(sc.outline(sc.key(58)))
    # Side street was capped by an embedded white edge line on the main road.
    mouth=a.patch(248,254,-2.82,2.81)
    white=material(sc,k,['NUIST_Road_Marking'])
    cuts=compact(white&mouth)
    p.add(k,cuts)
    roadsheet(p,'逸夫楼桥南 · 路缘开口',cuts,.03,lo=None)
    ground=sc.outline(C)
    win=a.patch(247,254,-2.675,2.675)
    edge=compact((ground&win)-road)
    p.add(C,edge)
    roadsheet(p,'逸夫楼桥南 · 路缘开口',edge,.034)
    p.markings(a.patch(249.55,254,-2.67,2.67))
def run(p):
    crown(p);dock(p)
    soften(p,75,76,61.45,W,'滨江南环 · 旗台外侧转角',2.35)
    soften(p,45,82,112.78,C,'南阶 · 转角',2.08)
    bridge(p);lanjiang(p)
    # Ends have the same measured 5 m section. Set stop lines back from the feet of the curves.
    for i,start,end in [(82,0,6.21),(45,128.3,134.3),(24,22,22.99)]:
        a=roadpos(i)
        if i!=24:p.markings(a.patch(start,end,-2.64,2.64))
