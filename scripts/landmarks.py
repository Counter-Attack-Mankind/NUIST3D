"""Central public buildings. Each envelope is modelled in its OSM local frame."""
from geometry import *
from central_finish import mount
from lakeside import exchange
import campus_detail
cfg=read(R/'data/central/landmarks.json')

def band(q,x,y,w,h,n,bays,z=.06,color='pane',ratio=.64,angle=0,trim='chalk'):
    start=len(q.v)
    d=w/bays;t=h/n
    for j in range(n):
        for i in range(bays):
            u=-w/2+(i+.5)*d
            q.box(u,-.046,z+t*(j+.25),d*ratio,.12,t*.53,color)
            q.box(u,-.115,z+t*(j+.25),.072,.055,t*.53,trim)
            q.box(u,-.092,z+t*(j+.225),d*ratio+.14,.18,.09,trim)
    mount(q,start,(x,y),angle)

def block(q,x,y,w,d,h,n,m='plaster',bays=0,side=0,z=.06,roof='grout',ratio=.64):
    q.box(x,y,z,w,d,h-z,m)
    q.box(x,y,h,w+.32,d+.32,.24,roof)
    if bays:
        for s in (-1,1):band(q,x,y+s*d/2,w,h-z,n,bays,z,ratio=ratio,angle=90+s*90)
    if side:
        for s in (-1,1):band(q,x+s*w/2,y,d,h-z,n,side,z,ratio=ratio,angle=s*90)

def lobby(q,x,y,w,h=3.5):
    q.box(x,y-1.25,.017,w,2.6,h+.043,'steelblue')
    for j in range(5):q.box(x+w*(j/4-.5),y-2.58,.06,.096,.14,h,'stone')
    q.box(x,y-1.52,h+.06,w+.65,3.25,.28,'grout')
    q.box(x,y-2.94,.015,w+.44,.86,.11,'stone')

def gable(q,x,y,z,w,d,rise,m):
    q.loft(rect(x,y,w,d),rect(x,y,w,.14),z,rise,m)

def theatre(q):
    q.box(-5,-4.8,.06,43,37,13.54,'stone')
    gable(q,-5,-4.8,13.6,43.4,37.4,5.6,'basalt')
    block(q,-4,18.7,43,10.4,10,2,'wine',10,3)
    for i in range(6):
        x=-22.3+i*6.93
        q.box(x,-23.35,.06,3.55,.26,11.6,'clay')
        q.box(x+2.33,-23.38,.06,.24,.36,11.65,'grout')
        if i in (1,2):q.box(x-2.49,-23.36,9.3,1.42,.19,2.35,'slate')
    q.box(17,-4.6,.06,1.25,31,8.6,'midnight')
    q.box(21,-4.6,4.2,9.4,31,6.55,'orange')
    q.box(25.76,-4.6,5, .16,29,4.9,'slate')
    for i in range(29):q.box(25.95,-18.6+i,5,.4,.19,4.9,'chalk')
    for i in range(9):q.box(20.6,-18.6+3.5*i,.04,.38,.46,4.17,'basalt')
    q.box(21,-4.6,10.75,9.52,31.2,.19,'grout')
    for i in range(5):q.box(23.3+i*.69,-4.6,.017,.69,31.5,.13*(5-i),'stone')

def office(q):
    q.box(0,.7,.06,48.4,14.45,21.54,'grout')
    band(q,0,7.925,48.4,21.5,6,14,angle=180)
    q.box(0,-6.58,.06,47.8,.2,21.5,'warm')
    for i in range(15):q.box(-23.8+3.4*i,-7.27,.06,.38,1.55,21.6,'titanium')
    for j in range(6):
        q.box(0,-6.71,2.11+j*3.51,47.5,.1,1.17,'midnight')
        q.box(0,-7.25,3.32+j*3.51,48,1.38,.23,'grout')
    q.box(0,0,21.66,48.8,16,.68,'grout')
    for s in (-1,1):
        lobby(q,s*5.1,-7.6,4.4)
        q.box(s*9,-8.9,.06,3.3,2.6,1.62,'pane')
        q.box(s*9,-8.9,1.68,3.46,2.86,.2,'grout')
        q.box(s*24.18,1,.06,.58,9.6,21.56,'titanium')
        block(q,s*24.85,2,1.15,8,3.6,1,'grout',0,2)

