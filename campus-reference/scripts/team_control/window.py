"""Controller only. Build a separate non-colliding E12 trim pass and verify it on reopen."""
import bpy,sys,hashlib
from pathlib import Path

root=Path(__file__).resolve().parents[2]
source=(root/'NUIST.blend').resolve()
target=root/'.work/evening/windowW7.blend'
actual=Path(bpy.data.filepath).resolve()
assert bpy.app.background and actual in {source,target}
assert bpy.context.scene.get('evening') and bpy.context.scene.unit_settings.scale_length==1
def strips():
    return [o for o in bpy.context.scene.objects if o.name.startswith('D10.F SF ')]
if actual==source:
    assert not target.exists() and not strips()
    with source.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()=='cdfe78f4bf9bea3e39827920a184e7845bc0cbe6196794b9b3a2c981b24e8004'
    sys.path.insert(0,str(root/'scripts/team_surfaces'))
    from reveals import apply_candidate
    apply_candidate()
    for mesh in {o.data for o in strips()}:
        uv=mesh.uv_layers.new(name='UVMap')
        for face in mesh.polygons:
            a=mesh.vertices[face.vertices[0]].co
            for loop in face.loop_indices:
                p=mesh.vertices[mesh.loops[loop].vertex_index].co
                uv.data[loop].uv=((p.xy-a.xy).length,p.z)
        mesh.update()
    target.parent.mkdir(parents=True,exist_ok=True)
    assert len(strips())==6
    assert bpy.ops.wm.save_as_mainfile(filepath=str(target),copy=True,compress=True)=={'FINISHED'}
else:
    assert len(strips())==6
    assert len({o.data for o in strips()})==4
    assert sum(len(o.data.polygons)*2 for o in strips())==2048
    for o in strips():
        assert not o['collision'] and o['estimated'] and o.data.uv_layers.active
        src=bpy.data.objects[o['surfaceSource']]
        # RNA round-trips rotations and non-uniform scales through float32.
        delta=max(((o.matrix_world @ v.co)-(src.matrix_world @ v.co)).length for v in o.data.vertices)
        print(o.name,'max world drift m',delta)
        assert delta < .00005
    print('Verified trim',len(strips()),'instances')
