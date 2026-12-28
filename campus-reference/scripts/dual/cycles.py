"""Physically lit, read-only Blender test. No scene or video input modifications."""
from pathlib import Path
import json,sys,time,math,bpy
from math import radians,tan,atan
from mathutils import Matrix,Vector
work=Path('.work/dual')
spec,tag,w,samples,*opts=sys.argv[sys.argv.index('--')+1:]
assert tag.replace('-','').isalnum()
w=int(w)
pano='probes' in opts
h=w//2 if pano else w*9//16
cameras=json.loads((work/(spec+'.json')).read_bytes())
dest=work/tag
dest.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.refresh_devices()
assert any(d.type=='OPTIX' for d in prefs.devices)
prefs.compute_device_type='OPTIX'
for d in prefs.devices:d.use=d.type=='OPTIX'
scene.cycles.device='GPU'
s=scene.cycles
s.samples=int(samples);s.use_adaptive_sampling=True
s.adaptive_threshold=.018 if pano else .012
s.use_denoising=True
s.diffuse_bounces=2;s.glossy_bounces=3;s.transparent_max_bounces=12
s.max_bounces=5;s.sample_clamp_indirect=2.1
r=scene.render;r.film_transparent=False
r.resolution_percentage=100
r.resolution_x=w;r.resolution_y=h
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.image_settings.color_depth='8'
r.use_persistent_data=True
scene.use_nodes=False
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=.12
scene.view_settings.gamma=1
world=bpy.data.worlds.new('Measured-view fill')
world.use_nodes=True
scene.world=world
nodes=world.node_tree.nodes
link=world.node_tree.links.new
bg=next(n for n in nodes if n.type=='BACKGROUND')
coord=nodes.new('ShaderNodeTexCoord')
noise=nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value=5.2
noise.inputs['Detail'].default_value=6
noise.inputs['Roughness'].default_value=.585
link(coord.outputs['Generated'],noise.inputs['Vector'])
ramp=nodes.new('ShaderNodeValToRGB')
a,b=ramp.color_ramp.elements
a.position=.35;a.color=(.316,.495,.74,1)
b.position=.72;b.color=(1,1,1,1)
link(noise.outputs['Fac'],ramp.inputs['Fac'])
link(ramp.outputs['Color'],bg.inputs['Color'])
bg.inputs['Strength'].default_value=1.02
camera=bpy.data.objects.new('Dual video QA',bpy.data.cameras.new('Dual video QA'))
scene.collection.objects.link(camera);scene.camera=camera
camera.data.clip_start=.064;camera.data.clip_end=2500
if pano:camera.data.type='PANO';camera.data.panorama_type='EQUIRECTANGULAR'
points=[Vector(v[:3])for v in cameras.values()]
for o in list(scene.objects):
    if o==camera or o.hide_render:continue
    if o.type!='MESH':o.hide_render=True;continue
    pts=[o.matrix_world@Vector(v)for v in o.bound_box]
    center=sum(pts,Vector())/8
    radius=max((p-center).length for p in pts)
    limit=465 if pano else (550 if radius<13 else 1350)
    if all((center-u).length>limit+radius for u in points):o.hide_render=True
sun=bpy.data.lights.new('Sunlight','SUN')
sun.energy=2.83;sun.angle=radians(4.3)
sun.color=(1,.938,.87)
obj=bpy.data.objects.new('Daylight',sun);scene.collection.objects.link(obj)
obj.rotation_euler=(radians(36),radians(22),radians(23))
for index,(key,v) in enumerate(cameras.items()):
    path=dest/(key+'.png')
    if path.exists() and path.stat().st_size>10000:continue
    x,y,z,b,p,roll,fov=v
    camera.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(-radians(b),4,'Z')@Matrix.Rotation(radians(90+p),4,'X')@Matrix.Rotation(radians(roll),4,'Z')
    camera.data.lens=18*h/w/tan(radians(.5*fov))
    print('CAMERA',index,key,list(camera.location),flush=True)
    r.filepath=str(path.resolve());t=time.time()
    bpy.ops.render.render(write_still=True)
    print('DONE',index,key,round(time.time()-t,1),flush=True)

