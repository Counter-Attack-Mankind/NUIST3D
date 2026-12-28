from core import *
import numpy as np
def continuous():
    s=Site('E12-PAVE','资料3 0、2–13、16。连续沥青按同一世界坐标映射，施工年代及面层配方未测。',origin,0)
    road=M['NUIST_VTarmac']
    layers={'West asphalt','NUIST_Asphalt_Aged','NUIST_Asphalt','NUIST_VTarmac','Road'}
    total=0
    for obj in list(S.objects):
        if obj.type!='MESH' or obj.hide_render or obj.hide_viewport:continue
        m=obj.data
        slots=[i for i,mat in enumerate(m.materials) if mat and mat.name in layers]
        if not slots or '快速路' in obj.name or '地下通道' in obj.name:continue
        if obj.name in ('Ground','Central · 盘城新街接缝') or '盘城新街' in obj.name:continue
        assert m.users==1,obj.name
        idx=np.empty(len(m.polygons),'i')
        m.polygons.foreach_get('material_index',idx)
        hit=np.isin(idx,slots)
        if not np.any(hit):continue
        for slot in slots:m.materials[slot]=road
        points=np.empty((len(m.vertices),3),'f')
        m.vertices.foreach_get('co',points.ravel())
        mat=np.array(obj.matrix_world)
        xy=points @ mat[:2,:3].T + mat[:2,3]
        repeats=np.empty(len(idx),'i')
        m.polygons.foreach_get('loop_total',repeats)
        mask=np.repeat(hit,repeats)
        rows=np.empty(len(m.loops),'i')
        m.loops.foreach_get('vertex_index',rows)
        layer=m.uv_layers.active or m.uv_layers.new()
        uv=np.empty((len(rows),2),'f')
        layer.data.foreach_get('uv',uv.ravel())
        uv[mask]=xy[rows[mask]]/4.31
        layer.data.foreach_set('uv',uv.ravel())
        m.update()
        record(obj,s,'asphalt material / UV')
        total+=1
    print('Asphalt',total,flush=True)
def run():
    patch('E12-ROAD','资料3 路面标注0、2至13、16；R1716–1730、B122–184。宽度按模型净距估算。','paving12')
    continuous()
