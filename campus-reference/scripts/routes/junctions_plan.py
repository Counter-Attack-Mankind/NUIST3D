"""Second pass from the measured wheel paths and root coordinates."""
from alignment import *
from network import Surface
E='Campus589632384'
W='West-lawn'
C='Central · 草坪'
pit='R11 · 东苑主道 · 侧石和树池'
def west(p):
    # V9 342-348. Trim the raised kerb plate at the intersection; leave
    # the outer hedge and the curved western kerb in place.
    sc=p.sc
    a=axis(81)
    mouth=substring(a,932,945).buffer(2.52,cap_style='flat')
    g=merge([sc.outline(k)&mouth for k in ['V9 edge','V9 walk']])
    print('north-west return',g.area)
    p.cut(g.buffer(.0005),['V9 edge','V9 walk'])
    seam=compact(g-sc.outline(sc.key(81))-sc.outline('V9 road'))
    add_layer(p.plan,'文园西北 · 支路收口',seam,'NUIST_VTarmac',.041,-.18)
    for j,(x,y) in enumerate([(-988.764,268.278),(-988.11,269.671),(-987.413,271.106),(-977.042,265.676),(-975.68,265.594),(-974.297,265.47),(-972.832,265.435)]):
        k='V9 belt turn'+['','.001','.002','.003','.004','.005','.006'][j]
        p.relocate(k,(x,y),-.07,'V9 342–348 贴转角灌木与围墙，避免封住支路')
    # The two ends of the western terrace connect to a lower path via stairs.
    # The curved apron on 58 had a spur cutting into the drive at its narrowest.
    street='D10 · 泳馆街道'
    lawn='D10 · 泳馆草地'
    zone=box(-437,-382,-427,-372)
    old=clean(sc.outline(street)&zone)
    extra=compact((old.buffer(3.1,quad_segs=8).buffer(-3.1,quad_segs=8)-old)&zone&sc.outline(lawn))
    p.add(lawn,extra)
    add_layer(p.plan,'水云方 · 转角路面',extra,'asphalt',.036,-.18)
    print('pool radius',extra.area)
