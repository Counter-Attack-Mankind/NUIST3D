"""R2178–2274. Wende west, south and east carriageways in travelled order."""
from alignment import axes
from corridors import *
from network import Surface
f=Plan([458.45679476,86.76060773],99.448)
def world(x,y):return f.origin+f.B@[x,y]
def local(pts):return (np.asarray(pts)-f.origin)@f.B
def build():
    sc=Scene('east4')
    p=Grid(sc);plan=p.plan
    a=Strip(axes('east4')[124],[(0,2.5),(10,2.5),(19,3.674),(66,3.63),(83,2.5),
                      (145,2.5),(157,3.51),(239,3.539),(307,3.547),(325,2.5)])
    b=Strip(axis(62),[(0,2.5),(16,2.5),(29,3.72),(113,3.79),(129,3.88),(216,3.81),(232,2.5)])
    # One row of parallel parking. Keep the east yard and the R7 east forecourt open.
    west=[(152,196),(204,237),(248,291)]
    east=[(39,77),(158,203)]
    south=a.lane(10,83)
    lane=merge([south,a.lane(145,325),b.lane(16,232),
                *[a.patch(l,r,2.975,5.542)for l,r in west],
                *[b.patch(l,r,2.97,5.59)for l,r in east]])
    w=[];y=[]
    for i,(g,lo,hi,blocks) in enumerate([(a,10,83,[]),(a,145,325,[]),(b,16,232,[(120.43,6.68)])]):
        for l,r in openings(g,blocks,lo,hi):
            if r-l<.15:continue
            for side in [-1,1]:w.append(g.mark(l,r,lambda width:side*(width-.268),.111))
            if i>0:y.extend(g.mark(t,min(r,t+3.82),0,.107) for t in np.arange(l,r,7.202))
    # Existing R7 kerbs no longer describe the lane. Recut on both sides.
    kerb=merge([b.patch(l,r,lambda t:sgn*t,lambda t:sgn*(t+.161))for l,r,sgn in
                [(99,115.715,1),(127.14,147,1),(99,118,-1),(123,147,-1)]])
    # South stair and scooter bay. Do not disturb the drive to the eastern portico.
    square=merge([f.apply(box(-104.668,-31.574,-94.434,8.472)),a.patch(30,65,-7.56,-2.94)])
    # Auxiliary passage from the Wende garden to the rear courtyard.
    garden=box(9.27,7.2,37.18,54.3)
    stairs=box(9.27,12.15,17.41,24.21)
    through=box(29.437,7.2,31.86,59.7)
    through=through|box(13.35,10.314,31.44,12.78)|box(12.72,11.98,15.03,22.46)
    steps=box(-52.16,44.71,-22.17,50.319)
    apron=box(-28.805,45.81,-22.165,57.28)
    road=compact(lane)
    kerb=compact(kerb-road)
    grass=compact(f.apply(garden-through-stairs))
    square=merge([square,clean(f.apply(through|stairs|apron))])-road
    flight=clean(f.apply(steps))-square
    mask=merge([road,kerb,grass,square,flight])
    hits=sc.project(mask,maxz=-8,report=True)
    # Remove any daylight overlap at the two entrances. The paths meet at
    # the base of the existing facade instead of passing through its mesh.
    skirt=merge([g for k,g in hits.items()if k.startswith(('W478391045','WEN-'))])
    square=compact(square-skirt);grass=compact(grass-skirt);flight=compact(flight-skirt)
    mask=merge([road,kerb,grass,square,flight])
    old='R7 · 文德楼南北路侧石'
    for k,g in hits.items():
        if k==old or k.startswith(('W478391045','WEN-')):continue
        if k.startswith(('交通','Campus','East ','East plaza','R105','R682','R971','R142','R11 · 场地外缘')):
            p.add(k,mask)
        else:print('check',k,g.area);assert g.area<.005
    stripe(plan,'文德楼 · 三面环道与停车带',road,merge(w),merge(y),-9.959,-10.18)
    add_layer(plan,'文德楼 · 南侧铺地和友谊林园路',square,'paving',-9.923,-10.18)
    key='文德楼 · 两侧路缘'
    add_layer(plan,key,kerb,'curb',-9.87,-10.13)
    p.target[key]=old
    # The raised centre drains away to the paved field edges.
    def grade(x,y):
        u,v=local(np.stack([x,y],1)).T
        d=smooth((u-15)/5)*smooth((29.44-u)/5)*smooth((v-12.78)/7)*smooth((54.3-v)/7)
        return -10.08+.298*d
    add_layer(plan,'文德楼 · 银杏内庭草坡',grass,'中苑 · 春草',grade,-10.183,'soil',[(grass.envelope.buffer(1),(1.35,1.39))])
    p.specs.update(a=a.p.tolist(),b=b.p.tolist(),west=west,east=east)
    # Existing thirty Ginkgo remain in the original roadside order. Move only
    # individuals inside the two paths or the glazed stair enclosure.
    trees=[];roots=[]
    for k,o,pt in plantings(sc,mask.buffer(2).bounds):
        if pt.distance(mask)>1.6:continue
        x,y=local(o['pos'][:2])
        u,v=tree_near(a,o['pos'][:2]);s,d=tree_near(b,o['pos'][:2])
        if k in ('东苑 · 灌木.003','东苑 · 灌木.011'):
            x1=23.8 if x<27 else 26.78
            xy=world(x1,39.486)
            p.relocate(k,xy,float(grade(*xy[:,None])[0]-.042),'银杏内庭')
        elif x< -93 and y<10 and v<0 and u<72:
            # Rear stair centre and cycle rank. Keep mature trees in the rest of the strip.
            if pt.distance(square)<1.06:
                xy=world(-100.34,{'Tree 0.782':12.17,'Tree 1.782':22.54,'Tree 1.781':-34.06,'东苑 · 行道.115':-41.48}[k])
                p.relocate(k,xy,-10.107,'文德南阶')
        elif pt.distance(road)<.783 and pt.distance(b.line)<7.2:
            p.relocate(k,b.point(s,math.copysign(max(6.47,abs(d)),d)),-10.083,'文德路东侧')
        elif pt.distance(road)<.76:
            p.relocate(k,a.point(u,6.596 if v>0 else -5.18),-10.098,'文德路西侧')
    for k,o in sc.db.items():
        if o['mesh']!='Tevy · Ginkgo biloba v1':continue
        x,y=local(o['pos'][:2]);pt=Point(o['pos'][:2])
        if x>9 and x<37 or -55<x<-18:
            if -54<x<-18:
                y=max(y,51.86)
                if -29<x<-26:x=-29.614
                if -24<x<-22:x=-21.491
            if 9<x<37:
                y=max(y,54.882)
                if 25<x<27.9:x=25.448
                if 27.9<x<34.8:x=33.523
            p.relocate(k,world(x,y),-10.089,'友谊林路缘与梯棚口')
        roots.append([x,y])
    for u,vv in [(13.168,[27,33.57,40.23,46.464]),(19.51,[19.88,26.75,33.33,40.14,46.94]),
                   (25.69,[19.978,26.8,33.55,46.89]),(34.51,[19.4,26.51,33.09,39.772,46.59]),
                   (41.62,[34.16,41.08,48.51]),(49.23,[35.46,42.34,49.97])]:
        for v in vv:
            xy=world(u,v)
            assert Point(xy).distance(square)>1
            h=float(grade(*xy[:,None])[0])if u<37 else -10.08
            trees.append([*xy,h-.05])
    p.specs['inside']=trees
    print('Area',road.area,square.area,grass.area,flight.area,kerb.area,'trees',len(trees))
    print('Moves',list(p.moves))
    p.complete('friend_plan')
if __name__=='__main__':build()

