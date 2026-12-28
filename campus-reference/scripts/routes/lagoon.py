"""Grade the western water network and ponds. Retain all P8 and D10 hardscape."""
from boulevard import *
def smooth_grades(o):
    # The profile builder emits a triangle soup. Share normals only at exact
    # bank vertices and avoid smoothing the underside or the curb into the lawn.
    mesh=o.data
    verts=np.empty((len(mesh.vertices),3),'f');mesh.vertices.foreach_get('co',verts.ravel())
    n=np.empty((len(mesh.polygons),3),'f');mesh.polygons.foreach_get('normal',n.ravel())
    counts=np.empty(len(n),'i');mesh.polygons.foreach_get('loop_total',counts)
    idx=np.empty(len(mesh.loops),'i');mesh.loops.foreach_get('vertex_index',idx)
    use=np.repeat(n[:,2]>.312,counts)
    loops=np.repeat(n,counts,axis=0)
    _,shared=np.unique(verts[idx[use]],axis=0,return_inverse=True)
    total=np.zeros((shared.max()+1,3))
    np.add.at(total,shared,loops[use])
    total/=np.maximum(np.linalg.norm(total,axis=1,keepdims=True),1e-6)
    loops[use]=total[shared]
    mesh.polygons.foreach_set('use_smooth',np.asarray(n[:,2]>.312,dtype=bool))
    mesh.normals_split_custom_set(loops.tolist())
    mesh.update()
def run():
    s=Site('R11-W','R1754–1777、临江楼校方航拍、P8、D10 和原始环境轮廓',(0,0),0)
    spec=applygrid(s,'lake_plan')
    for k in ['天鹅湖与支流 · 分段草坡','人才公寓 · 曲岸']:
        smooth_grades(S.objects['R11 · '+k])
    # Seat pavilion columns and the stone plinth into the bed without changing
    # the bridge, glass, sculpture or railing height.
    o=S.objects['藕舫园 · 折桥水亭、岸栏与景石']
    assert not o.parent and o.data.users==1
    for vert in o.data.vertices:
        if vert.co.z<-.023:vert.co.z-=.403
    o.data.update()
    log(o,s,'池底基脚延伸')

