"""Cache editable source faces, identifiers and UVs. Read only. Blender background."""
import bpy, hashlib, sys, json, gzip
from pathlib import Path
from mathutils import Matrix
tag=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'base'
assert tag.isalnum()
evening='--evening' in sys.argv
base=Path('.work/evening' if evening else '.work/routes')/tag
if evening and tag=='base':
    assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='7e920fbedd04bf3df86f396bd21ffb9c488f19a29079561eb9ca4e41396fbd62'
elif tag!='base':
    assert bpy.context.scene.get('routes')
    assert Path(bpy.data.filepath).stem==tag
else:assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==json.loads((base/'data/verification-current.json').read_bytes())['sha256']
items=json.loads((base/'items.json').read_bytes())
out=base/'faces'
out.mkdir(exist_ok=True)
for obj in bpy.context.scene.objects:
    if obj.name not in items:continue
    m=obj.data
    entry=items[obj.name]
    if m.users!=1:continue
    local=evening and obj.name in {'R971606029_0 盘城新街','文达地下通道 · 纵坡与挡墙','R11 · 文德楼西 · 盘城新街护坡'}
    if not local and (max(entry['size'])<3 or (entry['size'][2]>5 and entry['size'][0]<180)):continue
    if entry['bounds'][2]>2.1 or len(m.polygons)>50000:continue
    uv=m.uv_layers.active
    verts=[tuple(obj.matrix_world@p.co) for p in m.vertices]
    if len(m.uv_layers)>1 or m.color_attributes:print('Extra',obj.name,[l.name for l in m.color_attributes])
    polys=[[p.index,p.material_index,[verts[i] for i in p.vertices],[tuple(uv.data[i].uv) for i in p.loop_indices] if uv else []] for p in m.polygons]
    with gzip.open(out/(str(entry['n'])+'.gz'),'wt',encoding='utf8',compresslevel=1) as f:
        json.dump(polys,f,separators=(',',':'))
print('Source geometry',len(list(out.glob('*.gz'))))
