"""Radar superstructure fitted to a72–78. Local origin at the base of the tower axis."""
from kit import *
def cells(order=3):
    # Dual of a frequency-3 subdivided icosahedron. Screen seams follow the sphere.
    from itertools import combinations
    g=(1+sqrt(5))*.5
    corners=[Vector(p).normalized()for a in [-1,1]for b in [-g,g]for p in [(0,a,b),(b,0,a),(a,b,0)]]
    opts={}
    def add(p):
        p.normalize()
        idx=tuple(round(k,6) for k in p)
        opts.setdefault(idx,p)
        return idx
    pairs={}
    def tri(*t):
        a,b,c=[opts[k]for k in t]
        v=(b-a).cross(c-a).normalized()
        if v.dot(a)<0:v.negate()
        for i,j in [(0,1),(1,2),(2,0)]:pairs.setdefault(tuple(sorted((t[i],t[j]))),[]).append(v)
    for a,b,c in combinations(corners,3):
        if max((a-b).length,(b-c).length,(a-c).length)>1.06:continue
        points={(i,j):add((order-i-j)*a+i*b+j*c)for i in range(order+1)for j in range(order-i+1)}
        for i in range(order):
            for j in range(order-i):
                tri(points[i,j],points[i+1,j],points[i,j+1])
                if i+j+1<order:tri(points[i+1,j],points[i+1,j+1],points[i,j+1])
    assert len(pairs)==30*order*order and all(len(p)==2 for p in pairs.values())
    return pairs.values()
def radome(q,d):
    from tower import dome
    radius=5.61;level=70.23;base=65.58
    j=len(q.f)
    dome(q,base,radius,sqrt(radius**2-(level-base)**2),'radome',80,42)
    end=len(q.f)
    for a,b in cells():
        r=Matrix.Rotation(radians(13),3,'Z')@Matrix.Rotation(radians(18),3,'X')
        a=r@a;b=r@b
        path=[a.lerp(b,k/4).normalized()*(radius+.001)+Vector((0,0,level))for k in range(5)]
        for u,v in seg(path):
            if max(u.z,v.z)<base+.04:continue
            if u.z<base:u=u.lerp(v,(base-u.z)/(v.z-u.z))
            if v.z<base:v=v.lerp(u,(base-v.z)/(u.z-v.z))
            if (u-v).length>.003:d.line(u,v,.034,'joint',5)
    return j,end
def cage(q,d):
    # Oval safety frame around the equipment terrace. Straight lengths between rounded ends.
    x,y=11.08,8.04
    ring=arc(x,0,y,-90,90,10)+[ (t,y) for t in (8.31,5.54,2.77,0,-2.77,-5.54,-8.31)]+arc(-x,0,y,90,270,10)+[(t,-y)for t in (-8.31,-5.54,-2.77,0,2.77,5.54,8.31)]
    for i,(a,b) in enumerate(seg(ring,True)):
        q.beam((*a,46.6),(*a,53.79),.162,'satin')
        for z in [48.45,49.89,51.27,52.52,53.75]:q.beam((*a,z),(*b,z),.139,'satin',.185)
        if i%3==0:d.beam((*a,49.88),(*b,52.57),.073,'rail')
    # Rear service enclosure and detail below the raised screen.
    q.prism(clipped(29.66,11.58,3.44),46.6,1.91,'pearl')
    q.prism(clipped(29.82,11.76,3.56),48.49,.16,'rail')
    q.prism(clipped(29.85,11.78,3.58),48.63,.33,'chalk',[clipped(29.42,11.35,3.39)])
    for s in [-1,1]:
        for j in range(-4,5):
            d.box(j*2.32,s*5.809,46.79,1.38,.062,1.18,'pane' if j not in (2,-2)else 'umber')
        for i in range(5):
            d.box(s*15.18,(i-2)*1.72,47.17,.45,1.47,.9,'chalk')
            d.line((s*15.31,(i-2)*1.72,47.6),(s*15.46,(i-2)*1.72,47.6),.362,'rail',10)
