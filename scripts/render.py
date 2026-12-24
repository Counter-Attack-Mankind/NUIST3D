import bpy,sys,json,time,bmesh
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit import B,R,audit,root
from verify_mesh import road_check
road_check()
s=bpy.context.scene
objs=list(s.objects)
build=[o for o in objs if 'height_m' in o]
invalid=[]
records={b['id']:b for b in B}
max_error=0
for o in build:
    bm=bmesh.new();bm.from_mesh(o.data)
    record=records[o['id']]
    vertices=[o.matrix_world@v.co for v in bm.verts]
    base=[v for v in vertices if abs(v.z+.08)<.001]
    expected=[p for ring in [record['footprint'],*record['holes']] for p in ring]
    if len(base)!=len(expected):raise ValueError(o.name+' footprint vertex count')
    max_error=max(max_error,abs(max(v.z for v in vertices)-record['height_m']),
                  max(min(((v.x-x)**2+(v.y-y)**2)**.5 for v in base) for x,y in expected))
    if 'tower' in record:
        if not any(abs(v.z-record['podium_height_m'])<.001 for v in vertices):raise ValueError('Missing podium')
        if o['levels_est']!=19 or o['official_podium_levels']!=6:raise ValueError('Storeys')
    if not all(e.is_manifold for e in bm.edges) or abs(min((o.matrix_world@v.co).z for v in bm.verts)+.08)>.001 or bm.calc_volume(signed=True)<=0:invalid.append(o.name)
    bm.free()
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
target=root/'renders'
if 'windows' in args:target=target/'windows'
target.mkdir(parents=True,exist_ok=True)
if 'cpu' in args:
    s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.max_bounces=1;s.cycles.use_denoising=False
if 'test' in args:s.render.resolution_percentage=40
report=dict(version=bpy.app.version_string,buildings=len(build),roads=len(R),objects=len(objs),unique_mesh_faces=sum(len(m.polygons) for m in bpy.data.meshes),scene_faces=sum(len(o.data.polygons) for o in objs if o.type=='MESH'),bytes=Path(bpy.data.filepath).stat().st_size,collections={c.name:len(c.objects) for c in bpy.data.collections},invalid=invalid,engine=s.render.engine,render_seconds={})
report['max_vertex_or_height_error_m']=max_error
if max_error>.001:raise ValueError('Scene geometry does not match the database')
print(report,flush=True)
if invalid or not audit() or {o['id'] for o in build}!={b['id'] for b in B} or len(build)!=len(B):raise ValueError('Scene failed checks')
selected={o.name for o in bpy.data.collections['Cameras'].objects}.intersection(args)
for cam in bpy.data.collections['Cameras'].objects:
    if selected and cam.name not in selected:continue
    if 'test' in args and cam.name not in ('Overview','Library','EastWalk','WestField'):continue
    s.camera=cam
    s.render.filepath=str(target/(cam.name+'.png'))
    start=time.perf_counter()
    bpy.ops.render.render(write_still=True)
    report['render_seconds'][cam.name]=round(time.perf_counter()-start,2)
(target/('partial.json' if selected else 'stats.json')).write_text(json.dumps(report,indent=2),encoding='utf8')
