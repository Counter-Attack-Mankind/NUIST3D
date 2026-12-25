"""Background only. Never save changes to the source blend."""
import bpy, json, array
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path

out = Path(__file__).resolve().parent / 'public'
out.mkdir(exist_ok=True)
scene = bpy.context.scene
assert scene.unit_settings.scale_length == 1
objects = [o for o in scene.objects if o.type == 'MESH' and not o.hide_render]
verts, faces, boxes = [], [], []
for o in objects:
    pts = [o.matrix_world @ Vector(p) for p in o.bound_box]
    x,y,z = [list(a) for a in zip(*pts)]
    groups = [c.name for c in o.users_collection]
    if any(g.startswith('Buildings_') for g in groups) or (
        o.dimensions.z > 6 and min(o.dimensions.xy)>6 and max(o.dimensions.xy)<160
        and o.data.users < 8 and not any(t in g for g in groups for t in ('林带','行道树','乔木','Greenery','Roads','围墙'))):
        boxes.append([round(v,3) for v in (min(x),min(z),-max(y),max(x),max(z),-min(y))])
    elif max(z)<3.5 and min(z)>-15 and max(o.dimensions.xy)>4:
        offset = len(verts)
        verts.extend(o.matrix_world @ v.co for v in o.data.vertices)
        faces.extend(tuple(offset+i for i in p.vertices) for p in o.data.polygons)
tree = BVHTree.FromPolygons(verts,faces)
grid = array.array('h')
for z in range(-550,651,2):
    for x in range(-1050,1131,2):
        hit = tree.ray_cast((x,-z,10),(0,0,-1))[0]
        grid.append(round(hit.z*100) if hit else 0)
(out/'campus.bin').write_bytes(grid.tobytes())
(out/'campus.json').write_text(json.dumps(dict(boxes=boxes,bounds=[-1050,-550,1130,650],step=2)))
print('COLLISION',len(boxes),len(grid),flush=True)

# Replace unsupported shader chains in this unsaved process only.
for m in bpy.data.materials:
    if not m.node_tree: continue
    nodes = m.node_tree.nodes
    bs = next((n for n in nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not bs: continue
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
