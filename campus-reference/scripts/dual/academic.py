"""A143.1–153.8. Use the existing Academic 3 centreline and preserve its through opening."""
from ac_stone import *
from letter import words
from pool_detail import place
import applyplan
O=(-444.216,-9.359)
A=98.785
REF='a143.1–153.8 / 学科楼群东侧'
KEY=['','W1114843831','W1114843832','W862959367','W862959368']
TITLE=['','学科1号楼','学科2号楼','学科3号楼','逸夫楼']
def foundation(site,ring):
    p=Site(site.key,site.ref)
    q=Parts()
    q.prism([p.local(site.point(*pt))[:2]for pt in ring],-.103,16.763,'chalk panels',top='ac roof')
    q.create(p)
def mansard(q,ring,height,s):
    # The old full-width flat cap concealed the blue slopes from above.
    if s.key in KEY[3:]:
        o=OLD[s.key]
        for v in o.data.vertices:
            if v.co.z>19.9:v.co.z=16.66
        o.data.update()
        mark(o,s.key,REF)
    ring=list(ring)
    if sum(cross((0,0),a,b)for a,b in seg(ring,True))<0:ring.reverse()
    ns=[Vector((a[1]-b[1],b[0]-a[0])).normalized()for a,b in seg(ring,True)]
    inset=[]
    for i,p in enumerate(ring):
        a,b=ns[i-1],ns[i]
        inset.append(tuple(Vector(p)+(a+b)*(1.981/max(.83,1+a.dot(b)))))
    q.loft(ring,inset,16.614,height-16.639,'indigo tile')
    q.prism(inset,height-.026,.026,'rail',top='ac roof' if s.key in KEY[1:3] else 'aggregate')
    for a,b in seg(inset,True):q.beam((*a,height+.041),(*b,height+.041),.162,'tile')
    for a,b in zip(ring,inset):q.beam((*a,16.641),(*b,height),.112,'rail')
def edge(q,d,ring,skip):
    ring=list(ring)
    if sum(cross((0,0),a,b)for a,b in seg(ring,True))<0:ring.reverse()
    for i,(a,b)in enumerate(seg(ring,True)):
        if skip(a,b):continue
        L=dist(a,b)
        if L<4.2:
            q.beam((*a,20.379),(*b,20.379),.466,'pearl',.762);continue
        n=max(1,round(L/8.6))
        between(q,d,a,b,n,seed=i,blank=(list(range(n))if L<6.2 else [j for j in range(n)if (j+i)%4==0 and n>3]))
def entry(q,d,x,y,sgn,i):
    for k in range(4):q.box(x,y-2.761-k*.334,-.052,7.966,.337,.708-k*.156,'dressed')
    q.box(x,y-1.257,-.049,7.992,2.679,.705,'dressed')
    q.box(x,y-.198,.652,6.324,.427,4.116,'ac tint')
    q.box(x,y-1.399,4.237,7.955,3.344,1.162,'dressed')
    for j in range(7):d.box(x+(j-3)*.96,y-.459,.65,.079,.118,3.591,'silver')
    for h in [1.046,2.099,3.187]:d.box(x,y-.461,h,6.326,.148,.08,'satin')
    for j in [-1,1]:
        q.box(x+3.491*j,y-.29,.023,.889,.749,4.244,'pearl')
        d.rail([(x+j*3.915,y-.11,.662),(x+j*3.915,y-2.775,.662),(x+j*3.915,y-3.841,.196)],1.016)
    u=x-1.639*sgn
    q.box(x,y-.165,5.379,8.154,.931,10.781,'ac teal')
    q.box(u,y-.727,5.372,5.133,.968,10.76,'chalk panels')
    for j in range(3):
        d.box(x+sgn*(1.369+j*1.052),y-.681,5.412,.045,.135,10.432,'satin')
    for j in range(6):d.box(x+sgn*2.515,y-.674,6.913+1.452*j,3.213,.145,.075,'rail')
    # Horizontal building name and vertical short name are present at the recessed entrance.
    for j,c in enumerate('环科院' if i==1 else '电信院'):
        words(d,c,u,y-1.229,13.711-1.986*j,1.481,1.61,'coated',font='simkai.ttf')
    title=Parts()
    words(title,TITLE[i],x,y-3.091,4.851,.548,.859,'bronze',font='simkai.ttf')
    title.create(Site(KEY[i],REF,O,A),solid=False,replace='楼名 · '+TITLE[i])
    if i==2:
        # Small glass canopy visible between the tower and the last bay.
        q.box(x-3.616,y-3.175,3.78,4.316,5.541,.178,'lib attic')
        for k in range(3):d.box(x-5.628+k*2.012,y-3.178,3.967,.072,5.621,.047,'silver')
