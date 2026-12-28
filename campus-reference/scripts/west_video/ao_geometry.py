"""Export the opaque building mesh and facade probes to an ignored AO workspace.
This file runs in Blender with no scene edits. Leaf opacity is handled by the Cycles ground pass.
"""
from pathlib import Path
import bpy,numpy as np,json
from mathutils import Vector
root=Path('.work/vref/ambient')
root.mkdir(exist_ok=True)
scene=bpy.context.scene
assert scene.get('westVideo')
vert=[];faces=[];ids=[];n=0;total=0;cache={}
for o in scene.objects:
    if o.hide_render or o.type!='MESH':continue
    m=o.data
    if o.name.startswith(('V9.F','W6.F','V9 lake','V9.B cycle','V9.M cycle')) or m.name.startswith(('Tevy','Kiln')):continue
    b=np.array([o.matrix_world@Vector(p)for p in o.bound_box])
    lo,hi=b.min(axis=0),b.max(axis=0)
    if lo[0]>-423 or hi[0]<-1080 or hi[1]<-340 or lo[1]>355 or hi[2]<.34:continue
    if m.name not in cache:
        v=np.empty((len(m.vertices),3),'f')
        m.vertices.foreach_get('co',v.ravel())
        i=np.empty((len(m.loop_triangles),3),'i')
        m.loop_triangles.foreach_get('vertices',i.ravel())
        cache[m.name]=v,i
    v,i=cache[m.name]
    mat=np.array(o.matrix_world,dtype='f')
    pts=v@mat[:3,:3].T+mat[:3,3]
    if not o.name.startswith(('V9.M','W6.M')) or max(hi-lo)>2:
        vert.append(pts)
        faces.append(i+n)
        n+=len(pts)
    if m.users>1 or not o.name.startswith(('W862959','W124544','W111484','A02','CW-','V9.B ','V9.M ','P8 LIN','P8 CW','WY','W6.M CW','W6.M WY17','OLD-','NEW-','SERVICE')):continue
    if o.name.startswith(('WY-WALK','V9.M cycle','V9.B cycle')) or hi[2]<1:continue
    index=len(ids)
    loops=np.empty(len(m.loops),'i')
    m.loops.foreach_get('vertex_index',loops)
    normals=np.empty((len(m.polygons),3),'f')
    m.polygons.foreach_get('normal',normals.ravel())
    normals=normals@np.linalg.inv(mat[:3,:3])
    normals/=np.maximum(1e-8,np.linalg.norm(normals,axis=1,keepdims=True))
    count=np.empty(len(m.polygons),'i')
    m.polygons.foreach_get('loop_total',count)
    vi=pts[loops]
    start=np.r_[0,np.cumsum(count)[:-1]]
    centres=np.repeat(np.add.reduceat(vi,start,axis=0)/np.maximum(1,count[:,None]),count,axis=0)
    bias=centres-vi
    probe=vi+bias*np.minimum(.18,.077/np.maximum(.0001,np.linalg.norm(bias,axis=1,keepdims=True)))
    normal=np.repeat(normals,count,axis=0)
    np.savez(root/f'{index}.npz',normal=normal,probe=np.float32(probe),loops=loops)
    ids.append((o.name,m.name,len(loops),len(m.vertices)))
    total+=len(loops)
np.savez(root/'world.npz',vertices=np.concatenate(vert),indices=np.concatenate(faces))
(root/'jobs.json').write_text(json.dumps(ids,ensure_ascii=False),encoding='utf8')
print('Occluders',n,len(vert),'receivers',len(ids),'corners',total,flush=True)

