"""Reopen the saved file, audit the delta and take local views."""
import bpy,bmesh,json,sys,time
from mathutils import Vector
from math import *
from pathlib import Path
D=Path(__file__).resolve().parent
(D/'local').mkdir(exist_ok=True)
S=bpy.context.scene
data=D.parent/'v03/data'
def read(f):return json.loads(f.read_bytes())
def write(name,value): (D/name).write_text(json.dumps(value,indent=1,ensure_ascii=False),encoding='utf8')
assert S['notice'].startswith('V0.4')
baseline=read(data/'mesh.json')
old={b['id']:b for b in read(data/'buildings.json') if b['active']}
parents=[o for o in S.objects if 'id' in o]
assert len(parents)==len(old) and set(o['id'] for o in parents)==set(old)
for o in parents:
 k=o['id'];b=old[k]
 assert dist(o.location[:2],b['centre'])<.001 and o['height_m']==b['height_m']
 assert sum(len(a.data.polygons)for a in [o,*o.children_recursive])==baseline['meshes'][k]['faces']
assert all(not o.name.startswith('桥栏 R971606039_0')for o in S.objects)
assert not bpy.data.libraries and not S.objects.get('图书馆前广场')
objects={o['detail_id']:o for o in S.objects if 'detail_id' in o}
assert len(objects)==sum('detail_id' in o for o in S.objects)
assert len([o for o in S.objects if '1316148870' in o.name])==1
site=objects['1316148870']
assert not site['basketball'] and len(site.data.vertices)==4 and len(site.data.polygons)==2
env=read(data/'environment.json')
outline=next(s['ring'] for s in env['sports'] if s['id']=='1316148870')
error=max(min(dist((site.matrix_world@v.co)[:2],p)for v in site.data.vertices)for p in outline)
assert error<.001
issues=[];db=[];feet={}
for k,o in sorted(objects.items()):
 bm=bmesh.new();bm.from_mesh(o.data)
 bad=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
 zero=sum(f.calc_area()<1e-8 for f in bm.faces)
 if zero or (bad and k not in ('1316148870','WY-01','E-501')):issues.append((k,bad,zero))
 dims=[round(v,3)for v in o.dimensions]
 bm.transform(o.matrix_world)
 low,high=[round(f(v.co.z for v in bm.verts),4)for f in (min,max)]
 feet[k]=[[list(v.co[:2])for v in f.verts] for f in bm.faces if max(v.co.z for v in f.verts)<=.14 and abs(f.normal.z)>.99]
 db.append(dict(id=k,name=o['label'],zone=o['area'],type=o['facility'],reference=o['reference'],period=o['period'],confidence=o['confidence'],metric=o['metric'],anchor_m=list(o.location),local_dimensions_m=dims,z_range_m=[low,high],angle_deg=round(degrees(o.rotation_euler.z),3),faces=len(bm.faces)))
 bm.free()
assert objects['LIB-SOUTH'].dimensions.z<3.5
write('details.json',db)
write('local/support.json',feet)
stats=dict(objects=len(S.objects),preserved_buildings=len(old),facilities=len(db),faces=sum(len(o.data.polygons)for o in S.objects if o.type=='MESH'),detail_faces=sum(d['faces']for d in db),size=Path(bpy.data.filepath).stat().st_size,invalid=issues,outline_error_m=error,cleared=json.loads(S['04_clear_procedural_trees']),seconds={})
print(stats,flush=True);write('quality.json',stats)
assert not issues
out=D/'renders'
if 'windows' in sys.argv:out=out/'windows'
out.mkdir(parents=True,exist_ok=True)
S.render.engine='BLENDER_EEVEE'
if hasattr(S,'eevee'):S.eevee.taa_render_samples=32
S.render.resolution_percentage=100;S.render.resolution_x=1350;S.render.resolution_y=900
S.render.image_settings.file_format='PNG'
cam=S.camera
def shot(name,p,eye,scale=0,lens=44):
 cam.data.type='ORTHO' if scale else 'PERSP'
 if scale:cam.data.ortho_scale=scale
 cam.data.lens=lens;cam.data.clip_start=.035
 cam.location=eye;cam.rotation_euler=(Vector(p)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
 S.render.filepath=str(out/(name+'.png'));t=time.perf_counter()
 bpy.ops.render.render(write_still=True)
 stats['seconds'][name]=round(time.perf_counter()-t,3)
def local(key,x,y,z):return objects[key].matrix_world@Vector((x,y,z))
def detail(key,name,focus,eye,scale=0,lens=44):
 shot(name,local(key,*focus),local(key,*eye),scale,lens)
if 'check' not in sys.argv:
 detail('LIB-SOUTH','Ding',(0,0,1.34),(3.8,-6.9,3.5),lens=54)
 detail('LIB-SOUTH','Library',(0,0,2.81),(1,-11,1.55),lens=27)
 detail('1316148870','Wenyuan',(0,0,1),(12,-65,115),132)
 detail('WY-03','Service',(-4,-1,3.3),(11,-12,3.4),lens=22)
 detail('E-334','Tu',(0,0,2.53),(3,-10.8,2.1),lens=45)
 detail('MET-01','Meteorology',(-1,-18,4),(9,-56,8),lens=35)
 detail('WEN-01','Wende',(20,0,6),(49,1.5,5.7),lens=26)
 detail('C-346','Lake',(-5,-12,1),(1,-6,3),lens=27)
 detail('E-495','Juxian',(-30,-.6,1),(-17,-.35,2.23),lens=30)
 detail('E-501','River',(-294,150,1),(-288.6,130,2.2),lens=28)
 shot('Overview',(0,0,0),(185,-1040,1480),2540)
 write('quality.json',stats)