def student(q):
    block(q,-2.4,-18.4,63.5,18.4,12.4,3,'chalk',20,5)
    block(q,21.9,5.9,6.6,30,11.8,3,'grout',0,7)
    block(q,-18.6,5,9,28.6,10.6,3,'chalk',0,6)
    block(q,2,19,42,25.2,14.45,3,'chalk',9,5,roof='basalt',ratio=.79)
    for x in [-31,-18,-12,5,19,27]:
        q.box(x,-27.79,.06,.64,.48,12.33,'grout')
    for i in range(5):
        x=-16+i*9
        q.box(x,5,9.48,8.8,3.3,.24,'stone')
        q.beam((x-4.3,3.47,9.65),(x-4.3,6.45,13.35),.14,'chalk')
    for i in range(7):
        y=-8+i*6.45
        q.box(-22.7,y,10.84,.24,.26,3.85,'brass')
        q.box(-20.8,y,14.63,5.2,.29,.24,'brass')
    for x in (-23.3,-18.4):q.box(x,11.35,14.86,.25,39,.24,'brass')
    for i,m in enumerate(['wine','brass','jade','indigo']):
        q.box(-11+i*7,-1.5,.067,6.98,14.8,.04,m)

def staff(q):
    q.box(1,3.2,.06,52,23.8,11.24,'walnut')
    gable(q,1,3.2,11.3,52.6,24.4,3.15,'basalt')
    for i in range(25):
        x=-23+i*2
        q.box(x,-8.78,.06,.87,.22,10.86,'taupe')
        q.box(x,-8.91,7.3,1.73,.09,2.5,'midnight')
    for s in (-1,1):
        for i in range(15):q.box(1+s*26.06,-7.9+i*1.57,.06,.21,.18,11.26,'stone')
        q.box(1+s*26.1,3.2,2.9,.9,5.8,.18,'stone')
    for i in range(18):
        q.loft(rect(-16+i*2,3.2,1.93,2.9),rect(-16+i*2,3.2,1.93,1.2),14,.85,'mist')
    block(q,-5.2,-15.3,19.5,13.3,6.8,2,'grout',5,3)
    q.box(9.5,-10.5,3.25,10,4,.28,'indigo')
    for i in range(3):
        for j in range(3):
            q.box(16+i*1.7,-10-j*1.6,.03,1.52,1.38,1.25,'stone')
            q.round(16+i*1.7,-10-j*1.6,1.28,.56,.1,'basalt',n=10)


def jijia(q):
    block(q,3.8,-8.45,50.2,12.45,11.1,3,'stone',17,4,ratio=.81)
    block(q,-16,5.68,10.6,18.6,11.1,3,'grout',3,5)
    block(q,-10.9,11,10,8,11.1,3,'grout',3)
    block(q,4.9,2.1,8,8.4,11.1,3,'stone',2)
    block(q,2.12,12.6,23,12.55,18.5,5,'grout',6,3)
    for j in [1,3]:q.box(2.12,6.22,j*3.69,23,.19,3.6,'stone')
    band(q,2.12,6.1,23,18.3,5,6,ratio=.48)
    # Cylindrical barrel vault running parallel to the south wing.
    profile=[(-8.45-6.47*cos(i*pi/20),11.35+3.28*sin(i*pi/20)) for i in range(21)]
    start=len(q.v)
    q.prism(profile,-7.5,36.6,'indigo')
    for j in range(start,len(q.v)):
        y,z,x=q.v[j];q.v[j]=(x,y,z)
    for x in [-7.46+i*1.82 for i in range(21)]:
        for (y,z),(v,t) in seg(profile):q.beam((x,y,z),(x,v,t),.052,'azure')

