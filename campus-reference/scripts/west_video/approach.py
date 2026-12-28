"""Extension of the P8 bridge approaching from the east. Cleanly terminate the old taper.
Executed by profile.py with the same Shapely cut and triangulation helpers.
"""
from math import *
from shapely import LineString, Polygon, Point, get_parts
def build(src,out,cuts,roads,axis,pos,band,clean,union,rect,surface,stripe):
    c,s=cos(radians(30.08)),sin(radians(30.08))
    def bridge(u,d):
        return -602.28+c*u-s*d,-236.2+s*u+c*d
    def station(x,y):return (x+602.28)*c+(y+236.2)*s
    start=bridge(47,0)
    ln=axis([start,bridge(54,0),*roads['R586028697'][2:7]])
    # Widen the road east of the existing bridge. The original 47 m end cross section is unchanged.
    def strip(values):
        return clean(Polygon([pos(ln,t,d)[:2]for t,d in values]))
    def span(scale,offset):
        return [(0,4.15+offset),(7,4.15+offset),(18,scale+offset),(40,scale+offset),
                *[(ln.project(Point(p)),scale+offset)for p in list(ln.coords)[2:-1]],
                (ln.length-21,scale+offset),(ln.length,2.5+offset*.04)]
    def envelope(scale,e=0):
        v=sorted(span(scale,e))
        return strip(v+[(t,-d) for t,d in reversed(v)])
    lane=envelope(5.22)
    full=envelope(5.22,2.1)
    # Ramps and access from the southern cross street, road surface remains unbroken.
    joining=axis(roads['R682188171'])
    paths=axis(roads['R682188163'])
    branches=clean(joining.buffer(2.67)|paths.buffer(1.81))
    walks=full-lane-branches
    pits=[]
    planting=[]
    for side in (1,-1):
        for t in (16,27.5,39,50.5,62,73.5,85,96.5,108,119.5,131):
            x,y,a=pos(ln,t,side*6.26)
            p=rect(x,y,a,-.716,.716,-.58,.58)
            if p.difference(walks).area>.02:continue
            pits.append(p)
            planting.append((x,y))
    soil=union(pits)
    border=walks&lane.buffer(.193)
    walks=walks-soil-border
    t0=ln.length-22.6
    white=union([stripe(ln,side*3.36,.14,0,t0) for side in (-1,1)])
    yellow=stripe(ln,0,.138,0,ln.length)-white
    z0=.02968
    def deck(x,y):
        return .072+max(0,min(1,(station(x,y)-47)/22))*(z0-.072)
    def walk(x,y):return deck(x,y)+.135
    def pit(x,y):return deck(x,y)+.086
    split=rect(*start,30.08,-.02,22,-17,17)
    for p,key,h,lo in [(lane-white-yellow,'VTarmac',deck,None),(lane&yellow,'V yellow',deck,None),
        (lane&white,'Road_Marking',deck,None),(walks,'VWalk',walk,-.14),(border,'Kerbstone',walk,-.14),(soil,'Soil',pit,None)]:
        for part in [p-split,p&split]:
            surface('V9 bridge approach',part,key,h,lo)
    mask=clean(lane|walks|soil|border)
    trim=rect(*start,30.08,0,24,-9,9)
    # Stop the replaced street exactly on the terminal section and reuse the original paint IDs.
    for k,rows in src.items():
        if not k.startswith(('P8 road','R586028697','R682188171','R682188163','Central · 草坪','交通 ·','West-lawn','Garden West')):continue
        drop=[]
        cut=trim if k=='P8 road' else clean(mask.buffer(.325)) if k.startswith('交通') else mask
        for i,m,v in rows:
            if max(p[0]for p in v)<-568 or min(p[1]for p in v)>-130 or max(p[1]for p in v)<-224:continue
            if k=='P8 road' and max(station(*p[:2])for p in v)<47.0003:continue
            low,hi=min(p[2]for p in v),max(p[2]for p in v)
            shape=Polygon([p[:2] for p in v])
            if not shape.is_valid:shape=shape.buffer(0)
            if hi-low<.001 and shape.area>1e-6:
                if not cut.intersects(shape):continue
                surface(k,shape-cut,m,hi)
            else:
                a,b=max(((a[:2],b[:2])for a in v for b in v),key=lambda x:dist(*x))
                edge=LineString([a,b])
                if not cut.intersects(edge):continue
                if shape.area>max(.0001,.002*edge.length):continue
                for q in get_parts(edge-cut):
                    if q.length<.0002:continue
                    a,b=q.coords[0],q.coords[-1]
                    out[k].append((m,[(*a,low),(*b,low),(*b,hi),(*a,hi)]))
            if i in cuts.get(k,[]):raise ValueError(('overlap with west cut',k,i))
            drop.append(i)
        if drop:cuts.setdefault(k,[]).extend(drop)
    # Inlay arrows and a zebra crossing in the sloped lake avenue using each face's own plane.
    angle=97.87
    path=axis([(-643.2,-258.4),(-643.2+174*cos(radians(angle)),-258.4+174*sin(radians(angle)))])
    paint=[rect(*pos(path,11,0),-1.405,1.405,-3.35+j*.8,-2.914+j*.8) for j in range(9)]
    for t,d,sign in [(26,-1.546,1),(28,1.546,-1)]:
        x,y,a=pos(path,t,d)
        co,si=cos(radians(a)),sin(radians(a))
        paint.append(Polygon([(x+sign*(co*u-si*v),y+sign*(si*u+co*v)) for u,v in
            [(-2.55,-.15),(.48,-.15),(.03,-.49),(2.02,0),(.03,.49),(.48,.15),(-2.55,.15)]]))
    # At 00:18–00:21 there is another crossing, normal to the main avenue.
    # Keep the two approach alignments separate. The northbound arrow is downstream.
    paint.extend(rect(-602.28,-236.2,28.2,-36.854,-33.243,-.584+j*.789,-.191+j*.789) for j in range(10))
    p=union(paint)
    # A dark circle in the right-hand lane and the transition off the bridge resurfacing.
    centre=rect(-602.28,-236.2,28.2,-18.919,-18.917,5.19,5.192).centroid
    cover=centre.buffer(.329,quad_segs=13)
    for i,m,v in src['P8 road']:
        if m not in ['NUIST_Asphalt','Yellow11','NUIST_Road_Marking']:continue
        shape=Polygon([a[:2]for a in v])
        if not (p.intersects(shape) or cover.intersects(shape)) or not shape.is_valid or not shape.area:continue
        a,b,c1=v[:3]
        dx,dy,dz=[u-w for u,w in zip(b,a)]
        ex,ey,ez=[u-w for u,w in zip(c1,a)]
        det=dx*ey-dy*ex
        if abs(det)<1e-6:continue
        def grade(x,y):return a[2]+((x-a[0])*(dz*ey-dy*ez)+(y-a[1])*(dx*ez-dz*ex))/det
        surface('P8 road',shape-p-cover,m,grade)
        surface('P8 road',shape&cover,'V ink',grade)
        surface('P8 road',shape&p,'Road_Marking',grade)
        cuts.setdefault('P8 road',[]).append(i)
    # Ground-level apron of the blue stair. The riverside walk (z=.09) starts at its north end.
    pad=union([rect(-678,-288,29.61,57.57,67.23,-20.34,4.63),
               rect(-678,-288,29.61,67.1,73.71,-8.88,-5.21)])
    existing=[]
    for name,rows in src.items():
        if name not in ('P8 road','PATH-R971606036_0','WY-WALK'):continue
        for i,m,v in rows:
            if min(q[0] for q in v)>-610 or max(q[0] for q in v)<-640:continue
            shape=Polygon([q[:2]for q in v])
            if shape.area>1e-6 and shape.intersects(pad):existing.append(shape)
    pad=clean(pad-union(existing))
    surface('V9 LIN apron',pad,'VApron',.09,-.16)
    for i,m,v in src['West-lawn']:
        if min(q[0]for q in v)>-610 or max(q[0]for q in v)<-640:continue
        if max(q[2]for q in v)-min(q[2]for q in v)>.001:continue
        shape=Polygon([q[:2]for q in v])
        if shape.area<1e-6 or not shape.intersects(pad):continue
        if i in cuts.get('West-lawn',[]):
            # A long triangle may already have been split near the original bridge landing.
            continue
        surface('West-lawn',shape-pad,m,v[0][2])
        cuts.setdefault('West-lawn',[]).append(i)
    pieces=out['West-lawn']
    out['West-lawn']=[]
    for m,v in pieces:
        shape=Polygon([q[:2]for q in v])
        if shape.area>1e-6 and shape.intersects(pad) and max(q[2] for q in v)-min(q[2] for q in v)<.001:
            surface('West-lawn',shape-pad,m,v[0][2])
        else:out['West-lawn'].append((m,v))
    return list(ln.coords),[(x,y,deck(x,y))for x,y in planting]

