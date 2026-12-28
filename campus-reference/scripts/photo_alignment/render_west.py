"""Matched Blender camera. Only the unsaved background session changes."""
import bpy,math,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[2]
scene=bpy.context.scene
cam=bpy.data.objects.new('W6 check',bpy.data.cameras.new('W6 perspective'))
scene.collection.objects.link(cam)
scene.camera=cam
cam.data.clip_start=.12
cam.data.clip_end=3200
cam.data.sensor_fit='VERTICAL'
cam.data.lens=cam.data.sensor_height/(2*math.tan(math.radians(37.5)))
scene.render.resolution_percentage=100
scene.render.resolution_x=1056
scene.render.resolution_y=594
scene.render.image_settings.file_format='PNG'
scene.render.engine='CYCLES'
scene.cycles.samples=3
scene.cycles.max_bounces=2
scene.cycles.use_denoising=True
for view in json.loads((R/'data/reconstruction/west/views.json').read_bytes()):
    if view['id'] not in ('fit','entry'):continue
    x,z,y,a,b=view['pose']
    cam.location=x,-y,z
    cam.rotation_euler=Vector((-math.sin(a)*math.cos(b),math.cos(a)*math.cos(b),math.sin(b))).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(R/f".work/six/blender-{view['id']}.png")
    bpy.ops.render.render(write_still=True)
