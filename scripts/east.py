"""East campus assemblies. All local building coordinates are metres above the East datum."""
from geometry import *
from landmarks import band,block,lobby
from central_finish import mount
from lakeside import exchange
from campus_detail import fence
import campus_detail
import collections
cfg=read(R/'data/east/sites.json')
datum=read(R/'data/central/relief.json')['east']
bs={b['id']:b for b in read(R/'data/campus/buildings.json') if b['zone']=='East' and b['active']}
def put(q,name,p=(0,0),a=0,z=datum,group='east'):
    o=q.finish(name,group);o.location=(*p,z);o.rotation_euler.z=radians(a)
    o['estimated']=True;o['reference']='data/east/sites.json'
    return o

def sign(name,p,a,x,y,z,size,mat='Letter',face=0,base=datum):
    campus_detail.label(name,p,a,x,y,z+base,size,'east',face)
    o=C['east'].objects[-1];o.data.materials[0]=M[mat]
    o['estimated']=True
    return o

def hip(q,x,y,z,w,d,m,rise=2.6):
    q.loft(rect(x,y,w+.82,d+.82),rect(x,y,max(1,w-d*.84),.18),z,rise,m)
    q.box(x,y,z+rise,max(1,w-d*.84),.26,.13,m)

def balcony(q,x,y,w,h,n):
    pts=[(x+w*(i/10-.5),y-1.55*sin(pi*i/10)) for i in range(11)]
    for j in range(n):
        z=h*j/n+.12
        q.prism(pts,z,.15,'chalk')
        for a,b in seg(pts):
            q.beam((*a,z+.25),(*b,z+.25),.15,'plaster',.24)
            q.beam((*a,z+.82),(*b,z+.82),.095,'azure')
            q.beam((*a,z+1.08),(*b,z+1.08),.095,'chalk')
            q.box(*a,z+.27,.061,.061,.81,'titanium')
        for s in [-1,1]:q.box(x+s*w*.48,y-.19,z+.16,.19,.55,h/n-.13,'chalk')

def dorm(q,b,pts,h,n):
    name=b['name'];flat=name in cfg['flat_dorm'];w=max(x for x,y in pts)-min(x for x,y in pts)
    y=min(y for x,y in pts)
    # Side returns on the two long north blocks do not carry balcony stacks.
    if flat:w-=8
    bays=round(w/4.05)
    band(q,0,y,w,h,n,bays,ratio=.77)
    for j in range(bays):
        x=(j+.5-bays/2)*w/bays
        if flat:
            q.box(x-w/bays*.46,y-.11,.06,.28,.48,h,'taupe')
            if j%2==0:
                for f in range(n):q.box(x,y-.3,(f+.09)*h/n,1.58,.44,.63,'grout')
        else:balcony(q,x,y-.14,w/bays*.97,h,n)
    if flat:
        for j in range(3):
            x=(j-1)*w*.29
            q.loft(rect(x,y+3.05,3.2,2.6),rect(x,y+3.05,.15,2.3),h+.46,1.56,'taupe')
    hip(q,0,(y+max(v for _,v in pts))/2,h,w+(8 if flat else 0),max(v for _,v in pts)-y,
        'taupe' if flat or name=='硕园2栋' else 'wine')
    if name=='硕园5栋':
        q.box(0,y-.47,.07,w,.41,2.46,'steelblue')
        q.box(0,y-1,2.6,w,1.9,.22,'grout')

def canteen(q,b):
    p=b['centre'];a=b['angle_deg']
    block(q,-12,0,53,37,12.4,3,'grout',12,6)
    block(q,26,9.9,34,17,12.4,3,'grout',8,4)
    # Bowed curtain wall between red brick stair cores.
    arc=[(10+25.6*cos(t*pi/42),2-23*sin(t*pi/42))for t in range(22)]
    q.prism([(10,2)]+arc,.06,12.34,'pane',top='grout')
    for u,v in seg(arc):
        q.box(*u,.06,.14,.14,12.48,'midnight')
        for z in [3.8,7.94,11.86]:q.beam((*u,z),(*v,z),.25,'slate')
        q.beam((*u,12.57),(*v,12.57),.52,'grout')
    for x,y in [(7,-20),(36,2)]:
        q.box(x,y,.06,5.8,4.6,13.25,'brick')
        q.box(x,y,13.31,5.25,4.1,.18,'grout')
    for j,ch in enumerate('厚善园'):sign(ch,p,a,39,1.6,10.7-j*1.65,1.45,face=90)
    for j in range(4):q.box(26,-15.6-j*.4,.017,9,.41,.14*(4-j),'stone')
    q.box(22,-18.45,3.55,11,3.8,.2,'mist')

