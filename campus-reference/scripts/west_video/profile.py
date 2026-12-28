"""Cut existing surfaces and insert disjoint, metric west-campus street sections.
System Python + Shapely >=2.1. Read the scan, not the historical procedural campus.
"""
from pathlib import Path
from collections import defaultdict
from math import *
import json
from shapely import (Polygon,Point,LineString,box,union_all,get_parts,constrained_delaunay_triangles,
                     set_precision,prepare,segmentize)
from shapely.geometry.polygon import orient
from shapely.ops import substring
from shapely.affinity import affine_transform
from markings import fire_lane
work=Path('.work/vref')
src=json.loads((work/'surfaces.json').read_bytes())
roads={r['id'].split('_')[0]:r['line'] for r in json.loads(Path('data/campus/roads.json').read_bytes())}
out=defaultdict(list)
cuts={}
def clean(p):
    return set_precision(p if p.is_valid else p.buffer(0),.001)
def union(seq):
    return clean(union_all([clean(p) for p in seq]))
def parts(p):
    for q in get_parts(p):
        if q.geom_type=='Polygon' and q.area>1e-6:yield orient(q)
def surface(name,p,key,h,side=None,edge='Kerbstone'):
    def z(x,y):return h(x,y) if callable(h) else h
    for q in parts(p):
        for t in constrained_delaunay_triangles(q).geoms:
            if t.area>2e-7:
                out[name].append((key,[(x,y,z(x,y)) for x,y in list(orient(t).exterior.coords)[:-1]]))
        if side is not None:
            for ring in [q.exterior,*q.interiors]:
                for a,b in zip(ring.coords,ring.coords[1:]):
                    if dist(a,b)>.0004:
                        out[name].append((edge,[(*a,side),(*b,side),(*b,z(*b)),(*a,z(*a))]))
def rect(x,y,deg,x1,x2,y1,y2):
    c,s=cos(radians(deg)),sin(radians(deg))
    return clean(affine_transform(box(x1,y1,x2,y2),[c,-s,s,c,x,y]))
def band(ln,d1,d2,start=0,end=None):
    if end is None:end=ln.length
    cut=substring(ln,start,min(end,ln.length)).simplify(.001)
    if cut.length<.002:return Polygon()
    def offset(d):
        return [pt for part in get_parts(cut.offset_curve(d,join_style=2)) for pt in part.coords]
    return clean(Polygon(offset(d1)+offset(d2)[::-1]))
def axis(v):
    return LineString(v)
def pos(ln,s,d):
    t=ln.interpolate(s)
    a,b=[ln.interpolate(min(ln.length,max(0,s+i))) for i in [-.2,.2]]
    angle=atan2(b.y-a.y,b.x-a.x)
    return t.x-sin(angle)*d,t.y+cos(angle)*d,degrees(angle)
def stripe(ln,d,w,start,end):
    return band(ln,d-w/2,d+w/2,start,end)

# Road widths are inferred from successive video frames. Keep the original control points.
field=axis(roads['R682188165'][2:])
south=axis(roads['R682188173'][::-1])
west=axis([(-922.8,-116),(-926.8,-85),(-929.8,-66.5),(-935.7,-23.63),(-936.8,-1),(-935.8,5.3),(-932.8,50.9),(-928.8,84.6)])
food=axis(roads['R971606043'][::-1])
north=axis(roads['R971602090'][:-1])
shop=axis([(-948.8,294.8),(-857,288.42)])
drying=axis([(-857,288.42),(-767.7,282.2)])
alley=axis([(-952.8,258.2),(-948.8,294.8)])
turn=axis([(-986.1,260.2),(-952.8,258.2)])
rim=axis(list(reversed(roads['R971602093'][-10:-1])))
print('rim',list(rim.coords))
# Avoid changing the section south of the canteens.
rim=substring(rim,0,rim.project(Point(-1024,96.5)))
# 00:40–00:45. Use the terminal P8 yellow stripe as a surveyed mesh control.
lake=axis([(-667.02509,-86.03886),(-668.3944,-76.1331),(-669.494,-67.86),
           (-670.055,-57.463),(-672.902,-42.992),(-674.92,-25.061)])
