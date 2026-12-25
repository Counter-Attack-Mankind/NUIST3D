import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from geometry import *
shots=[
 ('fengyun',(-6,51,1),(118,-163,198),254),
 ('farm',(-569,183,2),(161,-190,253),315),
 ('library',(-254,17,14),(110,-137,94),176),
 ('library-west',(-296,12,7),(-44,-6,2),0),
 ('colleges',(-417,-36,11),(158,-221,172),348),
 ('clock',(-436,-106,22),(52,-62,13),78),
 ('auto',(-443,-9.3,3),(28,4.3,-.6),0),
 ('platform',(-65,86,4),(47,-14,14),70),
 ('wang',(-525,93,2),(4,-13,4),13)]
if __name__=='__main__':
    cam=S.camera
    S.render.engine='BLENDER_WORKBENCH'
    S.render.resolution_x=1200;S.render.resolution_y=845;S.render.resolution_percentage=100
    S.display.shading.color_type='MATERIAL';S.display.shading.light='STUDIO'
    S.display.shading.show_cavity=True;S.display.shading.cavity_type='BOTH'
    S.display.shading.show_shadows=True;S.display.shading.shadow_intensity=.25
    S.view_settings.exposure=.7;S.render.image_settings.file_format='PNG'
    for name,p,v,w in shots:
        cam.data.type='ORTHO' if w else 'PERSP';cam.data.ortho_scale=w or 35
        cam.data.lens=34;cam.data.clip_start=.18
        cam.location=Vector(p)+Vector(v);cam.rotation_euler=(-Vector(v)).to_track_quat('-Z','Y').to_euler()
        S.render.filepath=str(L/(name+'.png'))
        bpy.ops.render.render(write_still=True)