def shops(q,b):
    for i in range(14):
        x=-43+i*6.04
        y=1.9-i*.22
        for j in range(2):
            z=.06+j*3.65
            q.box(x,y,z,6.02,9.8,3.64,'indigo' if (i+j)%3 else 'brick')
            q.box(x,y-4.96,z+.26,5.68,.19,2.58,'midnight')
            for t in range(4):q.box(x-2.74+t*1.82,y-5.12,z+.15,.084,.12,2.75,'stone')
            q.box(x,y-5.08,z+2.9,6.01,.22,.6,'orange' if j==0 else 'slate')
        for z in (.06,3.71):
            q.box(x,y+4.95,z+.3,5.51,.15,2.53,'steelblue')
            for t in [-1,0,1]:q.box(x+t*1.51,y+5.05,z+.3,.12,.12,2.54,'stone')
        q.box(x,y,7.36,6.03,10.14,.24,'grout')
        q.box(x,y-5.91,3.67,6.03,2.32,.18,'stone')
        q.guard((x-3,y-6.97,3.85),(x+3,y-6.97,3.85))
    sign('信大藕遇',b['centre'],b['angle_deg'],-4,6.11,6.74,1.21,'chalk',180)
    sign('信大藕遇',b['centre'],b['angle_deg'],-4,-5.28,6.79,1.42,'chalk')

def hotel(q,b,pts,h):
    if b['id']=='W862952682':
        for i in range(11):
            x=-18+i*4.76
            q.box(x,-12+.07*(x+18),.06,.52,1.05,h,'warm')
        q.box(-4,0,h,41,8,2.8,'grout')
        for i in range(5):q.round(24+i*1.81,5,h,.79,1.9,'titanium')
        block(q,35,-2,6,17,8.2,2,'warm',2,3)
        q.box(40,-1,4.15,7,15,.34,'slate')
        sign('南气宾馆',b['centre'],b['angle_deg'],40.05,-1,4.97,1.25,face=90)
    else:
        hip(q,-1,1.4,h,92,12,'taupe')
        lobby(q,1,-5,11)
        for x in [-22,22]:q.box(x,-4.8,.06,3.74,4,h+.55,'warm')
        sign('南气宾馆餐饮部',b['centre'],b['angle_deg'],1,-7.95,4.4,1.04)

def training(q,b,w,y,h):
    south=b['id']=='W1316175146'
    for j in range(6):
        x=(j-2.5)*w/6
        for s in (-1,1):q.box(x+s*1.34,0,h,.22,29 if south else 23,1.03,'grout')
    for v in (-10,0,10):q.box(0,v,h+.95,w,.23,.35,'chalk')
    if south:
        q.box(0,y-.47,.06,10.4,.98,14.2,'steelblue')
        for z in [4,8,12]:q.box(0,y-1,z,10.74,.28,.2,'grout')
        lobby(q,0,y-1,7.6)
        sign('培训楼',b['centre'],b['angle_deg'],0,y-1.14,15.1,1.44)

