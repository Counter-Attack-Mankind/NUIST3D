"""Incremental patch for review (1). Start with review-eab40825.blend. No save."""
import bpy, bmesh, runpy, json
from mathutils import Matrix, Vector
from math import sin,cos,pi,hypot
from pathlib import Path
root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
assert s.get('photo26') and not s.get('review7')
g=runpy.run_path(str(root/'scripts/geometry.py'))
Kit,rect,M=g['Kit'],g['rect'],g['M']
col=bpy.data.collections.new('审核 · 07')
s.collection.children.link(col)
g['C']['review']=col
for m in bpy.data.materials:
    if m.name.startswith(('E5 · ','P6 · ')): M[m.name[5:]]=m
def find(prefix):
    return next(o for o in s.objects if not o.hide_render and o.name.startswith(prefix))
def mark(o):
    o['review7']='data/environment/review7.md'
    return o
def place(q,name,anchor,replace=False):
    t=q.finish('R7 · '+name,'review')
    assert not t.data.validate(),name
    if replace:
        anchor.data=t.data
        bpy.data.objects.remove(t,do_unlink=True)
        return mark(anchor)
    t.matrix_world=anchor.matrix_world.copy()
    t['collision']=True
    return mark(t)
# A common monotone height transform keeps the old step datum and the canopy joints.
for name in ['W478388467','P6 · 体育馆 ·']:
    o=mark(find(name))
    for v in o.data.vertices:
        v.co.z+=.29*max(0,v.co.z-2.24)
o=mark(find('P6 · 体育馆题名'))
o.location.z+=.29*(o.location.z+10-2.24)
o.scale.y*=1.16
mark(find('Gym plaza')).data.materials[0]=M['前庭拼砖']
q=Kit()
for x in [-12,-6,6,12]:
    for i in [0,6,12]:
        q.round(x,-6.12+i*.45,.16*(i+1),.044,.91,'拉丝钢',n=10)
    q.beam((x,-6.12,1.07),(x,-.27,3.15),.082,'拉丝钢')
place(q,'体育馆南阶坡扶手',find('P6 · 体育馆 ·'))
for name in ['逸夫楼 · 柱廊','P6 · 逸夫楼']:
    for v in mark(find(name)).data.vertices:
        x,y,z=v.co
        if abs(x-29)<7 and abs(y)<7 and z>33.25:
            v.co.z+=.58*(z-33.25)
# E-495 retains the original abutments, solid underside and centre axis.
def deck(x):
    r=min(1,abs(x)/10.045)
    return .08+2.04*(1-1.48*r*r+.48*r**4)
q=Kit()
xx=[-10.045+i*20.09/64 for i in range(65)]
for a,b in zip(xx,xx[1:]):
    i=len(q.v)
    for z in [-.045,1]:
        for x,y in rect((a+b)/2,0,b-a,3.64):
            q.v.append((x,y,deck(x) if z==1 else z))
    q.face((i+4,i+5,i+6,i+7),'桥面细石')
    q.face((i+3,i+2,i+1,i),'芝麻灰')
    for j in [0,2]+([3] if a==xx[0] else [])+([1] if b==xx[-1] else []):
        u=i+j;v=i+(j+1)%4
        q.face((u,v,v+4,u+4),'毛石护坡')
place(q,'缓拱',find('E-495 '),True)
q=Kit()
for y in (-1.74,1.74):
    for j in range(-8,9):
        x=1.23*j;z=deck(x)
        q.box(x,y,z-.05,.26,.26,1.17,'桥面细石')
        q.loft(rect(x,y,.29,.29),rect(x,y,.205,.205),z+1.12,.085,'桥面细石')
        q.box(x,y,z-.04,.32,.31,.2,'芝麻灰')
        if j==8: continue
        for h in [.19,.41,.93]:
            q.beam((x,y,z+h),(x+1.23,y,deck(x+1.23)+h),.165,'桥面细石',.19)
        for u in [x+.22,x+1.01]:
            q.box(u,y,deck(u)+.43,.153,.156,.462,'桥面细石')
