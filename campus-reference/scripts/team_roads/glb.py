"""Read the uncompressed production GLB in Blender world metres."""
from pathlib import Path
import json
import struct
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
NAV = json.loads((ROOT / 'web/src/navigation.json').read_bytes())['roads']


def groups(path):
    with Path(path).open('rb') as f:
        magic, version, length, size, kind = struct.unpack('<4sIII4s', f.read(20))
        assert (magic, version, kind) == (b'glTF', 2, b'JSON')
        doc = json.loads(f.read(size))
        start = f.tell() + 8

        def load(idx):
            a = doc['accessors'][idx]
            b = doc['bufferViews'][a['bufferView']]
            assert 'byteStride' not in b and 'sparse' not in a
            fmt = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']]
            f.seek(start + b.get('byteOffset', 0) + a.get('byteOffset', 0))
            return np.fromfile(f, fmt, a['count'] * {'SCALAR': 1, 'VEC3': 3}[a['type']])

        def world(n, parent):
            assert 'matrix' not in n
            x, y, z, w = n.get('rotation', [0, 0, 0, 1])
            transform = np.eye(4)
            transform[:3, :3] = np.array([
                [1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
                [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]) * n.get('scale', [1, 1, 1])
            transform[:3, 3] = n.get('translation', [0, 0, 0])
            matrix = parent @ transform
            yield n, matrix
            for child in n.get('children', []):
                yield from world(doc['nodes'][child], matrix)

        roots = doc['scenes'][doc.get('scene', 0)]['nodes']
        for n, matrix in (pair for i in roots for pair in world(doc['nodes'][i], np.eye(4))):
            if 'mesh' not in n:
                continue
            prims = doc['meshes'][n['mesh']]['primitives']
            for p in prims:
                m = doc['materials'][p['material']]['name']

                def triangles(p=p, matrix=matrix):
                    q = load(p['attributes']['POSITION']).reshape(-1, 3)
                    q = (q @ matrix[:3, :3].T + matrix[:3, 3])[:, [0, 2, 1]]
                    q[:, 1] *= -1
                    return q[load(p['indices']).reshape(-1, 3)]

                yield n, m, triangles