def replace(o,b):
    name=b['name'];key=b['id'];p=b['centre'];a=b['angle_deg']
    pts=[frame((0,0),-a,x-p[0],y-p[1]) for x,y in b['footprint']]
    if sum(Vector(u).cross(Vector(v)) for u,v in seg(pts,True))<0:pts.reverse()
    y=min(v for u,v in pts);w=max(u for u,v in pts)-min(u for u,v in pts)
    n,h=b['levels_est'],b['height_m']
    residence=name.startswith(('晖园','硕园'))
    if name in cfg['tech']:n,h=cfg['tech'][name]
    if key=='W1316175152':n,h=2,7.6
    if key=='W862952683':n,h=3,11.1
    if key=='W862952682':n,h=6,21.4
    q=Kit();q.prism(pts,-.08,.14,'stone',top='grout')
    if key=='W862952691':canteen(q,b)
    elif key=='W1316175152':shops(q,b)
    else:
        m='warm' if name.startswith('南气') or key=='W862952683' or name in cfg['flat_dorm'] else 'chalk'
        if name.startswith('科创') and key!='W862952683':m='clay' if '3' in name or '1' in name else 'grout'
        q.prism(pts,.06,h-.06,m,top='grout')
        for u,v in seg(pts,True):
            vec=Vector(v)-Vector(u);angle=degrees(atan2(vec.y,vec.x));length=vec.length
            if length<2:continue
            j=len(q.v)
            if not (residence and vec.x>20):
                band(q,length/2,0,length,h-.06,n,max(1,round(length/3.65)),ratio=.63 if residence else .72)
            for f in range(n):q.box(length/2,-.085,h*(f+1)/n-.23,length,.31,.23,'grout')
            mount(q,j,u,angle)
        if residence:dorm(q,b,pts,h,n)
        elif key in ('W862952682','W862952683'):hotel(q,b,pts,h)
        elif key in ('W478391050','W1316175146'):training(q,b,w,y,h)
        else:
            hip(q,-2,0,h,w-2,12,'taupe',2.2)
            if n>1:
                for x in [-w*.36,w*.31]:
                    block(q,x,-4,7.6,6,h,3,'grout',2)
                    hip(q,x,-4,h+.24,7.6,6,'taupe',1.1)
    exchange(o,q);o.location=(*p,datum);o.rotation_euler.z=radians(a)
    o['original_name']=name;o['name']=cfg['assignments'].get(key,name)
    o['prior_height_m']=o['height_m'];o['height_m']=h;o['levels_est']=n
    o['reference']=cfg['basis'];o['east_detail']=True
    return [o['name'],n,h]


