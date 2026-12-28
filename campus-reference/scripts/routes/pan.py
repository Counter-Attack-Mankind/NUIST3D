"""Verge between the lower and upper streets."""
from boulevard import *
from lagoon import smooth_grades
def run():
    s=Site('R11-WEST','R2182–2218，文德西侧高差依原工程，草坡按上下路面顺接',(0,0),0)
    spec=applygrid(s,'pan_grade')
    smooth_grades(S.objects['R11 · 文德楼西 · 盘城新街护坡'])
    for i,pos in enumerate(spec['line']):
        h=9.422+1.118*cos(i*3.67)
        mesh=bpy.data.meshes['Tevy · plane-tree · R11'if i in (1,4,6,10)else'Tevy · european-beech']
        o=instance(s,mesh,pos,93*i,'文德西侧 · 坡地林缘',(h,h,h))


    # R2206–2226. Uninterrupted asphalt along the bend. Share the
    # projection with the inlaid carriageway right across the old seams.
    for key in ('R1057168422_0 service','R682188177_0 service','R11 · 文畅 · 文德楼侧路'):
        o=S.objects[key]
        mesh=o.data
        assert mesh.users==1 and mesh.materials[0].name=='West asphalt'
        mesh.materials[0]=bpy.data.materials['NUIST_VTarmac']
        uv=mesh.uv_layers.active.data
        for face in mesh.polygons:
            if face.material_index or face.normal.z<.5:continue
            for j in face.loop_indices:
                p=o.matrix_world@mesh.vertices[mesh.loops[j].vertex_index].co
                uv[j].uv=(p.x/4.31,p.y/4.31)
        log(o,s,'校正文德楼环路转弯处铺装色差及纹理接缝')