def front(i):
    s=Site(KEY[i],REF,O,A)
    q=Parts();d=Parts()
    if i==1:
        ring=[(20.287,-91.629),(67.275,-92.081),(67.676,-79.438),(69.223,-79.471),
              (70.773,-35.046),(68.072,-34.943),(68.292,-26.477),(52.086,-25.925),
              (50.226,-78.282),(26.921,-77.473),(28.762,-26.368),(11.601,-25.814),
              (9.989,-70.255),(13.892,-70.382),(13.62,-83.024),(20.287,-83.024)]
        p=(17.944,-83.024)
        out=(17.66,-80.615)
        end=6
    else:
        ring=[(-72.88,-92.359),(-25.53,-91.992),(-25.53,-83.744),(-15.048,-83.744),
              (-14.788,-27.681),(-32.288,-27.704),(-31.848,-30.371),(-33.431,-79.395),
              (-53.196,-78.817),(-52.91,-29.211),(-74.699,-28.482),(-76.272,-87.504)]
        p=(-20.093,-83.744)
        out=(-21.948,-80.351)
        end=6
    foundation(s,ring)
    # Walk the actual U, including the inner returns. The front recess gets its own entry.
    edge(q,d,ring,lambda a,b: (a,b)==(ring[0],ring[1]) or (max(a[1],b[1])<-82 and abs((a[0]+b[0])/2)<26))
    between(q,d,*ring[:2],end,seed=i)
    mansard(q,ring,20.927,s)
    x,y=out
    turret(q,d,x,y,height=25.782)
    entry(q,d,*p,1 if i==1 else -1,i)
    # Slightly recessed mechanical deck and access boxes.
    if i==1:
        units(q,d,34.652,-82.364,20.932,12,-2)
        units(q,d,21.456,-41.432,20.932,5,90)
        units(q,d,57.126,-37.431,20.932,5,91)
        units(q,d,63.409,-48.637,20.932,3,91)
        q.box(61.77,-77.596,20.913,5.553,3.278,2.729,'ivory')
        q.box(61.77,-77.596,23.627,5.69,3.451,.14,'lib attic')
        mast(d,61.434,-63.445,20.925,9.267)
    else:
        units(q,d,-44.281,-82.356,20.933,13,0)
        units(q,d,-63.721,-37.914,20.929,4,90)
        q.box(-66.32,-81.021,20.913,3.944,4.799,2.413,'pearl')
        q.box(-66.32,-81.021,23.318,4.102,4.878,.159,'frame')
        mast(d,-63.542,-73.562,20.918,10.351)
        q.box(-24.487,-33.671,20.929,1.027,1.162,1.042,'graphite')
        d.line((-24.487,-33.671,21.967),(-24.501,-33.231,22.665),.781,'pearl',14,1.023)
    q.create(s,replace=TITLE[i]+' · 柱廊坡顶及立面')
    d.create(s,TITLE[i]+' · 铝框、空调格栅与屋顶天线',False)
def mast(d,x,y,z,h):
    d.round(x,y,z,.144,h,'frame',.064,7)
    for j in range(3):
        a=j*2*pi/3
        d.line((x+1.549*cos(a),y+1.549*sin(a),z),(x,y,z+2.668),.053,'silver',5)
        d.line((x,y,z+h-2),(x+.555*cos(a),y+.555*sin(a),z+h-2),.055,'silver',5)
        d.box(x+.555*cos(a),y+.555*sin(a),z+h-2.221,.205,.177,1.976,'chalk')