def landmarks():
    # Radar sign on the south safety cage. Keep the existing radome and roof.
    b=bs['W478390591'];p=b['centre'];a=b['angle_deg']
    q=Kit()
    for j in range(8):
        x=(j-3.5)*2.85-1
        y=-4-7.72*sqrt(1-((x+1)/19.83)**2)
        q.box(x,y,46.65,.09,.09,4.53,'stone')
        angle=degrees(atan((x+1)*.024))
        start=len(q.v)
        q.box(0,0,47.91,2.85,.126,2.99,'midnight')
        mount(q,start,(x,y-.48),angle)
        sign('南京信息工程大学'[j],p,a,x,y-.59,49.4,2.63,'chalk',angle)
    for s in (-1,1):
        for i in range(7):
            x=-1+s*(5.25+i*3.95)
            q.box(x,-14.57,8.25,.42,.93,37.85,'chalk')
        for j in range(10):
            q.box(-1+s*16.25,-14.38,8.4+j*3.82,26,.61,.27,'grout')
    q.box(-1,-14.67,8.23,6.95,.56,38.03,'steelblue')
    for i in range(10):q.box(-1,-14.98,8.55+i*3.8,6.98,.13,.15,'slate')
    for x in [-3.2,-1,1.2]:q.box(x,-14.98,8.26,.1,.15,38,'azure')
    sign('NUIST',p,a,29.91,-4,44.55,2.4,'chalk',90)
    # Keep the manually positioned entrance lettering from backup/V12.
    sign('气象楼',cfg['met_sign_xy'],a,0,0,cfg['met_sign_above_ground'],1.58)
    put(q,'气象楼 · 竖肋、蓝色中轴与校名支架',p,a)
    b=bs['W478391045'];p=b['centre'];a=b['angle_deg']-90
    q=Kit()
    for s in [-1,1]:
        for t in (-.5,.5):
            x=46.1+3.6*t
            for y in (s*8,s*13):q.box(x,y,.01,.39,.39,28.65,'chalk')
            for j in range(7):q.box(x,s*10.5,3.88*(j+1),.41,5.4,.32,'grout')
        for y in (s*8,s*13):
            for j in range(7):q.box(46.1,y,3.88*(j+1),4,.44,.28,'chalk')
    q.box(39,0,27.66,21,19,.91,'stone')
    for j in range(28):q.box(39,j*.65-8.7,28.57,19.79,.6,.12,'grout')
    for x in [37,45]:
        for y in (-7,7):q.round(x,y,-.04,.46,4.15,'stone')
    put(q,'文德楼 · 东入口框架与金属顶',p,a)
    sign('文德楼',p,a,49.68,0,25.68,1.98,'Letter',90)
    p=bs['W478391048']['centre'];a=bs['W478391048']['angle_deg']
    q=Kit()
    for j in range(9):
        x=-29.4+6.32*j
        y=-19.6-(x+35.3)*.075
        q.box(x,y-.54,.12,5.78,.66,21.9,'azure' if j!=4 else 'steelblue')
        for i in range(6):q.box(x,y-.93,3.61*(i+1),5.8,.17,.11,'indigo')
        q.box(x-3.02,y-.88,0,.63,1.28,23.42,'chalk')
    q.round(2,8,23.8,4.6,4.1,'steelblue',n=26)
    q.round(2,8,27.9,4.84,.41,'chalk',n=26)
    q.box(-4,-22.57,22.51,61.2,1.27,1.34,'grout')
    sign('行政楼',p,a,-4,-23.35,23.38,1.45)
    put(q,'行政楼 · 玻璃立面、柱列与圆形楼梯顶',p,a)
    q=Kit()
    for j in range(6):
        z=3.2*j+.1
        q.loft([(823+18*cos(t*pi/18),202+14*sin(t*pi/18)) for t in range(36)],
               [(823+18*cos(t*pi/18),202+14*sin(t*pi/18)) for t in range(36)],z,3.02,'midnight')
        q.prism([(823+18.16*cos(t*pi/18),202+14.1*sin(t*pi/18)) for t in range(36)],z+3.02,.18,'stone')
    put(q,'培训楼 · 椭圆连接厅（候选）')
    q=Kit()
    for x in range(-8,10,2):q.box(x,0,-.02,1.94,1,.16,'grout')
    q.box(0,0,.14,5.82,4.4,3.23,'pane')
    for x in (-2.87,0,2.87):q.box(x,-2.22,.06,.19,.16,3.4,'stone')
    q.box(0,0,3.37,6.44,5,.34,'slate')
    for i in range(3):
        x=-3.6-i*.87
        q.box(x,0,-.05,.43,4.4,4.16+i*.24,'warm')
        q.box(x+2.85,0,4.11+i*.24,6.2,4.48,.18,'grout')
    gate=S.objects['东苑北门'];exchange(gate,q);gate.location=(382.7,433.5,datum)
    gate.rotation_euler.z=radians(12);gate['reference']=cfg['basis']
    sign('东苑北门',(382.7,433.5),12,0,-2.6,3.55,.62,'chalk')

def hoop_mesh():
    q=Kit()
    q.box(0,-1.78,0,.24,.24,3.41,'Fence6')
    q.box(0,-1.78,0,.72,.81,.22,'stone')
    q.beam((0,-1.78,2.46),(0,-.18,3.26),.15,'Fence6')
    q.box(0,-.95,3.24,.2,1.85,.17,'Fence6')
    q.box(0,0,2.90,1.8,.075,1.05,'chalk')
    for x in (-.295,.295):q.box(x,.045,3.05,.041,.028,.45,'brick')
    for z in (3.05,3.5):q.box(0,.047,z,.62,.025,.04,'brick')
    q.box(0,.115,3.05,.12,.16,.06,'orange')
    for i in range(16):
        def p(j,r,z):return (r*cos(pi*j/8),.38+r*sin(pi*j/8),z)
        q.beam(p(i,.23,3.05),p(i+1,.23,3.05),.038,'orange')
        if i%2==0:q.beam(p(i,.23,3.03),p(i+1,.14,2.68),.013,'chalk')
    o=q.finish('篮架原型','sport10');me=o.data;bpy.data.objects.remove(o,do_unlink=True)
    return me

