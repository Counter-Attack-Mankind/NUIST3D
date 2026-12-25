"""Central/East public spaces and underpass structures, Blender side."""
from geometry import *
from bisect import bisect_right
import campus_detail
cfg=read(R/'data/central/relief.json')
geo=read(L/'relief.json')
def finish(q,name,group='grade',p=(0,0),a=0):
    o=q.finish(name,group);o.location=(*p,0);o.rotation_euler.z=radians(a)
    o['estimated']=True;o['reference']='data/central/relief.json'
    return o

def offset(x,y):
    edge=geo['edge'];limit=geo['limit']
    i=max(0,min(len(edge)-2,bisect_right([p[1] for p in edge],y)-1))
    t=(y-edge[i][1])/(edge[i+1][1]-edge[i][1])
    def at(row):return (1-t)*row[i][0]+t*row[i+1][0]
    return max(0,min(1,(x-at(edge))/(at(limit)-at(edge))))*cfg['east']

def rebase():
    moved=0;trees=0
    for o in list(S.objects):
        if o.type!='MESH' or o.hide_render:continue
        group=o.users_collection[0].name
        if o.name.startswith(('东中苑地下通道','桥栏 R971606029')):
            bpy.data.objects.remove(o,do_unlink=True);continue
        if o.get('plant_asset') or o.name.startswith('Tree '):
            x,y=o.location.xy
            if x<180:continue
            z=offset(x,y)
            if not o.get('plant_asset'):
                loc=Vector((x,y))
                for rows in geo['rows'].values():
                    if any((loc-geometry.intersect_point_line(loc,Vector(a[:2]),Vector(b[:2]))[0]).length<max(a[3],b[3])+1
                           and -.1<=geometry.intersect_point_line(loc,Vector(a[:2]),Vector(b[:2]))[1]<=1.1 for a,b in seg(rows)):
                        o.hide_render=o.hide_viewport=True;o['reason']='地下通道开口';break
            if z:trees+=1
        elif group=='Buildings_East' or (group=='Facilities' and o.name.startswith('东苑')) or o.name.startswith(('MET-','WEN-','E-','桥栏 R')):
            mid=o.matrix_world@(sum((Vector(v) for v in o.bound_box),Vector())/8)
            if mid.x<260:continue
            z=cfg['east'];moved+=1
        else:continue
        if z:
            if not o.parent:o.location.z+=z
            o['grade_z']=z
    return dict(rigid=moved,trees=trees)

def quad(q,points,m):
    i=len(q.v);q.v.extend(points);q.face((i,i+1,i+2,i+3),m)

def pos(r,d,h=0):
    x,y,z,w,u,v=r
    return (x+d*u,y+d*v,z+h)

def lerp(a,b,t):return [x+(y-x)*t for x,y in zip(a,b)]
def strip(q,a,b,d,e,h,m):
    quad(q,[pos(a,d,h),pos(b,d,h),pos(b,e,h),pos(a,e,h)],m)

def crossing(name,rows):
    q=Kit();info=cfg['crossings'][name]
    for i,(a,b) in enumerate(seg(rows)):
        quad(q,[pos(a,-a[3]),pos(b,-b[3]),pos(b,b[3]),pos(a,a[3])],'basalt')
        strip(q,a,b,-.066,.066,.013,'brass')
        if i in (1,2,3,4):
            for t in [.4,.44,.48]:
                strip(q,lerp(a,b,t),lerp(a,b,t+.012),-a[3]+.45,a[3]-.45,.016,'brick')
        for s in [-1,1]:
            stepped=info.get('steps') and 1<=i<=4
            if stepped:
                # Landings followed by short flights down from the upper pedestrian path.
                n=round((a[2]-b[2])/.156)
                for j in range(n+1):
                    t0=0 if j==0 else .56+(j-1)*.44/n
                    t1=.56+j*.44/n
                    r=lerp(a,b,t0);t=lerp(a,b,t1)
                    z1=a[2]+.15+(b[2]-a[2])*j/n
                    r[2]=t[2]=z1
                    strip(q,r,t,*sorted([5*s,9.15*s]),0,'grout' if j%2 else 'titanium')
                    if j:
                        quad(q,[pos(r,5*s),pos(r,9.15*s),pos(r,9.15*s,(a[2]-b[2])/n),pos(r,5*s,(a[2]-b[2])/n)],'stone')
                    for d in [5*s,9.15*s]:
                        top=.04 if abs(d)>6 else z1
                        quad(q,[pos(r,d,-2.65),pos(t,d,-2.65),pos(t,d,top-z1+.02),pos(r,d,top-z1+.02)],'stone')
                    if j==0:
                        q.guard(pos(r,5.06*s),pos(t,5.06*s))
                    if j==n:
                        begin=lerp(a,b,.56)
                        q.guard(pos(begin,s*5.06,a[2]-begin[2]+.15),pos(t,s*5.06))
                if i in (1,4):
                    c=a if i==1 else b
                    quad(q,[pos(c,s*5,-.25),pos(c,s*9.15,-.25),pos(c,s*9.15,-c[2]+.05),pos(c,s*5,-c[2]+.05)],'stone')
                continue
            # Join the cut to the undulating terrain at the top of each sidewall.
            count=ceil(dist(a[:2],b[:2])/1.1)
            for k in range(count):
                r,t=[lerp(a,b,j/count) for j in [k,k+1]]
                left,right=[pos(c,s*c[3])for c in (r,t)]
                ta,tb=[(*p[:2],max(p[2]+.16,offset(*p[:2])+.12))for p in (left,right)]
                if i in (4,5,6) and name=='文达':
                    ta,tb=[(*p[:2],max(p[2]+.15,.09+cfg['east']*max(0,min(1,(p[0]-345)/8)))) for p in (left,right)]
                quad(q,[left,right,tb,ta],'stone' if k%5 else 'grout')
                if min(ta[2]-left[2],tb[2]-right[2])>1.9:
                    quad(q,[pos(c,s*(c[3]-.02),h) for c,h in [(r,1.24),(t,1.24),(t,1.49),(r,1.49)]],'indigo')
                if abs(offset(*left[:2]))<.02 and left[2]<-1 and i<4:
                    q.guard(ta,tb)
    o=finish(q,name+'地下通道 · 纵坡与挡墙')
    o['poi']=info['poi'];o['profile']='ref/3.png' if name=='文畅' else 'ref/2d153e53255a574de1da6ec02ce5f404.png'
    return min(r[2] for r in rows)

