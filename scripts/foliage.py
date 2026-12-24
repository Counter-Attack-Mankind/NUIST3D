"""LOD extraction from the CC0 Kiln London plane GLB. No generated branches or leaves."""
import bmesh,random
from geometry import *
def extract(source,near):
    trunk=source['Trunk']
    o=trunk.copy();o.data=trunk.data.copy();S.collection.objects.link(o)
    mod=o.modifiers.new('Simplify source bark','DECIMATE')
    mod.ratio=.34 if near else .034
    deps=bpy.context.evaluated_depsgraph_get()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(deps))
    bpy.data.objects.remove(o,do_unlink=True)
    bm=bmesh.new();bm.from_mesh(me)
    me.materials.append(source['leaves_0'].data.materials[0])
    uv=bm.loops.layers.uv.verify()
    # Source GLB stores two UV triangles per leaf card. Keep deterministic subsets.
    rng=random.Random(114)
    for name in ['leaves_0','leaves_1']:
        data=source[name].data
        for start in range(0,len(data.vertices),4):
            if rng.random()>(.44 if near else .035):continue
            ids=[start+i for i in (0,1,3,2)]
            pts=[data.vertices[i].co for i in ids]
            center=sum(pts,Vector())/4
            f=bm.faces.new([bm.verts.new(center+(v-center)*(1.47 if near else 4.7))for v in pts])
            f.material_index=1
            idx=start//4*6
            for loop,j in zip(f.loops,[0,1,2,5]):loop[uv].uv=data.uv_layers.active.data[idx+j].uv
    for v in bm.verts:
        v.co.x/=3.05;v.co.y/=3.05;v.co.z/=7.47
    bm.normal_update();bm.to_mesh(me);bm.free();me.update()
    me.name='Kiln · London plane · '+('near' if near else 'far')
    return me

def plant(avenue):
    global trees,meshes
    prev=set(S.objects)
    bpy.ops.import_scene.gltf(filepath=str(R/'assets/west/tree-plane.glb'))
    imported={o.name:o for o in S.objects if o not in prev}
    meshes={d:extract(imported,d) for d in [True,False]}
    for o in imported.values():bpy.data.objects.remove(o,do_unlink=True)
    for name,color in [('PlaneLeaf',(.067,.165,.05,1)),('PlaneBark',(.26,.20,.14,1))]:
        bpy.data.materials[name].diffuse_color=color
    trees=[]
    for o in S.objects:
        if not o.users_collection or not o.users_collection[0].name.startswith('052 · T') or o.hide_render:continue
        o['species_variant']='Kiln London plane · visual proxy'
        o['asset_source']='https://kilnstudio.tools/gallery/holodeck/tree-plane/'
        o['species_verified']=False
        if o.name in avenue:
            o.scale.x*=1.38;o.scale.y*=1.38
            o['crown_reference']='real.png · estimated'
        trees.append(o)
    lod()
    return len(trees)
def lod(eye=None):
    for o in trees:
        near=dist(o.location,eye)<61 if eye else min(dist(o.location.xy,p) for p in [(-837,-190),(-745,28),(-853,7)])<23
        o.data=meshes[near]
