"""Additive environment pass 3. Apply to the saved env2 scene. Caller owns saving."""
from pathlib import Path
from mathutils import Vector, Matrix
import bpy, bmesh, runpy

root = Path(__file__).resolve().parents[1]
scene = bpy.context.scene
reference = 'data/environment/flora.md'


def install_ginkgo(row):
    # Import a single full-resolution tree. The model's street grate is not evidenced here.
    selected = list(bpy.context.selected_objects)
    active = bpy.context.view_layer.objects.active
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(root/'assets/central/ginkgo-tree.glb'))
    imported = set(bpy.data.objects)-before
    parts = {o.name:o for o in imported}
    assert set(parts)=={'branches','trunk','leaves','tree_grate'}
    bpy.ops.object.select_all(action='DESELECT')
    for name in ['trunk','branches','leaves']:
        parts[name].select_set(True)
    trunk = parts['trunk']
    bpy.context.view_layer.objects.active = trunk
    bpy.ops.object.join()
    mesh = trunk.data
    mesh.name = 'Tevy · Ginkgo biloba v1'
    mesh.transform(trunk.matrix_world)
    top = max(v.co.z for v in mesh.vertices)
    # Preserve the root flare slightly below grade. Normalized width follows source aspect.
    mesh.transform(Matrix.Scale(1/top,4))
    for m in mesh.materials:
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE':
                n.image.name=m.name+' color'
                if not n.image.packed_file:n.image.pack()
    assert mesh.uv_layers.active and len(mesh.loop_triangles)==22586
    for o in row:
        height = o.dimensions.z
        o.data = mesh
        o.scale = (height,)*3
        o['reference']=reference
        o['collision']=False
    for o in [trunk,parts['tree_grate']]:
        bpy.data.objects.remove(o,do_unlink=True)
    for o in selected:o.select_set(True)
    bpy.context.view_layer.objects.active=active


def install_beds(met):
    # Keep the hand-built canopy and side walls. Remove only the 14 disconnected Tree solids.
    bm=bmesh.new()
    bm.from_mesh(met.data)
    ids={v for f in bm.faces if met.data.materials[f.material_index].name=='Tree' for v in f.verts}
    assert len(ids)==14*42 and all(met.data.materials[f.material_index].name=='Tree' for v in ids for f in v.link_faces)
    bmesh.ops.delete(bm,geom=list(ids),context='VERTS')
    bm.to_mesh(met.data)
    bm.free()
    met.data.update()
    met['reference']=reference
    replace_bases(met)


def replace_bases(met):
    # Legacy stepped planting bases only. Leave the 19 full-width treads and support columns intact.
    stairs=scene.objects['W478390591 正门 · 台阶与雨棚']
    assert stairs.data.users==1
    bm=bmesh.new()
    bm.from_mesh(stairs.data)
    ids=[v for v in bm.verts if abs(abs(v.co.x+1)-12.1)<.901 and
         -22.07<v.co.y<-13.93 and v.co.z<4.01 and
         all(f.material_index==2 for f in v.link_faces)]
    assert len(ids)==18*8 and all(e.other_vert(v) in ids for v in ids for e in v.link_edges)
    bmesh.ops.delete(bm,geom=ids,context='VERTS')
    bm.to_mesh(stairs.data)
    bm.free()
    stairs.data.update()
    geo=runpy.run_path(str(root/'scripts/geometry.py'))
    geo['C']['met']=met.users_collection[0]
    shrub=bpy.data.meshes['Tevy · juniper-shrub']
    q=geo['Kit']()
    for side in [-1,1]:
        def x(offset):
            return -1+side*(11.84+offset)
        def block(left,right,start,end,base,depth,mat,sloped=True):
            first=len(q.v)
            q.box(x((left+right)/2),(start+end)/2,base,right-left,end-start,depth,mat)
            for k in range(first,len(q.v)):
                u,v,h=q.v[k]
                if sloped or h>base:
                    h+=(v+22.14)*3/7
                q.v[k]=(u,v,h)
        # Notch the outside wall for the 640 mm canopy support.
        q.box(x(1.265),-19.70,-.07,.91,.70,.11,'中苑 · stone')
        for a,b,width in [(-22.14,-20.05,1.72),(-20.05,-19.35,.81),(-19.35,-14.1,1.72)]:
            block(0,width,a,b,-.07,.52,'中苑 · stone',False)
            block(.12,width-.14,max(a,-22),min(b,-14.24),.45,.025,'中苑 · coffee')
            block(width-.14,width,a,b,.45,.16,'中苑 · chalk')
        block(0,.12,-22.14,-14.1,.45,.16,'中苑 · chalk')
        for y in [-22.14,-14.24]:
            block(.12,1.58,y,y+.14,.45,.16,'中苑 · chalk')
        # Lower planting at the foot, a clipped row above, and a narrow gap at the pier.
        def plant(u,y,w,d,h,angle):
            o=bpy.data.objects.new('MET · 花池绿植',shrub)
            met.users_collection[0].objects.link(o)
            o.location=met.matrix_world@Vector((x(u),y,.435+(y+22.14)*3/7))
            o.rotation_euler.z=met.rotation_euler.z+side*angle
            o.scale=(w,d,h)
            o['collision']=False
            o['reference']=reference
        for i,y in enumerate([-21.72,-21.22,-20.72,-20.27]):
            for u in [.46,1.18]:
                plant(u,y,1.14,.92,.38+.045*i,(u-.8)*.45)
        plant(.37,-19.72,.98,1.22,.77,0)
        for j,(y,h) in enumerate([(-18.91,1.07),(-17.96,1.18),(-16.93,1.12),(-15.89,1.17),(-14.87,1.04)]):
            plant(.83,y,2.08,1.94,h,(j%3-1)*.19)
    bed=q.finish('MET · 南阶双侧花池','met')
    bed.matrix_world=met.matrix_world.copy()
    bed['reference']=reference
    bed['collision']=True
    assert not bed.data.validate()