def street():
    q=Kit()
    for a,b in seg(geo['street']):
        if a[1]<-90 or a[1]>315:continue
        x,y=Vector(a);v=Vector(b)-Vector(a);length=v.length;u=v.normalized();n=Vector((-u.y,u.x))
        def p(t,d,h):return (*(Vector(a)+u*t+n*d),h)
        for s in (-1,1):
            q.beam(p(0,5.55*s,.094),p(length,5.55*s,.094),.14,'chalk',.018)
            q.beam(p(0,6.2*s,.25),p(length,6.2*s,.25),.36,'stone',.32)
            for j in range(ceil(length/5)):
                t=j*length/ceil(length/5)
                q.box(*p(t,6.2*s,.08),.47,.47,1.48,'stone')
                q.box(*p(t,6.2*s,1.56),.55,.55,.09,'grout')
            q.guard(p(0,6.2*s,.42),p(length,6.2*s,.42),1,1.25,3)
        for t in range(0,int(length)-3,7):
            q.beam(p(t,0,.1),p(t+3,0,.1),.14,'chalk',.018)
    finish(q,'盘城新街 · 路缘与两侧护栏')


def title(text,p,a,x,y,z,size,m):
    campus_detail.label(text,p,a,x,y,z,size,'garden')
    C['garden'].objects[-1].data.materials[0]=M[m]

def nanqi():
    q=Kit();p=cfg['cafe'];a=8
    q.box(0,0,-.075,14,10,5.54,'chalk')
    q.box(0,-5.13,.04,13.85,.34,3.85,'midnight')
    for i in range(6):
        x=-5.75+2.3*i
        q.box(x,-5.36,.17,2.13,.13,3.26,'steelblue')
        q.box(x,-5.47,2.69,2.15,.11,.11,'basalt')
        q.box(x,-5.48,1.5,.09,.11,2.93,'stone')
    q.box(0,-5.28,3.51,14.23,.63,1.16,'basalt')
    q.box(0,-5.29,4.67,14.26,.63,.84,'chalk')
    q.box(7.02,0,1.5,.18,4.6,1.85,'midnight')
    q.box(7.46,0,3.36,1.12,5.1,.15,'coffee')
    for j in range(2):
        x=3.6*(-1)**j
        q.loft(rect(x,0,7.18,10.54),rect(x,0,.1,10.54),5.47,1.35,'clay')
        for i in range(23):
            y=-5.22+i*.47
            for s in [-1,1]:q.beam((x,y,6.82),(x+s*3.56,y,5.49),.058,'brick')
    for j in range(4):q.box(0,-5.81-j*.36,.015,5.6,.36,.155*(4-j),'stone')
    q.box(0,-5.46,.015,5.6,.34,.62,'stone')
    shop=finish(q,'明德楼东南 · 咖啡馆与德克士','garden',p,a)
    shop['site_id']='NQ-CAFE';shop['source']='ref/2.png'
    title('咖啡馆',p,a,-3.55,-5.64,4.11,.88,'chalk')
    title('德克士',p,a,3.55,-5.64,4.11,.9,'chalk')
    q=Kit()
    for s in (-1,1):
        q.box(s*2.1,0,-.04,.51,.59,3.63,'chalk')
        q.beam((s*2.5,0,3.42),(0,0,4.18),.27,'chalk',.54)
    q.box(0,0,3.09,5,.56,.62,'chalk')
    finish(q,'南气园 · 入口牌坊','garden',(277,194.2),a)
    title('南气园',(277,194.2),a,0,-.34,3.42,.57,'brick')
    q=Kit()
    for z,w,h in [(-.08,3.6,.32),(.24,2.7,.22),(.46,1.98,1.62),(2.08,2.24,.18)]:
        q.box(0,0,z,w,w,h,'midnight')
    q.loft(rect(0,0,1.19,.8),rect(0,0,1.73,.77),2.26,.74,'coffee')
    q.loft(rect(0,0,1.73,.77),rect(0,0,.52,.48),3,.26,'coffee')
    q.round(0,0,3.26,.25,.21,'coffee')
    q.round(0,-.09,3.47,.29,.6,'coffee',.415,10)
    q.round(0,-.09,4.07,.415,.22,'walnut',.21,10)
    q.loft(rect(0,-.46,.14,.18),rect(0,-.41,.07,.14),3.68,.22,'coffee')
    o=finish(q,'罗漠雕像 · 胸像与基座示意','garden',cfg['bust'],a)
    o['poi']=549
    title('罗漠',cfg['bust'],a,0,-1.03,1.72,.41,'brass')
    # Stone walk patterns on the outer approach.
    q=Kit()
    for j in range(14):
        x=267.8+j*.45
        q.box(x,211,.014,.16,22,.009,'stone')
    finish(q,'南气园 · 条石铺地','garden')

