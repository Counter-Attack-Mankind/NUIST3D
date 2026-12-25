import bpy, collections, hashlib
from pathlib import Path
from mathutils import Vector
scene=bpy.context.scene
objects=[o for o in scene.objects if not o.hide_render and o.type=='MESH']
meshes=set(o.data for o in objects)
def stats(ms):
    return [sum(f(m) for m in ms) for f in (lambda m:len(m.vertices),lambda m:len(m.polygons),lambda m:len(m.loops)-2*len(m.polygons))]
print(hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),scene.unit_settings.scale_length)
print(collections.Counter(o.type for o in scene.objects),len(objects),len(meshes),stats(list(meshes)),stats([o.data for o in objects]))
print(collections.Counter(c.name for o in objects for c in o.users_collection))
print(collections.Counter(mod.type for o in objects for mod in o.modifiers))
print(len(bpy.data.materials),[(i.name,tuple(i.size),i.packed_file.size if i.packed_file else 0) for i in bpy.data.images])
print([(m.name,len(m.polygons),m.users) for m in sorted(meshes,key=lambda m:-len(m.polygons)*m.users)[:15]])
print([(m.name,[n.type for n in m.node_tree.nodes]) for m in bpy.data.materials if m.node_tree and any(n.type=='TEX_IMAGE' for n in m.node_tree.nodes)][:12])
for o in objects:
    if o.users_collection[0].name=='Terrain' or '图书馆' in o.name or (o.dimensions.z>10 and o.dimensions.x>150):
        print(o.name, [tuple(round(x,1) for x in o.matrix_world@Vector(o.bound_box[i])) for i in [0,6]])
for m in bpy.data.materials:
    if m.node_tree and any(n.type=='TEX_IMAGE' for n in m.node_tree.nodes):
        print(m.name,[n.image.name for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image])
