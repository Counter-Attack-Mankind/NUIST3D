"""Reopen the saved trial and compare both variants in the exact same camera."""
from pathlib import Path
import bpy,bmesh,json
here=Path(__file__).resolve().parent
models=json.loads((here/'solids.json').read_bytes())
s=bpy.context.scene
assert Path(bpy.data.filepath).resolve()==(here/'NUIST-pilot.blend').resolve()
report={'blender':bpy.app.version_string,'blend_bytes':Path(bpy.data.filepath).stat().st_size,'models':{}}
(here/'renders').mkdir(exist_ok=True)
for key,cfg in models.items():
    s.camera=bpy.data.objects[key]
    data=report['models'][key]=dict(cfg['metrics'],ortho_m=s.camera.data.ortho_scale,camera=list(s.camera.location))
    for variant in ('Before','After'):
        for name in ('Before','After'):
            c=bpy.data.collections[name]
            c.hide_render=c.hide_viewport=name!=variant
        bpy.context.view_layer.update()
        objs=[o for o in bpy.data.collections[variant].objects if o['source_id']==cfg['id']]
        assert objs
        for o in bpy.data.collections[variant].objects:
            o.hide_render=o['source_id']!=cfg['id']
        faces=verts=tris=0;top=0
        for o in objs:
            bm=bmesh.new();bm.from_mesh(o.data)
            if variant=='After':
                assert all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
                assert bm.calc_volume(signed=True)>0,o.name
                assert not any(f.calc_area()<1e-7 for f in bm.faces),o.name
            top=max(top,max((o.matrix_world@v.co).z for v in bm.verts))
            faces+=len(bm.faces);verts+=len(bm.verts)
            tris+=sum(len(f.verts)-2 for f in bm.faces)
            bm.free()
        data[variant]=dict(objects=len(objs),faces=faces,vertices=verts,triangles=tris,top_m=round(top,2))
        if variant=='After':
            data[variant]['body_faces']=sum(len(o.data.polygons) for o in objs if not o['detail'])
        print(key,variant,data[variant],flush=True)
        for suffix in ('','-front'):
            s.camera=bpy.data.objects[key+suffix]
            s.render.filepath=str(here/'renders'/(key+suffix+'-'+variant+'.png'))
            bpy.ops.render.render(write_still=True)
(here/'results.json').write_text(json.dumps(report,indent=2),encoding='utf8')
