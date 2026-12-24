"""Original procedural surfaces, with a CC0 diffuse environment."""
from geometry import *
def surface(name,hexcode,r=.68,metal=0,grain=0,tiles=False):
    m=M.get(name) or bpy.data.materials.new(name)
    M[name]=m;m.use_nodes=True
    t=m.node_tree;n=t.nodes;link=t.links.new
    bs=next(i for i in n if i.type=='BSDF_PRINCIPLED')
    col=[(v/255)**2.2 for v in bytes.fromhex(hexcode)]+[1.]
    m.diffuse_color=col;bs.inputs['Base Color'].default_value=col
    bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=metal
    if not grain:return
    coord=n.new('ShaderNodeTexCoord')
    noise=n.new('ShaderNodeTexBrick' if tiles else 'ShaderNodeTexNoise')
    link(coord.outputs['Object'],noise.inputs['Vector'])
    noise.inputs['Scale'].default_value=grain
    if tiles:
        noise.inputs['Brick Width'].default_value=.8;noise.inputs['Row Height'].default_value=.42
        noise.inputs['Mortar Size'].default_value=.008
        for k,f in [('Color1',.81),('Color2',1.16),('Mortar',.47)]:
            noise.inputs[k].default_value=[i*f for i in col[:3]]+[1]
        color=noise.outputs['Color']
    else:
        ramp=n.new('ShaderNodeValToRGB')
        for e,f in zip(ramp.color_ramp.elements,([.76,1.18] if name in ['Ivory','White','Stone'] else [.39,1.49])):e.color=[i*f for i in col[:3]]+[1]
        link(noise.outputs['Fac'],ramp.inputs[0]);color=ramp.outputs[0]
    link(color,bs.inputs['Base Color'])
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.32
    bump.inputs['Distance'].default_value=.012
    link(noise.outputs['Fac'],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
    for i,node in enumerate(n):
        if node.type not in ('BSDF_PRINCIPLED','OUTPUT_MATERIAL'):node.location=(-990+185*(i-2),-330*(node==bump))
def lighting():
    for name,color in dict(Motor='252b33',Taxi='ffb208',Steel='92999c',Badge='1354a5',Glass='456478',
                          BlueGlass='336082',Rail='626464',Ink='28343b').items():
        surface(name,color,.23,.42 if 'Glass' in name else .56)
    for name,col,grain in [('Road','585859',15),('Walk','b5b2a8',6),('Ivory','e1ddd2',3),
         ('White','e6e2d9',3),('Grass','8ba158',.59),('Grass52','7f994c',.71),('Lawn','839954',.36),
         ('Turf','7b9143',.8),('Hedge','48622e',4),('Bark','654c3a',11),('Stone','aca89c',3)]:
        surface(name,col,grain=grain)
    for i,col in enumerate(['365724','79963e','304b2a','638441','496320','91a63a']):
        surface('Bud'+str(i//2)+str(i%2),col,.61)
    surface('Pavers','c3bcb1',grain=1,tiles=True)
    surface('Walk52','acab9e',grain=1.4,tiles=True)
    sun=S.objects['Sun'];sun.data.energy=2.25;sun.data.angle=.09
    sun.rotation_euler=Vector((-.55,.42,-.8)).to_track_quat('-Z','Y').to_euler()
    S.world.use_nodes=True;t=S.world.node_tree;t.nodes.clear()
    env=t.nodes.new('ShaderNodeTexEnvironment')
    env.image=bpy.data.images.load(str(R/'assets/forest.exr'));env.image.pack()
    bg=t.nodes.new('ShaderNodeBackground');bg.inputs[1].default_value=.52
    out=t.nodes.new('ShaderNodeOutputWorld')
    env.location=(-420,0);bg.location=(-120,0);out.location=(140,0)
    # Keep the forest for diffuse/specular light, without a giant forest on the horizon.
    path=t.nodes.new('ShaderNodeLightPath')
    mix=t.nodes.new('ShaderNodeMixRGB')
    mix.inputs[2].default_value=(.72,1.18,1.83,1)
    t.links.new(path.outputs['Is Camera Ray'],mix.inputs[0])
    t.links.new(env.outputs[0],mix.inputs[1]);t.links.new(mix.outputs[0],bg.inputs[0])
    t.links.new(bg.outputs[0],out.inputs[0])
    S.view_settings.view_transform='AgX';S.view_settings.exposure=.15

