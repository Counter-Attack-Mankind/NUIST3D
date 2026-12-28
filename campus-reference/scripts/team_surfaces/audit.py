"""Read-only E12 surface check. Input paths are web/public and the licensed texture subset."""
import gzip
import hashlib
import io
import json
import struct
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT if (ROOT / 'model/objects.csv').is_file() else ROOT / 'campus-reference'
LITE = REFERENCE.parent / 'campus-lite'
PUBLIC = Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'web/public'
KIT = Path(sys.argv[2]) if len(sys.argv)>2 else ROOT/'assets/realism/sources'
STAMP = json.loads((ROOT / 'data/verification-current.json').read_bytes())['sha256']
header = json.loads(gzip.decompress((LITE / 'campus.bin').read_bytes()))
lite = json.loads(header['doc'])
index = json.loads((PUBLIC / 'campus.json').read_bytes())
assert index['source'] == header['index']['source'] == STAMP
assert hashlib.sha256((PUBLIC / 'campus.bin').read_bytes()).hexdigest() == index['boundsHash']
glb = (PUBLIC / 'campus.glb').open('rb')
magic, version, size, length, tag = struct.unpack('<4sIII4s', glb.read(20))
assert (magic, version, size, tag) == (b'glTF', 2, index['glbBytes'], b'JSON')
full = json.loads(glb.read(length))


@lru_cache(maxsize=8)
def part(k):
    name, size, digest = header['parts'][k]
    assert Path(name).name == name
    raw = (LITE / name).read_bytes()
    assert len(raw) == size and hashlib.sha256(raw).hexdigest() == digest
    return gzip.decompress(raw)


def view(doc, i):
    if doc is full:
        buf = full['bufferViews'][i]
        glb.seek(28 + length + buf.get('byteOffset', 0))
        return glb.read(buf['byteLength'])
    k, start, length_bytes, *_ = header['spans'][i]
    return part(k)[start:start + length_bytes]


def floats(doc, i):
    acc = doc['accessors'][i]
    assert acc['componentType'] == 5126 and not acc.get('byteOffset')
    j = acc['bufferView']
    raw = view(doc, j)
    if doc is full:
        return np.frombuffer(raw, dtype='<f4').reshape(acc['count'], -1).astype(float)
    _, _, _, code, n, stride = header['spans'][j]
    assert code in (3, 4) and n == acc['count']
    cols = np.frombuffer(raw, dtype=np.uint8).reshape(code - 1, stride, n).astype(np.int64)
    delta = (cols << (8 * np.arange(stride))[None, :, None]).sum(axis=1)
    return np.cumsum((delta >> 1) ^ -(delta & 1), axis=1).T / (4096 if code == 4 else 2048)


def material(doc):
    mid = next(i for i, m in enumerate(doc['materials']) if m['name'] == 'NUIST_VTarmac')
    mat = doc['materials'][mid]
    pbr = mat['pbrMetallicRoughness']
    tex = [mat['normalTexture'], mat['occlusionTexture'], pbr['metallicRoughnessTexture'], pbr['baseColorTexture']]
    ids = [doc['textures'][t['index']]['source'] for t in tex]
    assert ids == [65, 66, 66, 67] and mat.get('alphaMode', 'OPAQUE') == 'OPAQUE'
    if doc is lite:
        assert mid == 103
    for i in (65, 66, 67):
        blob = view(doc, doc['images'][i]['bufferView'])
        if doc is lite:
            assert blob == (REFERENCE / 'textures' / f'{i:03}.webp').read_bytes()
        pixels = np.asarray(Image.open(io.BytesIO(blob)))
        print(i, pixels.shape, 'mean', pixels.mean((0, 1)).round(2), 'max', pixels.max((0, 1)))
        if i == 66 and doc is full:
            assert not pixels[:, :, 2].any()
    for node_id in (7551, 4525, 2930, 4560, 4572):
        name = lite['nodes'][node_id]['name']
        node = next(n for n in doc['nodes'] if n.get('name') == name)
        assert not {'translation', 'rotation', 'scale', 'matrix'}.intersection(node)
        mesh = doc['meshes'][node['mesh']]
        attrs = next(p['attributes'] for p in mesh['primitives'] if p['material'] == mid)
        assert 'NORMAL' in attrs
        xyz, uv = (floats(doc, attrs[k]) for k in ('POSITION', 'TEXCOORD_0'))
        error = np.max(np.abs(xyz[:, [0, 2]] - (uv - [0, 1]) * 4.31))
        assert error < (.00125 if doc is lite else .0001), (name, error)
        print(node_id, 'vertices', len(xyz), 'max UV error mm', round(error * 1000, 4), 'tangent', 'TANGENT' in attrs)


