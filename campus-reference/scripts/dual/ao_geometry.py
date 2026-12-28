"""Export the opaque building mesh and facade probes to an ignored AO workspace.
This file runs in Blender with no scene edits. Leaf opacity is handled by the Cycles ground pass.
"""
from pathlib import Path
import bpy,numpy as np,json
from mathutils import Vector
route=bool(bpy.context.scene.get('routes'))
evening=bool(bpy.context.scene.get('evening'))
root=Path('.work/evening/ambient' if evening else '.work/routes/ambient' if route else '.work/dual/ambient')
root.mkdir(exist_ok=True)
scene=bpy.context.scene
assert scene.get('dualFilm')
vert=[];faces=[];ids=[];n=0;total=0;cache={}
for o in scene.objects:
    if o.hide_render or o.type!='MESH':continue
    m=o.data
    if o.name.startswith(('R11.F','R11.M','V9.F','W6.F','D10.F','D10.M','D10.B','V9 lake','V9.B cycle','V9.M cycle')) or m.name.startswith(('Tevy','Kiln')):continue
    b=np.array([o.matrix_world@Vector(p)for p in o.bound_box])
    lo,hi=b.min(axis=0),b.max(axis=0)
    if hi[2]<(-9.764 if hi[0]>260 else .236):continue
    if evening and any(mat and mat.name=='E12 gallery glass'for mat in m.materials):continue
    if route and not evening and not (-885<lo[0]<-510 and -565<lo[1]<-185 or o.get('routesEvidence')):continue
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
    if m.users>1 or not len(m.polygons):continue
    if evening:
        if not o.get('eveningBake'):continue
    else:
        if not o.get('routesEvidence' if route else 'dualFilm') or hi[2]-lo[2]<.34:continue
        if route and not m.name.startswith('R11'):continue
    if not any(mat and mat.name.startswith(('D10 ','NUIST_','中苑 ·','P6 ·','V ')) for mat in m.materials):continue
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