def tower(q):
    block(q,-13,0,46,16,31.4,8,'stone',14,4,ratio=.78)
    block(q,28,0,15,17.2,29.5,8,'grout',5,5)
    block(q,15.25,0,10.45,18.9,32.7,8,'stone',2,0,ratio=.94)
    for x in [-36+i*3.28 for i in range(15)]+[21+i*2.8 for i in range(6)]:
        q.box(x,-8.4,.06,.68,1.47,30 if x<11 else 29.3,'grout')
    for i in range(8):q.box(15.25,-9.62,1.1+i*4,10.35,.28,2.12,'steelblue')
    lobby(q,15.25,-9.55,8.6)
    for x in (-28,-15,-1):q.box(x,2,31.64,6.8,4,2.9,'grout')
    x=15.25
    q.box(x,0,32.94,5.1,5.1,10,'grout')
    for s in (-1,1):
        for j in range(6):
            q.box(x+s*2.55,1.05,33.27+1.57*j,.14,1.18,1.07,'steelblue')
        q.box(x+s*2.55,2.21,32.94,.28,.49,10,'stone')
    q.box(x,0,42.94,7.25,7.25,1.25,'stone')
    q.box(x,0,44.19,7,7,2.16,'midnight')
    q.box(x,0,46.35,7.4,7.4,.35,'grout')
    q.loft(rect(x,0,6.6,6.6),rect(x,0,4,4),46.7,1.96,'stone')
    q.box(x,0,48.66,6.7,6.7,.35,'grout')
    q.round(x,0,49.01,1.19,1.54,'grout')
    for i in range(18):
        t=2*pi*i/18
        q.round(x+1.22*cos(t),1.22*sin(t),49.01,.073,1.38,'stone',n=6)
    for i in range(4):
        a=pi*i*.5+pi/4
        u,v=x+5.96*cos(a),5.96*sin(a)
        q.beam((x,0,48.82),(u,v,48.82),.61,'grout')
        q.beam((x+2.3*cos(a),2.3*sin(a),46.7),(u,v,48.82),.31,'chalk')
        q.round(u,v,49.1,.062,6.7,'brass',.022,n=8)
        t=a+pi/2
        q.guard((x+4.46*cos(a),4.46*sin(a),49.01),(x+4.46*cos(t),4.46*sin(t),49.01),.92,1.14,3)
    for j in range(12):
        a=-pi/2+j*pi/12;b=a+pi/12
        q.round(x,0,52.4+2.1*sin(a),max(.04,2.1*cos(a)),2.1*(sin(b)-sin(a)),'chalk',max(.04,2.1*cos(b)),20)

