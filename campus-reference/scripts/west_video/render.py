"""Read-only Cycles visual QA and baked reflection probes. Uses only scene geometry and project materials.
Blender ... -P scripts/west_video/render.py -- probes 512 32 tag
or ... -- views 1280 96 tag 6,9,15,... . The input file is never saved over.
Use -- timeline 1600 128 sequence to create an independent animated Blender copy.
"""
import bpy,json,sys,time,math,os
from pathlib import Path
from mathutils import Vector,Euler
root=Path(__file__).resolve().parents[2]
work=root/'.work/vref'
track=json.loads((root/'data/reconstruction/west_video/track.json').read_bytes())
mode,size,samples,tag,*rest=sys.argv[sys.argv.index('--')+1:]
assert mode in ('probes','views','timeline') and tag.isidentifier()
size,samples=int(size),int(samples)
s=bpy.context.scene
assert s.get('westVideo')
dest=work/tag
dest.mkdir(exist_ok=True,parents=True)
s.render.engine='CYCLES'
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.refresh_devices()
if any(d.type=='OPTIX' for d in prefs.devices):
    prefs.compute_device_type='OPTIX'
    for d in prefs.devices:d.use=d.type=='OPTIX'
    s.cycles.device='GPU'
else:print('Optix unavailable',flush=True)
s.cycles.samples=samples
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.032 if mode=='probes' else .014
s.cycles.use_denoising=True
s.cycles.diffuse_bounces=2
s.cycles.glossy_bounces=2
s.cycles.transparent_max_bounces=12
s.cycles.max_bounces=4
s.cycles.sample_clamp_indirect=1.8
s.render.film_transparent=False
s.render.resolution_percentage=100
s.render.resolution_x=size
s.render.resolution_y=size//2 if mode=='probes' else size*3//4
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.color_depth='8'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.182
s.view_settings.gamma=1
s.render.use_persistent_data=True
s.use_nodes=False
s.world=bpy.data.worlds.new('Overcast sky')
s.world.use_nodes=True
nodes=s.world.node_tree.nodes
link=s.world.node_tree.links.new
bg=next(n for n in nodes if n.type=='BACKGROUND')
coord=nodes.new('ShaderNodeTexCoord')
noise=nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value=4.3
noise.inputs['Detail'].default_value=5.
noise.inputs['Roughness'].default_value=.58
link(coord.outputs['Generated'],noise.inputs['Vector'])
ramp=nodes.new('ShaderNodeValToRGB')
a,b=ramp.color_ramp.elements
a.position=.29;a.color=(.42,.456,.61,1)
b.position=.69;b.color=(1,1,1,1)
link(noise.outputs['Fac'],ramp.inputs['Fac'])
link(ramp.outputs['Color'],bg.inputs['Color'])
bg.inputs['Strength'].default_value=1.28
cam=bpy.data.objects.new('Recorded viewpoint',bpy.data.cameras.new('V9'))
s.collection.objects.link(cam)
s.camera=cam
cam.data.clip_start=.1;cam.data.clip_end=1600
for o in list(s.objects):
    if o==cam or o.hide_render:continue
    if o.type!='MESH':
        o.hide_render=True
        continue
    bounds=[o.matrix_world@Vector(p) for p in o.bound_box]
    if min(p.x for p in bounds)>-220 or min(p.y for p in bounds)>465 or max(p.y for p in bounds)<-470:
        o.hide_render=True
sun=bpy.data.lights.new('Diffuse sun','SUN')
sun.energy=.91
sun.angle=math.radians(34.)
sun.color=(1,.974,.942)
day=bpy.data.objects.new('Soft sun',sun)
s.collection.objects.link(day)
day.rotation_euler=(math.radians(26),math.radians(-28),math.radians(123))
def glossy():
    for m in bpy.data.materials:
        if not m.name.startswith(('V pane','NUIST_Glass','V night','052 Glass')) or not m.node_tree:continue
        bs=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not bs:continue
        bs.inputs['Base Color'].default_value=(.081,.124,.152,1)
        bs.inputs['Roughness'].default_value=.132
        bs.inputs['Metallic'].default_value=.58
        bs.inputs['Coat Weight'].default_value=.15