southbound=substring(axis(roads['R971602093'][12:17][::-1]),0,18.4)
assert dist(southbound.coords[0],food.coords[0])<.06
lines={'field':(field,3.15),'south':(south,3.65),'west':(west,3.28),'food':(food,5.54),
       'north':(north,3.74),'shop':(shop,2.57),'drying':(drying,2.57),
       'lake':(lake,3.50),'return':(southbound,2.84),
       'alley':(alley,3.32),'turn':(turn,3.12),'rim':(rim,2.84)}
asphalt=union([band(l,-r,r) for l,r in lines.values()])
# The threshold is oblique to the centreline. Stage 8's external stair now sits
# inside the second bay, so the entrance apron can run all the way to the east end.
storefront=rect(-957,301,-4.35,.13,101.95,-7.61,-.231)
western=band(alley,1.66,7.19,13.6,alley.length)
asphalt=union([asphalt,storefront,western])
# Retain three existing vehicular branches through the kerb; the new footway ends at their mouths.
branches=union([band(axis(roads['R682188149']),-3.3,3.3),
        band(axis(roads['R971602092']),-3,3),band(axis(roads['R682188146']),-3.28,3.28),
        band(axis(roads['R1114843845']),-2.42,2.42),band(axis(roads['R1114843840']),-2.5,2.5),
        band(axis(roads['R1114843844']),-2.56,2.56),
        band(axis([(-767.7,282.2),(-767.4,295)]),-3.22,3.22),
        band(axis([(-767.7,282.2),(-857.2,288.43)]),-2.79,2.79)])
asphalt=clean(asphalt.buffer(1.75,quad_segs=5).buffer(-1.75,quad_segs=5))
# Radius on the actual two turning paths. Avoid the lawn corner cutting into the road.
for x,y in [(-670,-57.46),(-1024,96.47),(-948.8,294.8)]:
    clip=Point(x,y).buffer(12)
    asphalt=clean(asphalt|((asphalt&clip.buffer(6)).buffer(3.15).buffer(-3.15)&clip))
# Stone crossing landings, forecourts and two paved bays outside the link doors.
red=union([rect(-922.8,-116,7.6,2,10.65,72,86),
           rect(-922.8,-116,7.6,2,10.11,35,48),
           rect(-922.8,-116,7.6,-10.47,-2,29.2,43.1)])
old=union([rect(-943.05,27.79,84.72,-2.043,48,-8.8,.38),
           rect(-943.05,27.79,84.72,-10.11,1,-8.91,15.39)])
new=rect(-924.96,114.21,-5.58,-53,7,-25.33,1.32)
service=rect(-915.13,94.83,-3.53,-4.11,46.69,-9.93,.337)
shopstrip=union([band(shop,-7.955,-1.86,8,85.61),
                 rect(-948.8,294.8,-3.98,2.3,10.8,-11,-1.76).buffer(1.6,quad_segs=7)])
shops=band(shop,-.981,-.851,9.76,86.86)
openings=union([branches,band(axis(roads['R971606045']),-1.97,1.97),rect(-931,-74,6,-7,8,-3,3),
          rect(-764,25,7,-11,10,-2,2),rect(-763,-18,7,-11,10,-2,2),
          rect(-775,202,-4,-12,12,-3.2,3.2),rect(-771,245,-4,-10,10,-3.2,3.2),
          rect(-955,258,-4,-6,6,-3.7,3.7)])
# Five risers visible at 05:39–05:42. The neighbouring road remains at the local pavement datum.
steps=[rect(-986.1,260.2,-3.437,a,b,-3.12-(i+1)*.341,-3.12-i*.341)
       for i in range(5) for a,b in [(13.48,26.26),(28.34,35.17)]]
