"""Background only. Never save changes to the source blend."""
import bpy, json, array
from mathutils import Vector

from pathlib import Path

out = Path(__file__).resolve().parent / 'public'
out.mkdir(exist_ok=True)
scene = bpy.context.scene
assert scene.unit_settings.scale_length == 1
objects = [o for o in scene.objects if o.type == 'MESH' and not o.hide_render]
# Index only structures. Exact triangles come from the corresponding GLB node.
import hashlib, struct
def collider(o):
    if o.get('collision') is not None:
        return bool(o['collision'])
    if o.data.name.startswith(('Tevy','Kiln','秋色','银杏 · 秋色','花坛原型')):
        return False
    if o.name.startswith(('WY-07 ·','香樟路 · 下层灌木')):
        return False
    return not any(t in c.name for c in o.users_collection
                   for t in ('楼名字牌','楼名与街区字牌','道路标线'))

def index_glb():
    glb=out/'campus.glb'
    with glb.open('rb') as f:
        f.seek(12)
        size,kind=struct.unpack('<I4s',f.read(8))
        assert kind==b'JSON'
        doc=json.loads(f.read(size))
    rows=[]
    bounds=array.array('f')
    by_name={o.name:o for o in objects}
    for i,n in enumerate(doc['nodes']):
        o=by_name.get(n.get('name'))
        if o is None or 'mesh' not in n or not collider(o):continue
        x,y,z=zip(*(o.matrix_world @ Vector(p) for p in o.bound_box))
        bounds.extend([min(x),min(z),-max(y),max(x),max(z),-min(y)])
        key=o.get('id') or o.get('source_id') or o.get('poi')
        if not key and o.name.startswith(('图书馆 ·','LIB-','Library plaza')):
            key='W862952701'
        if not key and o.name.startswith('学科3号楼'):
            key='W862959367'
        rows.append([i,o.name,str(key or '')])
    (out/'campus.bin').write_bytes(bounds.tobytes())
    info=dict(version=2,source=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
              glbBytes=glb.stat().st_size,boundsHash=hashlib.sha256(bounds.tobytes()).hexdigest(),nodes=rows)
    (out/'campus.json').write_text(json.dumps(info,ensure_ascii=False),encoding='utf8')
    print('INDEX',len(rows),'GLB',len(doc['nodes']),len(doc['meshes']),len(doc['materials']),len(doc['images']))
    print('UV',sum('TEXCOORD_0' not in p['attributes'] for m in doc['meshes'] for p in m['primitives']))
    print('MAPPED WITHOUT UV',sum('TEXCOORD_0' not in p['attributes'] and 'baseColorTexture' in doc['materials'][p['material']].get('pbrMetallicRoughness',{}) for m in doc['meshes'] for p in m['primitives'] if 'material' in p))

# Replace unsupported shader chains in this unsaved process only.
for m in bpy.data.materials:
    if not m.node_tree or m.name.startswith('LIB-SOUTH · 04'): continue
    nodes = m.node_tree.nodes
    bs = next((n for n in nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not bs: continue
    # Keep glTF-ready PBR graphs, including normal, roughness, AO and metal maps.
    # Only flatten legacy procedural graphs with no explicit UV-based PBR setup.
    if m.get('gltf_ready') or (any(n.type=='TEX_IMAGE' for n in nodes)
        and not any(n.type in {'TEX_COORD','TEX_NOISE','TEX_BRICK','BUMP','HUE_SAT'} for n in nodes)):
        continue
    images = [n for n in nodes if n.type=='TEX_IMAGE' and n.image]
    links = m.node_tree.links
    for key in ('Base Color','Roughness','Normal','Alpha'):
        for link in list(bs.inputs[key].links): links.remove(link)
    if images:
        for n in images:
            for link in list(n.inputs[0].links): links.remove(link)
            rough = 'rough' in n.image.name
            links.new(n.outputs[0],bs.inputs['Roughness' if rough else 'Base Color'])
            if any(k in m.name for k in ('leaves','Leaf','needles','blossom','叶片','校标')):
                links.new(n.outputs[1],bs.inputs['Alpha'])
    elif tuple(bs.inputs['Base Color'].default_value)[:3] == (0.8,)*3:
        bs.inputs['Base Color'].default_value=m.diffuse_color

bpy.ops.export_scene.gltf(filepath=str(out/'campus.glb'),use_renderable=True,
    export_format='GLB',export_yup=True,export_animations=False,export_cameras=False,
    export_lights=False,export_vertex_color='NONE',export_gpu_instances=False)
print('GLB', (out/'campus.glb').stat().st_size)

index_glb()
