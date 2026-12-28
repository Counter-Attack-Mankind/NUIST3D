"""Compare an in-memory R11 replay against the final inventory before saving anything."""
import importlib
import json
from pathlib import Path
import sys

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model import ROOT, effects, prepare_routes


def compare_mesh(mesh, cache):
    arrays = (
        ('v', mesh.vertices, 'f', 3, 'co'),
        ('t', mesh.loop_triangles, 'i', 3, 'vertices'),
        ('slot', mesh.loop_triangles, 'i', 1, 'material_index'),
    )
    with np.load(cache, allow_pickle=False) as ref:
        for field, elements, dtype, width, prop in arrays:
            data = np.empty(len(elements) * width, dtype)
            elements.foreach_get(prop, data)
            if not np.array_equal(data, ref[field].ravel()):
                yield field


def check(dest):
    reference = json.loads((dest / 'items.json').read_bytes())
    objects = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.hide_render}
    differences = [(key, 'name') for key in sorted(objects.keys() ^ reference.keys())]
    seen = set()
    for key in sorted(objects.keys() & reference.keys()):
        obj = objects[key]
        entry = reference[key]
        if not np.allclose(np.array(obj.matrix_world), entry['mat'], rtol=0, atol=1e-5):
            differences.append((key, 'matrix'))
        mesh = obj.data
        if [a.name if a else '' for a in mesh.materials] != entry['mats']:
            differences.append((key, 'materials'))
        pair = mesh.name, entry['n']
        if pair not in seen:
            seen.add(pair)
            path = dest / 'geo' / f"{entry['n']}.npz"
            differences.extend((key, field) for field in compare_mesh(mesh, path))
    if len(seen) != len({row['n'] for row in reference.values()}) or len(seen) != len({obj.data.name for obj in objects.values()}):
        differences.append(('meshes', 'instance sharing'))
    print('Replay', len(effects), 'edits,', len(objects), 'objects,', len(seen), 'mesh pairs')
    if differences:
        raise RuntimeError(f'{len(differences)} differences, first 15: {differences[:15]}')
    print('Replay geometry verified')


if __name__ == '__main__':
    if not bpy.app.background:
        raise RuntimeError('Run in a separate background Blender process')
    prepare_routes()
    for module in 'binjiang flagcourt terrain south_tunnel north_tunnel reset boulevard central mingde avenue shortwalk juxian riverside estuary lagoon boardwalk park bluff junctions s8 arena friendship pan corners apron'.split():
        importlib.import_module(module).run()
        bpy.context.view_layer.update()
    check(ROOT / 'camp11')