deck=union([rect(-986.1,260.2,-3.437,13.48,32.3,-8.719,-4.825),
            rect(-986.1,260.2,-3.437,32.3,35.17,-6.61,-4.825)])
terrace=union([*steps,deck])
walkBands=[band(south,3.65,5.96),band(south,-4.03,-3.65),
           band(lake,3.5,5.6),band(lake,-5.6,-3.5),
           band(southbound,2.84,3.14),band(southbound,-3.04,-2.84),
           band(west,3.28,5.26,0,118),band(west,-5.27,-3.28,0,118),
           band(west,-5.68,-3.28,118,west.length),band(north,-6.1,-3.74),band(north,3.74,6.1),
           band(food,-8.03,-5.54),band(food,5.54,7.98),
           band(field,3.15,3.43),band(field,-3.43,-3.15),
           band(rim,2.84,3.14,0,89.11),band(rim,2.84,3.14,97.07,159.59),
           band(rim,-3.04,-2.84),band(turn,3.12,3.38),
           band(drying,2.57,2.79,10,80),band(drying,-2.81,-2.57,20,80),
           band(drying,-4.42,-2.57,45,72),band(alley,-5.64,-3.32,5.72,14.74)]
walk=union([*walkBands,rect(-922.8,-116,7.6,-6.59,-2.94,7.6,23.73),
            rect(-788.14,74.45,-5.77,-10.99,-5.86,165.94,172.86),
            rect(-788.14,74.45,-5.77,5.83,10.8,169.56,176.61),
            rect(-788.14,74.45,-5.77,5.61,20.21,24.48,28.76)])-openings-asphalt-terrace
red=red-asphalt-branches
corner=rect(-855.29,293.26,85.65,-4.7,10.31,-5.5,.4)
entry17=union([rect(-852,268.5,-5.04245,-2.785,2.785,5.052,18.73),
              rect(-948.8,294.8,-3.98,101.44,108.97,-9.61,-5.32)])
apron=union([old,new,service,corner,entry17,band(food,-9.73,-5.54,105,126)])-asphalt-branches
walk=walk-red-apron
curbs=clean(asphalt.buffer(.21))-asphalt
edge=walk.intersection(curbs)
walk=walk-edge
# Supported changes to relative grade: higher east bank of the lane at 01:10,
# elevated planting verge at 04:18–04:31 and field edge at 00:57.
banks=[]
for ln,side,a,b,d,w,h in [(south,-1,6,38,4.03,4.5,.59),(south,-1,50,81,4.03,4.4,.47),
        (north,-1,28,48.2,6.10,6.1,.46),(north,-1,54.8,114,6.10,6.7,.914),
        (north,1,17.4,56.2,6.1,9.11,.45),(field,1,100,150,3.43,5.92,.36),
        (field,-1,101.25,142.83,3.43,1.99,.209)]:
    for j in range(4):
        d0,d1=d+w*j/4,d+w*(j+1)/4
        p=band(ln,d0*side,d1*side,a,b)-openings
        def profile(x,y,ln=ln,a=a,b=b,d=d,w=w,h=h):
            pt=Point(x,y);q=ln.project(pt);u=(ln.distance(pt)-d)/w
            return .129+h*max(0,min(1,(q-a)/3,(b-q)/3,(1-u)*2,u*2))
        banks.append((p,profile))