def sports():
    rings={t['id']:t['ring'] for t in read(R/'data/campus/environment.json')['sports']}
    me=hoop_mesh();counts={}
    for zone,key,z in [('西苑','1057165400',.01),('中苑','1057168413',2.5),('东苑','478389350',datum+.01)]:
        a,b,c,d=[Vector(rings[key][i])for i in ([0,1,3,5] if zone=='中苑' else [0,1,2,3])]
        def uv(x,y):return a.lerp(b,x).lerp(d.lerp(c,x),y)
        if zone!='中苑':
            q=Kit()
            # Open opposing side gates in the perimeter, clear of the baskets.
            for x in [.003,.997]:
                for y,t in [(.003,.478),(.522,.997)]:fence(q,[uv(x,y),uv(x,t)],3.8)
            for y in (.003,.997):fence(q,[uv(.003,y),uv(.997,y)],3.8)
            put(q,zone+'篮球场 · 绿网与出入口',z=z,group='sport10')
        if zone=='西苑':
            old=next(o for o in S.objects if o.name.startswith('SPORT-1057165400'))
            assert sum(v.co.z<.08 for v in old.data.vertices)==80
            old['hoop_pairs']=10;counts[zone]=20;continue
        if zone=='中苑':
            bays=[(.115+i*.144,.797,.137,.183) for i in range(6)]+[(.827,.363+i*.215,.137,.201) for i in range(2)]
        else:
            nx,ny=cfg['east_grid']
            bays=[((i+.071)/nx,(j+.071)/ny,.858/nx,.858/ny)for i in range(nx) for j in range(ny)]
        for i,(x,y,w,h) in enumerate(bays):
            for side in [0,1]:
                pos=uv(x+w*.5,y+h*side);v=(uv(x+w*.5,y+h/2)-pos).normalized()
                o=bpy.data.objects.new(f'{zone}篮球场 · {i+1:02d}号篮架-{side+1}',me)
                C['sport10'].objects.link(o);o.location=(*(pos+v*1.2),z)
                o.rotation_euler.z=atan2(-v.x,v.y);o['court']=key;o['estimated']=True
        counts[zone]=2*len(bays)
    field=S.objects['东苑篮球场 478389350']
    for i,m in enumerate(field.data.materials):
        if m.name in ('Basket','Paint','Pitch'):field.data.materials[i]=M[{'Basket':'brick','Paint':'steelblue','Pitch':'jade'}[m.name]]
    q=Kit();a,b,c,d=map(Vector,rings['1321673119'])
    for u,v,t in [(a,d,1),(b,c,-1)]:
        centre=(u+v)/2;normal=(a-b).normalized()*t
        side=(v-u).normalized()
        for j in range(23):
            pt=centre+side*(j/22-.5)*7.32
            q.beam((*pt,2.5),(*(pt+normal*1.7),2.19),.024,'chalk')
            q.beam((*(pt+normal*1.7),2.19),(*(pt+normal*1.7),.05),.024,'chalk')
        for s in (-1,1):
            pt=centre+side*3.66*s
            q.round(*pt,.03,.073,2.47,'chalk')
        q.beam((*(centre+side*3.66),2.5),(*(centre-side*3.66),2.5),.14,'chalk')
    put(q,'东苑运动场 · 足球门与网',group='sport10')
    return counts


def apply():
    for key,title in [('east','10 · 东苑建筑及景观'),('sport10','11 · 三苑体育设施')]:
        C[key]=bpy.data.collections.new(title);S.collection.children.link(C[key])
    campus_detail.font=bpy.data.fonts.load('C:/Windows/Fonts/simhei.ttf')
    updates={}
    for key,b in bs.items():
        if key in ('W478388467','W478390591','W478391045','W478391048','W1424977472'):continue
        updates[key]=replace(next(o for o in S.objects if o.get('id')==key),b)
    landmarks()
    hoops=sports()
    trees=scenery()
    bpy.data.fonts.remove(campus_detail.font)
    return dict(sites=updates,hoops=hoops,trees=trees)