def back():
    s=Site(KEY[3],REF,O,A);q=Parts();d=Parts()
    ring=[s.local((*p,0))[:2]for p in BUILD[s.key]['footprint']]
    edge(q,d,ring,lambda a,b:max(a[1],b[1])<-5.1 or max(a[1],b[1])<7.1 and min(a[1],b[1])>5.4)
    mansard(q,ring,20.864,s)
    # Keep the centre 5 m clear. Neither glass nor mouldings extend below the lintel.
    for x in [-23.825,23.41]:
        turret(q,d,x,.035,w=10.526,height=25.217)
        q.box(x,-6.431,0,10.669,3.011,16.69,'chalk panels')
        q.box(x,-7.958,.227,.896,.071,15.103,'ac tint')
    between(q,d,(-18.605,-7.927),(18.191,-7.927),5,passage=True,attic=False)
    for x in [-14.83,14.609]:
        dormer(q,d,x,-7.988,16.507,2.901)
    q.box(0,-7.851,5.476,13.42,1.647,4.204,'pearl')
    q.box(0,-8.343,5.517,13.903,1.281,.54,'tile')
    q.box(0,-8.276,9.422,13.953,1.414,.299,'dressed')
    for j in [-1,1]:
        q.box(j*4.749,-7.195,-.043,3.533,2.548,5.617,'chalk panels')
        for k in [-6.973,6.109]:
            q.round(j*3.59,k,0,.347,5.418,'pearl',n=12)
        q.box(7.321*j,6.386,0,9.073,.512,5.415,'pearl')
        for i in range(3):q.box((4.711+i*2.484)*j,6.682,1.368,1.881,.175,2.329,'ac tint')
    between(q,d,(12.182,6.619),(-9.25,6.518),3,passage=True,attic=False)
    title=Parts();words(title,'自动化学院',0,-8.701,7.663,1.389,1.898,'bronze',font='simkai.ttf')
    title.create(s,solid=False,replace='楼名 · 自动化学院')
    # Central recessed equipment deck and two inclined panel frames.
    q.box(0,-3.957,20.857,20.281,6.676,.237,'aggregate')
    for i in [0,1]:
        x=1.19+i*4.622
        q.panel([(x-1.861,-6.482,21.218),(x+1.861,-6.482,21.218),(x+1.861,-3.17,22.776),(x-1.861,-3.17,22.776)],(0,0,.091),'ac blue')
        for j in [-1,1]:
            d.line((x+j*1.672,-3.175,21.015),(x+j*1.672,-3.175,22.812),.061,'silver')
        for j in range(5):
            d.line((x+(j-2)*.934,-6.482,21.317),(x+(j-2)*.934,-3.17,22.871),.038,'silver')
    units(q,d,-5.461,-4.775,21.099,4,0)
    # Building name on the south side remains at the authored world position.
    q.box(-30.116,30.95,16.676,1.084,11.805,2.931,'pearl')
    q.create(s,replace=TITLE[3]+' · 柱廊坡顶及立面')
    d.create(s,TITLE[3]+' · 隔断、窗套与屋顶设备',False)

def clock():
    # Carry forward the authored clock faces, hands, pyramid and pointed surrounds.
    s=Site(KEY[4],REF,O,A);q=Parts();d=Parts()
    name='逸夫楼 · 柱廊坡顶及立面'
    clock=S.objects[name]
    ring=[s.local((*p,0))[:2]for p in BUILD[s.key]['footprint']]
    mansard(q,ring,20.921,s)
    edge(q,d,ring,lambda a,b:max(a[1],b[1])<1)
    between(q,d,(-97.4,-3.533),(-73.283,-3.587),3)
    between(q,d,(-73.283,-6.621),(-55.551,-9.964),2,blank=[1])
    q.box(-108.192,-.068,.001,8.712,7.201,20.91,'chalk panels')
    q.box(-108.192,-3.671,5.038,8.81,.653,.76,'dressed')
    q.box(-108.192,-3.671,15.821,8.93,.853,.87,'dressed')
    q.panel([(-112.651,y,h)for y,h in [(-4.028,16.68),(-1.709,21.117),(-1.33,21.12),(-1.33,16.68)]],(9.077,0,0),'indigo tile')
    units(q,d,-59.993,26.118,20.921,6,89)
    units(q,d,-66.132,32.377,20.921,4,0)
    for i in range(3):
        x=-65.942+3.361*i
        d.line((x,13.774,21.856),(x,22.008,21.856),.443,'silver',10)
        for y in [14.223,21.79]:q.box(x,y,20.897,1.165,.902,1.425,'silver')
    # Eastern dial centre triangulated from a148 and a153. The peak remains extrapolated.
    loc=Site(KEY[4],REF,s.point(-103.748,-.689)[:2],A)
    def moved(v):
        a,b,z=s.local(v)
        x,y=frame((0,0),4.879,a+98.3,b-6.41)
        return (x*.869,y*.869,z+6.211)
    old=clock.data
    high=Parts()
    lookup={}
    for f in old.polygons:
        if max(old.vertices[i].co.z for i in f.vertices)<26:continue
        pts=[]
        for i in f.vertices:
            if i not in lookup:
                lookup[i]=len(high.v)
                high.v.append(moved(clock.matrix_world@old.vertices[i].co))
            pts.append(lookup[i])
        high.face(tuple(pts),old.materials[f.material_index].name)
    high.box(0,0,-.119,9.161,9.161,26.358,'chalk panels')
    for a in [0,90,180,270]:
        side=Parts()
        side.box(0,-4.623,5.022,1.039,.188,21.42,'shade')
        for k in [-1,1]:
            side.box(k*.674,-4.692,4.924,.316,.391,21.6,'pearl')
            side.box(k*3.846,-4.681,.513,.387,.214,25.76,'chalk')
        for h in np.arange(5.1,26.2,2.97):
            side.box(0,-4.742,h,1.1,.061,.083,'graphite')
        high.join(side,0,0,0,a)
    # Clock axis and current authoring frame stay independent from the large L-wing.
    high.create(loc,'逸夫楼 · 原钟盘与尖顶、东侧通高窗')
    p6=S.objects['P6 · 逸夫楼 · 钟塔尖拱']
    old_m=p6.matrix_world.copy()
    for v in p6.data.vertices:v.co=moved(old_m@v.co)
    p6.matrix_world=loc.matrix()
    mark(p6,s.key,s.ref,False)
    q.box(-130.091,74.285,16.638,1.229,9.792,2.91,'pearl')
    q.create(s,replace=name)
    d.create(s,'逸夫楼 · 连窗与设备细部',False)
