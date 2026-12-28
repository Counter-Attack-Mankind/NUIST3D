"""Run in Blender against the personal patch baseline. Read only."""
from pathlib import Path
import json, hashlib, bpy
work=Path('.work/vref')
work.mkdir(exist_ok=True,parents=True)
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='12df96ad06fb572f6063ceffe093d829de2c245fc50d75c3ae37757b702323e7'
surfaces={}
for o in bpy.context.scene.objects:
    if o.type!='MESH' or o.hide_render:continue
    if not o.name.startswith(('W862','W12454','W11148','A02','WY','Ridge-','NEW','OLD','SERVICE','CW-','West avenues','R11','R68','R97','R58','P8 road','P8 dorm','P8 field soil','W6 Forecourt','West-lawn','PATH-','KERB-','Ground','交通 ·','西苑 · 草','西苑田径','西苑篮球','西苑围墙','中西苑联围','香樟路','Lake','Garden West','LIN ·','Central · 草坪')):continue
    mesh=o.data
    vs=[tuple(o.matrix_world@v.co) for v in mesh.vertices]
    if not vs or min(p[0] for p in vs)>-380:continue
    rows=[]
    for p in mesh.polygons:
        pts=[vs[i] for i in p.vertices]
        if min(v[0] for v in pts)>-380 or max(v[1] for v in pts)<-340:continue
        rows.append([p.index,mesh.materials[p.material_index].name,pts])
    surfaces[o.name]=rows
(work/'surfaces.json').write_text(json.dumps(surfaces,separators=(',',':')))
print(len(surfaces),sum(map(len,surfaces.values())))