# Tree pits, manholes, parking lane and zebra crossings are inlaid, never coplanar decals.
pits=[];trees=[]
for ln,side,offset,stations in [
    (south,1,4.74,[11,23,34,56,70,84,101,113,124]),(south,-1,4.91,[12,23,32,52,64,76,87,105,116,128]),
    (west,1,4.56,[25,35,47,56,65,75,92,102,112,132,143,154,165,177,187]),
    (west,-1,4.52,[54,67,94,102,115,135,143,153,164,177,189]),
    (north,1,5.18,[74,85,115.33,124,134]),
    (north,-1,5.14,[72,81,89,97,105,113,124,133,141.2,152.34]),
    (food,1,6.5,[8,19,29,38,49,60,71,84,109,118,161,176,188,200,211,221,249,261,274,286,298,310,322]),
    (food,-1,6.6,[10,21,32,45,55,67,77,108,119,130,141,151,175,186,198,209,220,238,247,258,270,282,294,306,330]),
    (shop,-1,4.146,[21.74,46.92,52.8])]:
    for t in stations:
        x,y,angle=pos(ln,t,side*offset)
        pit=rect(x,y,angle,-.69,.69,-.57,.57)
        if ln==shop:
            trees.append([x,y,.115,6.5]);continue
        if ln==south and side==-1:
            trees.append([x,y,.39,11.3]);continue
        if pit.intersection(walk).area<1.12:continue
        trees.append([x,y,.1,11.3 if ln in [food,north] else 9.5])
        pits.append(pit)
soil=union(pits)&walk
walk=walk-soil
def arrow(s,d,sign):
    x,y,angle=pos(food,s,d)
    a=radians(angle)
    return Polygon([(x+sign*(cos(a)*u-sin(a)*v),y+sign*(sin(a)*u+cos(a)*v)) for u,v in
               [(-2,-.108),(.46,-.108),(.05,-.55),(2.1,0),(.05,.55),(.46,.108),(-2,.108)]])
def split_arrow():
    # 06:23–06:26. Opposite lane is left/right only at the tee.
    x,y,angle=pos(food,12.14,1.667)
    c,s=cos(radians(angle)),sin(radians(angle))
    half=[(2.02,0),(2.02,.132),(.17,.132),(-.219,.78),(.112,.78),
          (-.675,1.34),(-1.45,.78),(-1.112,.78),(-.694,0)]
    return union([Polygon([(x+c*u-i*s*v,y+s*u+i*c*v) for u,v in half]) for i in [-1,1]])
def cyclemark(s,d,ln=shop):
    x,y,angle=pos(ln,s,d)
    a=radians(angle)
    def p(u,v):return x+cos(a)*u-sin(a)*v,y+sin(a)*u+cos(a)*v
    return union([Point(*p(u,0)).buffer(.176,quad_segs=8).boundary.buffer(.021) for u in [-.31,.31]]+
                [LineString([p(u,v) for u,v in path]).buffer(.023) for path in
                 [[(-.31,0),(-.11,.231),(.23,.23),(-.02,0),(-.31,0)],[(-.02,0),(-.16,.31)],
                  [(.31,0),(.207,.301),(.303,.32)],[(-.218,.312),(-.085,.312)]]])
white=union([stripe(south,-1.91,.126,2.8,32.24),stripe(south,-1.91,.126,52.8,117.87),
    shops,cyclemark(7.8,-1.724),cyclemark(32.16,-1.82),
    cyclemark(28.77,-2.779,south),cyclemark(55.36,-2.779,south),
    stripe(south,-2.78,1.72,2.77,2.91),stripe(south,-2.78,1.72,32.14,32.24),
    stripe(south,-2.78,1.72,52.8,52.92),stripe(south,-2.78,1.72,117.77,117.87),
    stripe(shop,-1.724,1.68,9.76,9.86),stripe(shop,-1.724,1.68,86.77,86.87),
    stripe(drying,0,5.14,18.31,18.397),
    arrow(13.85,-1.642,1),split_arrow(),stripe(food,2.73,5.46,8.08,8.528),
    stripe(food,-3.29,.132,229,248.2),stripe(food,-3.29,.132,258.6,261),
    stripe(food,3.29,.132,243.1,261)]+
    [stripe(lake,j*2.87,.14,a,b) for j in (-1,1) for a,b in [(0,24.3),(33.8,lake.length)]]+
    [stripe(food,j*3.29,.132,a,b) for j in (-1,1) for a,b in [(8.53,89),(111,152),(171,229),(261,338)]]+
    [rect(*pos(food,s,0),-1.95,1.95,-5.07+j*.88,-4.59+j*.88) for s in [5.04,107.15] for j in range(12)]+
    [rect(*pos(ln,s,0),-1.56,1.56,-2.92+j*.86,-2.49+j*.86) for ln,s in [(west,197.25),(south,south.length-5.96),(north,7.19)] for j in range(7)])
