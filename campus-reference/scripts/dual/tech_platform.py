"""External platform and step system. Match the existing P8/V9 landing in world space."""
from kit import *
from tech_facade import curtain
def connect(s):
    o=S.objects['P8 LIN stairs']
    bm=bmesh.new();bm.from_mesh(o.data)
    local={v:s.local(o.matrix_world@v.co) for v in bm.verts}
    ends=[v for v,(x,y,z)in local.items()if 50.62<x<50.82 and (abs(y+38.472)<.005 or abs(y+46.242)<.005) and (abs(z-5.47)<.002 or abs(z-6.62)<.002)]
    assert len(ends)==8,len(ends)
    # Previous end stop is a single box. The oblique image shows the railing
    # continuing at the edge of a deck, with the centre open to the next bay.
    bmesh.ops.delete(bm,geom=ends,context='VERTS')
    bm.to_mesh(o.data);bm.free();o.data.update()
    mark(o,s.key,s.ref,True)
def guard(q,d,path,h=1.114):
    for p,r in seg(path):
        a=Vector(p);b=Vector(r)
        dz=Vector((0,0,h))
        n=ceil((b-a).length/1.29)
        q.beam(a+dz,b+dz,.079,'rail')
        q.beam(a+.162*dz,b+.162*dz,.141,'frame')
        d.beam(a+.423*dz,b+.423*dz,.039,'satin')
        for i in range(n+1):
            p=a.lerp(b,i/n)
            d.line(p,p+dz,.032,'graphite',6)
        for i in range(1,2*n,2):
            p=a.lerp(b,i/(2*n))
            q.beam(p,p+dz,.044,'rail')
def flight(q,d,x,start,end,width,z0,z1,N):
    # Stair and soffit are one extruded zigzag with a middle landing.
    h=(z1-z0)/N
    run=(end-start-.971)/N
    assert .254<run<.373,run
    y=start;edge=[(start,z0-.278)];rail=[(y,z0)]
    for i in range(N):
        z=z0+h*(i+1)
        edge.append((y,z))
        y+=run
        if i==N//2-1:
            rail.extend([(y,z),(y+.971,z)])
            y+=.971
        edge.append((y,z))
    edge.extend([(end,z1-.397),(rail[2][0],rail[2][1]-.434),(rail[1][0],rail[1][1]-.434)])
    rail.append((end,z1))
    q.panel([(x-width/2,y,z)for y,z in edge],(width,0,0),'dressed')
    for j in [-1,1]:
        u=x+j*(width/2-.046)
        guard(q,d,[(u,v,w+.057)for v,w in rail])
        for a,b in seg(rail):
            q.beam((u,*a),(u,*b),.241,'lin stone')
    for u,v in rail[1:2]:
        q.box(x,u+.484,z0-.017,.663,.484,v-z0-.307,'lin stone')
def deck(s):
    connect(s)
    q=Parts();d=Parts()
    outer=[(-69.89,-18.742),(-47.73,-18.742),(-47.73,-27.252),(-3.708,-27.252)]
    right=[(-.354,-27.252),(2.184,-27.252),(2.184,-29.419),(25.198,-29.419),(50.63078,-46.28187)]
    ring=outer[:-1]+right[1:]+[(50.6667,-38.43193),(48.725,-38.024),(48.725,8.231),(23.6,8.231),(23.6,-23.701),
        (1.225,-23.701),(1.225,6.711),(-23.367,6.711),(-23.367,-23.388),(-47.532,-23.388),(-47.532,.061),(-69.89,.061)]
    q.prism(ring,4.935,.535,'lin stone',top='porcelain')
    for line in [outer,right,[ring[0],ring[-1]]]:guard(q,d,[(*p,5.47)for p in line])
    # Partial enclosure at ground floor. Retain a separate walkable undercroft.
    for x,y,l,theta in [(-58.631,-12.676,20.773,0),(-35.442,-25.964,23.207,0),
         (-11.315,-16.206,23.006,0),(13.653,-27.511,20.823,0),(36.125,-32.748,25.284,-33.582)]:
        a,b=Parts(),Parts()
        a.box(0,.208,-.054,l,.571,5.004,'lin stone')
        curtain(a,b,0,-.219,.097,l-.578,4.387,round(l/2.08),1)
        for i in range(5):
            a.box(l*(i-2)*.198,-.441,-.076,.683,.761,5.021,'pearl')
        q.join(a,x,y,0,theta);d.join(b,x,y,0,theta)
    for x,y in [(-66,-17.35),(-53,-17.35),(-21,-24.735),(-12,-24.735),(-5.671,-24.735),(25.908,-26.007),(40.29,-35.813),(49.788,-42.133)]:
        q.box(x,y,-.112,1.211,1.112,5.081,'lin stone')
    # One ground-to-terrace stair and three short flights to the hall threshold.
    flight(q,d,-2.031,-37.073,-27.252,3.354,.062,5.47,32)
    for j,(x,y)in enumerate([(-50.453,-6.892),(-1.496,-10.168),(45.723,-25.862)]):
        w=3.469
        flight(q,d,x,y-8.442,y,w,5.47,9.831,26)
        q.box(x,y+1.577,9.413,w,3.154,.418,'pearl')
        q.box(x,y+2.589,5.452,.876,.711,4.001,'lin stone')
        guard(q,d,[(x-w/2,y,9.831),(x-w/2,y+3.154,9.831),(x+w/2,y+3.154,9.831)])
        # Small landing reaches the adjacent curtain-wall door.
        end=[-47.46,1.339,48.984][j]
        start=x+w/2
        q.box((start+end)/2,y+1.577,9.413,end-start,3.154,.418,'pearl')
        guard(q,d,[(start,y,9.831),(end,y,9.831)])
        q.box(end-.735,y+1.524,9.829,.33,2.694,3.385,'lin teal')
        for u in [.374,1.522,2.671]:d.box(end-.974,y+u,9.812,.168,.095,3.346,'silver')
        q.box(end-1.13,y+1.544,13.168,2.287,3.439,.218,'lin stone')
    q.create(s,'临江楼 · 临水高台、架空层与外梯')
    d.create(s,'临江楼 · 高台栏片和窗格',False)
