"""Blender background build. Save only the requested candidate."""
import bpy,sys,time,json
from pathlib import Path
start=time.perf_counter()
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent/d) for d in ('scripts','pilot')]
bpy.ops.wm.read_factory_settings(use_empty=True)
from model import *
from parts import Detail,generate,rect as boxring
from studio import studio
def data(n):return json.loads((here/'data'/(n+'.json')).read_bytes())
B[:]=[b for b in data('buildings') if b['active']]
R[:]=data('roads')
E.update(data('environment'));A.clear();A.update(E['areas'])
E['custom_gates']=True
E['clear']=['East parking plaza','West plaza','Gym plaza','Observatory']
setup()
for m,v in [('Inset',.43),('Stone',.72),('Shadow',.27)]:
 mat=M[m]=M['Roof'].copy();mat.name=m
 mat.diffuse_color=(v*.96,v*.98,v,1)
 mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=mat.diffuse_color
surfaces();venues()
models=json.loads((here.parent/'pilot/solids.json').read_bytes())
def frame(p,a):
 c,s=cos(a),sin(a)
 return lambda x,y:(p[0]+x*c-y*s,p[1]+x*s+y*c)
def bounds(p,a,ring):
 co=[frame((0,0),-a)(x-p[0],y-p[1]) for x,y in ring]
 x,y,X,Y=box(co)
 return frame(p,a)((x+X)/2,(y+Y)/2),X-x,Y-y
def wall(q,ring,z,h,n,grade):
 for u,v in seg(ring,True):
    length=dist(u,v)
    if length<.12:continue
    q.line(u,v,z+h-.21,.43,.43,'Trim')
    for j in range(1,n):
        q.line(u,v,z+j*h/n-.12,.24,.19,'Stone')
    if grade=='B' and length>8:
        for j in range(n):
            q.line(Vector(u).lerp(Vector(v),.04),Vector(u).lerp(Vector(v),.96),z+(j+.32)*h/n,.072,h/n*.44,'Inset')
        for j in range(1,ceil(length/6)):
            x,y=Vector(u).lerp(Vector(v),j/ceil(length/6))
            q.box(x,y,z+.15,.36,.36,h-.15,'Trim')
    if grade=='A' and length>7:
        for j in range(n):
            q.line(u,v,z+(j+.28)*h/n,.09,.47*h/n,'Inset')
        count=ceil(length/4.5)
        for j in range(count+1):
            x,y=Vector(u).lerp(Vector(v),j/count)
            q.box(x,y,z,.54,.54,h,'Trim')
def portal(q,b):
 i=b['index'];ring=b['footprint']
 # Orient the entrance along the most prominent south or east facing wall.
 sign=1 if sum(Vector(u).cross(Vector(v)) for u,v in seg(ring,True))>0 else -1
 edges=[]
 for u,v in seg(ring,True):
    if sign<0:u,v=v,u
    d=Vector(v)-Vector(u)
    score=d.y if i in (5,75) else d.x
    edges.append((score,u,v))
 _,u,v=max(edges);a=atan2(v[1]-u[1],v[0]-u[0])
 t=frame(Vector(u).lerp(Vector(v),.5),a)
 w=min(dist(u,v)*.73,24 if i in (0,3) else 17)
 n={3:20,25:5,0:14,71:6,82:3}.get(i,8)
 for j in range(n):
    d=(n-j)*.38+1
    q.prism([t(x,y-d/2) for x,y in boxring(0,0,w,d)],-.08,.08+.16*(j+1),'Stone')
 q.line(t(-w*.5,0),t(w*.5,0),.16*n,.55,4.6,'Shadow')
 q.line(t(-w*.56,-1.9),t(w*.56,-1.9),4.6+.16*n,4.4,.46)
 for x in [-.48,.48]:
    q.round(*t(x*w,-2.9),-.08,.35,4.7+.16*n)
 if i in [3,25,82]:
    for j in range(7):
        q.box(*t(w*(j/6-.5),-.37),4.95+.16*n,.75,.75,5.2)