q.box(0,-1.594,2.288,1.81,.1,.46,'桥面细石')
for h in [2.288,2.713]:q.box(0,-1.534,h,1.84,.04,.035,'芝麻灰')
place(q,'桥栏',find('聚贤桥 · 石栏'),True)
mark(find('E5 · 题字 聚贤桥')).location.z-=.552
# Cut existing faces at grade changes. No additional ground plane.
def cut(obj,planes,change):
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    for point,normal in planes:
        bmesh.ops.bisect_plane(bm,geom=[*bm.verts,*bm.edges,*bm.faces],dist=.00003,
                               plane_co=point,plane_no=normal)
    change(bm,obj)
    bm.normal_update()
    bm.to_mesh(mark(obj).data)
    bm.free()
    obj.data.update()
k=(657.221-613.472)/(403-241.791)
def west(y):return 613.472+(403-y)*k
def dike(x,y):
    d=x-west(y)
    h=min(1,(y-244)/12,(401-y)/14)
    return 1.04*max(0,h)*max(0,min(1,(d+9)/2.6,(-d-.94)/2.36),min(1,(d-22)/2.5,(30-d)/1.8))
planes=[((0,y,0),(0,1,0)) for y in (244,256,387,401)]
planes+=[((west(403)+d,403,0),(1,k,0)) for d in (-9,-6.4,-3.3,-.94,22,24.5,28.2,30)]
def slope(bm,o):
    for v in bm.verts:
        v.co.z+=dike(v.co.x,v.co.y)
    if o.name.startswith(('Campus','East · 校门','R1316175149')):
        for mat in ['地被','桥面细石']:
            if M[mat].name not in o.data.materials:o.data.materials.append(M[mat])
        for f in bm.faces:
            x,y,z=f.calc_center_median()
            d=x-west(y)
            if 244<y<401 and f.normal.z>.4:
                if 22<d<24.5:f.material_index=o.data.materials.find(M['地被'].name)
                if -.94<d<0 or 20.7<d<22:f.material_index=o.data.materials.find(M['桥面细石'].name)
for name in ['Campus589632384','East · 群英河慢行道','R1057158539_0','R1316175149_0','East · 校门、楼前','Garden East']:
    cut(find(name),planes,slope)
for o in list(s.objects):
    if o.hide_render or o.type!='MESH':continue
    x,y,z=o.location
    if dike(x,y)>0 and z<-9.5 and '平台' not in o.name:
        mark(o).location.z+=dike(x,y)
    if o.name.startswith('E5 · 西岸 · 垂枝柳'):
        o.scale*=1.2
    if o.name.startswith(('群英河 · 临水步道平台','E5 · 群英河 · 平台木栏')):
        for v in mark(o).data.vertices:
            if v.co.y<3.5:v.co.y=3.5+(v.co.y-3.5)*.57
        if not o.name.startswith('群'):continue
        q=Kit()
        for j in range(7):
            q.box(0,.49-.322*j,-.09,3.5,.322,.29+.147*j,'桥面细石')
        for side in [-1,1]:
            for j in [0,6]:
                q.box(1.82*side,.51-.322*j,.14+.15*j,.16,.18,.83,'芝麻灰')
            q.beam((1.82*side,.51,.97),(1.82*side,-1.422,1.87),.105,'芝麻灰')
        place(q,'群英河平台接坡阶梯',o)
# Horizontal bearings of the two R682188177 spans flanking the WEN access.
q=Kit()
spans=[((520.63,72.42),(516.52,94.31),-1),((525.56,73.27),(521.7,93.83),1),
       ((516.14,96.68),(512.53,122.75),-1),((520.89,98.77),(517.46,123.6),1)]