yellow=union([stripe(lake,0,.12,0,24.3),stripe(lake,0,.12,33.8,lake.length),
    stripe(food,0,.14,8.53,34.35)]+
    [stripe(food,0,.14,a,a+5.35) for a in range(36,332,8) if a not in (100,108)]+
    [stripe(food,0,.146,109.11,139.24),stripe(food,0,.146,80,105)]+
    [stripe(north,k,.119,s,s+5.42) for k in (-2.809,2.809) for s in (37.19,106.3,187.61)]+
    [stripe(north,0,5.736,s+j,s+j+.119) for s in (37.19,106.3,187.61) for j in (0,5.301)]+
    [fire_lane(north,pos,s) for s in (37.19,106.3,187.61)]+
    [stripe(food,-4.12,.13,66,80),stripe(food,4.12,.13,66,80)])
lids=[pos(ln,t,d) for ln,t,d in [(north,26,1.88),(north,99,-.04),(north,102,-2.77),
            (field,101.87,.2),(south,126.9,.81),(west,50,-1.34),(west,100,1.34),(west,162,.6),
            (alley,1.33,-.83),(alley,7,1.71),(shop,8,1.37),(shop,78,-.47),(shop,60,.09),(rim,127,-.92)]]
covers=union([Point(x,y).buffer(.34,quad_segs=10) for x,y,_ in lids])
grates=[pos(ln,t,d) for ln,t,d in [(north,28,-3.36),(west,13,3.03),(shop,45,-2.29),(shop,19,3.94),
           (drying,61,2.23),(drying,61,-2.23),(south,22,3.37),(food,96,-5.16)]]
drains=union([rect(x,y,a,-.38,.38,-.18,.18) for x,y,a in grates])
def z(x,y):
    # End of P8 deck to adjacent lane. Match the cross section on both sides.
    return .046+.026*max(0,1-max(0,y+85.55)/7) if x>-678 and y<-78.5 else .046
def pavement(x,y):return .16+(z(x,y)-.046)*1.807692
white=white&asphalt
yellow=(yellow&asphalt)-white
metal=(covers|drains)&asphalt
bed=asphalt-white-yellow-metal
# The western service lane has an irregular, worn strip at its eastern edge (05:49–06:06).
patch=Polygon([pos(rim,s,1.203+.33*sin(.19*s)+.132*cos(.63*s)+.05*sin(3.27*s))[:2] for s in range(18,131)]+
              [pos(rim,s,3.26)[:2] for s in reversed(range(18,131))])
worn=clean(patch)&bed
surface('V9 road',bed-worn,'VTarmac',z)
surface('V9 road',worn,'VRepair',z)
surface('V9 road',white-metal,'Road_Marking',z)
surface('V9 road',yellow-metal,'V yellow',z)
surface('V9 road',metal,'V ink',z)
surface('V9 apron',apron&(old|service|new),'VApron',.088,-.15)
surface('V9 apron',apron-old-service-new,'Granite_Pavement',.088,-.15)
surface('V9 parking',red,'Paving_Block',.09,-.14)
surface('V9 walk',walk,'VWalk',pavement,-.16)
surface('V9 edge',edge,'Kerbstone',pavement,-.155)
surface('V9 pit',soil,'Soil',.103)
strip=shopstrip-asphalt-walk-edge
# 06:05–06:20. The raised path forks from the patched strip. A narrow grass
# separator with trunks runs between the two, terminating at the crossing.
spur=union([band(rim,6.53,9.76,91.85,164.1),band(rim,2.79,16.26,89.11,97.07)])
spur=clean(spur-asphalt-edge-walk-apron)
def rise(x,y):
    p=Point(x,y)
    t=rim.project(p)
    return .046+min(1,max(0,(t-97.07)/9.5),max(0,(160-t)/12.19))*.432