def oufang():
    q=Kit()
    path=[(111.3,247),(115,248),(116,243.8),(121,244.8),(120.3,248.9),
          (124.2,249.6),(123.5,253.7),(127.5,254.45),(127,257.6),(133,258.65)]
    for a,b in seg(path):
        start=Vector(a);v=Vector(b)-start;n=Vector((-v.y,v.x)).normalized()
        count=ceil(v.length/.31)
        for j in range(count):
            pt=start+v*((j+.5)/count)
            d=v*(.493/count)
            q.prism([tuple(pt+n*s+d*r) for s,r in [(-1,-1),(-1,1),(1,1),(1,-1)]],.47,.2,'walnut')
        for s in (-1,1):
            u=start+n*s*.94
            q.guard((*u,.67),(*(u+v),.67),.87,1.5,2)
            q.round(*u,-.18,.13,.85,'coffee')
    q.box(133,259,.43,5.2,5.2,.24,'coffee')
    for x in (-1.96,1.96):
        for y in (-1.96,1.96):
            q.round(133+x,259+y,-.3,.135,4.14,'walnut')
    for y in (-2,2):q.guard((131,259+y,.67),(135,259+y,.67),.83)
    q.guard((135,257,.67),(135,261,.67),.83)
    # Curved hip roof with swept corners and a finial.
    def roof(t,u,k):
        x,y=[(u,-1),(1,u),(-u,1),(-1,-u)][k]
        return (133+3.36*x*t,259+3.36*y*t,5.73-2.04*t*(2-t)+.51*t*t*abs(u)**3)
    for k in range(4):
        for i in range(6):
            t=.025+.975*i/6;end=.025+.975*(i+1)/6
            for j in range(12):
                a=j/6-1;b=a+1/6
                quad(q,[roof(t,a,k),roof(end,a,k),roof(end,b,k),roof(t,b,k)],'clay')
            q.beam(roof(t,-1,k),roof(end,-1,k),.14,'warm')
    q.round(133,259,5.55,.24,.76,'brass',.04)
    for j in range(5):
        q.box(145+(j%2)*1.36,249+j//2*1.47,-.12,1.32,1.31,.56,'stone')
    q.round(145.74,250.37,.44,.76,1.9,'titanium',.32,6)
    q.round(145.6,250.38,2.34,.41,.53,'stone',.23,5)
    bank=read(R/'data/campus/environment.json')['areas']['Pool']
    for i,(a,b) in enumerate(seg(bank,True)):
        q.beam((*a,.065),(*b,.065),.28,'stone',.19)
        if i in (2,3,4,6,7,10):q.guard((*a,.14),(*b,.14),.96)
    for i in range(3):
        q.box(110.85+.17*i,247,.016, .19,2.14,.215*(i+1),'walnut')
    o=finish(q,'藕舫园 · 折桥水亭、岸栏与景石','garden');o['poi']=342
    q=Kit()
    for i in range(7):
        for y in (-1.15,1.15):q.box(i*3.8,y,-.08,.19,.19,3.35,'coffee')
    for y in (-1.15,1.15):q.box(11.4,y,3.27,23.3,.19,.25,'walnut')
    for j in range(40):q.box(-.3+j*.6,0,3.52,.15,3.74,.17,'walnut')
    finish(q,'藕舫园 · 南岸花架','garden',(121,231.7),9)

def apply():
    for k,label in [('garden','南气园与藕舫园'),('grade','盘城新街与下穿通道')]:
        C[k]=bpy.data.collections.new('中苑 · '+label);S.collection.children.link(C[k])
    info=rebase()
    info['low_points']={n:crossing(n,r) for n,r in geo['rows'].items()}
    street()
    campus_detail.font=bpy.data.fonts.load('C:/Windows/Fonts/simhei.ttf')
    nanqi();oufang()
    bpy.data.fonts.remove(campus_detail.font)
    return info

