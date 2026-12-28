from kit import *
def finish(n,span):
    m=finish_material(n,'ffffff')
    m['gltf_ready']=True
    m['dualSpan']=span
    tree=m.node_tree
    bs=next(t for t in tree.nodes if t.type=='BSDF_PRINCIPLED')
    def node(kind,x,y):
        t=tree.nodes.new('ShaderNode'+kind)
        t.location=(x,y)
        return t
    link=tree.links.new
    def image(suffix,y):
        t=node('TexImage',-1000,y)
        t.image=bpy.data.images.load(str(ROOT/'finishes'/f'{n}-{suffix}.png'))
        if suffix!='color':t.image.colorspace_settings.name='Non-Color'
        t.image.pack()
        return t.outputs[0]
    link(image('color',520),bs.inputs['Base Color'])
    sep=node('SeparateColor',-640,80)
    link(image('orm',80),sep.inputs[0])
    link(sep.outputs[1],bs.inputs['Roughness'])
    link(sep.outputs[2],bs.inputs['Metallic'])
    ao=node('Group',-310,560)
    ao.node_tree=bpy.data.node_groups['glTF Material Output']
    link(sep.outputs[0],ao.inputs['Occlusion'])
    norm=node('NormalMap',-630,-340)
    link(image('normal',-340),norm.inputs['Color'])
    link(norm.outputs[0],bs.inputs['Normal'])
def load():
    for n,span in [('cinder',9.63),('turf',53.671),('runup',8.7),('kiln',1.92),('grate',1.85),('guide',1.6),('cloud',3.9),('stele',2.3),('rose',6.4),('alu',4.8),('pearl',3.6),('porcelain',2.4),('standing',4.8),('dressed',3.6),('travertine',3.6),('quartz',3.6),('slate',3.84),('black sand',.96),('chalk panels',3.96),('wood deck',3.6),('canteen',2.4),('indigo tile',3.36)]:finish(n,span)