def detail(b):
 q=Detail();i=b['index'];p=b['centre'];r=b['footprint']
 a=radians(b['angle_deg']);h=b['height_m'];n=b['levels_est']
 c,L,D=bounds(p,a,r);t=frame(c,a)
 if i==120:
    x,y=p
    for z,rad,d,top,col in [(-.08,5,1.28,5,'Stone'),(1.2,3,25,2,'White'),(26.2,2,3.1,6,'Stone'),(29.3,6,1.8,6,'Inset'),(31.1,6.4,.9,6.4,'Trim')]:
        q.round(x,y,z,rad,d,col,top,24)
    for k in range(12):q.round(x+5.8*cos(k*pi/6),y+5.8*sin(k*pi/6),29.3,.15,1.8)
    q.sphere(x,y,37,5)
    return q
 if i==117:
    for j in range(10):
        q.prism([t(x,y) for x,y in boxring(0,-D/2+(j+.5)*D/10,L,D/10)],-.08,.08+h*(j+1)/10,'White')
    return q
 pitched=b['design']=='坡屋面' and b['footprint_m2']>.82*D*L and not b['holes']
 base=b.get('podium_height_m',h)
 if pitched:base-=2
 if i==0:base=12
 if i==45:base=4
 q.prism(r,-.08,base+.08,'White',b['holes'],'Roof')
 for ring in [r,*b['holes']]:wall(q,ring,0,base,6 if i==82 else n,b['class'])
 if i==82:
    # Two upper links close the open comb in the official oblique view.
    plan=frame(p,a-pi/2)
    for y0,y1 in [(1.3,-23.2),(48.9,23.6)]:
        for level in (2,3,4,5):
            z=level*base/6
            q.line(plan(18,y0+.25),plan(18,y1-.25),z,6.8,.48,'Trim')
            for x in (15,21):
                q.line(plan(x,y0+.25),plan(x,y1-.25),z+.48,.4,3.52,'Inset')
        q.line(plan(18,y0+.25),plan(18,y1-.25),base,7.6,.45,'Trim')
        for y in (y0-1,y1+1):
            for x in (15,21):q.box(*plan(x,y),0,1.05,1.05,base)
    for y in [-36,12]:
        q.prism([plan(x,v) for x,v in boxring(2,y,29,14)],base,.38,'Stone')
        q.prism([plan(x,v) for x,v in boxring(2,y,22,10)],base+.38,.12,'Inset')
    tow=b['tower'];q.prism(tow,base,h-base,'White',top='Roof')
    wall(q,tow,base,h-base,13,'A')
    center,W,T=bounds(p,a-pi/2,tow);u=frame(center,a-pi/2)
    for j in range(2):
        q.prism([u(x,y) for x,y in boxring(0,0,W*(.78-j*.31),T*(.53-j*.24))],h+j*1.6,1.6,'Stone')
    for j in range(5):
        q.line(u(-W*.42,(-.25+j*.11)*T),u(W*.42,(-.25+j*.11)*T),h+1.6,.27,.35)
 if i==0:
    for lo,hi,rise in [(-.5,.17,4),(.17,.5,3)]:
        for j in range(16):
            y0,y1=D*(j/16-.5),D*((j+1)/16-.5)
            z0,z1=[12.4+rise*sin(pi*k/16) for k in (j,j+1)]
            points=[t(L*x,y) for x,y in [(lo,y0),(hi,y0),(hi,y1),(lo,y1)]]
            q.prism(points,12,.4,'Stone',top='Roof' if hi==.5 else 'Trim')
            for k,z in enumerate((z0,z0,z1,z1)):q.v[-4+k]=(*points[k],z)
    for j in range(1,16):
        y=D*(j/16-.5)
        q.line(t(-.5*L,y),t(.17*L,y),12.32+4*sin(pi*j/16),.38,.26,'Stone')
    for side in [-1,1]:
        for j in range(9):
            q.box(*t(L*(j/9-.46),side*D*.496),0,1.15,1.5,12.2,'Trim')
 elif i==45:
    for j,g in enumerate(b['design_parts']):
        q.prism(g,base,h-base-j*.4,'Stone',top='Inset')
        for u,v in seg(g,True):q.line(u,v,h-j*.4,.38,.45)
 elif pitched:
    q.loft([t(x,y) for x,y in boxring(0,0,L,D)],[t(x,y) for x,y in boxring(0,0,L-D*.43,.55)],base,2,'Roof')
    q.line(t(-L*.4,0),t(L*.4,0),h-.12,.6,.3)
    for j in range(1,round(L/9)):
        for side in [-1,1]:
            q.box(*t(-L/2+j*L/round(L/9),side*(D/2-.18)),.35,.42,.46,base-.35)
 elif i==80:
    q.loft([t(x,y) for x,y in boxring(0,0,L*.68,D*.26)],[t(x,y) for x,y in boxring(0,0,L*.65,D*.2)],h,1.5,'Inset')
 elif i!=82 and b['class']!='C':
    x,y,d=b['core']
    q.box(x,y,h,d*2,d*1.8,2.35,'Stone')
    q.box(x,y,h+2.35,d*2+.4,d*1.8+.4,.28,'Trim')
    if i in (5,75,3):
        for v in r[:4]:
            q.box(*Vector(v).lerp(Vector(p),.12),h,5,5,1.4)
 if i in (5,75):
    for hole in b['holes']:
        for u,v in seg(hole,True):
            q.line(u,v,h,.95,.7,'Trim')
            q.line(u,v,h+.7,.4,.32,'Stone')
 if i==3:
    # South elevation: recessed floor glazing behind a full-height portico.
    u,v=r[1:3]
    for j in range(12):
        start,end=Vector(u).lerp(Vector(v),j/12),Vector(u).lerp(Vector(v),(j+1)/12)
        q.line(start,end,3.3,1.2,h-5.1,'Inset')
        q.box(*start,0,1.55,1.8,h,'Trim')
    q.line(u,v,h-1.8,2.1,1.92,'Trim')
 if i in (95,99,100,101,102,103):
    for j,factor in enumerate((.86,.71)):
        top=[Vector(p).lerp(Vector(x),factor) for x in r]
        q.prism(top,h+j*.9,.9,'Stone',top='Roof')
        for u,v in seg(top,True):q.line(u,v,h+.9+j*.9,.32,.24)
 if i==71:
    # Low glazed west wing spanning the open end of the U.
    u,v=r[1],r[4]
    q.line(u,v,-.08,6,5.4,'Inset');q.line(u,v,5.32,7,.55)
 if b['class']=='A' or i in (24,44,55,81,85):portal(q,b)
 return q
