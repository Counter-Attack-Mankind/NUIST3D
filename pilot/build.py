"""Blender 5.3 pilot. Read original objects via library append, save only the trial file."""
import sys,json,bpy,bmesh
sys.dont_write_bytecode=True
from pathlib import Path
from math import sin,cos,radians,pi,dist,atan2
from mathutils import Vector
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'scripts'))
bpy.ops.wm.read_factory_settings(use_empty=True)
from model import Mesh,C,M,S,seg
models=json.loads((here/'solids.json').read_bytes())
for key in ('Before','After','Studio'):
    C[key]=bpy.data.collections.new(key)
    S.collection.children.link(C[key])
for name,tone in dict(White=.83,Trim=.96,Roof=.62,Stone=.72,Inset=.43,Shadow=.28,Base=.49).items():
    mat=M[name]=bpy.data.materials.new('Pilot '+name)
    mat.diffuse_color=(tone,tone*.992,tone*.975,1)
    mat.use_nodes=True
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=mat.diffuse_color

sys.path.insert(0,str(here))
from parts import Detail,generate
ids=[v['id'] for v in models.values()]
with bpy.data.libraries.load(str(Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else here.parent/'local-backup/pre03/tracked/NUIST.blend'),link=False) as (src,dst):
    dst.objects=[name for name in src.objects if any(name.startswith(i+' ') or name=='Storeys '+i for i in ids)]
assert len(dst.objects)==6
for obj in dst.objects:
    C['Before'].objects.link(obj)
    obj['source_id']=next(i for i in ids if i in obj.name)
S.unit_settings.system='METRIC'
S.render.engine='BLENDER_EEVEE'
S.render.resolution_x=1120;S.render.resolution_y=840;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG'
S.view_settings.look='AgX - Medium High Contrast'
S.world=bpy.data.worlds.new('Diffuse skylight')
S.world.use_nodes=True
bg=S.world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(.7,.82,1,1)
bg.inputs['Strength'].default_value=.46
sun=bpy.data.lights.new('Day','SUN')
sun.energy=3.3;sun.angle=radians(6)
light=bpy.data.objects.new('Day',sun);C['Studio'].objects.link(light)
light.rotation_euler=(radians(28),radians(-33),radians(-27))
ground=Detail()
ground.box(0,0,-.23,4000,4000,.22,'Base')
ground.finish('Ground','Studio')
for key,cfg in models.items():
    generate(key,cfg,'After')
    cam=bpy.data.cameras.new(key)
    cam.type='ORTHO';cam.ortho_scale=cfg['scale'];cam.clip_end=5000
    eye=bpy.data.objects.new(key,cam);C['Studio'].objects.link(eye)
    target=Vector((*cfg['centre'],cfg['target_z']))
    az=radians(37+cfg['angle']);elev=radians(35)
    eye.location=target+Vector((sin(az)*cos(elev),-cos(az)*cos(elev),sin(elev)))*400
    eye.rotation_euler=(target-eye.location).to_track_quat('-Z','Y').to_euler()
    front=bpy.data.objects.new(key+'-front',cam.copy())
    C['Studio'].objects.link(front)
    az=radians((90 if key=='wen' else 0)+cfg['angle'])
    front.data.ortho_scale={'met':123,'wen':110,'lib':113}[key]
    front.location=target+Vector((sin(az),-cos(az),.033))*400
    front.rotation_euler=(target-front.location).to_track_quat('-Z','Y').to_euler()
S.camera=bpy.data.objects['met']
C['Before'].hide_render=True
C['Before'].hide_viewport=True
S['notes']='2025 三栋局部试验 | 官网斜视判读，非测绘 | © OpenStreetMap contributors ODbL'
S['source']='pilot/REPORT.md'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active;v.clip_end=5000;v.overlay.show_overlays=False
            v.region_3d.view_location=(*models['met']['centre'],25)
            v.region_3d.view_distance=115
            v.region_3d.view_rotation=S.camera.rotation_euler.to_quaternion()
            v.region_3d.view_perspective='ORTHO'
            v.shading.color_type='MATERIAL';v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(here/'NUIST-pilot.blend'),compress=True)
