"""Read only. Uses the saved substrate including its existing service road cutouts."""
import bpy,json
from pathlib import Path
out=Path(__file__).resolve().parents[2]/'.work/six'
out.mkdir(exist_ok=True,parents=True)
for o in bpy.context.scene.objects:
    if o.name=='Ground':
        assert not o.data.uv_layers and not bpy.context.scene.get('west6')
        (out/'substrate.json').write_text(json.dumps([[list(o.matrix_world@v.co) for v in o.data.vertices],
            [[p.material_index,*p.vertices] for p in o.data.polygons]]))
    if o.name.startswith(('SIG-CW','NORTH ·','KERB-R1114843843','PATH-R1114843843','R1114843843','WY-WALK','West-lawn','R1114843842','WY16-17-stairs','CW-N','WY17 ·','W862959378','西苑 · 行道.19')):
        print(o.name,list(o.location),o.data.users,tuple(o.scale),len(o.data.vertices),[m.name for m in o.data.materials])
        if o.name.startswith(('KERB','PATH','R1114','NORTH','WY-WALK','West-lawn')):
            (out/(o.name.split(' ')[0]+'.json')).write_text(json.dumps([[list(o.matrix_world@v.co) for v in o.data.vertices],
                [[p.material_index,*p.vertices] for p in o.data.polygons]]))
