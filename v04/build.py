"""Apply a local, independent detail layer to the saved V0.3 scene."""
import bpy,bmesh,json,sys,math
sys.dont_write_bytecode=True
from math import *
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D.parent/s) for s in ['scripts','pilot']]
from model import C,M,S
from parts import Detail,rect
def read(path):return json.loads(path.read_bytes())
assert S.get('notice','').startswith('V0.3')
manual=read(D/'manual.json')
assert manual['1316148870']['basketball'] is False and manual['1316148870']['keep_outline']
assert manual['LIB-SOUTH']['feature']=='鼎' and not manual['LIB-SOUTH']['flagpoles']
V=D.parent/'v03/data'
E=read(V/'environment.json')
roads={r['id']:r for r in read(V/'roads.json')}
P=read(D.parent/'pilot/solids.json')
M.update({m.name:m for m in bpy.data.materials})
for name,rgb in dict(Bronze=(.114,.151,.139),Patina=(.207,.258,.226),Granite=(.156,.168,.19),Path=(.48,.44,.39),Rail=(.24,.28,.29),Brick=(.46,.215,.16),Timber=(.38,.24,.15),Rescue=(.74,.16,.04)).items():
 m=M[name]=M['White'].copy();m.name=name;m.diffuse_color=(*rgb,1)
 m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=m.diffuse_color
groups={'Road':'道路及步行','Art':'雕塑与景观','Public':'公共设施','Entry':'建筑附件','Site':'场地','Bank':'桥岸'}
for k,n in groups.items():
 c=C[k]=bpy.data.collections.new('04 · '+n);S.collection.children.link(c)
def remove(name):
 o=S.objects[name];mesh=o.data
 bpy.data.objects.remove(o,do_unlink=True)
 if not mesh.users:bpy.data.meshes.remove(mesh)
def world(origin,a,x,y):
 c,s=cos(radians(a)),sin(radians(a))
 return (origin[0]+c*x-s*y,origin[1]+s*x+c*y)
class Kit(Detail):
 def rod(self,a,b,r,m='Rail',r2=None,n=8):
    u=Vector(a);v=Vector(b)-u;offset=len(self.v)
    self.round(0,0,0,r,v.length,m,r2,n)
    q=Vector((0,0,1)).rotation_difference(v)
    for i in range(offset,len(self.v)):self.v[i]=tuple(u+q@Vector(self.v[i]))
 def oval(self,x,y,z,rx,ry,rz,m='Bronze'):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)
    bm.verts.index_update();off=len(self.v)
    self.v.extend((x+v.co.x*rx,y+v.co.y*ry,z+v.co.z*rz) for v in bm.verts)
    for f in bm.faces:self.face([off+v.index for v in f.verts],m)
    bm.free()
 def band(self,path,r,z,m='Patina'):
    for a,b in zip(path,path[1:]):self.rod((*a,z),(*b,z),r,m)
def chain(points):return zip(points,points[1:])
def place(key,title,cat,q,x=0,y=0,a=0,conf='图面支持，年代待核',z=0):
 pos=world(origin,angle,x,y)
 obj=q.finish(key+' · '+title,cat)
 obj.location=(*pos,z);obj.rotation_euler.z=radians(angle+a)
 for name,val in dict(detail_id=key,label=title,area=zone,facility=groups[cat],reference=source,period='2024–2025 复原',confidence=conf,metric='位置、朝向与尺寸估算').items():obj[name]=val
 return obj
def setframe(p,a,area,ref):
 global origin,angle,zone,source
 origin=p;angle=a;zone=area;source=ref
def pilot(k,ref):
 setframe(P[k]['centre'],P[k]['angle'],'中苑' if k=='lib' else '东苑',ref)
def atroad(k,area,ref):
 r=roads['R'+k+'_0'];path=r['line']
 setframe(path[0],0,area,ref+' / '+r['source'])
 return [(x-origin[0],y-origin[1]) for x,y in path]
