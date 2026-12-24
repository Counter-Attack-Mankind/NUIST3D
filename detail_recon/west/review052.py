"""Post-save inspection and model-only views."""
import json,sys,bpy,bmesh
from pathlib import Path
from mathutils import Vector
from math import *
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;L=D.parent/'local/052';A=D/'data/052';S=bpy.context.scene
sys.path.insert(0,str(D))
from signature import signature
from probes import probe_entries
read=lambda p:json.loads(p.read_bytes())
keep=read(L/'protected.json')
assert all(k in S.objects and signature(S.objects[k])==v for k,v in keep.items())
assert len(set(o['id']for o in S.objects if 'id'in o))==140
assert not next(o for o in S.objects if o.get('detail_id')=='1316148870')['basketball']
assert all(S.objects[n].hide_render and S.objects[n].hide_viewport for n in read(A/'retired.json'))
samples=probe_entries(S,read,D,{f['id']:f for f in read(D/'data/features.json')['features']})
invalid=[];seen=set();floor={};trees={};radii={};zmin={};lanes={}
for o in S.objects:
 k=o.get('detail052')
 if not k:
    if 'width_m'in o and o.name.startswith(('R','J1 ')):
        v=[list(o.matrix_world@u.co)for u in o.data.vertices]
        lanes[o.name.split()[0]]=[[v[i]for i in p.vertices]for p in o.data.polygons]
    continue
 if k.startswith('T'):
    if o.data.name not in radii:radii[o.data.name]=max(v.co.xy.length for v in o.data.vertices)
    trees[k]=[list(o.location),list(o.scale),o.data.name]
 if o.data in seen:continue
 seen.add(o.data)
 bm=bmesh.new();bm.from_mesh(o.data);bm.transform(o.matrix_world);bm.normal_update()
 bad=sum(not e.is_contiguous or not e.is_manifold for e in bm.edges)
 zero=sum(f.calc_area()<1e-8 for f in bm.faces)
 if bad or zero:invalid.append([k,bad,zero])
 zmin[k]=min(v.co.z for v in bm.verts)
 for f in bm.faces:
    z=max(v.co.z for v in f.verts)
    if f.normal.z>.999 and z<.17 or k=='OLD-EXT' and f.normal.z>.999 or k.startswith('WY') and f.normal.z<-.999 and z<4:
        floor.setdefault(k,[]).append([round(z,4),[[round(v.co.x,5),round(v.co.y,5)]for v in f.verts]])
 bm.free()
deps=bpy.context.evaluated_depsgraph_get()
old=read(A/'links.json')['old'];a=radians(old['heading'])
issues=[]
def sample(x,y,z):
 u,v=old['origin'];p=Vector((u+x*cos(a)-y*sin(a),v+x*sin(a)+y*cos(a),z+2.1))
 hit,q,_,_,o,_=S.ray_cast(deps,p,Vector((0,0,-1)),distance=2.16)
 if not hit or abs(q.z-z)>.025:issues.append([x,y,z,o.name if hit else None,q.z])
for x in (-1,0,1):
 for j in range(old['count']):sample(x,(j+.5)*old['tread'],old['z']+(j+1)*old['rise'])
 for y in (15.3,16.5,17.6):sample(x,y,old['z']+48*old['rise'])
for x in (-2,-2.6,-3.4):sample(x,16.2,old['z']+48*old['rise'])
print('mesh',invalid[:10],'stair',len(issues),issues[:2],'protected',len(keep),flush=True)
# Probe the paved portion below each connector along its axis.
rays={}
for link in read(A/'links.json')['links']:
 k=link['id'];hits=[]
 for u,v in zip(link['axis'],link['axis'][1:]):
    a=Vector(u);b=Vector(v)
    for j in range(1,ceil((a-b).length)):
        p=a.lerp(b,j/ceil((a-b).length))
        hit,q,_,_,o,_=S.ray_cast(deps,Vector((*p,1.6)),Vector((0,0,-1)),distance=1.75)
        if not hit or o.get('detail052')!='WY-WALK':continue
        hit,t,_,_,o,_=S.ray_cast(deps,q+Vector((0,0,.01)),Vector((0,0,1)),distance=6)
        if hit and o.get('detail052')==k:hits.append(round(t.z-q.z,3))
 rays[k]=dict(samples=len(hits),min_m=min(hits,default=0))
print('corridors',rays,flush=True)
stats=dict(tree_radius_factors=radii,rays=rays,objects=len(S.objects),faces=sum(len(o.data.polygons)for o in S.objects if o.type=='MESH'),protected=len(keep),invalid=invalid,stair_issues=issues,entries=samples,trees=len(trees),meshes=len(seen),size=Path(bpy.data.filepath).stat().st_size)
(L/'mesh.json').write_text(json.dumps(dict(stats=stats,floor=floor,zmin=zmin,trees=trees,lanes=lanes)))
if 'render' in sys.argv:
 dest=D/'renders/052';dest.mkdir(exist_ok=True,parents=True)
 s=S.render;s.engine='BLENDER_EEVEE';s.resolution_percentage=100
 S.eevee.taa_render_samples=16
 s.image_settings.file_format='PNG'
 cam=S.camera
 def view(k,eye,target,lens=32,scale=0,size=(1560,1000)):
    s.resolution_x,s.resolution_y=size
    cam.location=eye;cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO' if scale else 'PERSP'
    cam.data.clip_start=.06;cam.data.clip_end=5000;cam.data.lens=lens
    if scale:cam.data.ortho_scale=scale
    s.filepath=str(dest/(k+'.png'));bpy.ops.render.render(write_still=True)
 view('Dorm',(-319,-318,520),(-852,94,0),scale=578)
 view('Link',(-835,110,84),(-849,154,5),47)
 view('Passage',(-838,140,1.65),(-851,161,3.8),27)
 view('Old',(-928,8,1.67),(-957,35,6.6),24)
 view('Stairs',(-954,12,1.67),(-969,27,5.3),29)
 view('Alley',(-824,22,1.67),(-771,29,2.3),25)
 view('Avenue',(-877,80,1.67),(-911,94,4.4),28)
 view('Sport',(-728,-152,1.67),(-732,-12,3.5),28)
 view('New',(-950,87,1.67),(-950,117,7),25)
 view('Service',(-877,79,1.67),(-896,95,3.1),26)
 view('West',(-813,-141,1150),(-813,-140,0),scale=1010,size=(1050,1860))
 view('Campus',(-163,-762,788),(-812,-133,0),scale=995,size=(1640,1510))
 view('Garden',(-826,98,125),(-831,150,0),28)
 view('North',(-855,99,770),(-855,100,0),scale=497,size=(1550,1550))
