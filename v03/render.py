"""Verify saved scene. Render campus or isolated comparison plates."""
from pathlib import Path
import bpy,bmesh,sys,json,time
from math import *
from mathutils import Vector
here=Path(__file__).resolve().parent
out=here/'renders';out.mkdir(exist_ok=True)
temp=here/'local';temp.mkdir(exist_ok=True)
s=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if 'windows' in args:
 out=out/'windows';out.mkdir(exist_ok=True)
rows=json.loads((here/'data/buildings.json').read_bytes())
items={b['id']:b for b in rows if b['active']}
objs=list(s.objects)
parents={o['id']:o for o in objs if 'id' in o}
gates=[o for o in objs if 'id_gate' in o]
assert set(items)==set(parents) and len(parents)==sum('id' in o for o in objs)
assert len(gates)==9 and not bpy.data.libraries
stats=dict(version=bpy.app.version_string,objects=len(objs),unique_faces=sum(len(m.polygons) for m in bpy.data.meshes),scene_faces=sum(len(o.data.polygons) for o in objs if o.type=='MESH'),size=Path(bpy.data.filepath).stat().st_size,building_count=len(items),meshes={},invalid=[],render_s={})
ground={}
for k,o in parents.items():
 b=items[k];faces=0;low=100;high=-1;bad=zero=0;ground[k]=[]
 assert dist(o.location[:2],b['centre'])<.001 and o['name']==b['name']
 assert o['levels_est']==b['levels_est'] and abs(o['height_m']-b['height_m'])<.001
 assert o['source']==b['model_source'] and dist(o['wgs84'],b['wgs84'])<1e-5
 for obj in [o,*o.children_recursive]:
    bm=bmesh.new();bm.from_mesh(obj.data);bm.transform(obj.matrix_world)
    bad+=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
    zero+=sum(f.calc_area()<1e-7 for f in bm.faces)
    for f in bm.faces:
        if all(v.co.z<.001 for v in f.verts) and abs(f.normal.z)>.99:
            ground[k].append([[round(v.co.x,4),round(v.co.y,4)] for v in f.verts])
    faces+=len(bm.faces)
    low=min(low,min(v.co.z for v in bm.verts))
    high=max(high,max(v.co.z for v in bm.verts));bm.free()
 if bad or zero or low>.001 or low<-.2 or not ground[k]:stats['invalid'].append([k,bad,zero,low])
 stats['meshes'][k]=dict(faces=faces,min_z=round(low,4),top_z=round(high,3),levels=o['levels_est'],body=o['height_m'])
assert parents['W1245445293']['levels_est']==19 and parents['W1245445293']['official_podium_levels']==6
assert abs(parents['W1316148869']['height_m']-20.85)<.001
(temp/'ground.json').write_text(json.dumps(ground))
road_db=json.loads((here/'data/roads.json').read_bytes())
surf={}
for o in bpy.data.collections['Roads'].objects:
 if not o.name.startswith(('R','J')) or o.type!='MESH' or 'width_m' not in o:continue
 key=o.name.split()[0]
 points=[o.matrix_world@v.co for v in o.data.vertices]
 surf[key]=[[[round(points[i].x,4),round(points[i].y,4)] for i in f.vertices] for f in o.data.polygons]
assert set(surf)=={r['id'] for r in road_db if not r['tags'].get('tunnel')}
(temp/'road_faces.json').write_text(json.dumps(surf))
stats['surface_roads']=len(surf)
stats['tunnel_clearance']=next(o['clearance_m'] for o in objs if 'clearance_m' in o)
def record():
 (out/'mesh.json' if 'windows' in args else here/'data/mesh.json').write_text(json.dumps(stats,indent=1))
print('Mesh check',stats['invalid'],stats['scene_faces'],flush=True)
assert not stats['invalid']
if 'check' in args:
 record();sys.exit(0)
s.render.engine='BLENDER_EEVEE'
if hasattr(s,'eevee'):s.eevee.taa_render_samples=16
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
def render(path,w,h):
 s.render.resolution_x=w;s.render.resolution_y=h
 s.render.filepath=str(path)+'.png'
 t=time.perf_counter();bpy.ops.render.render(write_still=True)
 stats['render_s'][path.name]=round(time.perf_counter()-t,3)
def view(target,az,el,scale):
 cam=s.camera;cam.data.type='ORTHO';cam.data.ortho_scale=scale
 a,e=radians(az),radians(el)
 cam.location=Vector(target)+2400*Vector((cos(e)*sin(a),-cos(e)*cos(a),sin(e)))
 cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
if 'plates' not in args:
 for n in ['Overview','East','Central','West','WestField','EastWalk','Library','Tunnel']:
    s.camera=s.objects[n];render(out/n,2200 if n=='Overview' else 1600,1320 if n=='Overview' else 960)
 s.camera=s.objects['Overview']
 for n,u,v,w,h in [('West',480,575,880,760),('Central',1390,738,1140,740),('East',2320,1100,1050,750)]:
    x=(u-1432)/1.3;y=(v-893)/.736
    view(((x+y)/sqrt(2),(x-y)/sqrt(2),0),45,34.47,w/1.3)
    render(out/('Map'+n),w,h)
 record()
else:
 baseline=Path(args[args.index('plates')+1]).resolve()
 assert baseline!=Path(bpy.data.filepath)
 cases=[(b['id'],parents[b['id']]) for b in rows if b['class']=='A']
 cases.extend((o.name,o) for o in gates if o.name in ['东苑东门','西苑南门','中苑南门'])
 with bpy.data.libraries.load(str(baseline),link=False) as (src,dst):
    names=[n for n in src.objects if any(n.startswith(k+' ') or n=='Storeys '+k or n==k for k,o in cases)]
    dst.objects=names.copy()
 original={}
 for n,obj in zip(names,dst.objects):
    s.collection.objects.link(obj)
    original.setdefault(next(k for k,o in cases if n.startswith(k+' ') or n=='Storeys '+k or n==k),[]).append(obj)
 for o in list(s.objects):
    if o.type=='MESH':o.hide_render=True
 bpy.ops.mesh.primitive_plane_add(size=5000,location=(0,0,-.09))
 bpy.context.object.data.materials.append(bpy.data.materials['Base'])
 s.camera=s.objects['Overview']
 for k,o in cases:
    b=items.get(k)
    i=b['index'] if b else -1
    a=b['angle_deg'] if b else 0
    az={0:a-90,2:a,5:a,75:a,80:a-90,82:a-90,120:0,-1:90 if '东' in k else 29}.get(i,a)
    z=stats['meshes'][k]['top_z'] if b else 8
    size=max(42,hypot(b['length_m'],b['width_m']) if b else 55,z*1.63)
    for mode,group in [('old',original[k]),('new',[o,*o.children_recursive])]:
        for part in group:part.hide_render=False
        for j,(angle,elev) in enumerate([(az,4),(az+90,4),(az+180,4),(az+37,37)]):
            view((*(o if b else group[0]).location[:2],z*.46),angle,elev,size*(1.42 if j==3 else 1.25))
            render(temp/f'{k}_{mode}_{j}',640,480)
        if mode=='new':
            view((*o.location[:2],z*.46),45,34.47,size*1.42)
            render(temp/f'{k}_map',640,480)
        for part in group:part.hide_render=True