def lamp(q,x,y,side):
 q.round(x,y,0,.21,.3,'Rail')
 q.round(x,y,.3,.095,5.6,'Stone',.06)
 q.rod((x,y,5.6),(x,y+1.25*side,6.18),.055,'Stone')
 q.oval(x,y+1.32*side,6.17,.16,.4,.09,'Rail')
def ball(q,x,y):
 q.round(x,y,0,.245,.09,'Stone',.21)
 q.oval(x,y,.315,.25,.25,.25,'Stone')
def bench(q,x,y):
 for j in range(5):q.box(x,y-.22+j*.11,.43,1.84,.096,.055,'Timber')
 for j in range(3):q.box(x,y+.28+j*.04,.56+j*.14,1.84,.06,.12,'Timber')
 for dx in [-.72,.72]:
    for s in [-1,1]:q.rod((x+dx,y+s*.29,0),(x+dx,y+s*.16,.45),.04)
    q.rod((x+dx,y+.16,.41),(x+dx,y+.39,.93),.038)
    q.rod((x+dx,y-.24,.43),(x+dx,y-.24,.66),.03)
    q.rod((x+dx,y-.24,.66),(x+dx,y+.29,.66),.03)
def ding():
 q=Kit()
 # Thin flush plinth, four tapered feet and flared shoulders.
 q.box(0,0,0,2.45,1.84,.09,'Granite')
 for s in (-1,1):
    for t in (-1,1):
        x,y=.684*s,.432*t
        q.round(x,y,.09,.146,.67,'Bronze',.159,12)
        q.round(x,y,.65,.18,.51,'Bronze',.233,12)
        for z in (.18,.615,.74,.98):q.round(x,y,z,.183 if z<.74 else .215,.032,'Patina',n=12)
        q.oval(x,y+t*.16,.85,.107,.05,.13,'Patina')
 # Open vessel with inner wall and rim, bottom closed on both sides.
 loops=[(1.1,1.75,1.12),(1.19,1.85,1.2),(2.01,2.09,1.39),(2.065,2.21,1.48),(2.15,2.21,1.48),(2.15,1.91,1.19),(1.34,1.59,.96)]
 start=len(q.v)
 for z,w,d in loops:q.v.extend((x,y,z) for x,y in rect(0,0,w,d))
 q.face([start+j for j in (3,2,1,0)],'Bronze')
 for j in range(len(loops)-1):
    for i in range(4):
        u=start+j*4+i;v=start+j*4+(i+1)%4
        q.face((u,v,v+4,u+4),'Patina' if j in (0,3,4) else 'Bronze')
 q.face([start+24+i for i in range(4)],'Bronze')
 for s in (-1,1):
    x=s*1.018
    for t in (-1,1):q.box(x,.315*t,2.14,.117,.116,.39,'Bronze')
    q.box(x,0,2.53,.117,.746,.11,'Patina')
    # Simplified raised angular scrolls, no invented inscription.
    for sign in [-1,1]:
        points=[(.02,1.36),(.36,1.36),(.36,1.61),(.65,1.61),(.65,1.44),(.52,1.44),(.52,1.53)]
        for dz in (0,.31):
            ps=[(sign*u,s*(.6+(z+dz-1.19)*.116),z+dz)for u,z in points]
            for u,v in chain(ps):q.rod(u,v,.034,'Patina')
        for z in (1.29,1.69,1.97):
            q.box(.85*sign,s*(.6+(z-1.19)*.116),z-.032,.13,.086,.064,'Patina')
        q.rod((sign*.84,s*.56,1.1),(sign*1.01,s*.69,2.04),.059,'Patina')
 return q
