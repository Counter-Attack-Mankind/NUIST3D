"""Run after web export in background Blender, against the saved root file."""
import bpy, hashlib, json, struct
from pathlib import Path

root = Path(__file__).resolve().parents[1]
source = Path(bpy.data.filepath).resolve()
candidate = source != root/'NUIST.blend'
assert source.is_relative_to(root)
target = root/('data/verification-environment.json' if candidate else 'data/verification-current.json')
assets = root / 'web/public'
if source.parent in (root/'.work/dual',root/'.work/routes',root/'.work/evening') and bpy.context.scene.get('dualFilm'):
    target=source.with_suffix('')/'verification.json'
    assets=target.parent/'public'


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


legacy = json.loads((root/'data/verification.json').read_bytes())
index = json.loads((assets/'campus.json').read_bytes())
assert index['source'] == digest(source)
glb = assets/'campus.glb'
assert glb.stat().st_size == index['glbBytes']
with glb.open('rb') as stream:
    magic, version, size, length, kind = struct.unpack('<4s4I', stream.read(20))
    assert magic == b'glTF' and version == 2 and size == glb.stat().st_size
    doc = json.loads(stream.read(length))
bounds = (assets/'campus.bin').read_bytes()
assert hashlib.sha256(bounds).hexdigest()==index['boundsHash']
assert len(bounds) == 24*len(index['nodes'])
for j,(i,name,key) in enumerate(index['nodes']):
    assert doc['nodes'][i]['name'] == name
    assert not bpy.context.scene.objects[name].hide_render
    row = struct.unpack_from('<6f', bounds, 24*j)
    assert all(a<=b for a,b in zip(row,row[3:]))
objects = [o for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render]
meshes = {o.data for o in objects}
assert len(objects)==len(doc['nodes'])
assert all(i.packed_file for i in bpy.data.images if i.name.startswith('LIB-SOUTH · 04'))
assert any('normalTexture' in m and m['name'].startswith('LIB-SOUTH · 04') for m in doc['materials'])
missing = [doc['materials'][p['material']]['name'] for m in doc['meshes'] for p in m['primitives']
           if 'TEXCOORD_0' not in p['attributes'] and 'material' in p and
           'baseColorTexture' in doc['materials'][p['material']].get('pbrMetallicRoughness',{})]
report = dict(source=source.relative_to(root).as_posix(),sha256=index['source'],bytes=source.stat().st_size,blender=bpy.app.version_string,
    legacy={k:legacy[k] for k in ('sha256','bytes')},
    after=dict(objects=len(objects),unique=len(meshes),instances=len(objects)-len(meshes),
               faces=sum(len(o.data.polygons) for o in objects),unique_faces=sum(len(m.polygons) for m in meshes),
               triangles=sum(len(o.data.loop_triangles) for o in objects)),
    materials=len(bpy.data.materials),packed=sum(bool(i.packed_file) for i in bpy.data.images),
    glb={k:len(doc[k]) for k in ['nodes','meshes','materials','images']},
    assets={p.name:dict(bytes=p.stat().st_size,sha256=digest(p)) for p in [glb,assets/'campus.json',assets/'campus.bin']},
    colliders=len(index['nodes']),projectionFallback={n:missing.count(n) for n in sorted(set(missing))})
if index.get('meshoptBytes'):
    packed=assets/'campus.meshopt.glb'
    assert packed.stat().st_size==index['meshoptBytes']
    with packed.open('rb') as stream:
        magic,ver,length,n,kind=struct.unpack('<4s4I',stream.read(20))
        assert magic==b'glTF' and ver==2 and length==index['meshoptBytes']
        compact=json.loads(stream.read(n))
    assert 'EXT_meshopt_compression' in compact['extensionsRequired']
    for key in ['nodes','scenes','materials','meshes','accessors','images']:
        assert doc.get(key)==compact.get(key),key
    report['assets'][packed.name]=dict(bytes=length,sha256=digest(packed))
target.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(report['after'], report['projectionFallback'])