def changwang(q):
    # Local X points north on this building. The arched glazing spans the east entrance.
    # Recess the east entrance below a glazed barrel vault.
    q.prism([(-37.225,-18.97),(-17.4,-18.97),(-17.4,-11.1),(-1.32,-11.1),
             (-1.32,-18.97),(13.625,-18.97),(13.625,23.13),(-37.225,23.13)],.06,19.44,'grout')
    band(q,-9.36,-11.1,15.9,19.34,5,5,ratio=.81)
    for s in [-1,1]:
        q.box(-9.36+s*7.95,-15.1,.06,.29,7.9,19.44,'stone')
    block(q,29.4,-9,31.8,19.6,11.5,3,'grout',9)
    block(q,35.6,1.05,19.3,19.5,11.5,3,'grout',0,5)
    block(q,35.6,-4,19.3,29.5,16.1,1,'chalk',6,7,z=11.74)
    for x in [-24.7,6.8]:
        band(q,x,-19,12,19.35,5,3)
        q.box(x,-19.45,.06,1.24,1,19.4,'jade')
        for j in range(24):q.box(x,-20,.45+.78*j,1.38,.14,.1,'stone')
        q.box(x,-15.1,19.5,7.3,7.25,4.1,'grout')
    band(q,-11.8,23.13,50.5,19.4,5,14,angle=180)
    for j in range(5):
        z=3.86*j+.4
        for x,w in [(-27.38,19.84),(6.14,14.86)]:
            q.box(x,-19.04,z+3.25,w,.32,.28,'azure')
        q.box(-11.8,23.24,z+3.25,51.16,.32,.28,'azure')
        for i in range(23):
            y=-18.1+1.82*i;x=-37.32-max(0,1-((y-2)/7)**2)*1.62
            q.box((x-36.95)/2,y,z, -36.95-x,1.81,3.2,'grout')
            q.box(x-.05,y,z+.55,.14,1.64,1.85,'pane')
            q.box(x-.16,y,z+2.55,.39,1.82,.19,'chalk')
    for i in range(12):
        x=-17.4+1.34*i;t=x+1.34
        def ridge(u):return 19.56+2.5*(1-((u+9.36)/8.04)**2)
        for j in range(8):
            y=-17.9+j*2.35
            q.beam((x,y,ridge(x)),(t,y,ridge(t)),.13,'steelblue',2.32)
    for j in range(3):q.box(-10,2.2+j*1.5,19.52,16,1.4,.48,'brass')
    for i in range(13):
        x=-17.4+1.34*i
        q.box(x,-9.68,ridge(x),.074,18.8,.086,'titanium')
    lobby(q,-9.5,-11.1,10)
    for x in [-15,-4]:
        q.box(x,-18.7,.06,.81,.81,6.5,'brass')
        q.round(x,-18.7,6.56,.75,.52,'warm')
        q.round(x,-18.7,7.08,.62,.47,'brass',.18)
    q.box(-9.5,-16.32,5.6,12.6,6.6,.48,'grout')

def mingde(q):
    block(q,-11,-5.5,19,15,23.3,6,'grout',5,4)
    block(q,-2,-19.95,51.2,12.68,23.3,6,'grout',13,3)
    q.box(-1.5,-26.46,.06,43,.38,7.5,'brass')
    band(q,-1.5,-26.7,42,7.4,2,11,ratio=.86)
    block(q,-8,-19,28,12,26.97,1,'grout',7,z=23.54)
    q.box(-9,-18,27.21,13,7,3.3,'grout')
    for j in range(5):q.round(-14+j*2.1,-19,30.51,.9,1.4,'titanium')
    block(q,-1,12.1,53.4,20.25,27.6,7,'chalk',14,5)
    # Curved east stairwell and blue vertical glazing.
    east=[(25,1.95),(33,1.95),(35.6,5),(35.3,11.9),(33.3,18.2),(28,22.32),(25,22.32)]
    q.prism(east,.06,27.54,'grout')
    for u,v in seg(east)[1:-1]:
        i=len(q.v);length=dist(u,v)
        q.box(length/2,-.06,.42,length,.22,26.5,'indigo')
        for j in range(8):q.box(length/2,-.23,.42+3.77*j,length,.28,.12,'azure')
        mount(q,i,u,degrees(atan2(v[1]-u[1],v[0]-u[0])))
    # Two opposed flights per floor, with a half landing at the round end.
    for j in range(6):
        z=.06+3.88*j
        q.box(25.62,-15.9,z,3.96,1.97,.2,'taupe')
        q.box(25.62,-23.49,z+1.94,3.96,1.52,.2,'taupe')
        ring=[(25.62+1.98*cos(t*pi/18),-24.23-1.98*sin(t*pi/18))for t in range(19)]
        q.prism(ring,z+1.94,.2,'taupe')
        q.strip(ring,.16,z+2.14,'warm')
        for u,v in seg(ring):
            q.beam((*u,z+3.12),(*v,z+3.12),.095,'brass')
            q.round(*u,z+2.14,.036,.98,'taupe',n=6)
        for s in [-1,1]:
            x=25.62+s*.98
            for i in range(12):
                y=-16.87-(i+.5)*.49
                q.box(x,y,z+.012+(i+1 if s<0 else 23-i)*1.94/12,1.95,.49,.19,'warm')
            for d in [-.92,.92]:
                q.guard((x+d,-16.87,z+.2+(3.88 if s>0 else 0)),(x+d,-22.75,z+2.14),.98,1.05)
    q.box(25.62,-15.9,23.34,3.96,1.97,.2,'taupe')
    for y in [-24.23,-15.12]:
        for x in (23.78,27.46):q.round(x,y,.06,.13,25.4,'taupe')
    lobby(q,-4,-26.85,6.2)