remove('图书馆前广场')
pilot('lib','U04-2 / P175')
plaza=E['landmarks']['图书馆前广场']
setframe(plaza,angle,'中苑','U04-2 / P175')
place('LIB-SOUTH','图书馆南广场方鼎与低基座','Art',ding(),conf='现场与全景确认，纹样概化')
pilot('lib','P175 / F')
q=Kit()
for side in [-1,1]:
 for dx in [3.4,10.2]:q.box(side*dx,-54,.009,.56,55,.009,'Granite')
 for y in [-36,-52,-68,-80]:q.box(6.8*side,y,.009,6.26,.48,.009,'Granite')
place('LIB-01','南广场嵌带铺装','Road',q)
q=Kit()
for s in (-1,1):
 x=9*s
 q.box(x,-27.3,.01,2.25,2.25,.77,'Stone')
 q.round(x,-27.3,.78,.72,.28,'Granite',.51)
 q.round(x,-27.3,1.06,.48,.82,'Stone',1.22,24)
 q.round(x,-27.3,1.88,1.26,.16,'Trim',n=24)
 q.oval(x,-27.3,2.35,.85,.85,.69,'Tree')
 for j in range(14):
    a=j*pi/7
    q.rod((x+.48*cos(a),-27.3+.48*sin(a),1.09),(x+1.2*cos(a),-27.3+1.2*sin(a),1.9),.046,'Trim')
place('LIB-02','门阶两侧带肋花钵','Public',q)
q=Kit()
for s in (-1,1):
 for x in (16.35,):
    q.rod((s*x,-26.2,.17),(s*x,-20,1.76),.25,'Stone',n=6)
 for x in (3,8,13):
    q.box(x*s,-22.7,2,1.22,1.22,11.82,'Stone')
    q.box(x*s,-22.7,13.7,1.66,1.66,.45,'Trim')
place('LIB-03','门廊方柱包面与台阶边带','Entry',q)
q=Kit()
for s in (-1,1):
 q.box(s*21,-39,.01,6.8,10,.17,'Stone')
 q.box(s*21,-39,.18,6.38,9.55,.06,'Lawn')
 q.round(s*17.35,-38,.02,.087,3.2,'Rail')
 for d in (-1,1):
    q.rod((s*17.35,-38,2.7),(s*17.35+d*.45,-38,3.22),.055)
    q.oval(s*17.35+d*.45,-38,3.34,.16,.16,.24,'Trim')
place('LIB-04','入口绿池及双头庭灯','Public',q)
# West. Keep the historical ring exactly, discard the generated court mesh.
site=next(s for s in E['sports'] if s['id']=='1316148870')
remove(next(o.name for o in S.objects if o.name.endswith(' 1316148870')))
ring=site['ring']
centre=tuple(sum(v)/len(v) for v in zip(*ring))
a=degrees(atan2(ring[2][1]-ring[1][1],ring[2][0]-ring[1][0]))
setframe(centre,a,'西苑','U04-1 / 1316148870 / P510 / F')
q=Kit()
q.prism([world((0,0),-a,x-centre[0],y-centre[1]) for x,y in ring],.008,0,'Lawn')
siteobj=place('1316148870','文园北侧场地 · 绿地园路（正式用途待核）','Site',q,conf='现场排除篮球用途，航拍支持绿地')
siteobj['basketball']=False;siteobj['osm_way']='1316148870'
q=Kit()
for ps,w in [([(-19,-38),(-8,-28),(-1,-15),(4,-6),(13,3),(19,7),(26,9)],2.35),([(-20,15),(-17,5),(-8,0),(4,-6)],1.55)]:
 q.strip(ps,w,.024,'Walk')
for ps in [[(-14,-20),(-11,-9),(-13,-3),(-17,5)],[(-14,10),(-4,8),(6,10),(17,15)]]:
 for u,v in chain(ps):
    n=ceil(dist(u,v)/1.35)
    for j in range(n):q.box(*Vector(u).lerp(Vector(v),j/n),.012,.81,.65,.035,'Stone')
place('WY-01','穿园支路和间隔步石','Road',q)
q=Kit()
q.box(0,0,-.08,32,11,4.48)
q.box(0,0,4.4,32.6,11.6,.26,'Roof')
for s in [-1,1]:
 q.box(0,s*5.65,4.66,32.5,.23,.36,'Trim')
 q.box(s*16.17,0,4.66,.22,11.3,.36,'Trim')