for (x,y),(u,v),sign in spans:
    length=hypot(u-x,v-y)
    dx,dy=(u-x)/length,(v-y)/length
    def pt(t,w):
        return (x+t*dx+sign*w*dy,y+t*dy-sign*w*dx)
    lo,hi=2,length-1
    if x==520.89:lo=length-3
    if x==516.14:lo=6
    q.prism([pt(lo,0),pt(hi,0),pt(hi,.17),pt(lo,.17)],-10.11,.24,'芝麻灰')
    def lift(bm,o):
        for p in bm.verts:
            a,b,z=p.co
            t=(a-x)*dx+(b-y)*dy
            w=sign*((a-x)*dy-(b-y)*dx)
            if lo-.01<t<hi+.01 and .05<w<6 and abs(z+10.08)<.006:
                p.co.z=-9.888
    cut(find('Campus589632384'),[( (*pt(t,0),0),(dx,dy,0)) for t in [lo-1.5,lo,hi,hi+1.5]]+
        [((*pt(0,w),0),(dy,-dx,0)) for w in [0,.09,5.9,8.5]],lift)
place(q,'文德楼南北路侧石',find('Campus589632384'))
# Shared tree geometry. Avoid duplicating a trunk when the two surveys overlap.
plane=find('Tree 1.460')
hazel=s.objects['图书馆前庭 · 1']
for o in list(s.objects):
    x,y,z=o.location
    if o.type!='MESH' or o.hide_render:continue
    if 487<x<530 and 69<y<128 and (o.name.startswith(('Tree ','文德楼东侧绿地'))):
        if o.name.startswith('文德楼') and abs(x-518+(y-96)*.17)<10:
            o.data=plane.data
        o.scale.x*=1.28;o.scale.y*=1.28
        if o.data==plane.data:o.scale.z=8.85
        mark(o)
    if o.name.startswith('图书馆前庭 ·') and o.dimensions.z>2:
        o.scale*=1.72
s.view_layers[0].update()
def sample(x,y,h):
    ok,p,n,i,o,m=s.ray_cast(bpy.context.evaluated_depsgraph_get(),(x,y,h),(0,0,-1))
    return (o.name,p.z) if ok else ('',0)
def plant(src,x,y,h,size,name):
    ground,z=sample(x,y,h)
    if not any(key in ground for key in ('草坪','Campus589','Garden','绿地')):return
    o=mark(bpy.data.objects.new('R7 · '+name,src.data))
    col.objects.link(o)
    o.location=(x,y,z-.015)
    o.rotation_euler.z=x+y
    o.scale=(size,)*3
    o['collision']=False
for o in list(s.objects):
    if o.get('review7') and o.type=='MESH' and o.name.startswith(('Tree ','文德楼东侧绿地')):
        x,y,z=o.location
        if sample(x,y,-9.8)[1]>-9.92:o.location.z=-9.9
wen=find('WEN-02')
for side in [-1,1]:
    for u in [36,37.5,39,43,44.5,46,50,51.5]:
        x,y,z=wen.matrix_world@Vector((u,side*6.86,0))
        plant(hazel,x,y,-9.65,.86,'文德楼坛边')
for y in [381,365,349,320,304,288,275]:
    plant(plane,west(y)-10.2,y,-8.5,9.4,'西岸上层树列')
    for offset in [0,1.3,2.6]:
        plant(hazel,west(y)-9.65,y+offset,-8.5,.78,'慢道绿带')
lib=find('W862952701 ·')
q=Kit()
for side in [-1,1]:
    for i in range(9):
        q.box(side*27.8,-37.86+i*.32,-1.49,7.25,.32,.21+.16*i,'芝麻灰')
    for u,v in [(24,-58),(34,-67),(45,-57),(51,-48),(55,-61),(29,-74),(42,-80),(55,-77)]:
        x,y,z=lib.matrix_world@Vector((side*u,v,0))
        plant(plane,x,y,.7,8.8,'图书馆环路乔木')