for b in B:
 col='Buildings_'+b['zone'];ident=b['id']
 code=next((k for k,v in models.items() if v['id']==ident),None)
 if code:
    generate(code,models[code],col)
    objects=[v for v in C[col].objects if v.get('source_id')==ident]
    o=objects[0];bpy.context.view_layer.update()
    for obj in objects[1:]:
        obj.parent=o;obj.matrix_parent_inverse=o.matrix_world.inverted()
        obj['source']=b['model_source']
 else:
    o=detail(b).finish(ident,col,b['centre'])
 o.name=ident+' · '+b['name']
 for key in ['id','name','levels_est','height_m','basis','level_basis','length_m','width_m','angle_deg','footprint_m2','model_ground_m2','wgs84','centre','zone','class','design','confidence','status']:
    o[key]=b[key]
 o['source']=b['model_source'];o['POI']=b['map']['poi'];o['source_date']=b['source_date'] or '未知'
 for k,v in (b['official'] or {}).items():
    if v is not None:o['official_'+k]=v
for name,p in E['gates'].items():
 q=Detail();east=name=='东苑东门'
 a=pi/2 if east or '西门' in name else radians(29 if '西苑南' in name or '中苑南' in name else 8)
 t=frame(p,a)
 for side in [-1,1]:
    for j in range(4 if east else 1):
        x=side*(9+j*3.25)
        for z,d,h,m in [(-.14,2.8,1,'Stone'),(.86,2,6.5-j*.8,'White'),(7.36-j*.8,2.5,.35,'Roof')]:
            q.box(*t(x,0),z,d,d,h,m)
    q.line(t(9*side,0),t(23*side,0),-.08,1.2,2.3,'Stone')
 if name=='西苑南门':
    for x in (-4,4):q.box(*t(x,0),-.08,2.5,3,3.4)
    q.line(t(-12,0),t(12,0),3.32,4,.52)
 if name=='中苑南门':
    for sign in [-1,1]:
        q.box(*t(13*sign,0),-.08,6,4,3.28)
        q.line(t(7*sign,0),t(17*sign,0),3.2,5,.5)
 if east:
    q.round(*p,-.08,3.7,1.1,'Stone');q.round(*p,1,1.4,3.1);q.sphere(*p,6,2.15)
 gate=q.finish(name,'Facilities',p);gate['source']='A + M03 估算';gate['id_gate']=name
