"""Blender → local QA ray mesh. Visibility only, no changes to the scene."""
from pathlib import Path
import numpy as np,bpy,sys
from mathutils import Vector
from collections import Counter
vertices=[];indices=[];nv=0
cache={};counts=Counter()
for o in bpy.context.scene.objects:
    if o.type!='MESH' or o.hide_render or o.name.startswith(('V9.F','W6.F')):continue
    b=np.array([o.matrix_world@Vector(p) for p in o.bound_box])
    lo,hi=b.min(0),b.max(0)
    if lo[0]>-321 or hi[0]<-1120 or hi[1]<-345 or lo[1]>397:continue
    if max(hi-lo)<.33:continue
    m=o.data
    if m.name not in cache:
        a=np.empty((len(m.vertices),3),'f')
        m.vertices.foreach_get('co',a.ravel())
        i=np.empty((len(m.loop_triangles),3),np.int32)
        m.loop_triangles.foreach_get('vertices',i.ravel())
        cache[m.name]=(a,i)
    a,i=cache[m.name]
    mat=np.array(o.matrix_world,dtype='f')
    vertices.append(a@mat[:3,:3].T+mat[:3,3])
    indices.append(i+nv)
    nv+=len(a)
    counts[m.name]+=len(i)
print('ray scene',nv,sum(counts.values()),counts.most_common(5))
tag=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'rays'
assert tag in ('rays','reference-old','reference-new')
np.savez(Path('.work/vref')/(tag+'.npz'),vertices=np.concatenate(vertices),indices=np.concatenate(indices))