def close_cheeks():
    """Follow the existing hexagonal coping underside down to the stair foundation."""
    if scene.get('met_cheeks'):return
    met=next(o for o in scene.objects if o.name.startswith('MET-01 '))
    geo=runpy.run_path(str(root/'scripts/geometry.py'))
    geo['C']['met']=met.users_collection[0]
    q=geo['Kit']()
    mat='中苑 · stone'
    for sign in [-1,1]:
        # The sloping coping has two bottom edges and a bevel on each side.
        def point(offset,y):
            return (-1+sign*offset,y)
        def underside(offset,y):
            pair=sorted((v.co for v in met.data.vertices
                         if abs(sign*(v.co.x+1)-offset)<.002 and v.co.z<4.2),
                        key=lambda v:v.y)
            lo=min((v for v in pair if v.y<-20),key=lambda v:v.z)
            hi=min((v for v in pair if v.y>-16),key=lambda v:v.z)
            return lo.z+(hi.z-lo.z)*(y-lo.y)/(hi.y-lo.y)
        k=len(q.v)
        for y in [-22.06,-14.10]:
            for u in [11,11.36,11.48,11.72,11.84]:
                q.v.append((*point(u,y),underside(max(11.36,u),y)))
            q.v.extend([(*point(u,y),-.07) for u in (11.84,11)])
        for j in [0,4,5,6]:
            a=k+j
            b=k+(j+1)%7
            q.face((a,b,b+7,a+7),mat)
        # Do not duplicate the three contact surfaces shared with the coping.
        for i in [k,k+7]:
            q.face(tuple(range(i,i+7)),mat)
    obj=q.finish('MET · 南阶翼墙填芯','met')
    obj.matrix_world=met.matrix_world.copy()
    obj['collision']=True
    obj['reference']=reference
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(obj.data)
    bm.free()
    assert not obj.data.validate()
    scene['met_cheeks']=True


def install():
    if scene.get('flora_patch')=='env3':return
    assert scene.get('river_patch')=='P496-P500' and bpy.context.mode=='OBJECT'
    row=[o for o in scene.objects if o.get('plant11')=='银杏']
    beds=[o for o in scene.objects if o.get('plant11')=='花坛' and o.name.startswith('东苑 · 花坛')]
    met=next(o for o in scene.objects if o.name.startswith('MET-01 '))
    assert len(row)==30 and all(o.data.name=='银杏 · 秋色阔叶代理' for o in row)
    assert len(beds)==25 and all(o.data.name.startswith('花坛原型') for o in beds)
    assert met.data.users==1
    install_ginkgo(row)
    install_beds(met)
    for o in beds:
        o['parked_env3']=True
        o.hide_render=o.hide_viewport=True
    scene['flora_patch']='env3'
    bpy.context.view_layer.update()
    print('env3',len(row),len(beds))

install()
close_cheeks()
