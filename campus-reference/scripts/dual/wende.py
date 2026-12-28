"""W478391045 / 文德楼. A79–96, 2025 campus publication frame 18."""
from kit import *
from wen_middle import upper,sides,sash
from wen_entry import landing,drives,awning
from applyplan import insert
def stair(q,d,x):
    # Two matching dark inset lobby facades. No temporary carpet or event banner.
    w=3.35
    z=.039
    Y=-42.731
    path=[(Y,-.161)]
    for j in range(2):
        for k in range(13):
            y=Y+j*6.343+.342*k
            if j+k:path.append((y,z))
            z+=.146
            path.append((y,z))
    path.extend([(-28.684,z),(-28.684,-.16)])
    q.panel([(x-w,y,t) for y,t in path],(2*w,0,0),'dressed')
    for s in [-1,1]:
        points=[(Y,-.159),(Y,.711),(Y+4.1,2.54),(Y+6.343,2.54),(Y+10.447,4.514),(-28.618,4.514),(-28.618,-.159)]
        q.panel([(x+s*w,y,t)for y,t in points],(s*.42,0,0),'stone')
    q.box(x,-28.016,z-.464,17.832,2.94,.464,'stone')
    q.box(x,-27.409,z,17.494,.323,2.775,'shade')
    q.box(x,-27.743,6.211,17.649,.667,13.567,'smoke')
    q.box(x,-27.844,19.68,17.718,.714,.715,'coolglass')
    for i in range(9):d.box(x+(i-4)*2.17,-28.089,6.25,.051,.085,13.52,'graphite')
    for i in range(4):
        d.box(x,-28.091,6.334+3.333*i,17.426,.082,.056,'graphite')
    for i in range(-6,7):d.box(x+1.433*i,-27.64,z,.115,.175,2.511,'rail')
    for s in [-1,1]:
        q.box(x+s*3.019,-27.72,z,.74,.82,2.524,'pearl')
        d.box(x+s*4.807,-27.159,1.212,2.249,.32,1.698,'pane')
    sash(d,x,-27.391,20.491,16.888,2.351,16,'coolglass',1.916,light=False)
def perimeter(q,d,ring,side,inner=False):
    # The eastern returns carry the surveyed stairs and glazing and are detailed below.
    for a,b in seg(ring,True):
        a=np.array(a);b=np.array(b)
        n=dist(a,b)
        if n<4.46:continue
        p=(a+b)*.5
        ang=degrees(atan2(*(b-a)[::-1]))
        if not inner and p[1]<-16.06 and abs(a[0]-b[0])>n*.91:continue
        if (not inner and abs(p[0])<32 and p[1]>-13.38 and p[1]<0):continue
        nx=max(1,round(n/6.23))
        low=p[1]<-25
        for j in range(nx):
            u=a+(b-a)*((j+.5)/nx)
            for i in range(6):
                if inner and max(a[1],b[1])>14.98 and abs(p[1])>14.8 and abs(p[0])>58 and abs(p[0])<71:
                    if j!=nx//2 or i%2:continue
                    width=2.37
                else:width=n/nx*(.906 if low or inner else .779)
                if width>1.34:
                    h=2.242 if i<5 else 2.376
                    z=.959+i*3.879
                    if low or (inner and i==5):sash(d,*u,z,width,h,max(3,round(width/.976)),'frost',1.6,ang,False)
                    else:
                        k=len(d.v)
                        d.box(0,-.046,z,width,.136,h,'pane' if (i+j)%6==0 else 'frost')
                        d.box(0,-.137,z-.045,width+.036,.235,.088,'frame')
                        d.box(0,-.129,z+1.606,width,.079,.069,'silver')
                        for dx in [-.24,0,.24]:d.box(dx*width,-.117,z,.063,.065,h,'frame')
                        d.rotate(k,ang,*u)