def crossover(p):
    sc=p.sc
    # Shift the last metres of the red trail around the south-west end post,
    # with graded approaches at both kerbs. No cuts to the bridge rails.
    walk='R11 · 东苑南河 · 西岸坡道'
    key='群英河 · 西岸过街接坡'
    stations=np.array([217.64072,218.81,220.21,221.98,223.52,225.1,226.66])
    centres=[658.79186,658.43,657.706,656.417,655.132,654.291,653.79]
    y=np.linspace(stations[0],stations[-1],21)
    x=PchipInterpolator(stations,centres)(y)
    width=np.interp(y,stations,[1.475,1.48,1.524,1.632,1.564,1.365,1.288])
    def band(dw):
        return clean(Polygon([*zip(x-width-dw,y),*list(zip(x+width+dw,y))[::-1]]))
    old=clean(sc.outline(walk))
    zone=clean(Polygon([(656.78,217.64072),(660.81,217.64072),(658.67,226.34),(655,226.67),(651.92,226.67)]))
    shape=compact(zone&old)
    route=compact(band(0)&shape)
    edge=compact((band(.112)&shape)-route)
    green=compact(shape-edge-route)
    p.add(walk,zone)
    def red(x,y):
        return -9.961+.1061*smooth((226.34-y)/10.25)
    regions=[(zone.envelope,(.66,.63))]
    add_layer(p.plan,key,route,'E5 · 红色慢行道',red,-10.107,regions=regions)
    add_layer(p.plan,key,edge,'curb',lambda x,y:red(x,y)+.009,-10.107,regions=regions)
    add_layer(p.plan,key,green,'E5 · 地被',lambda x,y:red(x,y)-.05,-10.107,regions=regions)
    # Remove the remaining red wedge on the far side of the railing.
    wedge=clean(sc.outline(sc.key(116))&box(655.10,226.26,657.43,226.84))
    p.add(sc.key(116),wedge)
    add_layer(p.plan,key,wedge,'E5 · 地被',-10.015,-10.18)
    # Use only the exact old sidewalk silhouette. Model tactile corners and
    # a shallow cut-down against the asphalt instead of a floating decal.
    for x0,y0,dx in [(653.63,227.63,-.188),(651.70,240.25,-.16)]:
        def distance(x,y):return np.abs(x-x0-dx*(y-y0))
        def sw(w):return clean(Polygon([(x0+dx*h+side*w,y0+h)for side,h in [(-1,-2.2),(1,-2.2),(1,2.2),(-1,2.2)]]))
        zone=sw(2.733)
        g=compact(sc.outline(pit)&zone)
        # Restore the original elevation on the two sides, use the slope of the abutment.
        def level(x,y):
            u=(x-668.78)*.9917+(y-235.92)*.128
            return -9.959+.414*smooth((16.55-abs(u))/15.7)+.008+.145*smooth((distance(x,y)-1.147)/1.586)
        p.add(pit,zone)
        seg=compact(g&sw(1.094))
        for q,m in [(seg,'walk'),(g-seg,'walk')]:
            add_layer(p.plan,key,q,m,level,regions=[(zone,(.396,.634))])
        skirts(p.plan,key,g,level,-10.21,'stone',[(zone,(.396,.634))])
        print('lowered kerb',x0,g.area)
    # Tree pit was punched in the through path for the lab. Keep a tree on
    # each side of the path and place the moved root in an actual soil socket.
    centre=Plan([732.167,236.187],5.8)
    outline=clean(centre.apply(box(-.844,-.73,.844,.73)))
    cut=compact(sc.outline(pit)&outline)
    p.add(pit,outline)
    inner=cut.buffer(-.11,join_style='mitre')
    add_layer(p.plan,'正气东路 · 补植池',cut-inner,'stone',-9.806)
    add_layer(p.plan,'正气东路 · 补植池',inner,'soil',-9.877,-10.151,'stone')
    skirts(p.plan,'正气东路 · 补植池',inner,-9.806,-9.88,'stone')
    p.relocate('D10 · 东苑主路悬铃木.011',centre.origin,-9.937,'46 支路口避让，下设树穴')


def roots(p):
    sc=p.sc
    # Preserve all previous meshes. Aerial verification of the as-built lawn
    # edges is less precise than the street survey, so all relocations are D.
    places={'Tree 0.030':(988.254,262.629),'D10 · 东门行道.008':(984.494,264.114),
        'Tree 0.123':(181.461,108.504),'中苑 · 灌木.013':(-476.336,-160.361),
        'T0479':(-725.812,-415.239),'T1097':(-654.832,-403.148),
        '中苑 · 灌木.026':(17.531,306.08),'D10 · 塔基围合绿篱':(34.76,278.76),
        'D10 · 塔基围合绿篱.001':(32.483,280.17),'D10 · 塔基围合绿篱.002':(31.945,289.817),
        'D10 · 藕舫园东侧对植悬铃木.010':(177.768,240.953),
        '东苑 · 林带.125':(807.692,37.122),'东苑 · 林带.131':(772.747,47.724)}
    for k,o in sc.db.items():
        if k.startswith('D10 · 东门道旁'):
            x,y,z=o['pos'];places[k]=(x-1.53,y+1.121)
    sf=Surface(sc.name)
    data={**places,**{k:a[:2]for k,a in p.moves.items()}}
    c,z,j=sf.cast(np.array(list(data.values())))
    for (k,pt),kind,h,m in zip(data.items(),c,z,j):
        if kind!=3:print('check',k,pt,kind,sf.keys[m],h)
        if k not in places:continue
        o=sc.db[k]
        base_z=o['bounds'][2]-o['pos'][2]
        target=h-base_z-.049
        if not np.isfinite(target):raise ValueError(k)
        p.relocate(k,pt,target,'对照路网、树穴和树根平面退回路外')
def build():
    p=Grid(Scene('bluff1'))
    west(p)
    crossover(p)
    roots(p)
    p.complete('junctions_plan')
if __name__=='__main__':build()