surface('V9 high path',segmentize(spur,1.28),'VBoundary',rise,-.15,'VStone')
outer=union([band(rim,-5.72,-3.04,1,164),band(rim,3.14,5.22,2,158),band(rim,3.14,6.53,97.07,160),
             band(rim,9.76,14.5,97.07,157),
             band(drying,2.79,8.45,12.6,80)])-asphalt-walk-edge-red-branches-apron-terrace-soil
outer=clean(outer-spur)
surface('V9 verge',outer,'052 Grass52',.111,-.147)
vergeEdge=strip.intersection(clean(asphalt.buffer(.17)))
surface('V9 verge',strip-vergeEdge,'052 Grass52',.122,-.15)
surface('V9 verge',vergeEdge,'Kerbstone',.153,-.15)
used=union([asphalt,apron,walk,red,edge,soil,strip,outer,spur])
for i,p in enumerate(steps):surface('V9 terrace',p-used,'VStone',.046+.141*(i//2+1),-.15,'VBlueStone')
surface('V9 terrace',deck-used,'VBoundary',.046+.141*5,-.15)
used=union([used,terrace])
for p,fn in banks:
    q=clean(p-used)
    surface('V9 slope',segmentize(q,1.2),'052 Grass52',fn,-.12,'Soil')
    used=clean(used|q)
# Clip both the top and sides of the original pieces. Ground at -0.18 m remains the campus foundation.
paintCut=clean(used.buffer(.47)|band(alley,-4.6,4.6)|band(turn,-4.2,4.2)|band(rim,-4.6,4.6))
prepare(used);prepare(paintCut)
for k,rows in src.items():
    if not k.startswith(('West avenues','R111','R97160','R682','KERB-','PATH-','West-lawn','WY-WALK','WY-05','P8 dorm','W6 Forecourt','交通 ·','OLD-A','OLD-S','NEW-A')):continue
    cut=paintCut if k.startswith('交通') else used
    drop=[]
    for i,m,pts in rows:
        if min(p[0] for p in pts)>-660 or max(p[1] for p in pts)<-122:continue
        low=min(p[2] for p in pts);high=max(p[2] for p in pts)
        if high<-.12 or high>.25:continue
        xy=[p[:2] for p in pts]
        if high-low<.0005:
            p=Polygon(xy)
            if not cut.intersects(p):continue
            if not p.is_valid:p=p.buffer(0)
            if not p.area:continue
            surface(k,p-cut,m,high)
        else:
            a,b=max(((a,b) for a in xy for b in xy),key=lambda t:dist(*t))
            line=LineString([a,b])
            if not cut.intersects(line):continue
            # Earlier kerb skirts were battered by 0.5 mm. Use projected width
            # rather than total area so even the long skirts are split.
            if Polygon(xy).area>max(.0001,.0015*line.length):continue
            for part in get_parts(line-cut):
                if part.length<.0005:continue
                a,b=part.coords[0],part.coords[-1]
                out[k].append((m,[(*a,low),(*b,low),(*b,high),(*a,high)]))
        drop.append(i)
    if drop:cuts[k]=drop
import approach
eastline,eastpits=approach.build(src,out,cuts,roads,axis,pos,band,clean,union,rect,surface,stripe)
(work/'approach.json').write_text(json.dumps([eastline,eastpits]))
print('cuts',len(cuts),'surfaces',len(out),'trees',len(trees),'area',used.area)
(work/'profile.json').write_text(json.dumps([cuts,out,trees,lids,grates]))
(work/'lines.json').write_text(json.dumps({k:[list(l.coords),r] for k,(l,r) in lines.items()}))