def oufang(q):
    block(q,-4.2,12.35,55.6,18.83,31.4,8,'taupe',18,5,ratio=.56)
    block(q,13.79,-11.47,19.96,28.7,31.4,7,'chalk',0,10,z=4.1,ratio=.38)
    q.box(11.65,-10, .06,15.3,22,4.04,'stone')
    for j in range(5):q.box(22.45,-23+6*j,.06,1.4,1.44,4.04,'chalk')
    for j in range(5):
        x=-22.3+j*5.8;h=9.1+j*3.94
        q.box(x,-20.04,.06,5.8,11.15,h-.06,'walnut')
        band(q,x,-25.64,5.8,h-1,j+2,3,ratio=.55)
        q.box(x,-20.04,h,5.8,11.1,.24,'olive')
        for y in (-25.47,-14.61):q.box(x,y,h+.24,5.8,.25,.6,'chalk')
        for y in (-24.4,-15.7):q.box(x,y,h+.24,5.22,.98,.21,'walnut')
        for k in [-1,1]:q.box(x+k*2.7,-20.04,h+.24,.16,10.74,.87,'grout')
        for k in range(3):q.box(x+(k-1)*1.93-.87,-25.8,.7,.22,.48,h-.48,'brass')
    for x in [-31+i*3.08 for i in range(12)]:q.box(x,2.69,2,.35,.51,26.8,'taupe')
    for k in range(7):q.box(-14.3,2.59,3.95+k*3.9,35.5,.5,.28,'brass')
    for x,y in [(-14,13),(16,-17)]:q.box(x,y,31.64,10.6,6.6,3.17,'grout')

def mingyuan(q):
    block(q,-4,2,19.8,8.7,8.6,2,'grout',6,3,roof='basalt',ratio=.45)
    q.box(-4,-2.46,.06,19.8,.23,3.76,'clay')
    band(q,-4,-2.63,19.8,3.7,1,6,ratio=.43)
    q.box(-4,2,8.84,20.5,9.7,.36,'basalt')
    block(q,7,-6.28,7.77,7.25,4.2,1,'clay',3,3,roof='basalt')
    block(q,8.42,.95,4.9,7.8,4.2,1,'clay',2,2,roof='basalt')

def beichen(q):
    block(q,-36,12.2,19.9,19.56,9,2,'plaster',5,5)
    for x,w in [(-11.675,13.65),(25.125,16.55)]:
        block(q,x,-1.64,w,16.9,16.8,4,'grout',4,4)
    for x,w in [(-27,17),(6,21.7),(42.3,17.8)]:
        block(q,x,-4.2,w,21.9,20,5,'chalk',6,5,ratio=.56)
        for j in (-.44,-.22,.22,.44):q.box(x+w*j,-15.29,.06,.43,.51,19.9,'grout')
        for s in [-1,1]:
            for y in [-11,-5,1]:
                a=x+s*2.8;b=x+s*7.1
                q.beam((a,y,20.24),(b,y,22.58),.21,'titanium')
                q.beam((b,y,22.58),(b,y,20.24),.18,'stone')
                q.beam((b,y,22.58),(b,y+3.9,22.58),.21,'grout')
    lobby(q,6,-15.52,8.6)
    for x in (1,11):
        q.round(x,-18,.06,.52,5.72,'taupe')
        q.round(x,-18,5.78,1.18,.35,'chalk')


