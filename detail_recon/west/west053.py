"""Shared local frames, QA export and helpers for the incremental West pass."""
import bpy,json,sys,bmesh
from math import *
from pathlib import Path
from mathutils import Vector,Matrix
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[1];A=D/'data/053';L=D.parent/'local/053'
A.mkdir(exist_ok=True,parents=True);L.mkdir(exist_ok=True,parents=True)
sys.path[:0]=[str(R/'scripts'),str(R/'pilot'),str(D)]
from model import S,M,C
from surface import Kit,pavement_mesh
from signature import signature
def read(p):return json.loads(p.read_bytes())
def save(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf8')
F={x['id']:x for x in read(D/'data/features.json')['features']}
B={b['id']:b for b in read(R/'v03/data/buildings.json') if b['zone']=='West' and b['active']}
links=read(D/'data/052/links.json')['links']
M.update({m.name:m for m in bpy.data.materials})
for m in list(M.values()):
 if m.name.startswith('052 '):M[m.name[4:]]=m
M['Panel']=M['Outline']=M['Trim']
def frame(p,a,x,y):
 c,s=cos(radians(a)),sin(radians(a))
 return (p[0]+x*c-y*s,p[1]+x*s+y*c)
def orient(a,b):return degrees(atan2(b[1]-a[1],b[0]-a[0]))
def col(group):
 if group not in C:
    key='053 · '+group
    C[group]=bpy.data.collections.get(key) or bpy.data.collections.new(key)
    if key not in S.collection.children:S.collection.children.link(C[group])
 return C[group]
def tag(o,k,source):
 o['west053']=k;o['evidence']=source;o['status']='estimated';return o
def add(q,k,group,p,a,source):
 col(group);o=q.finish(k,group)
 o.location=(*p,0);o.rotation_euler.z=radians(a)
 return tag(o,k,source)
def project(path):
 bpy.context.view_layer.update()
 data={};trees={};roads={};walk=[];beds={};curbs={}
 ids={r['id'] for r in read(D.parent/'local/west/audit.json')['roads']}
 for o in S.objects:
    if o.type!='MESH' or o.hide_render:continue
    k=o.get('west053','');key=o.get('detail052','');v=o.get('west_id','');n=o.name.split()[0]
    if key.startswith('T') and key[1:].isdigit():
        trees[key]=list(o.location)[:2];continue
    name=o.get('id') or o.get('building_id') or ''
    if name in B or v in ('SERVICE','OLD','NEW') or key.startswith('WY') and key!='WY-WALK' or k.startswith(('WY','CW','CC','LIN','WALL')) and 'WALK'not in k:
        dest=data.setdefault(k or key or name or v,[])
    elif n in ids:dest=roads.setdefault(n,[])
    elif key=='WY-WALK' or k=='WY-WALK':dest=walk
    elif key.startswith(('hedge','turf','Shrub')):dest=beds.setdefault(key,[])
    elif (key or v).startswith(('KERB-','PATH-')):dest=curbs.setdefault(key or v,[])
    else:continue
    points=[o.matrix_world@pt.co for pt in o.data.vertices]
    for f in o.data.polygons:
        pts=[points[i] for i in f.vertices]
        if min(t.z for t in pts)>2.35:continue
        if abs(sum(u.x*t.y-u.y*t.x for u,t in zip(pts,pts[1:]+pts[:1])))<.00003:continue
        dest.append([[round(t.x,4),round(t.y,4)]for t in pts])
 path.write_text(json.dumps(dict(parts=data,roads=roads,walk=walk,trees=trees,beds=beds,curbs=curbs)))
def store(name):
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(L/name),compress=True)