def strip(path, tile):
    # Same 4.31 m square with 512x512 sample centres. Never export reference pixels.
    grid = ((np.arange(512) + .5) * 4.31 / (512 * tile)) % 1
    with Image.open(path) as im:
        y = np.asarray(im.convert('L'))
        v = (grid * im.height).astype(int)
        u = (grid * im.width).astype(int)
        sample = y[np.ix_(v, u)]
    print(path.stem, tile, 'm', round(4.31 / tile, 3), 'repeats', round(sample.mean(), 2), round(sample.std(), 2))


for doc in (full, lite):
    print('GLB' if doc is full else 'lite')
    material(doc)


def check_profiles():
    from reveals import PAIRS, geometry

    total = 0
    for sample, second in PAIRS:
        node = next(n for n in full['nodes'] if n.get('name') == sample.node)
        if second:
            name = sample.node + second if second.startswith('.') else second
            assert next(n for n in full['nodes'] if n.get('name') == name)['mesh'] == node['mesh']
        slots = {full['materials'][p['material']]['name']: p for p in full['meshes'][node['mesh']]['primitives']}
        assert sample.finish in slots
        triangles = []
        for slot in (sample.glass, 'D10 frost') if sample.label == '滨江穿堂内门' else (sample.glass,):
            primitive = slots[slot]
            points = floats(full, primitive['attributes']['POSITION'])[:, [0, 2, 1]]
            points[:, 1] *= -1
            idx = full['accessors'][primitive['indices']]
            indices = np.frombuffer(view(full, idx['bufferView']), dtype={5123: '<u2', 5125: '<u4'}[idx['componentType']])
            triangles.extend(points[indices.reshape(-1, 3)])
            if slot == sample.glass:
                assert np.linalg.norm(points - sample.corner, axis=1).min() < .0002, sample.node

        # Verify both ends of every reveal touch an existing glass triangle.
        a, b, c = np.asarray(triangles).transpose(1, 0, 2)
        normal = np.cross(b - a, c - a)
        normal /= np.maximum(1e-10, np.linalg.norm(normal, axis=1)[:, None])
        vertices, faces = geometry(sample)
        verts = np.asarray(vertices)
        contacts = 0
        for j in range(0, len(vertices), 10 if sample.label == '沁园35南北窗' else 8):
            for p in verts[j:j + 2]:
                hit = np.abs(np.sum((p - a) * normal, axis=1)) < .0002
                for u, v in ((a, b), (b, c), (c, a)):
                    hit &= np.sum(np.cross(v - u, p - u) * normal, axis=1) >= -.0001
                assert hit.any(), (sample.node, p)
                contacts += 1
        for f in faces:
            a, b, c, d = verts[list(f)]
            assert np.linalg.norm(np.cross(b - a, c - a)) > 1e-7
            assert np.allclose(c - b, d - a)
        total += len(faces) * 2 * (2 if second else 1)
        print(sample.label, contacts, 'glass contacts')
    print('Candidate triangles across instances', total)


check_profiles()
glb.close()
strip(REFERENCE / 'textures/067.webp', 4.31)
for item in json.loads((KIT / 'resources.json').read_bytes()):
    name = item['path']
    if '_diff_' in name and any(k in name for k in ('asphalt', 'plaster', 'granite', 'pavement')):
        path = KIT / name
        assert item['license'] == 'CC0-1.0'
        assert hashlib.sha256(path.read_bytes()).hexdigest() == item['sha256']
        strip(path, item['tile_m'][0])
