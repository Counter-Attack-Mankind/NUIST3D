"""Attach the computed visibility to a copy with unchanged topology. Export in the active attribute.
The colors modulate the web PBR shader. Offline Cycles naturally computes its own ambient visibility.
"""
from pathlib import Path
import bpy,sys,json,hashlib,numpy as np
work=Path('.work/vref')
root=work/'ambient'
scene=bpy.context.scene
jobs=json.loads((root/'jobs.json').read_bytes())
assert scene.get('westVideo') and not scene.get('westAmbient')
count=0
for i,(name,key,n,nv) in enumerate(jobs):
    o=scene.objects[name];mesh=o.data
    assert mesh.name==key and len(mesh.vertices)==nv and len(mesh.loops)==n and mesh.users==1
    value=np.load(root/f'{i}.npy')/255.
    assert n==len(value)
    c=mesh.color_attributes.new(name='WestVisibility',type='BYTE_COLOR',domain='CORNER')
    # Keep the glass and back sides from going black when near the back of a reveal.
    value=.26+.74*value
    raw=np.float32(np.stack([value,value,value,np.ones(n)],axis=1))
    c.data.foreach_set('color',raw.ravel())
    mesh.color_attributes.active_color=c
    mesh.update()
    count+=n
scene['westAmbient']='V9.2'
print('Visibility corners',count,'meshes',len(jobs),'other existing colour layers',
      sum(bool(m.color_attributes) and 'WestVisibility' not in m.color_attributes for m in bpy.data.meshes),flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(work/'lit.blend'),compress=True)

