"""Apply a prepared ground plan in Blender. Does not save or switch files."""
import bpy,bmesh,hashlib,json
import numpy as np
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[1]
scene=bpy.context.scene
folder=root/'.work/ground'


def signature(o):
    mesh=o.data
    v=np.empty(len(mesh.vertices)*3,np.float32)
    mesh.vertices.foreach_get('co',v)
    mat=np.array(o.matrix_world)
    v=v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
    idx=np.empty(len(mesh.loop_triangles)*3,np.int32)
    mi=np.empty(len(mesh.loop_triangles),np.int32)
    mesh.loop_triangles.foreach_get('vertices',idx)
    mesh.loop_triangles.foreach_get('material_index',mi)
    return hashlib.sha256(v.astype('f').tobytes()+idx.tobytes()+mi.tobytes()
                          +str([m.name for m in mesh.materials]).encode()).hexdigest()


def replace_faces(o,op):
    bm=bmesh.new()
    bm.from_mesh(o.data)
    ix=o.data.materials.find(op['material'])
    assert ix>=0
    matrix=o.matrix_world
    inverse=matrix.inverted()
    def selected(f):
        if f.material_index!=ix:return False
        if op['level'] is None:return True
        points=[matrix@v.co for v in f.verts]
        if f.normal.z<.65 or max(abs(p.z-op['level']) for p in points)>.0001:return False
        if op.get('limits'):
            a,b,c,d=op['limits']
            return (max(p.x for p in points)>=a and min(p.x for p in points)<=c and
                    max(p.y for p in points)>=b and min(p.y for p in points)<=d)
        return True
    remove=[f for f in bm.faces if selected(f)]
    assert remove
    bmesh.ops.delete(bm,geom=remove,context='FACES')
    cache={}
    def vertex(p):
        key=tuple(p)
        if key not in cache:cache[key]=bm.verts.new(inverse@Vector(p))
        return cache[key]
    for tri in op['triangles']:
        face=bm.faces.new([vertex(p) for p in tri])
        face.material_index=ix
    added=set(cache.values())
    if op['level'] is None:
        # Close exposed edges to the pre-existing adjacent level, leaving flush joins open.
        bottom={'MET-02':-10.,'WEN-02':-10.08,'WY-01':.008}.get(o.name.split(' ')[0])
        if bottom is not None:
            for edge in list(bm.edges):
                if not edge.is_boundary or edge.verts[0] not in added:continue
                loop=edge.link_loops[0]
                a,b=loop.vert,loop.link_loop_next.vert
                u,v=[matrix@p.co for p in (a,b)]
                if o.name.startswith('MET-02') and abs(a.co.y-b.co.y)<.01:continue
                if o.name.startswith('WEN-02') and abs(a.co.x-b.co.x)<.01:continue
                if o.name.startswith('MET-02') and op['material']=='Road':
                    if min(a.co.y,b.co.y)<-56 and abs(a.co.y-b.co.y)<3:continue
                pts=[b,a]
                for pt in (u,v):
                    if pt.z>bottom+.0001:
                        pt.z=bottom
                        pts.append(bm.verts.new(inverse@pt))
                if len(pts)>2:bm.faces.new(pts).material_index=ix
    if o.name.startswith('R1424946421'):
        for edge in list(bm.edges):
            if not edge.is_boundary:continue
            loop=edge.link_loops[0]
            a,b=loop.vert,loop.link_loop_next.vert
            if abs(a.co.x-b.co.x)<4:continue
            bot=[bm.verts.new((pt.co.x,pt.co.y,-10.08)) for pt in [a,b]]
            bm.faces.new([b,a,*bot]).material_index=ix
    bm.normal_update()
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def curb(o):
    # Reuse the two existing side stones. Replace only their long box faces.
    bm=bmesh.new()
    bm.from_mesh(o.data)
    ix=o.data.materials.find('Stone')
    old=[f for f in bm.faces if f.material_index==ix and abs(f.calc_center_median().x+1)>6]
    assert len(old)==16,len(old)
    bmesh.ops.delete(bm,geom=old,context='FACES')
    for side in [-1,1]:
        # Splayed end heights ease the transition to flush paving.
        count=18
        length=18.2/count
        for j in range(count):
            rings=[]
            for y in [-56+j*length+.0015,-56+(j+1)*length-.0015]:
                h=.19-.084*max(0,1-min(y+56,-37.8-y)/1.5)
                cross=[(-.115,-.015),(.115,-.015),(.115,h-.018),(.097,h),(-.097,h),(-.115,h-.018)]
                rings.append([bm.verts.new((-1+side*6.7+x,y,z)) for x,z in cross])
            a,b=rings
            for row in [a,b[::-1]]+[[a[k-1],b[k-1],b[k],a[k]] for k in range(len(a))]:
                bm.faces.new(row).material_index=ix
    bm.normal_update()
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def pave(o,angle):
    mesh=o.data
    if mesh.uv_layers or mesh.users!=1:return
    uv=mesh.uv_layers.new()
    co,si=np.cos(angle),np.sin(angle)
    for face in mesh.polygons:
        material=mesh.materials[face.material_index].name
        scale={'West asphalt':2.8,'West pavement':3.1,'中苑 · 春草':4}.get(material,2.8)
        for j in face.loop_indices:
            p=o.matrix_world@mesh.vertices[mesh.loops[j].vertex_index].co
            x,y=co*p.x+si*p.y,co*p.y-si*p.x
            if abs(face.normal.z)<.65:
                x,y=(y if abs(face.normal.x)>.7 else x),p.z
            uv.data[j].uv=(x/scale,y/scale)