def scenery():
    q=Kit()
    for i in range(-24,25):
        x=i*.41;z=.08+(24-abs(i))*.108
        q.box(x,0,-.045,.41,3.64,z+.045,'stone')
        for s in (-1,1):
            if i%3==0:q.round(x,1.74*s,z,.102,1.12,'chalk',n=8)
            if i<24:
                dz=.108 if i<0 else -.108
                for h in [.24,.67,1.05]:q.beam((x,s*1.74,z+h),(x+.41,s*1.74,z+h+dz),.115,'chalk')
    o=next(o for o in S.objects if o.name.startswith('E-495 '))
    exchange(o,q);o.location=(623.41,407.45,datum);o.rotation_euler.z=radians(9);o['reference']=cfg['basis']
    for y in [333,262]:
        q=Kit();q.box(0,0,-.1,13,3,.26,'walnut')
        for j in range(-6,7):q.round(j,1.4,.16,.056,1.05,'slate')
        for h in (.55,1.18):q.beam((-6,1.4,h),(6,1.4,h),.09,'slate')
        put(q,'群英河 · 临水步道平台',(591.217+.272*(485-y)-2,y),-74.7)
    p=cfg['sign'];q=Kit();q.box(0,0,-.04,13,.97,.38,'stone')
    for text,x in [('我',-4.7),('南信大',2.37)]:sign(text,p,10,x,0,1.55,2.5,'Letter')
    j=len(q.v)
    q.prism([(-2.15+1.16*sin(t)**3,1.66+.074*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t)))for t in [-i*pi/24 for i in range(48)]],-.15,.3,'brick')
    q.v[j:]=[(x,-z,y) for x,y,z in q.v[j:]]
    q.box(-2.15,0,.34,.11,.12,.33,'slate')
    put(q,'我爱南信大 · 心形标识',p,10)
    q=Kit()
    for i,r in enumerate([2.4,1.97,1.42]):q.round(0,0,-.03+i*.18,r,.18,'stone',n=32)
    q.round(0,0,.51,.33,5.6,'walnut',.15)
    q.round(0,0,6.11,.24,.45,'brass')
    for s in [-1,1]:
        q.prism([(s*x,y) for x,y in [(0,.36),(.9,.62),(2.35,1.4),(1.55,.04),(.17,-.29)]],6.45,.11,'brass')
    q.beam((0,-1.29,6.46),(0,.93,6.62),.29,'brass')
    q.beam((0,.78,6.63),(0,.96,7.07),.22,'brass')
    q.beam((0,.96,7.07),(0,1.45,7.05),.12,'brass')
    put(q,'往昔园 · 相风铜鸟示意',cfg['bird'],15,0)
    sign('涂长望',(603.6,106.96),0,0,-1.31,1.04,.38,'brass')
    assets={o['plant_asset']:o.data for o in S.objects if o.get('plant_asset')}
    counts=collections.Counter()
    row_axis=read(R/'data/perimeter/plan.json')['ginkgo']
    # Retain the existing avenue positions and heights, share normalized tree meshes.
    for o in S.objects:
        if not o.name.startswith('Tree ') or o.hide_render or o.get('species_variant') or o.location.x<260 or o.location.z>datum+.01:continue
        x,y=o.location.xy
        row=row_axis if 378<x<425 and 0<y<190 else []
        if (1011<x<1025 and 265<y<320 or 738<x<791 and -16<y<0 or
            any((Vector((x,y))-geometry.intersect_point_line(Vector((x,y)),Vector(a),Vector(b))[0]).length<3.7 and
                0<=geometry.intersect_point_line(Vector((x,y)),Vector(a),Vector(b))[1]<=1 for a,b in seg(row))):
            o.hide_render=o.hide_viewport=True;o['reason']='门区净空或银杏行列重复';continue
        h=o.dimensions.z
        kind='plane-tree' if o.location.x<700 else 'european-beech'
        o.data=assets[kind];o.scale=(.82*h,.82*h,h)
        o['east_tree']=kind;counts['原位换树']+=1
    for i,(x,y,title,h) in enumerate(read(L/'east.json')['trees']):
        # The East entrance apron extends beyond Wende's cadastral polygon.
        if 485<x<512 and 78<y<110:continue
        if title=='晖园' and x<340 and y<256:continue
        kind='european-beech' if title=='文德楼东侧绿地' or i%2 else 'plane-tree'
        o=bpy.data.objects.new(title+' · 阔叶代理',assets[kind])
        C['east'].objects.link(o);o.location=(x,y,datum-.07)
        o.scale=(h*.81,h*.81,h);o.rotation_euler.z=i*2.39
        o['east_tree']=kind;o['estimated']=True;counts[title]+=1
    return dict(counts)