for j in range(-3,4):
 q.box(j*4.5,-5.51,1.27,1.75,.09,1.94,'Inset')
 q.box(j*4.5,-5.59,1.22,2,.23,.12,'Stone')
place('WY-02','场地北缘单层附房（用途待核）','Site',q,0,23,conf='P510 与 F 可见屋面，年代和层数待核')
q=Kit()
for x,y,h in [(-21,-18,5.7),(-23,-6,6.5),(17,-21,6),(21,-15,7),(15,-27,5.4)]:
 q.round(x,y,0,.14,h*.7,'Bark',n=7)
 q.oval(x,y,h*.7,2.5,2.5,h*.45,'Tree')
place('WY-07','文园场地南侧乔木组团示意','Site',q)
setframe((-893.02,93.46),-3.53,'西苑','P209 / A02 / R971606043_0')
q=Kit()
for j in range(3):q.box(0,-.99+j*.21,.01,42,1.76-j*.42,.15*(j+1),'Stone')
q.box(0,-.16,.44,39,.4,3,'Inset')
q.box(0,-1,3.4,40,2.45,.35,'Stone')
for i in range(-5,6):q.box(i*3.8,-.9,.39,.32,.32,3.1,'Trim')
for i in range(-2,3):
 for j in [-2,-1,0,1,2]:q.box(i*7+j*.93,-.29,4.25,.31,.75,4.35,'Trim')
place('WY-03','服务楼南侧门阶、挑檐与竖向遮阳','Entry',q)
q=Kit()
for x in (-15,8):lamp(q,x,-8,-1)
q.box(15,-7.4,0,.105,.105,2.65,'Rail')
for s in [-1,1]:q.box(15+s*.48,-7.4,2.31,.94,.15,.24,'Inset')
place('WY-04','服务楼路灯与方向牌','Public',q)
q=Kit()
q.box(0,-5.42,-.05,46,7.44,.16,'Walk')
q.box(0,-9.14,.02,46,.21,.135,'Stone')
for i in range(9):q.box(30.0+i*.52,-18.8,.091,.3,3.5,.008,'Trim')
place('WY-05','服务楼人行道、路缘与路口斑马线','Road',q)
# Entrances. Axes use the same building-local frames as pilot/parts.py.
pilot('met','P121 / P499 / W478390591')
q=Kit()
for i in range(-2,3):
 q.box(-1+i*5,-17.1,8.91,.18,6.9,.19,'Stone')
for i in range(5):q.box(-1,-20.45+i*1.57,8.91,28.75,.17,.2,'Stone')
for s in (-1,1):
 q.rod((-1+s*11.6,-22.15,.18),(-1+s*11.6,-14,3.92),.24,'Trim',n=6)
 for j in range(7):q.oval(-1+s*12.12,-21.3+1.05*j,1.05+j*.45,.69,.77,.69,'Tree')
place('MET-01','气象楼格栅雨棚、台阶翼墙与球灌木','Entry',q)
q=Kit()
q.box(-1,-30,.01,32,15.7,.07,'Walk')
q.box(-1,-47,.011,13.2,18.4,.062,'Road')
for s in (-1,1):
 q.box(-1+s*6.7,-46.9,.02,.23,18.2,.17,'Stone')
 for dx in [1.5,4.6]:ball(q,-1+dx*s,-38.2)
place('MET-02','门前车道收口与四枚石球','Road',q)
pilot('wen','P107 / 1424946420 / 1424946421')
q=Kit()
for side in [-1,1]:
 q.rod((25.7,side*11.78,.22),(15.6,side*11.78,3.88),.29,'Stone',n=6)
 for y in (1.5,4.8):ball(q,34.3,side*y)
