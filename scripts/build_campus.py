import bpy,sys,time
from pathlib import Path
start=time.perf_counter()
sys.path.insert(0,str(Path(__file__).resolve().parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
from model import *
if not audit():raise RuntimeError('Check data/processed/audit.json')
setup()
surfaces()
buildings()
venues()
trees()
S.world=bpy.data.worlds.new('Daylight')
S.world.use_nodes=True
bg=S.world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(.76,.85,1,1)
bg.inputs['Strength'].default_value=.42
sun=bpy.data.lights.new('Afternoon','SUN')
sun.energy=3.5;sun.angle=radians(5)
light=bpy.data.objects.new('Sun',sun);C['Lighting'].objects.link(light)
light.rotation_euler=(radians(40),radians(-27),radians(-25))
def camera(name,p,eye,z,target,scale=0,lens=32):
    cam=bpy.data.cameras.new(name)
    cam.clip_start=.15;cam.clip_end=15000;cam.lens=lens
    if scale:cam.type='ORTHO';cam.ortho_scale=scale
    o=bpy.data.objects.new(name,cam);C['Cameras'].objects.link(o)
    o.location=(*eye,z)
    o.rotation_euler=(Vector((*p,target))-o.location).to_track_quat('-Z','Y').to_euler()
    return o
def P(u,v):return local(G['offset'],u*G['scale'],-v*G['scale'])
for n,u,v,w in [('Overview',490,256,2490),('West',162,262,1330),('Central',460,239,1130),('East',783,208,975)]:
    p=P(u,v)
    cam=camera(n,p,local(p,170 if n!='Overview' else 0,-820),1320 if n=='Overview' else 980,0,w)
    if n=='Overview':S.camera=cam
camera('Library',P(366,239),P(317,307),62,9,lens=39)
camera('EastWalk',P(681,240),P(785,298),86,12,lens=33)
camera('WestField',P(170,374),P(266,437),104,24,lens=37)
camera('Tunnel',P(648,289),P(708,345),83,0,lens=47)
S.render.engine='BLENDER_EEVEE' if bpy.app.version>=(5,0,0) else 'BLENDER_EEVEE_NEXT'
S.render.resolution_x=1600;S.render.resolution_y=960;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG'
S.render.filepath='//renders/Overview.png'
S.view_settings.view_transform='AgX'
S.view_settings.look='AgX - Medium High Contrast'
S.view_settings.exposure=-.15
S['notice']='V0.2 | 2025-12-31 CST | OSM历史外轮廓与校图估算，非实测 | © OpenStreetMap contributors (ODbL) | README.md'
S['origin_WGS84']=G['origin']
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active;v.clip_end=15000;v.clip_start=.2
            v.region_3d.view_distance=1510;v.region_3d.view_location=(*P(490,256),0)
            v.region_3d.view_rotation=S.camera.rotation_euler.to_quaternion()
            v.region_3d.view_perspective='ORTHO'
            v.overlay.show_overlays=False
            v.shading.color_type='MATERIAL';v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'NUIST.blend'),compress=True)
print('Build seconds',time.perf_counter()-start)