def gate():
    info=cfg['gate']
    road=next(r for r in read(R/'data/campus/roads.json') if r['id']==info['axis'])
    u,v=map(Vector,road['line'][-2:])
    p=u.lerp(v,(info['y']-u.y)/(v.y-u.y))
    a=degrees(atan2(v.x-u.x,u.y-v.y))
    q=Kit()
    for s in [-1,1]:
        q.box(s*8.6,0,-.08,4.7,5.6,7.28,'walnut')
        q.box(s*11.16,0,-.08,.5,7.8,7.3,'grout')
        for y in [-2.32,2.32]:q.box(s*3.02,y,-.08,.47,.62,5.56,'stone')
        q.box(s*8.6,-2.85,.04,4.73,.21,.51,'taupe')
    q.box(0,0,7.2,22.84,7.82,.63,'grout')
    for y in [-2.32,2.32]:q.box(0,y,5.48,12.52,.76,1.72,'stone')
    o=q.finish('南京气象学院 · 老校门','public')
    o.location=(*p,0);o.rotation_euler.z=radians(a)
    o['poi']=44;o['estimated']=True;o['reference']=info['photo'];o['axis']=info['axis']
    campus_detail.label('南京气象学院',p,a,0,-2.75,6.34,1.47,'public')
    C['public'].objects[-1].data.materials[0]=M['midnight']
    for x,words in [(-8.55,'好勤学奋'),(8.55,'朴艰素苦')]:
        for i,ch in enumerate(words):
            campus_detail.label(ch,p,a,x+(i%2-.5)*1.52,-2.86,5.09-1.6*(i//2),1.04,'public')
            C['public'].objects[-1].data.materials[0]=M['brass']
    return dict(xy=list(p),angle=a,clear=5.48,width=5.57)

def apply():
    C['public']=bpy.data.collections.new('中苑 · 老校门与楼名')
    S.collection.children.link(C['public'])
    campus_detail.font=bpy.data.fonts.load('C:/Windows/Fonts/simhei.ttf')
    models={f.__name__:f for f in (theatre,office,student,staff,jijia,tower,changwang,mingde,oufang,mingyuan,beichen)}
    ids={o.get('id'):o for o in S.objects if o.get('id')}
    result={}
    for k,(name,kind,n,h,desc) in cfg['sites'].items():
        o=ids[k];b=campus_detail.bs[k]
        assert o['name']==name and abs(o.rotation_euler.z)<1e-5
        ring=[tuple(v.co.xy) for v in o.data.vertices[:len(b['footprint'])]]
        q=Kit();q.prism(ring,-.08,.14,'stone',top='grout')
        first=len(q.v);models[kind](q)
        a=b['angle_deg'];mount(q,first,(0,0),a)
        exchange(o,q)
        o['prior_height_m']=o['height_m'];o['prior_levels']=o['levels_est']
        o['height_m']=h;o['levels_est']=n;o['height_basis']=cfg['basis']
        o['facade_type']=desc;o['reference']=cfg['source'];o['landmark']=kind
        result[k]=dict(levels=n,height=h,highest=round(max(v[2] for v in q.v),2))
        if kind=='jijia':
            for i,ch in enumerate(name):campus_detail.label(ch,b['centre'],a,-9.8,-14.98,9.6-1.55*i,1.35,'public')
        if kind=='changwang':
            campus_detail.label(name,b['centre'],a,-9.5,-19.68,5.95,1.12,'public')
        if kind=='tower':
            campus_detail.label(name,b['centre'],a,15.25,-12.76,4.11,1.12,'public')
    info=gate()
    bpy.data.fonts.remove(campus_detail.font)
    return dict(sites=result,gate=info)