def apply():
    if scene.get('road_patch')=='env1':return
    assert bpy.context.mode=='OBJECT'
    plan=json.loads((folder/'plan.json').read_bytes())
    hashes=json.loads((folder/'hashes.json').read_bytes())
    for op in plan:
        o=scene.objects[op['name']]
        assert o.data.users==1 and signature(o)==op['hash'],o.name
    for op in plan:
        o=scene.objects[op['name']]
        if op.get('covered'):
            o.hide_render=True
            o.hide_viewport=True
            o['covered_by']='W478391045 / WEN-01'
        else:replace_faces(o,op)
    curb(next(o for o in scene.objects if o.name.startswith('MET-02 ·')))
    counts=0
    for name,sig in hashes.items():
        o=scene.objects.get(name)
        if not o or o.hide_render or o.data.users!=1:continue
        mats=o.data.materials
        local=name.startswith(('R1424946421_0','WEN-01 ·','WEN-02 ·','MET-02 ·','WY-01 ·','East plaza','East · 校门'))
        road='Road' in mats and o.users_collection[0].name=='Roads'
        old=any(m.name in ('West asphalt','West pavement','中苑 · 春草') for m in mats)
        if not (local or road or old):continue
        if name not in {op['name'] for op in plan} and signature(o)!=sig:
            print('Unmerged local change',name)
            continue
        for i,m in enumerate(list(mats)):
            if m.name=='Road':mats[i]=bpy.data.materials['West asphalt']
            if local and m.name=='Walk':mats[i]=bpy.data.materials['West asphalt' if name.startswith('R1424946421') else 'West pavement']
        pave(o,.14543828 if name.startswith(('MET-','East')) else o.rotation_euler.z)
        counts+=1
    scene['road_patch']='env1'
    bpy.context.view_layer.update()
    print('Ground plan applied',len(plan),counts)


def inlay():
    if scene.get('pan_inlay'):return
    assert scene.get('road_patch')=='env1' and bpy.context.mode=='OBJECT'
    plan=json.loads((folder/'inlay.json').read_bytes())
    for op in plan:
        o=scene.objects[op['name']]
        assert o.data.users==1 and signature(o)==op['hash'],o.name
    for op in plan:
        o=scene.objects[op['name']]
        replace_faces(o,op)
        if op['material']=='West asphalt':
            uv=o.data.uv_layers.active
            for f in o.data.polygons:
                if f.normal.z<.99:continue
                for i in f.loop_indices:
                    v=o.matrix_world@o.data.vertices[o.data.loops[i].vertex_index].co
                    uv.data[i].uv=(v.x/2.8,v.y/2.8)
    scene['pan_inlay']=True
    bpy.context.view_layer.update()


import sys
if '--inlay' in sys.argv:inlay()
else:apply()
