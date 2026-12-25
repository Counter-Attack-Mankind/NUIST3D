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
relief=[
 ('nanqi',(269,205,4),(75,-92,73),101),
 ('wenda',(330,189,0),(68,-96,86),134),
 ('wenchang',(389,6,0),(100,-48,106),143),
 ('wenda-road',(335,189,-8.95),(-41,-5,5.4),0),
 ('wenchang-road',(391,5,-8.95),(-23,7,2.7),0),
 ('oufang-garden',(132,257,1),(73,-99,92),99),
 ('changwang-door',(84,225,10),(92,-33,45),71),
 ('shangxian-roof',(232,141,43),(58,-75,45),51),
 ('mingde-stairs',(241,195,12),(52,-36,19),49)]
eastern=[
 ('east-hoops',(446,341,-8),(44,-63,35),56),
 ('east-tech',(831,519,-4),(36,-159,91),236),
 ('east-bird',(280,158,4),(25,-74,24),19),
 ('east-radar',(593,177,36),(39,-146,27),84),
 ('east-halls',(357,398,-4),(136,-142,156),168),
 ('east-courts',(457,313,-9),(51,-98,142),220),
 ('east-street',(452,440,-5),(-65,168,76),119),
 ('east-hotel',(663,438,-2),(82,-158,128),193),
 ('east-wende',(455,86,2),(197,-100,114),234),
 ('east-admin',(794,174,4),(119,-178,142),249),
 ('east-bridge',(623,407,-9),(27,-50,30),51),
 ('east-overview',(575,258,0),(211,-667,910),845),
 ('east-river',(728,318,-7),(167,-200,231),335),
 ('east-logo',(747,34,-9),(-11,-51,18),27),
 ('east-garden',(580,114,-2),(111,-215,144),212)]
perimeter=[
 ('flowers',(71.86,-19.39,.3),(4,-9,5),10),
 ('gate-courts',(250,-17,1),(72,-120,92),101),
 ('ginkgo',(404,91,-4),(-113,-105,94),188),
 ('valley',(204,-76,5),(45,-293,309),395),
 ('east-wall',(1008,298,-7),(118,-33,89),175),
 ('west-wall',(-642,307,0),(30,99,64),129),
 ('road-lines',(245,-5,1),(-40,-72,52),54),
 ('campus-edge',(0,-50,-2),(0,-305,2250),2320),
 ('east-woods',(914,179,-6),(21,-153,103),195)]
if __name__=='__main__':
    shots=perimeter if "--perimeter" in sys.argv else eastern if "--east" in sys.argv else relief if '--relief' in sys.argv else public if '--public' in sys.argv else shots+public+relief+eastern+perimeter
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
        S.view_settings.exposure=-.28 if (name,p,v,w) in public+relief+eastern+perimeter else .4
        cam.data.type='ORTHO' if w else 'PERSP';cam.data.ortho_scale=w or 35
        cam.data.lens=29;cam.data.clip_start=.18
        cam.location=Vector(p)+Vector(v);cam.rotation_euler=(-Vector(v)).to_track_quat('-Z','Y').to_euler()
        S.render.filepath=str(L/(name+'.png'))
        bpy.ops.render.render(write_still=True)
