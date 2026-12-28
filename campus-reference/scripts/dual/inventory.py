"""Read-only Blender inventory and world-space geometry cache for evidence alignment."""
import bpy,json,math,sys,hashlib
from pathlib import Path
from mathutils import Vector
from collections import Counter
import numpy as np
s=bpy.context.scene
b=Path('.work/dual')
tag=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'base'
out=b/tag
geo=out/'geo'
geo.mkdir(parents=True,exist_ok=True)
names={};items={}
for o in s.objects:
    if o.type!='MESH' or o.hide_render:continue
    mat=np.array(o.matrix_world,dtype='d')
    m=o.data
    if m.name not in names:
        n=len(names);names[m.name]=n
        v=np.empty((len(m.vertices),3),'f')
        m.vertices.foreach_get('co',v.ravel())
        t=np.empty((len(m.loop_triangles),3),'i')
        m.loop_triangles.foreach_get('vertices',t.ravel())
        tmat=np.empty(len(m.loop_triangles),'i')
        m.loop_triangles.foreach_get('material_index',tmat)
        np.savez(geo/f'{n}.npz',v=v,t=t,slot=tmat)
    pts=np.array([o.matrix_world@Vector(p) for p in o.bound_box])
    lo,hi=pts.min(axis=0),pts.max(axis=0)
    obj=dict(mesh=m.name,n=names[m.name],bounds=np.r_[lo,hi].round(4).tolist(),mat=mat.tolist(),users=m.users,
          pos=list(o.location),angles=list(o.rotation_euler),size=list(o.dimensions),mats=[a.name if a else '' for a in m.materials],
          count=len(m.loop_triangles),coll=[a.name for a in o.users_collection],
          props={k:v for k,v in o.items()if isinstance(v,(int,float,str,bool))})
    items[o.name]=obj
(out/'items.json').write_text(json.dumps(items,ensure_ascii=False,separators=(',',':')),encoding='utf8')
print(len(items),len(names),'tags',dict(s.items()).keys())
print(hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest())