q.box(30.05,0,.005,8.9,22,.065,'Road')
place('WEN-01','文德楼东入口边梁、集散面及球墩','Entry',q)
q=Kit()
q.box(43.7,0,.003,18.6,11.4,.014,'Road')
for s in [-1,1]:
 q.box(44,s*5.7,.012,18.3,.22,.16,'Stone')
place('WEN-02','文德楼东入口两侧铺地与侧石','Road',q)
# Sculpture at the meteorological building, aligned to its south elevation.
remove('东苑校训广场')
setframe(E['landmarks']['东苑校训广场'],8.333,'东苑','P499 / H-TU / POI 334')
q=Kit()
q.box(0,0,.01,9,7.8,.08,'Walk')
q.box(0,0,.09,1.95,1.84,1.74,'Granite')
q.box(0,0,1.83,1.31,1.17,.2,'Bronze')
for side in [-1,1]:
 q.oval(.21*side,-.075+.08*side,2.135,.146,.295,.11)
 q.rod((.21*side,.08*side,2.16),(.17*side,-.05*side,2.86),.113,'Bronze',.145)
 q.rod((.17*side,-.05*side,2.86),(.15*side,0,3.5),.145,'Bronze',.178)
 q.rod((side*.35,0,4.2),(side*.48,.075,3.77),.14,'Bronze',.13)
 q.rod((side*.48,.075,3.77),(side*.39,-.16,3.48),.13,'Bronze',.096)
 q.oval(side*.39,-.17,3.46,.093,.095,.14)
 q.rod((side*.22,.13,4.18),(side*.39,.21,2.69),.18,'Patina',.25)
q.oval(0,0,3.47,.34,.24,.43)
q.rod((0,0,3.42),(0,0,4.18),.297,'Bronze',.368,12)
q.oval(0,0,4.166,.435,.255,.187)
q.round(0,0,4.25,.123,.23,'Bronze')
q.oval(0,-.04,4.61,.177,.202,.246)
q.oval(0,.01,4.74,.184,.187,.145,'Patina')
q.oval(0,-.235,4.6,.037,.047,.045)
q.rod((.35,.18,3.46),(.62,.22,2.74),.13,'Patina',.176)
q.rod((-.25,-.19,4.24),(.07,-.34,3.73),.048,'Patina')
place('E-334','涂长望先生雕像与方座 · 轮廓示意','Art',q,conf='校方活动与全景确认，造型估算')
q=Kit()
for i in range(48):
 if i%12 in (0,1,11):continue
 a=i*pi/24;b=a+pi/24
 q.prism([(r*cos(t),r*sin(t))for r,t in [(6,a),(15,a),(15,b),(6,b)]],0,.17,'Lawn')
 q.line((15*cos(a),15*sin(a)),(15*cos(b),15*sin(b)),.01,.23,.24,'Stone')
place('E-335','雕像广场分区花坛','Art',q)
# Railings follow the original bridge centreline. Do not narrow the pedestrian deck.
remove('桥栏 R971606039_0')
path=atroad('971606039','东苑','P496 / POI 495')
q=Kit()
for u,v in chain(path):
 # Remaining span after the two riverside footpath junctions.
 if u[0]>-12 or v[0]<-40:continue
 if u[0]>-19:
    u=Vector(u).lerp(Vector(v),(-19-u[0])/(v[0]-u[0]))
 d=Vector(v)-Vector(u);normal=Vector((-d.y,d.x)).normalized()
 for side in (-1,1):
    p=Vector(u)+normal*1.31*side;r=Vector(v)+normal*1.31*side
    count=ceil(d.length/2.35)
    for j in range(count):
        x,y=p.lerp(r,j/count)
        q.box(x,y,.07,.24,.24,1.17,'Stone')
        q.round(x,y,1.24,.154,.15,'Trim',n=8)
        if j==count-1 and v==path[-2]:q.box(*r,.07,.24,.24,1.25,'Stone')
    for z,h in [(.08,.13),(.32,.18),(.91,.15)]:q.line(p,r,z,.16,h,'Stone')
