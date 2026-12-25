"""Apply once to the current scene. Never save or reset the user's file."""
import bpy
import numpy as np


TAG = 'LIB-SOUTH · 04'
scene = bpy.context.scene


def material(name, rgb, rough, metal=0):
    m = bpy.data.materials.new(TAG + ' ' + name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    bs = next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for key, v in [('Base Color', m.diffuse_color), ('Roughness', rough), ('Metallic', metal)]:
        bs.inputs[key].default_value = v
    return m


def texture(m, pixels, normal=False):
    h,w,_ = pixels.shape
    name = m.name + (' normal' if normal else ' color')
    img = bpy.data.images.new(name, w, h, alpha=False)
    if normal:
        img.colorspace_settings.name = 'Non-Color'
    rgba = np.ones((h,w,4), dtype=np.float32)
    rgba[:,:,:3] = pixels.clip(0,1)
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.pack()
    nodes, links = m.node_tree.nodes, m.node_tree.links
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = img
    out = tex.outputs['Color']
    if normal:
        n = nodes.new('ShaderNodeNormalMap')
        links.new(out,n.inputs['Color'])
        out = n.outputs['Normal']
    links.new(out,next(n for n in nodes if n.type=='BSDF_PRINCIPLED').inputs['Normal' if normal else 'Base Color'])


def project(o, anchor, scale):
    mesh = o.data
    uv = mesh.uv_layers.active or mesh.uv_layers.new()
    transform = anchor.matrix_world.inverted() @ o.matrix_world
    for face in mesh.polygons:
        axis = max(range(3),key=lambda i:abs(face.normal[i]))
        for i in face.loop_indices:
            p = transform @ mesh.vertices[mesh.loops[i].vertex_index].co
            uv.data[i].uv = ((p.y if axis==0 else p.x)/scale, (p.y if axis==2 else p.z)/scale)


def boxes(label, anchor, mat, parts):
    verts,faces=[],[]
    for x,y,z,w,d,h in parts:
        i=len(verts)
        verts.extend((x+a*w/2,y+b*d/2,z+c*h/2)
                     for c in (-1,1) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)])
        faces.extend(tuple(i+j for j in f) for f in
                     [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    mesh=bpy.data.meshes.new(label)
    mesh.from_pydata(verts,[],faces)
    mesh.materials.append(mat)
    obj=bpy.data.objects.new(TAG+' '+label,mesh)
    collection.objects.link(obj)
    obj.matrix_world=anchor.matrix_world
    obj['source_id']='W862952701'
    return obj


def apply():
    global collection
    if TAG in bpy.data.collections:
        if not bpy.data.collections[TAG].get('complete'):
            raise RuntimeError('Inspect unfinished library patch')
        return
    ding=next(o for o in scene.objects if o.name.startswith('LIB-SOUTH · 图书馆'))
    plaza=scene.objects['Library plaza']
    band=next(o for o in scene.objects if o.name.startswith('LIB-01 ·'))
    hall=scene.objects['W862952701 中央阅览厅0 · 分层']
    assert all(o.data.users==1 for o in (ding,plaza,band,hall))
    collection=bpy.data.collections.new(TAG)
    scene.collection.children.link(collection)
    # Cached nxd394 panorama. Module, colours and weathering are estimates.
    stone=material('斑点灰花岗岩',(.23,.23,.23),.78)
    rng=np.random.default_rng(175)
    y,x=np.indices((512,512))
    def noise(n):
        return rng.standard_normal((n,n)).repeat(512//n,0).repeat(512//n,1)
    grain=noise(512)
    joints=(x%64==0)|(y%64==0)
    value=.49+noise(8)*.029+grain*.058+noise(128)*.016+noise(32)*.009
    value[joints]*=.52
    texture(stone,value[:,:,None]*[1,.997,.972])
    height=grain*.027-joints*.41
    normal=np.stack([np.roll(height,1,k)-np.roll(height,-1,k) for k in (1,0)]+[np.ones_like(height)],2)
    texture(stone,.5+.5*normal/np.linalg.norm(normal,axis=2,keepdims=True),True)
    plaza.data.materials[0]=stone
    project(plaza,ding,4.8)
    band.data.materials[0]=material('深灰嵌带',(.076,.082,.09),.69)
    bronze=material('铸铜',(.09,.072,.05),.56,.68)
    oxide=material('铜绿浮雕',(.082,.105,.087),.6,.48)
    mottling=noise(16)*.025+noise(64)*.02+noise(512)*.042
    texture(bronze,np.array([.30,.255,.20])+mottling[:,:,None]*[.38,1,1.4])
    for i,m in enumerate(ding.data.materials):
        ding.data.materials[i]={'Granite':stone,'Bronze':bronze,'Patina':oxide,'Trim':oxide}[m.name]
    project(ding,ding,2.4)
    # Recessed plaque with a narrow border. No speculative lettering.
    trim=material('暗金属压条',(.14,.124,.093),.44,.72)
    boxes('铭牌框',ding,trim,[(0,-1.25,.038,.68,.4,.04)])
    boxes('铭牌面',ding,oxide,[(0,-1.25,.061,.606,.335,.012)])
    glass=material('阅览厅玻璃',(.052,.091,.129),.22,.23)
    for i,m in enumerate(hall.data.materials):
        if m.name.endswith('pane'):
            hall.data.materials[i]=glass
    frames=[]
    for face in hall.data.polygons:
        if hall.data.materials[face.material_index]!=glass or face.normal.y>-.95 or face.center.y>0 or face.area<50:continue
        x,y,z=face.center
        frames.append((x,y-.04,z+.38,51.9,.068,.061))
        frames.append((x,y-.10,z-1.05,51.96,.22,.095))
        for j in range(-23,24):
            frames.append((j*52/48,y-.05,z,.067 if j%3 else .125,.091,2.06))
    assert frames
    boxes('南窗竖梃与窗台',hall,material('深灰窗框',(.087,.091,.092),.47,.35),frames)
    collection['complete']=True
    print('Library patch',len(frames),'frame components')


apply()
