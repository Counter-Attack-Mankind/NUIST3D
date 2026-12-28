"""Approach and parking geometry using B20–45, M164–187 and local map E-D3."""
from corridors import *
E='Campus589632384'
def forecourt(sc,p,g,b,a):
    plan=p.plan
    quad=Plan((829.184,123.046),8.154)
    west=clean(quad.apply(box(-4.18,-16,4.18,11.92))-g-sc.outline(sc.key(37))-sc.outline(sc.key(53)))
    p.cut(west,[E,'East · 校门、楼前与庭院'])
    # Offset in the approach before the straight through walk.
    seam=merge([quad.apply(box(-4.20,y-.078,4.20,y+.078)) for y in np.arange(-12,12,2.5)]+[
                quad.apply(box(x-.079,-16,x+.079,12))for x in [-3.77,3.77]])
    slate='旗阵广场 · 中轴花岗岩'
    add_layer(plan,slate,west-seam,'paving',-9.903)
    add_layer(plan,slate,west&seam,'stone',-9.903)
    skirts(plan,slate,west,-9.903,-10.225,'stone')
    p.specs['reserve']=[]
    for k,o,pt in plantings(sc,(793,100,862,143)):
        x,y=(np.asarray(pt.coords[0])-quad.origin)@quad.B
        if -13.2<y<10.3 and abs(x)<27.33:
            p.specs['reserve'].append(k)
    lot=clean(sc.outline('East parking plaza'))
    # Perimeter and two double-loaded aisles. Recess the paint at the drive.
    datum=Plan((940.74,178.8),9.444)
    inter=LineString([(883,146.43),(899,149.14),(921.3,153.24)])
    north=LineString([(915.42,204.48),(915.5,214.35),(920,222),(920,259.4),(919.4,265.97)])
    arms=merge([curve(q,smooth_length=3.).buffer(2.83,cap_style='flat')for q in [inter,north]])
    spot=merge([lot,arms&sc.outline(E)-g])
    extent=compact(spot-lot)
    # Traffic turning radii at both lot openings.
    land=sc.outline(E)
    for road in [sc.outline(sc.key(37)),sc.outline(sc.key(64))]:
        full=merge([spot,road])
        join=compact(((full.buffer(2.8,quad_segs=5).buffer(-2.8,quad_segs=5)-full)&land&spot.buffer(3))-g)
        spot=merge([spot,join])
    p.add(E,clean(spot-lot))
    # Space between row tails remains available for entering from the west.
    ink=[]
    for u,v in [(-26.6,-21.45),(-15,-9.85),(-9.85,-4.7),(2,7.15),(7.15,12.3),(20.68,25.83)]:
        start=-21.2 if u<-16 else -25.8
        for y in np.arange(start,25.98,2.57):
            ink.append(box(u,y-.052,v,y+.052))
        x=v if u in (-15,2,20.68)else u
        ink.append(box(x-.055,start,x+.055,y+.055))
    lines=clean(spot&datum.apply(merge(ink)))
    k='东苑停车场 · 车道'
    k1='东苑停车场 · 车道划线'
    p.target[k]='East parking plaza'
    p.target[k1]='停车分隔与观测样地'
    add_layer(plan,k,spot-lines,'NUIST_VTarmac',-9.969)
    add_layer(plan,k1,lines,'中苑 · chalk',-9.969)
    skirts(plan,k,spot,-9.969,-10.216,'curb')
    for k,o,pt in plantings(sc,arms.buffer(3).bounds):
        if pt.distance(spot)<.65:
            for offset in [(4,0),(-4,0),(0,5.3),(0,-5.3),(5,-7),(-6,-6),(9,0)]:
                x,y=np.asarray(pt.coords[0])+offset
                q=Point(x,y)
                if q.distance(spot)>1.26 and q.distance(g)>1 and q.within(land):
                    p.relocate(k,(x,y),-10.086,'停车场通道清障')
                    break
    # Photo B34–43. Small openings for existing planes punctuate the bays.
    slots=[];ink=[];vehicles=[]
    for u,n in [(74.2,2),(82.44,2),(92.14,3),(106.42,3),(119.68,1),(126.72,2)]:
        slots.append(b.patch(u,u+2.617*n,3.5,9.34))
        for i in range(n+1):
            t=u+i*2.617
            ink.append(b.patch(t-.048,t+.048,3.5,9.34))
            if i<n:vehicles.append(t+1.31)
    zone=clean((merge(slots)-g)&land)
    k='雷丁楼西 · 停车铺地'
    stripe(plan,k,zone,merge(ink),Polygon(),-9.948,-10.218,mat='block')
    p.specs['parking']=vehicles
    p.add(E,zone)
    print('Parking and quad',spot.area,zone.area,west.area,p.specs['reserve'])
    return merge([spot,west,zone])

