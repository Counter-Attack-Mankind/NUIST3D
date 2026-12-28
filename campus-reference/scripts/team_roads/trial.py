"""Blender background only. Run on a verified copy. Never saves the file."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

import bpy
import bmesh
from mathutils import Vector

SHA = 'cdfe78f4bf9bea3e39827920a184e7845bc0cbe6196794b9b3a2c981b24e8004'
BRIDGE = 'V9 bridge approach'
TARGETS = (BRIDGE, 'R586028697_0 service', 'R11 · 中苑干道 · 车道',
           'R682188152_0 service', 'Central · 草坪', '交通 · 中心黄线', '交通 · 边缘白线')


def snapshot(o):
    mesh = o.data
    assert mesh.users == 1 and len(mesh.uv_layers)<=1 and not o.modifiers, o.name
    pts = [tuple(o.matrix_world @ v.co) for v in mesh.vertices]
    selected = {}
    mesh.calc_loop_triangles()
    for p in mesh.polygons:
        x, y, z = zip(*(pts[i] for i in p.vertices))
        if min(x)<-334 and max(x)>-446 and min(y)<-105 and max(y)>-162 and max(z)>-1:
            selected[p.index] = []
    for t in mesh.loop_triangles:
        if t.polygon_index in selected:
            selected[t.polygon_index].append([pts[i] for i in t.vertices])
    return selected


def apply(o, cuts, fresh):
    m = o.data
    inv = o.matrix_world.inverted()
    before = len(m.polygons)
    bm = bmesh.new()
    bm.from_mesh(m)
    bm.faces.ensure_lookup_table()
    original = [(bm.faces[int(i)], pieces) for i, pieces in cuts.items()]
    # Interpolate UVs and custom layers while the original faces still exist.
    for source, parts in original:
        for points in parts:
            face = bm.faces.new([bm.verts.new(inv @ Vector(p)) for p in points])
            face.material_index = source.material_index
            for loop in face.loops:
                loop.copy_from_face_interp(source)
    bmesh.ops.delete(bm, geom=[f for f, _ in original], context='FACES')
    if fresh:
        slots = [s.name for s in m.materials]
        uv = bm.loops.layers.uv.active or bm.loops.layers.uv.new()
        verts = {}
        def vertex(p):
            key = tuple(p)
            if key not in verts:
                verts[key] = bm.verts.new(inv @ Vector(p))
            return verts[key]
        for material, points in fresh:
            face = bm.faces.new([vertex(p) for p in points])
            face.material_index = slots.index(material)
            face.normal_update()
            axis = max(range(3), key=lambda i: abs(face.normal[i]))
            for loop, (x, y, z) in zip(face.loops, points):
                loop[uv].uv = ((y if axis == 0 else x)/4.31, (y if axis == 2 else z)/4.31)
                for layer in (*bm.loops.layers.color.values(), *bm.loops.layers.float_color.values()):
                    loop[layer] = (1, 1, 1, 1)
                for layer in (*bm.verts.layers.color.values(), *bm.verts.layers.float_color.values()):
                    loop.vert[layer] = (1, 1, 1, 1)
    bm.normal_update()
    bm.to_mesh(m)
    bm.free()
    m.update()
    assert not m.validate(), o.name
    assert len(m.polygons) == before - len(cuts) + sum(map(len, cuts.values())) + len(fresh)
    o['w01Trial'] = 'D | R586028697_0 140-249.06 m'
    print('W01', o.name, before, len(m.polygons), 'collision', o.get('collision', 'inherit'))


def run():
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if '--preview-d' not in args:
        print('W01 unchanged. To try the D variant pass --preview-d PATH_TO_PYTHON')
        return
    path = Path(bpy.data.filepath).resolve()
    # Only a named scratch copy under .work may receive the estimated road profile.
    assert bpy.app.background and '.work' in path.parts and path.parent.name=='production'
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    scene = bpy.context.scene
    assert scene.unit_settings.scale_length == 1 and not scene.get('w01Road')
    inputs = {name: snapshot(scene.objects[name]) for name in TARGETS}
    # The R11 sidewalk is a read-only tie-in. Its top vertices already exist.
    sidewalk = 'R11 · 中苑干道 · 路缘与人行道'
    inputs[sidewalk] = snapshot(scene.objects[sidewalk])
    plan = Path(__file__).with_name('plan.py')
    exe = args[args.index('--preview-d')+1]
    raw = subprocess.run([exe, '-X', 'utf8', '-B', str(plan)], input=json.dumps(inputs).encode(),
                         stdout=subprocess.PIPE, check=True).stdout
    changes = json.loads(raw)
    for name in TARGETS:
        apply(scene.objects[name], changes['cuts'][name], changes['new'] if name == BRIDGE else [])
    scene['w01Road'] = 'D | R586028697_0 140-249.06 m'
    bpy.context.view_layer.update()


run()
