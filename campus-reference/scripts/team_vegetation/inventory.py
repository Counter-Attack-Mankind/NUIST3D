"""Map E12 instance IDs to lod/geometry.ts vegetation prototypes and verify local sidecars."""
from pathlib import Path
import csv
import gzip
import hashlib
import json
import re
import struct

root = Path(__file__).resolve().parents[2]
output = root / 'data/team_vegetation'
art = root / 'web/src/vegetation'
reference = root if (root / 'model/objects.csv').is_file() else root / 'campus-reference'
model = reference / 'model'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
with gzip.open(reference.parent / 'campus-lite/campus.bin') as f:
    scene = json.loads(json.load(f)['doc'])
with (model / 'objects.csv').open(encoding='utf-8-sig') as f:
    objects = list(csv.DictReader(f))
with (model / 'meshes.csv').open(encoding='utf-8-sig') as f:
    meshes = {int(m['mesh']): m for m in csv.DictReader(f)}
materials = read(model / 'materials.json')
plant = re.compile('leaves|Leaf|needles|blossom|叶片|柳叶|柳枝|柳梢|bark|Bark|twig|bamboo_prop')
vegetation = {m['id'] for m in materials if plant.search(m['name'])}
children = {child for o in scene['nodes'] for child in o.get('children', [])}
counts = {}
assert len(objects) == len(scene['nodes'])
with (output / 'instances.csv').open('w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f, lineterminator='\n')
    writer.writerow(['node', 'model_mesh', 'origin_x_m', 'origin_y_m', 'origin_z_m'])
    for row in objects:
        i = int(row['node'])
        node = scene['nodes'][i]
        assert row['name'] == node['name']
        if not vegetation.intersection(map(int, row['materials'].split())):
            continue
        proto = int(row['mesh'])
        counts[proto] = counts.get(proto, 0) + 1
        assert i not in children and 'matrix' not in node
        writer.writerow([i, proto, *(round(v, 3) for v in node.get('translation', [0, 0, 0]))])

prototypes = []
for k, n in sorted(counts.items()):
    mesh = meshes[k]
    prototypes.append(dict(mesh=k, label=mesh['name'], count=n, triangles=int(mesh['triangles']),
                           materials=[materials[int(i)]['name'] for i in mesh['materials'].split()]))
sources = read(root / 'assets/central/sources.json')
textures = []
for name in art.joinpath('.gitignore').read_text().splitlines():
    path = art / name.lstrip('/')
    blob = path.read_bytes()
    if path.suffix == '.png':
        key = {'plane': 'plane-tree', 'ginkgo': 'ginkgo-tree', 'hazel': 'hazel-shrub'}[path.stem.split('_')[0]]
        ref = next(r for r in sources if '/' + key + '/' in r['url'])
        w, h = struct.unpack('>II', blob[16:24])
        url, source, channel = ref['url'], ref['source_sha256'], 'normal'
    else:
        w = h = 1024
        url = 'https://polyhaven.com/a/sparse_grass'
        source, channel = hashlib.sha256(blob).hexdigest(), 'baseColor'
    textures.append(dict(file=path.name, sha256=hashlib.sha256(blob).hexdigest(), bytes=len(blob),
                         width=w, height=h, channel=channel, url=url, source_sha256=source, license='CC0-1.0'))
record = dict(nodes=sum(counts.values()), prototypes=prototypes, textures=textures)
(output / 'inventory.json').write_text(json.dumps(record, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print('nodes', record['nodes'], 'prototypes', len(counts), 'bytes', sum(t['bytes'] for t in textures),
      'approxRGBA8MipMiB', sum(t['width']*t['height']*16/3 for t in textures)/2**20)
