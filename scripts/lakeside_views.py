import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from geometry import *
cam=S.camera
S.render.engine='BLENDER_WORKBENCH'
S.render.resolution_x=1040;S.render.resolution_y=680;S.render.resolution_percentage=100
S.display.shading.color_type='MATERIAL';S.display.shading.light='STUDIO'
S.display.shading.show_cavity=True;S.display.shading.cavity_type='BOTH'
S.display.shading.show_shadows=True;S.display.shading.shadow_intensity=.26
S.view_settings.exposure=.65;S.render.image_settings.file_format='PNG'
for name,p,v,w in [('bin',(-693,-418,5),(78,-132,108),106),
                  ('bridge',(-552,-422,1),(14,-116,125),109),
                  ('garden',(-499,-278,2),(46,-123,215),172),
                  ('apartments',(-241,192,1),(118,-420,500),605),
                  ('apt-sw',(-435.6,91.65,1.35),(1.05,-8.9,.52),18),
                  ('apt-s',(-131.3,133.4,1.35),(1,-10,.52),21),
                  ('stand',(-434,-267,2),(165,-105,92),165)]:
    cam.data.type='ORTHO';cam.data.ortho_scale=w
    if name.startswith('apt-'):
        cam.data.type='PERSP';cam.data.lens=18;cam.data.clip_start=.16
    cam.location=Vector(p)+Vector(v);cam.rotation_euler=(-Vector(v)).to_track_quat('-Z','Y').to_euler()
    S.render.filepath=str(L/('ls-'+name+'.png'))
    bpy.ops.render.render(write_still=True)
