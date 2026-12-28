"""Principal approach. A27/A31 give the lines of the steps, A32 shows the underpass."""
from kit import *
from letter import words
from pool_detail import place
Y=-25.99
W=22.35
N=14
rise=.15
tread=.365
flight=tread*(N-1)
landing=2.039
pitch=flight+landing
top=Y+2*pitch+flight
H=N*3*rise
pier=2.54
ax=(2*W-pier)/3
def stairs(site):
    main=Parts();r=Parts();d=Parts()
    # One continuous stepped section, including the open sloping lower face of the last flight.
    edge=[(Y,-.135)]
    for j in range(3):
        y=Y+j*pitch
        for i in range(N):
            h=(j*N+i+1)*rise
            if i+j:edge.append((y+i*tread,h-rise))
            edge.append((y+i*tread,h))
            d.box(0,y+i*tread-.012,h-.033,2*W-.28,.04,.029,'tile')
        for x in (-ax,0,ax):
            for s in (-1,1):
                a=x+s*1.88
                r.rail([(a,y-.12,h-(N-1)*rise),(a,y+flight,h)],1.02,1.26,.031,'rail',3)
                if j<2:r.rail([(a,y+flight,h),(a,y+pitch-.12,h)],1.02,1.5,.031,'rail',3)
    edge.extend([(0,H),(0,H-1.09),(top,H-1.09),(-10.31,4.09),(-10.31,-.135)])
    main.panel([(-W,y,z) for y,z in edge],(2*W,0,0),'dressed')
    for s in [-1,1]:
        main.box(s*(W-.35),-1.81,-.142,.7,3.64,H-.77,'alu')
        r.rail([(s*(W-.14),top,H),(s*(W-.14),-.24,H)],1.01,1.55,.034,'rail',3)
    # Hollow stone cheek walls. Central separators rise twice, outer cheeks three times per flight.
    for x in [-1.5*ax,-.5*ax,.5*ax,1.5*ax]:
        n=3 if abs(x)>12 else 2
        for j in range(3):
            y0=Y+j*pitch
            y1=y0+(pitch if j<2 else flight+.26)
            for t in range(n):
                a,b=y0+(y1-y0)*t/n,y0+(y1-y0)*(t+1)/n
                h=j*2.1+(t+1)*2.1/n+.64
                lo=(-.138 if a<-10.32 else 4.81)
                if j==2:lo=4.7 if a>top-2.6 else 4.05
                if j==2 and t==0:
                    main.box(x,(a-10.31)*.5,2.71,pier,-10.31-a,1.54,'pearl')
                main.box(x,(a+b)/2,lo,pier,b-a,h-lo-.29,'pearl')
                # Exposed seams between the cap and dark recess
                main.prism(rect(x,(a+b)/2,pier+.025,b-a-.038),h-.303,.303,'chalk',[rect(x,(a+b)/2,pier-.48,b-a-.51)])
                d.box(x,(a+b)/2,h-.288,pier-.475,b-a-.507,.027,'warm')
                d.box(x,a-.01,h-1.34,.16,.037,1.33,'joint')
    main.create(site,'体育馆 · 三跑广阶与架空平台')
    r.create(site,replace='R7 · 体育馆南阶坡扶手')
    d.create(site,'体育馆 · 踏步鼻口和柱槽',False)
def front(site):
    q=Parts();d=Parts();letters=Parts()
    q.box(0,.36,-.099,71.8,.89,26.08,'alu')
    q.box(0,-.098,6.28,41.34,.23,18.91,'pane')
    # Doors, pale green spandrels and curtain wall. The four load-bearing columns fork at the top.
    uv=np.linspace(-20.48,20.48,17)
    for i,(x,X) in enumerate(seg(uv)):
        for j,(a,b) in enumerate(seg([6.33,10.48,11.36,12.92,14.3,15.72,17.18,18.93,20.16,22.03,23.61,25.13])):
            c='shade' if j==0 else ('frost' if j in (1,7) else ('blue' if j>4 else 'aqua'))
            d.box((x+X)*.5,-.26,a,X-x-.042,.116,b-a-.042,c)
    for x in uv:d.box(x,-.323,6.315,.064,.108,18.82,'graphite')
    for z in [6.32,7.92,10.47,11.36,12.92,14.3,15.72,17.18,18.93,20.16,22.03,23.61,25.13]:
        d.box(0,-.326,z,41.04,.13,.042,'graphite')
    for x in np.linspace(-12.16,12.16,17):
        d.box(x,-.422,6.32,.064,.13,3.02,'rail')
        if abs(x)<12:
            for s in [-1,1]:d.round(x+s*.18,-.54,7.14,.022,.9,'silver',n=6)
    d.box(0,-.46,9.28,24.37,.31,.32,'satin')
    for s in [-1,1]:
        for i in range(34):
            q.box(s*32.92,-.88,1.13+i*.724,5.95,1.63,.091,'rail')
    q.box(0,-.569,25.11,59.96,1.13,.7,'satin')
    q.box(0,-.564,24.98,59.9,1.14,.123,'graphite')
    for x in [-20.4,-12.79,-5.114,5.114,12.79,20.4]:
        if abs(x)<20:
            q.round(x,-1,H,.538,14.31,'silver',n=20)
            for z in [6.96,10.3,14.96,16.06,20.6]:d.round(x,-1,z,.548,.055,'graphite',n=20)
        for side in [-1,1]:
            d.line((x,-.965,20.51),(x+side*3.55,-9.94,26.47),.124,'graphite')
            d.line((x,-.965,20.51),(x+side*2.11,-1,26.91),.115,'graphite')
        d.line((x,-1.23,20.4),(x,-8.65,15.26),.049,'satin')
        d.line((x,-1.23,10.86),(x,-8.65,14.97),.057,'satin')
    # Entry truss and glass edge use the actual front collision object.
    q.box(0,-4.46,15.22,47.34,8.92,.147,'frost')
    q.box(0,-8.87,15.08,47.32,.158,.18,'silver')
    for y in [-8.77,-5.7,-2.48]:
        d.box(0,y,14.58,46.68,.094,.084,'frame')
        for x in np.arange(-23,23,1):
            for dx in [0,1]:d.line((x+dx,y,15.218),(x+.5,y,14.624),.036,'frame',5)
    for x in np.linspace(-23.32,23.32,25):
        d.box(x,-4.44,15.15,.078,8.74,.093,'frame')
        d.beam((x,-.4,14.79),(x,-8.77,14.614),.067,'frame')
    for x in np.linspace(-38.32,38.32,25):
        d.beam((x,-10.63,26.49),(x,1.12,27.55),.125,'graphite')
    for y in [-10.1,-4.49,-.42]:
        d.box(0,y,25.96,72,.1,.15,'graphite')
        for x in np.linspace(-36,36,19)[:-1]:
            for dx in [0,4]:d.beam((x+2,y,25.96),(x+dx,y,(26.72 if y<-6 else 27.35)),.102,'graphite')
    words(letters,'体育馆',0,-1.6,19.08,2.74,9.95,'gold',font='STXINGKA.TTF')
    letters.create(site,solid=False,replace='P6 · 体育馆题名')
    q.create(site,replace='P6 · 体育馆 · 南幕墙百叶和悬挑桁架')
    d.create(site,'体育馆 · 竖梃、拉索与网架',False)

