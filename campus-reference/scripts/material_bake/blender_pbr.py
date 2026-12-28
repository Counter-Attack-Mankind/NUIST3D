"""Pack explicit glTF metallic-roughness and tangent normals in the candidate."""
import bpy,json
from pathlib import Path
folder=Path(__file__).resolve().parents[2]/'assets/materials/nuist'
specs=json.loads((folder/'library.json').read_bytes())

def library():
    group=bpy.data.node_groups.get('glTF Material Output')
    if not group:
        group=bpy.data.node_groups.new('glTF Material Output','ShaderNodeTree')
        group.interface.new_socket(name='Occlusion',in_out='INPUT',socket_type='NodeSocketFloat')
    result={}
    for name,s in specs.items():
        key=name[6:]
        mat=bpy.data.materials.new(name)
        mat.use_nodes=True
        mat.use_fake_user=True
        mat['gltf_ready']=True
        mat['uv_m']=s['metres']
        result[key]=mat
        nodes=mat.node_tree.nodes
        link=mat.node_tree.links.new
        bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
        rgba=[((x/255+.055)/1.055)**2.4 for x in bytes.fromhex(s['srgb'])]+[1.]
        mat.diffuse_color=rgba
        bs.inputs['Base Color'].default_value=rgba
        bs.inputs['Roughness'].default_value=s['roughness']
        bs.inputs['Metallic'].default_value=s['metallic']
        if 'pixels' not in s:continue
        def node(kind,x,y):
            n=nodes.new('ShaderNode'+kind)
            n.location=(x,y)
            return n
        def texture(suffix,y):
            t=node('TexImage',-980,y)
            t.image=bpy.data.images.load(str(folder/f'{key}_{suffix}.png'))
            if suffix!='color':t.image.colorspace_settings.name='Non-Color'
            t.image.pack()
            return t.outputs[0]
        link(texture('color',490),bs.inputs['Base Color'])
        sep=node('SeparateColor',-600,120)
        link(texture('orm',120),sep.inputs[0])
        link(sep.outputs[1],bs.inputs['Roughness'])
        link(sep.outputs[2],bs.inputs['Metallic'])
        ao=node('Group',-300,520)
        ao.node_tree=group
        link(sep.outputs[0],ao.inputs['Occlusion'])
        normal=node('NormalMap',-550,-290)
        link(texture('normal',-270),normal.inputs['Color'])
        link(normal.outputs[0],bs.inputs['Normal'])
    return result

def uv(o,axis=None):
    mesh=o.data
    layer=mesh.uv_layers.active or mesh.uv_layers.new(name='Metric')
    world=o.matrix_world
    coords=[world@v.co for v in mesh.vertices]
    for poly in mesh.polygons:
        m=mesh.materials[poly.material_index]
        span=m.get('uv_m',2.8 if m.name=='West asphalt' else 4.)
        n=world.to_3x3()@poly.normal
        horizontal=abs(n.z)>.7
        for i in poly.loop_indices:
            p=coords[mesh.loops[i].vertex_index]
            if horizontal:a,b=p.x,p.y
            elif axis:a,b=axis(p.x,p.y),p.z
            else:a,b=(p.x if abs(n.y)>abs(n.x) else p.y),p.z
            layer.data[i].uv=a/span,b/span

def missing_uv():
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or o.hide_render or o.data.uv_layers:continue
        if any(m and m.node_tree and any(t.type=='TEX_IMAGE' for t in m.node_tree.nodes) for m in o.data.materials):
            uv(o)
            print('Added UV',o.name)