place(q,'图书馆两翼梯级',lib)
# Connect both flights to the existing ring by reclassifying a cut in the lawn.
for side in [-1,1]:
    def lane(u,v):return lib.matrix_world@Vector((side*u,v,0))
    a,b=lane(27.8,-38),lane(30,-53)
    t=(b-a).normalized();n=Vector((-t.y,t.x,0))
    def connect(bm,o):
        if len(o.data.materials)<2:o.data.materials.append(M['前庭拼砖'])
        for f in bm.faces:
            p=f.calc_center_median()-a
            if -.05<p.dot(t)<(b-a).length and abs(p.dot(n))<1.95 and f.normal.z>.7:
                f.material_index=1
    cut(find('Central · 图书馆前草坪'),[(a,t),(b,t),(a+n*1.95,n),(a-n*1.95,n)],connect)
# JS-E tall gable, ribbed skylight and glazed links to adjacent halls.
js=find('JS-E ·')
for v in mark(js).data.vertices:
    v.co.z+=max(0,v.co.z-6.45)*2.75
q=Kit()
for side in [-1,1]:
    for j in range(13):
        x=-7.2+j*1.2
        i=len(q.v)
        q.v.extend([(x-.57,0,14.69),(x+.57,0,14.69),(x+.57,side*9.2,9.29),(x-.57,side*9.2,9.29)])
        q.face(tuple(range(i,i+4))[::side],'sky')
        q.beam((x-.6,0,14.72),(x-.6,side*9.2,9.32),.09,'zinc')
    for d in [0,9.2]:
        q.box(0,side*d,14.67-d*.586,15.66,.15,.11,'steel')
    length=6.2
    q.box(10,side*(13.5+length/2),0,6.1,length,4.85,'pane')
    q.box(10,side*(13.5+length/2),4.85,6.5,length,.19,'slate')
    for i in range(6):q.box(13.09,side*(13.7+i*1.12),0,.12,.086,4.85,'zinc')
place(q,'见山园中馆天窗与连廊',js)
for y in [-307,-292,-277,-262,-247,-232]:
    for x in [-468,-455]:plant(plane,x,y,1,7.6,'见山园东缘')
q=Kit()
def arc(t,z,r):
    return (10+(24.46+z*.126+r)*cos(t),2-(21.86+z*.126+r)*sin(t),z)
for i in range(25):
    t=i*pi/48
    if i%4==0 and i!=12:
        q.beam(arc(t,.05,.18),arc(t,11.54,.18),.235,'暖白',.36)
    if i==24:continue
    for z in [3.55,4.49,7.55,8.46,11.53,12.59]:
        q.beam(arc(t,z,.08),arc(t+pi/48,z,.08),.122,'暖白')
    for z in [5.36,9.35]:
        q.beam(arc(t,z,.19),arc(t+pi/48,z,.19),.059,'拉丝钢')
        for j in range(6):
            a=t+pi*j/288
            q.beam(arc(a,z-.83,.19),arc(a,z,.19),.028,'拉丝钢')
place(q,'厚善园弧形挑框与栏杆',find('E5 · 厚善园 · 外倾'))
gate=find('东苑北门')
q=Kit()
for x in [-3.6,-4.47,-5.34]:
    q.box(x,2.31,0,.32,.21,4.31-.27*(x+3.6),'深铜')
    q.box(x,2.425,.19,.063,.04,3.87-.27*(x+3.6),'金字')
for z in [.18,1.12,3.34]:q.box(0,2.335,z,5.96,.146,.09,'深铜')
for i in range(15):q.box(-11.42+.38*i,.409,.01,.021,.028,2.53,'拉丝钢')
q.box(-8.72,.14,2.59,5.77,.61,.12,'深铜')
q.loft(rect(12.31,1.29,1.08,1.33),rect(13.9,1.29,.24,1.25),-.11,4.43,'芝麻灰')
q.box(14.15,1.38,-.12,4.2,1.91,.27,'芝麻灰')
place(q,'东苑北门铜饰与楔形侧翼',gate)
# The sign faces across the canal. Position approximate, independent of the northern decks.
q=Kit()
a=1.835
for j in range(8):
    t=(j-3.5)*1.62+(.52 if j>=4 else -.52)
    x,y=656.4+t*cos(a),205+t*sin(a)
    q.box(x,y,-10.12,.088,.088,.58,'朱红木栏')