def wing(site,s):
    # Historical footprint retained with the original two lightwells. Datum is the east wall of the entrance.
    ring=([(-94.60,28.17),(-94.49,-36.17),(-76.74,-36.11),(-76.75,-27.33),(-55.75,-27.26),(-55.72,-44.84),(-36.87,-44.79),(-36.89,-32.34),(-31.42,-32.33),(-31.44,-16.06),(-31.4,-3.72),(-38.64,-3.74),(-38.58,28.95),(-49.61,28.92),(-49.6,24.5),(-55.22,24.48),(-55.25,40.8),(-64.17,40.77),(-64.19,44.68),(-77.57,44.64),(-77.54,28.22)] if s<0 else
        [(30.6,-3.55),(30.62,-15.86),(30.65,-30.66),(37.29,-30.64),(37.23,-44.85),(56.5,-44.78),(56.47,-27.26),(74.65,-27.21),(74.67,-36.14),(93.64,-36.08),(93.53,29.59),(75.91,29.53),(75.94,40.98),(66.99,40.95),(67,45.02),(53.32,44.98),(53.35,28.51),(37.23,28.56),(37.29,-3.53)])
    c=-64.95 if s<0 else 65.01
    front=46.295*s if s<0 else 46.865
    outer=84.25*s
    lobby=-66.252 if s<0 else 65.575
    hole=rect(c,.5,22,29.4)[::-1]
    q,d,roof=Parts(),Parts(),Parts()
    q.prism(ring,-.134,.913,'basalt',[hole])
    q.prism(ring,.779,22.922,'pearl',[hole],'aggregate')
    q.strip(ring,.403,23.913,'chalk',True)
    for r in [ring,hole]:
        for a,b in seg(r,True):
            q.beam((*a,23.946),(*b,23.946),.443,'pearl',.524)
            if (a[1]+b[1])*.5<-23:
                q.beam((*a,23.51),(*b,23.51),.732,'coolglass',.598)
    perimeter(q,d,ring,s)
    perimeter(q,d,hole,s,True)
    stair(q,d,lobby)
    awning(q,roof,front,-37.489,21.678,19.883,25.041,8)
    q.box(front,-36.012,23.71,19.416,18.256,1.374,'pearl')
    # A narrow window stack on the inner corner and one top row on the blank end wall.
    sash(d,front+s*1.77,-44.886,20.489,13.812,2.206,15,'pane',1.41,light=False)
    for j in range(6):
        sash(d,front-s*7.735,-44.882,1.253+3.821*j,2.41,2.117,2,'coolglass',1.453,light=False)
        d.box(front+s*1.923,-44.867,.698+j*3.84,14.82,.092,.042,'seam')
        if j>0:
            sash(d,outer+s*3.763,-36.182,.779+3.927*j,9.621,2.398,10,'frost',1.393,light=False)
        y= -32.415 if s<0 else -30.714
        if j>0:
            sash(d,s*34.02,y,.974+3.867*j,5.303,2.478,6,'coolglass',1.017,light=False)
        q.box(s*34.058,y-.542,3.402+3.842*j,6.554,1.061,.764,'pearl')
    for dx in [-6.17,7.471]:
        d.box(front+dx*s,-44.919,1.164,.064,.097,19.29,'seam')
    for a in [-.9,2.11,5.35]:
        d.box(outer-s*a,-36.187,.523,.038,.227,22.821,'seam')
    # Light outer frames over the end return balconies.
    for u in [.716,9.283]:q.box(outer+s*u,-36.853,-.135,.765,1.966,24.304,'pearl')
    for z in [3.628,7.54,11.453,15.365,19.278,23.19]:q.box(outer+4.896*s,-36.969,z,9.178,1.81,.955,'pearl')
    q.box(outer-3.35*s,-31.92,23.7,4.42,4.051,2.147,'pearl')
    q.box(outer-3.35*s,-31.92,25.847,4.643,4.289,.211,'stone')
    sash(d,outer-3.36*s,-33.962,24.166,1.383,1.249,3,'coolglass',.918,light=False)
    for i in range(8):
        x=s*(34.127+1.067*(i%4));y=-24.156+1.475*(i//4)
        roof.box(x,y,23.701,1.028,1.383,1.265,'frame')
        roof.round(x,y,24.963,.403,.079,'graphite',n=10)
        roof.box(x,y-.694,23.93,.829,.056,.83,'rail')
    for y in [-22.309,-21.907]:
        roof.box(s*47.909,y,23.871,21.665,.147,.152,'rail')
    name='W478391045 '+('南院0'if s<0 else '北院0')
    q.create(site,replace='W478391045 · 文德楼'if s<0 else name)
    d.create(site,replace=name+' · 分层',solid=False)
    roof.create(site,'文德楼 · '+('南' if s<0 else '北')+'院折板与设备',False)
def run():
    site=Site('W478391045','a79–96 / film18 · 文德楼',z=-10)
    finish_material('coolglass','465560',.265,.29)
    finish_material('smoke','1e2530',.24,.236)
    insert(site,'wen')
    landing(site)
    drives(site)
    upper(site)
    sides(site)
    for s in [-1,1]:wing(site,s)