def trees():
    s=Site(KEY[3],REF,O,A)
    applyplan.insert(s,'ac')
    for name,x,y in [('中苑 · 林带.188',-7.637,-56.242),('中苑 · 行道.102',-8.416,-66.182),
           ('Tree 0.363',9.561,-51.174),('Tree 0.364',6.624,-58.732),('Tree 0.365',-7.271,-77.125),
           ('Tree 1.883',6.506,-43.71),('教学楼间 · 1326',8.927,-71.535),('教学楼间 · 1332',6.737,-68.179),
           ('中苑 · 林下.007',6.978,-62.35)]:
        o=S.objects[name]
        o['dualFormerXYZ']=list(o.location)
        o.location=s.point(x,y,-.08)
        mark(o,s.key,s.ref)
    for j,(x,y,h)in enumerate([(-7.64,-37.22,8.175),(-9.4,-45.11,9.456),(-7.317,-50.923,8.773),
          (7.462,-35.014,8.918),(7.598,-66.337,6.917),(-11.79,-70.527,7.187),(-11.872,-32.216,8.135)]):
        place(s,'Tevy · european-beech','D10 · 学科间路乔木',x,y,-.086,j*79,[5.379,5.461,h])
    for k in [-1,1]:
        for j in range(12):
            y=-32.871-j*3.656
            for i in range(3):
                x=k*(6.56+.631*i+.35*cos(j*1.93))
                if k>0 and j in [3,5,9]:continue
                place(s,'Tevy · hazel-shrub','D10 · 教学楼间绿带',x,y+i*.78,-.085,i*116+73*j,[1.329,1.441,1.539+.361*cos(j*1.93)])
        for i in range(12):
            x=9.937 if k>0 else -12.793
            place(s,'Tevy · hazel-shrub','D10 · 教学楼前庭短篱',x,-84.891+i*.781,-.084,98*i,[1.107,1.221,1.031])
    d=Parts()
    for j in [-1,1]:
        for y in [-83,-58,-32]:
            x=j*(5.933 if y<-55 else 5.151)
            d.round(x,y,-.083,.104,4.622,'coated',.059,n=9)
            d.round(x,y,4.534,.238,.331,'shell',.314,n=8)
            d.round(x,y,4.863,.341,.178,'graphite',.044,n=9)
    d.create(s,'学科楼 · 沿路庭灯')
def run():
    for n,c in [('ac tint','374e57'),('ac teal','365360'),('ac blue','2a4454'),('ac mid','546870'),('ac spandrel','263a40')]:
        finish_material(n,c,.216,.318)
    finish_material('ac roof','474952',.812)
    finish_material('ac vent','535459',.474)
    front(1);front(2);back()
    clock()
    trees()