for r in R:
 if r['tags'].get('bridge')!='yes' or r['tags']['highway']=='trunk':continue
 q=Detail()
 for u,v in seg(r['line']):
    d=(Vector(v)-Vector(u)).normalized()
    for side in [-1,1]:
        off=Vector((-d.y,d.x))*side*(r['width_m']/2+.1)
        q.line(Vector(u)+off,Vector(v)+off,.04,.25,.88,'Trim')
 q.finish('桥栏 '+r['id'],'Roads',r['line'][0])
q=Detail()
for name,step in [('East parking plaza',3),('Observatory',12)]:
 u,v,w,x=map(Vector,A[name]);count=int((x-u).length/step)
 for j in range(1,count):
    f=j/count
    q.strip([u.lerp(x,f),v.lerp(w,f)],.19,.025,'Trim')
q.finish('停车分隔与观测样地','Facilities')
for name,p in E['landmarks'].items():
 q=Detail();t=frame(p,radians(8))
 if name.startswith('天鹅湖'):
    for j in range(4):q.round(*p,-.08+.18*j,16.5-j*.55,.18,'Stone' if j%2 else 'Trim',n=36)
 elif name.startswith('东苑'):
    q.round(*p,-.08,6,.35,'Stone',n=28)
    for j in range(3):q.round(*p,.27+.4*j,3-j*.6,.4)
    q.box(*p,1.47,1.9,1.9,3.5,'Stone')
    for j in (-1,1):q.line(t(j*2,0),t(j*12,0),.01,.82,.22)
 else:
    for x in [-4,0,4]:q.round(*t(x,0),-.08,.14,12 if x else 14,'Trim',n=8)
    q.prism([t(x,y) for x,y in boxring(0,0,13,3)],-.08,.42,'Stone')
 o=q.finish(name,'Facilities',p);o['source']='M03 相对位置与尺度示意'
trees()
# Keep pedestrian platforms clear without changing the historic tree seed.
for o in list(C['Greenery'].objects):
 if o.name.startswith('Tree') and any(dist(o.location[:2],p)<r for p,r in zip(E['landmarks'].values(),[20,22,9])):
    bpy.data.objects.remove(o,do_unlink=True)
studio()
S.view_settings.look='AgX - High Contrast'
S.view_settings.exposure=.14
bpy.data.lights['Afternoon'].angle=radians(2.5)
S.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.32
for name,val in [('Roof',.57),('Inset',.34)]:
    mat=M[name];mat.diffuse_color=(val*.91,val*.96,val,1)
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=mat.diffuse_color
S['notice']='V0.3 | 2025-12-31 CST | M03 形态估读，非实测 | © OpenStreetMap contributors ODbL | v03/REPORT.md'
S.render.filepath='//v03/renders/Overview.png'
bpy.context.preferences.filepaths.save_version=0
dest=Path(sys.argv[sys.argv.index('--')+1]).resolve() if '--' in sys.argv else here/'candidate.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
print('Build seconds',time.perf_counter()-start)
