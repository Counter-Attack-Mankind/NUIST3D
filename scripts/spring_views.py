"""Render the spring scene with alpha-tested foliage, using Cycles CPU or OptiX."""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from geometry import *
shots=[
 ('cherry-walk',(-227,-81,3),(-35,-9.5,-1),0),
 ('blossom',(-245,-74,7),(80,-41,96),158),
 ('qinyuan',(-191,-167,11),(120,-187,135),296),
 ('talent',(-242,230,22),(177,-345,201),479),
 ('qinyuan-east',(86,80,9),(50,-111,49),129),
 ('talent-detail',(-285,218,22),(97,-153,59),184)]
public=[
 ('old-gate',(244.74,12.6,3.85),(-4,-25,-1.3),0),
 ('theatre',(105,2,8),(90,-49,44),89),
 ('lizheng',(169,55,10),(37,-94,42),74),
 ('centres',(310,86,7),(95,-128,113),181),
 ('jijia',(149,192,10),(36,-92,70),79),
 ('shangxian',(223,140,31),(55,-110,58),101),
 ('changwang',(75,226,11),(84,-133,93),133),
 ('mingde',(214,210,15),(91,-101,93),106),
 ('oufang',(211,274,16),(71,-100,143),101),
 ('beichen',(110,326,10),(105,-170,88),141),
 ('mingyuan',(216,342,4),(85,-68,65),46)]
if __name__=='__main__':
    shots=public if '--public' in sys.argv else shots+public
    cam=S.camera
    S.render.engine='CYCLES'
    prefs=bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type='OPTIX';prefs.refresh_devices()
        for d in prefs.devices:d.use=d.type=='OPTIX'
        S.cycles.device='GPU' if any(d.use for d in prefs.devices) else 'CPU'
    except (TypeError,RuntimeError):
        S.cycles.device='CPU'
    S.cycles.samples=8;S.cycles.max_bounces=3;S.cycles.transparent_max_bounces=16
    S.cycles.use_denoising=True
    S.render.resolution_x=1440;S.render.resolution_y=930;S.render.resolution_percentage=100
    S.render.film_transparent=False;S.render.use_compositing=False
    S.view_settings.exposure=.4;S.render.image_settings.file_format='PNG'
    for name,p,v,w in shots:
        S.view_settings.exposure=-.28 if (name,p,v,w) in public else .4
        cam.data.type='ORTHO' if w else 'PERSP';cam.data.ortho_scale=w or 35
        cam.data.lens=29;cam.data.clip_start=.18
        cam.location=Vector(p)+Vector(v);cam.rotation_euler=(-Vector(v)).to_track_quat('-Z','Y').to_euler()
        S.render.filepath=str(L/(name+'.png'))
        bpy.ops.render.render(write_still=True)