place('E-495','聚贤桥分栏石柱与镂空栏板','Bank',q)
path=atroad('1057158539','东苑','P500 / POI 501')[22:28]
q=Kit()
q.strip(path,2.39,.075,'Brick')
for u,v in chain(path):
 d=Vector(v)-Vector(u);right=Vector((d.y,-d.x)).normalized()
 for side in (-1,1):q.line(Vector(u)+right*side*1.27,Vector(v)+right*side*1.27,0,.17,.145,'Stone')
 p=Vector(u)+right*2.7;r=Vector(v)+right*2.7
 for z in (.24,.44,.64,.84,1.06):q.rod((*p,z),(*r,z),.029 if z<1 else .051)
 n=ceil(d.length/2.1)
 for i in range(n):q.round(*p.lerp(r,i/n),-.08,.066,1.18,'Stone')
q.round(*r,-.08,.066,1.18,'Stone')
place('E-501','群英河步道铺装、侧石及岸栏','Bank',q)
q=Kit()
for x,y in [path[1],path[3]]:lamp(q,x-1.85,y,-1)
place('E-502','群英河步道灯','Public',q)
# The platform is built from four concentric steps, upper deck Z=0.64.
setframe(E['landmarks']['天鹅湖音乐台'],0,'中苑','P480 / POI 346')
q=Kit()
for j in range(18):
 a,b=[radians(-166+i*7.7) for i in (j,j+1)]
 u,v=[(14.66*cos(t),14.66*sin(t)) for t in (a,b)]
 for h in [.19,.39,.59,.79,1.01]:q.rod((*u,h),(*v,h),.022 if h<1 else .041)
 q.round(*u,0,.06,1.04,'Stone')
q.round(*v,0,.06,1.04,'Stone')
place('C-346','天鹅湖音乐台临水栏杆','Bank',q,z=.64)
q=Kit();bench(q,0,0)
place('C-347','湖畔靠背座椅','Public',q,-5.7,-11.6,-26,z=.64)
q=Kit()
for j in range(24):
 u,v=[(sin(i*pi/12)*.33,0,.61+cos(i*pi/12)*.33) for i in (j,j+1)]
 q.rod(u,v,.077,'Trim' if j%6<2 else 'Rescue')
q.box(0,-.06,1.07,.46,.05,.24,'Trim')
place('C-348','栏杆救生圈与提示牌','Public',q,-1.4,-14.4,-5,z=.64)
# Grounded ramp and landing for the service block, confined to the observed curb cut.
setframe((-893.02,93.46),-3.53,'西苑','P209 / P209反向')
q=Kit()
q.box(25.5,-7.1,-.045,5,3.1,.155,'Walk')
q.box(25.5,-9.2,-.045,3.8,1.1,.155,'Walk')
for i in (-1,-2):q.v[i]=(*q.v[i][:2],.11)
for i in (-3,-4):q.v[i]=(*q.v[i][:2],.052)
ball(q,27.42,-8.4)
place('WY-06','路口缓坡与石墩','Road',q)
# Remove only procedural trees whose stems or crowns would cover the new entrances.
cleared=[]
for o in list(bpy.data.collections['Greenery'].objects):
 if not o.name.startswith('Tree'):continue
 x,y=o.location[:2]
 if (-918<x<-863 and 80<y<95) or (661<x<690 and 129<y<215 and abs((x-676)+.245*(y-140))<4):
    cleared.append(o.name);bpy.data.objects.remove(o,do_unlink=True)
S['notice']='V0.4 | 2025 场景 · 局部形态估算 | © OpenStreetMap contributors ODbL | v04/REPORT.md'
S['04_clear_procedural_trees']=json.dumps(cleared)
S.render.filepath='//v04/renders/Overview.png'
bpy.context.preferences.filepaths.save_version=0
(D/'local').mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(D/'local/candidate.blend'),compress=True)