def antenna(q,d):
    # Open steel supports and a maintenance stair turning round the centre.
    for i in range(4):
        t=radians(i*90)
        x,y=cos(t),sin(t)
        def p(r,z):return ((x-y)*r,(x+y)*r,z)
        for z,r,w,h in [(48.65,2.6,1.84,53.78),(53.78,1.84,1.78,55.72),(55.72,1.78,2.71,58.22)]:
            q.beam(p(r,z),p(w,h),.22,'satin')
            xx,yy,_=p(r,z)
            q.beam((xx,yy,z),(-yy,xx,z),.178,'satin')
            u,v,_=p(w,h)
            d.beam((xx,yy,z),(-v,u,h),.121,'rail')
            d.beam((-yy,xx,z),(u,v,h),.121,'rail')
    q.round(0,0,48.65,.315,9.72,'rail',n=12)
    for i in range(48):
        a=360*i/16
        k=len(d.v)
        z=48.81+i*.19
        d.box(1,0,z,1.56,.405,.061,'frame')
        d.round(1.68,.1,z,.024,.945,'satin',n=5)
        d.rotate(k,a)
    q.round(0,0,58.01,3.82,.47,'rail',4.26,28)
    q.round(0,0,58.48,4.26,4.15,'pane',6.94,28)
    q.round(0,0,62.63,6.94,.33,'graphite',7.08,28)
    q.round(0,0,62.96,7.07,.126,'frame',n=28)
    q.round(0,0,63.086,5.23,2.45,'frost',3.494,28)
    q.round(0,0,65.536,3.494,.25,'silver',3.17,28)
    for i in range(28):
        t=i*2*pi/28;c,s=cos(t),sin(t)
        d.beam((4.23*c,4.23*s,58.34),(7.03*c,7.03*s,62.82),.056,'rail')
        d.beam((5.25*c,5.25*s,63.06),(3.51*c,3.51*s,65.55),.075,'graphite')
        if i%7==0:
            q.beam((6.86*c,6.86*s,62.87),(8.52*c,8.52*s,62.87),.162,'rail')
            q.round(8.42*c,8.42*s,62.83,.081,10.54,'graphite',.049,8)
            q.round(8.42*c,8.42*s,73.37,.046,5.04,'rail',.021,7)
    for z,r in [(64.16,4.49),(65.28,3.7)]:
        for a,b in seg(arc(0,0,r,0,360,28)):d.beam((*a,z),(*b,z),.042,'rail')
def dishes(q,d):
    for x,y,t,s in [(-20.36,-5.32,-50,1.34),(20.86,-6.05,52,.99),(-23.62,-2.42,-64,.89)]:
        q.round(x,y,46.58,.12,1.35,'rail',n=8)
        old=len(q.v)
        q.round(0,0,0,.196,.24,'frame',.68*s,20)
        q.round(0,0,.24,.68*s,.22,'chalk',s,20)
        q.round(0,0,.46,s,.062,'chalk',n=20)
        rot=Matrix.Rotation(radians(t),3,'Z')@Matrix.Rotation(radians(47),3,'X')
        q.v[old:]=[tuple(rot@Vector(p)+Vector((x,y,47.91))) for p in q.v[old:]]
        for a in [0,120,240]:
            v=Vector((.921*s*cos(radians(a)),.921*s*sin(radians(a)),.527))
            d.line(rot@v+Vector((x,y,47.91)),rot@Vector((0,0,1.13))+Vector((x,y,47.91)),.023,'rail',6)
    for x in [-25.2,24.8]:
        for j in range(6):
            y=-5.98+2.33*j
            d.box(x,y,46.62,2.44,2.02,1.25,'frame')
            d.round(x,y,47.86,.737,.08,'graphite',n=12)
def run(site):
    roof=Site(site.key,site.ref,site.point(-.83,-5.8)[:2],site.angle,site.p[2])
    q,d=Parts(),Parts()
    lo,hi=radome(q,d)
    antenna(q,d);cage(q,d);dishes(q,d)
    o=q.create(roof,replace='W478390591 雷达平台与球罩')
    for i in range(lo,hi):o.data.polygons[i].use_smooth=True
    d.create(roof,'气象楼 · 球罩拼缝、检修梯与屋顶设备',False)
    # Retain the original individual lettering but replace the opaque backing with open steel frames.
    letters=Parts()
    for j,key in enumerate(['南','京','信','息','工','程','大','学.001']):
        x=(j-3.5)*3.87
        y=-8.04 if abs(x)<11.08 else -sqrt(8.04**2-(abs(x)-11.08)**2)
        theta=__import__("math").copysign(asin((abs(x)-11.08)/8.04),x) if abs(x)>11.08 else 0.
        o=S.objects['楼名 · '+key]
        o['dualFormerXYZ']=list(o.location)
        o.location=roof.point(x,y-.422,51.98)
        o.scale.x*=1.22;o.scale.y*=1.196;o.rotation_euler.z=radians(roof.angle)+theta
        mark(o,site.key,site.ref,False)
        for h in (51.23,52.58):letters.box(x,y-.154,h,.124,.605,.096,'rail')
    letters.create(roof,'气象楼 · 校名托臂',False)