place(q,'校训字支架',find('Campus589632384'))
font=bpy.data.fonts.load('C:/Windows/Fonts/simhei.ttf',check_existing=True)
for j,text in enumerate(['明德格物','立己达人']):
    curve=bpy.data.curves.new('校训','FONT')
    curve.body=text
    curve.font=font
    curve.align_x=curve.align_y='CENTER'
    curve.size=1.57
    curve.extrude=.095
    tmp=bpy.data.objects.new('校训临时',curve)
    col.objects.link(tmp)
    bpy.context.view_layer.update()
    mesh=bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp,do_unlink=True)
    bpy.data.curves.remove(curve)
    mesh.materials.append(M['朱红木栏'])
    o=mark(bpy.data.objects.new('R7 · '+text,mesh))
    col.objects.link(o)
    t=(j*2-1)*3.76
    o.location=(656.4+t*cos(a),205+t*sin(a),-8.945)
    o.rotation_euler=(pi/2,0,a)
    o['collision']=False
# Photo 23 shows the opposite railing. Keep the returns clear.
q=Kit()
bank=[(635.653,400.976),(655.026,326.751),(661.715,302.077),(675.466,253.677)]
for (x,y),(u,v) in zip(bank,bank[1:]):
    n=round(hypot(u-x,v-y)/2.55)
    for i in range(n):
        q.box(x+.19+(u-x)*i/n,y+.05+(v-y)*i/n,-9.87,.16,.16,1.02,'桥面细石')
    for j in range(8):
        z=-9.68+j*.106
        q.beam((x+.19,y+.05,z),(u+.19,v+.05,z),.035,'拉丝钢')
q.box(u+.19,v+.05,-9.87,.16,.16,1.02,'桥面细石')
place(q,'群英河东侧岸栏',find('Campus589632384'))
# Reuse the ground triangles around the existing Yangxin Rd alignment.
axis=Vector((cos(.20944),sin(.20944),0))
normal=Vector((-axis.y,axis.x,0))
center=Vector((380,446.85,0))
def forecourt(bm,o):
    o.data.materials.append(bpy.data.materials['West asphalt'])
    o.data.materials.append(M['芝麻灰'])
    for f in bm.faces:
        p=f.calc_center_median()-center
        if abs(p.dot(axis))<48 and -10<p.dot(normal)<7 and f.normal.z>.8:
            f.material_index=len(o.data.materials)-(2 if p.dot(normal)>-4 else 1)
cut(find('Ground'),[(center+axis*t,axis) for t in [-48,48]]+
    [(center+normal*t,normal) for t in [-10,-4,7]],forecourt)
# Local box projection on stonework, including the previously stretched vertical faces.
for name in ['聚贤桥 · 石栏','E-495 ','E5 · 群英河 · 贴岸','R7 · 群英河东侧','R7 · 东苑北门','R7 · 图书馆两翼']:
    obj=mark(find(name))
    me=obj.data
    uv=me.uv_layers.active or me.uv_layers.new()
    size=2.1 if '贴岸' in name else 1.65
    for f in me.polygons:
        axis=max(range(3),key=lambda i:abs(f.normal[i]))
        for j in f.loop_indices:
            p=me.vertices[me.loops[j].vertex_index].co
            uv.data[j].uv=tuple(p[i]/size for i in range(3) if i!=axis)
    me.update()
# Near-coincident intersections round to the same float32 coordinate.
for name in ['Ground','Campus589632384','East · 校门、楼前与庭院']:
    me=s.objects[name].data
    bm=bmesh.new()
    bm.from_mesh(me)
    tiny=[e for e in bm.edges if e.calc_length()<1e-6]
    bmesh.ops.dissolve_degenerate(bm,edges=tiny,dist=1e-6)
    bm.to_mesh(me)
    bm.free()
    me.update()
    assert all(f.area>1e-10 for f in me.polygons),name
s['review7']='review (1)'
bpy.context.view_layer.update()