glossy()
def weather():
    # The same generated curb and damp-patch mask as the browser. The .blend
    # on disk retains its original portable glTF material graph.
    img=bpy.data.images.load(str(root/'web/src/west-verge.png'))
    img.colorspace_settings.name='Non-Color'
    if mode=='timeline':img.pack()
    for m in bpy.data.materials:
        if m.name not in ['NUIST_VTarmac','NUIST_VRepair','NUIST_Road_Marking','V yellow']:continue
        nd=m.node_tree.nodes
        connect=m.node_tree.links.new
        shader=next(n for n in nd if n.type=='BSDF_PRINCIPLED')
        pos=nd.new('ShaderNodeNewGeometry').outputs['Position']
        scale=nd.new('ShaderNodeVectorMath')
        scale.operation='MULTIPLY_ADD'
        scale.inputs[1].default_value=(1/640,1/640,1/640)
        scale.inputs[2].default_value=(1056/640,320/640,0)
        connect(pos,scale.inputs[0])
        lookup=nd.new('ShaderNodeTexImage')
        lookup.image=img
        lookup.extension='EXTEND'
        connect(scale.outputs[0],lookup.inputs[0])
        mask=lookup.outputs[0]
        def mapping(socket,a,b,c,d):
            n=nd.new('ShaderNodeMapRange')
            connect(socket,n.inputs[0])
            for i,val in enumerate((a,b,c,d)):n.inputs[i+1].default_value=val
            return n.outputs[0]
        def change(factor):
            base=shader.inputs['Base Color']
            node=nd.new('ShaderNodeMixRGB')
            node.blend_type='MULTIPLY'
            node.inputs[0].default_value=1
            if base.is_linked:connect(base.links[0].from_socket,node.inputs[1])
            else:node.inputs[1].default_value=base.default_value
            connect(factor,node.inputs[2])
            connect(node.outputs[0],base)
        noise=nd.new('ShaderNodeTexNoise')
        connect(pos,noise.inputs['Vector'])
        noise.inputs['Scale'].default_value=6.439
        noise.inputs['Detail'].default_value=4.912
        if m.name in ['NUIST_Road_Marking','V yellow']:
            change(mapping(noise.outputs[0],.31,.623,.18,.831))
            continue
        axes=nd.new('ShaderNodeSeparateXYZ')
        connect(pos,axes.inputs[0])
        change(mapping(axes.outputs[1],-93,-81,.415,.804))
        change(mapping(mask,.025,.471,1.042,.526))
        change(mapping(noise.outputs[0],.22,.76,.826,1.162))
        connect(mapping(mask,.434,.895,.852,.161),shader.inputs['Roughness'])
weather()
def summer():
    # Match the web's green-leaf view while leaving seasonal source variants intact.
    for m in bpy.data.materials:
        if not m.node_tree:continue
        bs=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not bs:continue
        links=m.node_tree.links
        base=bs.inputs['Base Color']
        if not base.is_linked:continue
        last=base.links[0].from_node
        if '秋色' in m.name and last.type=='MIX_RGB' and last.inputs[1].is_linked:
            links.new(last.inputs[1].links[0].from_socket,base)
        if m.name.startswith(('ginkgo_leaves','cherry_blossom')):
            # Preserve the photographed silhouette and alpha of the licensed vegetation assets.
            old=base.links[0].from_socket
            ramp=m.node_tree.nodes.new('ShaderNodeValToRGB')
            ramp.color_ramp.elements[0].color=(.009,.026,.003,1)
            ramp.color_ramp.elements[1].color=(.18,.341,.079,1)
            links.new(old,ramp.inputs['Fac'])
            links.new(ramp.outputs[0],base)
summer()
if mode=='probes':
    cam.data.type='PANO'
    cam.data.panorama_type='EQUIRECTANGULAR'
    # World +Y is the panorama centre, +X three quarters from the left.
    cam.rotation_euler=(math.pi/2,0,0)
    positions=[]
    for item in track:
        x,z,y,*_=item['pose']
        if not positions or min(math.dist((x,-y),p[:2])for p in positions)>18.25:
            positions.append([x,-y,z+1.674])
    (dest/'sites.json').write_text(json.dumps(positions))
    print('Probe count',len(positions),flush=True)
    ids=range(len(positions))
else:
    cam.data.type='PERSP'
    cam.data.sensor_fit='VERTICAL'
    cam.data.angle=math.radians(84)
    cam.data.lens=cam.data.sensor_height/(2*math.tan(math.radians(42)))
    if mode=='timeline':
        sys.path.insert(0,str(Path(__file__).parent))
        from timeline import make
        make(s,cam,track,dest)
        ids=[]
    else:
        ids=range(392) if not rest or rest[0]=='all' else [int(t)for t in rest[0].split(',')]
start=time.time()
for i in ids:
    filename=dest/f'{i}.png'
    if filename.exists():continue
    if mode=='probes':
        cam.location=positions[i]
    else:
        x,z,y,yaw,pitch,*roll=track[i]['pose']
        cam.location=(x,-y,z)
        base=Euler((math.pi/2+pitch,0,yaw),'XYZ')
        cam.rotation_euler=(base.to_matrix()@Euler((0,0,roll[0] if roll else 0)).to_matrix()).to_euler()
    s.render.filepath=str(filename)
    bpy.ops.render.render(write_still=True)
    print('Rendered',i,round(time.time()-start,2),flush=True)

