"""Build a single-channel static sky-visibility map for the two ground elevations of D10 in Cycles.
Run on a read-back candidate. No scene changes saved. Only occluders cast, only the white sensor is camera-visible.
"""
import bpy,sys,os
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[2]
s=bpy.context.scene
size,samples=map(int,sys.argv[sys.argv.index('--')+1:][:2])
zone=sys.argv[-1]
assert zone in ('central','east')
x,y,z=(-140.,-44.,.22) if zone=='central' else (718.,216.,-9.777)
s.render.engine='CYCLES'
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.refresh_devices()
if any(d.type=='OPTIX' for d in prefs.devices):
    prefs.compute_device_type='OPTIX'
    for d in prefs.devices:d.use=d.type=='OPTIX'
    s.cycles.device='GPU'
s.cycles.samples=samples
s.cycles.use_adaptive_sampling=False
s.cycles.use_denoising=True
s.cycles.diffuse_bounces=0
s.cycles.glossy_bounces=0
s.cycles.transparent_max_bounces=8
s.cycles.max_bounces=0
s.render.film_transparent=False
s.render.resolution_percentage=100
s.render.resolution_x=s.render.resolution_y=size
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='BW'
s.render.image_settings.color_depth='8'
s.view_settings.view_transform='Raw'
s.view_settings.exposure=0
s.view_settings.gamma=1
s.use_nodes=False
s.world=bpy.data.worlds.new('Unit isotropic dome')
s.world.use_nodes=True
bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs['Color'].default_value=(1,1,1,1)
bg.inputs['Strength'].default_value=1
n=0
for o in list(s.objects):
    if o.hide_render:continue
    if o.type!='MESH':
        o.hide_render=True
        continue
    v=[o.matrix_world@Vector(p) for p in o.bound_box]
    if o.name.startswith(('P8 road','V9 slope','V9 terrace','P8 banks','V9 bridge approach','V9 high path')) or max(p.z for p in v)<z+.067 or min(p.x for p in v)>x+575 or max(p.x for p in v)<x-575 or min(p.y for p in v)>y+575 or max(p.y for p in v)<y-575 or (zone=='east' and min(p.z for p in v)>-3.):
        o.hide_render=True
        continue
    o.visible_camera=False
    o.visible_shadow=True
    n+=1
print('Occluders',n,flush=True)
# 1024 metres across each tile.
cam=bpy.data.objects.new('Sky sensor',bpy.data.cameras.new('Orthographic'))
s.collection.objects.link(cam)
s.camera=cam
cam.location=(x,y,150)
cam.data.type='ORTHO';cam.data.ortho_scale=1024;cam.data.clip_end=300
bpy.ops.mesh.primitive_plane_add(size=1028,location=(x,y,z))
m=bpy.data.materials.new('Lambert receiver')
m.use_nodes=True
nodes=m.node_tree.nodes
nodes.clear()
receiver=nodes.new('ShaderNodeBsdfDiffuse')
receiver.inputs['Color'].default_value=(1,1,1,1)
m.node_tree.links.new(receiver.outputs[0],nodes.new('ShaderNodeOutputMaterial').inputs[0])
bpy.context.object.data.materials.append(m)
s.render.filepath=str(root/f'.work/dual/visibility-{zone}.png')
bpy.ops.render.render(write_still=True)
