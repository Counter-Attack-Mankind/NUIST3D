"""Central residence modules and shared CC0 trees. Retain surveyed footprint vertices."""
from geometry import *
import re,hashlib,collections,bmesh
from lakeside import exchange
settings=read(R/'data/central/spring.json')
base=R/'assets/central'
catalog=read(base/'sources.json')
pal={
'plaster':'eee5d6','titanium':'b1bbc3','brick':'a44e44','chalk':'f6f3e9','slate':'40587b',
'walnut':'775244','coffee':'67483f','oat':'f0ce8d','wine':'985052','indigo':'5781ac',
'clay':'ae5f59','orange':'cf6141','taupe':'948276','azure':'7198be','warm':'ead6b4',
'pane':'51799a','midnight':'354f69','basalt':'536170','grout':'d5d2c6','brass':'d0ad65',
'olive':'7f9944','jade':'519a7d','steelblue':'436895','mist':'b6d1dc','stone':'a5a9ab'}
def rgb(value):
    return tuple((int(value[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def paint():
    for k,value in pal.items():
        m=bpy.data.materials.new('中苑 · '+k);m.diffuse_color=rgb(value)
        m.roughness=.29 if k in ['pane','midnight','indigo'] else .73
        M[k]=m
    for k in [*pal,'Slate6','Window6','Ivory6','Fence6','Chamber6','Apparatus','Display6','Letter','Crop0','Crop1','Crop2']:
        m=M[k];m.use_nodes=True
        bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Base Color'].default_value=m.diffuse_color
        bs.inputs['Roughness'].default_value=m.roughness
        if k in ('pane','indigo','midnight','Window6'):bs.inputs['Metallic'].default_value=.24
def grass():
    m=bpy.data.materials.new('中苑 · 春草')
    m.diffuse_color=(.114,.219,.052,1);m.use_nodes=True
    tree=m.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(base/'leafy_grass.jpg'));tex.image.pack()
    uv=tree.nodes.new('ShaderNodeTexCoord')
    vec=tree.nodes.new('ShaderNodeVectorMath');vec.operation='SCALE';vec.inputs['Scale'].default_value=.24
    tree.links.new(uv.outputs['Object'],vec.inputs[0]);tree.links.new(vec.outputs[0],tex.inputs[0])
    shader=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs['Roughness'].default_value=.92
    tint=tree.nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY'
    tint.inputs[0].default_value=1;tint.inputs[2].default_value=(.56,1.24,.41,1)
    tree.links.new(tex.outputs[0],tint.inputs[1])
    tree.links.new(tint.outputs[0],shader.inputs['Base Color'])
    for o in S.objects:
        if o.name in ['Central · 草坪','Central · 沁园及图书馆东绿地','风云赛场 · 绿色阶坡','Central · 图书馆前草坪']:
            o.data.materials[0]=m
def source_mesh(slug):
    before=set(S.objects)
    bpy.ops.import_scene.gltf(filepath=str(base/(slug+'.glb')))
    imported=[o for o in S.objects if o not in before]
    parts=sorted([o for o in imported if o.type=='MESH'],key=lambda o:o.name)
    for obj in parts:
        if obj.name.startswith(('branches','trunk','stems')):
            mod=obj.modifiers.new('枝干简化','DECIMATE')
            mod.ratio=.32 if slug!='cherry-blossom-tree' else .64
            obj.data=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            obj.modifiers.clear()
        if obj.name.startswith(('leaves','needles','blossom')):
            bm=bmesh.new();bm.from_mesh(obj.data)
            bmesh.ops.join_triangles(bm,faces=list(bm.faces),cmp_uvs=True,angle_face_threshold=.1,angle_shape_threshold=.8)
            bm.to_mesh(obj.data);bm.free()
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:o.select_set(True)
    primary=parts[0];bpy.context.view_layer.objects.active=primary
    bpy.ops.object.join()
    me=primary.data
    me.transform(primary.matrix_world)
    bpy.data.objects.remove(primary,do_unlink=True)
    for obj in list(S.objects):
        if obj not in before:bpy.data.objects.remove(obj,do_unlink=True)
    me.name='Tevy · '+slug
    z0=min(v.co.z for v in me.vertices);z1=max(v.co.z for v in me.vertices)
    for v in me.vertices:
        v.co.z-=z0;v.co/=z1-z0
    for att in list(me.color_attributes):
        if att.name=='_WIND':me.color_attributes.remove(att)
    for m in me.materials:
        m.diffuse_color=(.135,.074,.041,1) if any(t in m.name for t in ['bark','twig','bamboo']) else {
        'cherry-blossom-tree':(.99,.61,.69,1),'pruned-garden-pine':(.046,.124,.065,1),
        'hazel-shrub':(.21,.37,.063,1),'juniper-shrub':(.044,.21,.113,1),
        'plane-tree':(.169,.292,.067,1),'european-beech':(.071,.192,.052,1)}[slug]
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image and not n.image.packed_file:n.image.pack()
        if any(t in m.name for t in ['blossom','leaves','needles']):
            tree=m.node_tree
            shader=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
            tex=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
            # Leaf cards receive diffuse sky light from both sides.
            tree.links.new(tex.outputs[0],shader.inputs['Base Color'])
            tree.links.new(tex.outputs[0],shader.inputs['Emission Color'])
            shader.inputs['Emission Strength'].default_value=.38 if 'blossom' in m.name else .19
    me.update()
    return me
def landscape():
    for item in catalog:
        name=item['url'].split('/')[-1]
        file=base/('leafy_grass.jpg' if name.endswith('.jpg') else item['url'].split('/')[-3]+'.glb')
        if hashlib.sha256(file.read_bytes()).hexdigest()!=item['sha256']:raise ValueError(file)
    plan=read(L/'plant7.json')
    for name in plan['retire']:
        o=S.objects[name];o.hide_render=o.hide_viewport=True
        o['reason']='中苑 · 地面冲突或樱花大道更新'
    meshes={path.stem:source_mesh(path.stem) for path in sorted(base.glob('*.glb'))}
    counts=collections.Counter();avenue=collections.Counter()
    for i,(old,kind,x,y,h,angle,region) in enumerate(plan['plants']):
        me=meshes[kind]
        if old:
            o=S.objects[old]
            if o.hide_render:continue
            o.data=me
            for c in list(o.users_collection):c.objects.unlink(o)
        else:o=bpy.data.objects.new(region+' · '+str(i),me)
        C['cherry' if kind=='cherry-blossom-tree' else 'green'].objects.link(o)
        o.location=(x,y,-.09);o.rotation_euler=(0,0,angle)
        w=h*(.86 if kind=='cherry-blossom-tree' else 1)
        o.scale=(w,w,h);o['plant_asset']=kind;o['zone']='Central';o['placement']=region
        o['source']='assets/central/sources.json';o['estimated']=True
        counts[kind]+=1
        if '樱花' in region:avenue[region]+=1
    assert len(avenue)==2 and len(counts)==6
    grass()
    return dict(assets=dict(counts),avenue=dict(avenue),retired=len(plan['retire']))
def style(b):
    title=b['name']
    for prefix,section in [('沁园','housing'),('人才公寓','apartments')]:
        m=re.fullmatch(prefix+r'(\d+)栋',title)
        if m:
            n=int(m[1]);return section,next(k for k,v in settings[section].items() if n in v)
    return None,None
def mount(q,i,u,a):
    for j in range(i,len(q.v)):
        x,y,z=q.v[j];q.v[j]=(*frame(u,a,x,y),z)
def floor_module(kind,sub,bays,gable):
    # One linked facade stack per edge, unit length and unit floor height.
    q=Kit()
    apt=kind=='apartments';cool=sub=='cool';navy=sub in ['round','brown']
    wall='walnut' if navy else 'oat' if apt else 'plaster'
    for j in range(bays):
        x=j+.5
        project=apt and not gable and j%4 in [0,3]
        d=.48 if project else .12
        if project:q.box(x,-.22,.02,.97,.52,.97,'grout')
        if cool:q.box(x,-.11,.21,1,.16,.62,'steelblue')
        q.box(x,-d-.04,.21,.78 if apt else .67,.11,.62,'pane' if (j%3) else 'midnight')
        q.box(x,-d-.11,.205,.029,.075,.62,'chalk')
        q.box(x,-d-.108,.64,.78 if apt else .67,.073,.025,'grout')
        q.box(x,-d-.052,.164,.86,.22,.05,'chalk')
        if project:
            q.box(x,-d-.19,.09,.99,.47,.07,'chalk')
            q.box(x,-d-.37,.15,.93,.057,.194,'indigo')
            q.box(x,-d-.37,.344,.96,.066,.023,'chalk')
        elif not apt and not gable and j%3==1:
            q.box(x,-.38,.095,.98,.84,.067,'grout')
            q.box(x,-.76,.16,.98,.123,.225,'brick' if sub.startswith('brick') else 'chalk')
            for s in [-1,1]:q.box(x+s*.46,-.42,.16,.055,.77,.35,'grout')
        if j%2==0:q.box(j+.045,-.147,0,.075,.36,1,'chalk' if apt else wall)
        if apt and j%4==2:q.box(j,-.27,0,.31,.33,1,'walnut' if navy else 'oat')
    q.box(bays/2,-.08,.94,bays,.32,.06,'grout' if apt else 'chalk')
    # Omit hidden backs from repeated bays, retaining all outward-facing reveals.
    visible=[(f,m) for f,m in zip(q.f,q.m) if not all(abs(q.v[i][1]-q.v[f[0]][1])<1e-7 for i in f)
             or (Vector(q.v[f[1]])-Vector(q.v[f[0]])).cross(Vector(q.v[f[2]])-Vector(q.v[f[0]])).y<0]
    q.f,q.m=map(list,zip(*visible))
    return q
def residence(o,b,kind,sub):
    k=b['id'];n=len(b['footprint']);apt=kind=='apartments'
    assert all(v.co.z<.01 for v in o.data.vertices[:n])
    ring=[tuple(v.co.xy)for v in o.data.vertices[:n]]
    if sum(Vector(a).cross(Vector(c)) for a,c in seg(ring,True))<0:ring.reverse()
    if k in settings['height_override']:
        mod=settings['height_override'][k]
        o['prior_height_m']=o['height_m'];o['height_m']=mod['height'];o['levels_est']=mod['levels']
        o['height_basis']=mod['reason']
    levels=int(o['levels_est']);height=o['height_m']
    flat=apt or sub=='flat'
    h=height if flat else height-2.15
    q=Kit()
    wall={'brick_red':'brick','brick_blue':'brick','orange':'warm','brown':'walnut','round':'coffee','cream':'oat','flat':'stone'}.get(sub,'plaster')
    roof={'brick_red':'clay','brick_blue':'azure','cool':'taupe','orange':'orange','clay':'wine','red':'brick','taupe':'taupe'}.get(sub,'grout')
    q.prism(ring,-.08,h+.08,wall,top='grout')
    a=b['angle_deg']
    pts=[frame((0,0),-a,*v) for v in ring]
    x1,y1=map(min,zip(*pts));x2,y2=map(max,zip(*pts));width=x2-x1;depth=y2-y1
    if not flat:
        i=len(q.v)
        panels=[(x1,x2,y1,y2)]
        if n==8:panels=[(x1,x2,y1,6.1),(x1,x1+9,6.1,y2),(x2-9,x2,6.1,y2)]
        if n==10:panels=[(x1,4,-6.5,y2),(4,x2,y1,4.8)]
        for l,r,f,t in panels:
            x=(l+r)*.5;y=(f+t)*.5
            q.loft(rect(x,y,r-l+.75,t-f+.72),rect(x,y,max(1,r-l-6),.22),h,2.15,roof)
            q.box(x,y,height,max(1,r-l-6),.28,.095,roof)
        mount(q,i,(0,0),a)
    for u,v in seg(ring,True):
        vec=Vector(v)-Vector(u);angle=atan2(vec.y,vec.x);length=vec.length
        gable=abs(cos(angle-radians(a)))<.6
        i=len(q.v)
        q.box(length*.5,-.095,h-.24,length,.39,.28,'chalk')
        if flat:q.box(length*.5,-.035,h+.04,length,.18,.65,'slate' if apt else 'grout')
        if length>3:
            q.box(length*.5,-.053,0.06,length,.14,.55,'basalt')
            if apt:q.box(length*.5,-.38,h-1.27,length,.88,1,'slate')
            if apt and not gable:
                for frac in [.19,.5,.81]:
                    q.box(length*frac,-.29,h-1.31,4,1.04,2.08,'chalk')
                    q.box(length*frac,-.38,h+.77,4.2,1.31,.17,'slate')
        mount(q,i,u,degrees(angle))
        if length<3.2:continue
        bays=max(1,round(length/(3.36 if apt else 3.83)))
        key=(kind,sub,bays,gable,levels)
        if key not in stacks:
            m=floor_module(kind,sub,bays,gable)
            count=len(m.v);fs=m.f[:];vs=m.v[:];ms=m.m[:]
            for fl in range(1,levels):
                m.v.extend((x,y,z+fl)for x,y,z in vs)
                m.f.extend(tuple(t+fl*count for t in face)for face in fs);m.m.extend(ms)
            o2=m.finish('共享立面 · '+str(key),'walls')
            stacks[key]=o2.data
        else:
            o2=bpy.data.objects.new('立面',stacks[key]);C['walls'].objects.link(o2)
        o2.name=k+' · '+('端墙'if gable else '窗列与阳台')
        o2['residence_id']=k;o2['estimated']=True
        o2.location=(o.location.x+u[0],o.location.y+u[1],.1)
        o2.rotation_euler.z=angle;o2.scale=(length/bays,1,(h-.39)/levels)
    i=len(q.v)
    if flat:
        for x in [-width*.295,width*.295]:
            q.box(x,0,h,7.1,5.2,2.25,'chalk')
            q.box(x,0,h+2.25,7.4,5.5,.32,'slate')
            for s in [-1,1]:q.box(x+2*s,0,h+2.57,.83,1.38,.52,'stone')
    if sub=='round':
        for s in [-1,1]:
            for j in range(levels):
                q.round(s*(width/2-.6),0,j*h/levels+.12,3.55,.23,'chalk',n=16)
                q.round(s*(width/2-.6),0,j*h/levels+.35,3.32,h/levels-.29,'pane',n=16)
    if sub=='brick_blue':
        for x in [-width*.32,width*.32]:
            q.box(x,0,h,6,depth*.43,2.4,'brick')
            q.box(x,0,h+2.4,6.36,depth*.46,.24,'grout')
    mount(q,i,(0,0),a)
    exchange(o,q);o['reference']=settings['basis'];o['facade_type']=sub
stacks={}

def finish():
    paint()
    for key,name in [('green','公园与行道树'),('cherry','图书馆 · 樱花大道'),('walls','住宅共享立面')]:
        C[key]=bpy.data.collections.new('中苑 · '+name);S.collection.children.link(C[key])
    bs={b['id']:b for b in read(R/'data/campus/buildings.json') if b['zone']=='Central' and b['active']}
    totals=collections.Counter()
    for o in list(S.objects):
        if o.type!='MESH' or o.hide_render:continue
        k=o.get('id') or o.get('source_id')
        if k not in bs and k not in ('C054','C055'):continue
        if k in ['W862959367','W862959368','W1114843831','W1114843832','A08']:continue
        name=bs[k]['name'] if k in bs else o.name
        kind,sub=style(dict(name=name))
        if kind and o.get('id'):
            residence(o,bs[k],kind,sub);totals[kind]+=1;continue
        wall='plaster';roof='titanium';ledge='chalk';glass='pane'
        if '图书馆'in name:roof='slate';wall='grout'
        elif '气象谷'in name:wall='chalk';glass='steelblue';ledge='indigo'
        elif '1960'in name:wall='brick';roof='basalt'
        elif '食堂'in name:wall='warm';glass='indigo'
        elif '湖滨'in name:roof='wine';wall='mist'
        elif '游泳馆'in name:glass='indigo';roof='mist'
        elif '宿舍'in name:wall='titanium';roof='taupe'
        elif '幼儿园'in name:wall='warm';ledge='jade'
        elif '明德'in name or '藕舫'in name:wall='grout';roof='slate'
        elif '附楼'in name or '剧场'in name:wall='stone';ledge='brass'
        palette={'White':wall,'Stone':ledge,'Trim':'chalk','Inset':glass,'Roof':roof,'Shadow':'midnight'}
        if o.data.users>1:o.data=o.data.copy()
        for i,m in enumerate(o.data.materials):
            if m.name in palette:o.data.materials[i]=M[palette[m.name]]
        if o.get('id'):
            o['facade_type']='校图分区配色';totals['painted']+=1
    assert totals['housing']==20 and totals['apartments']==17,totals
    return dict(buildings=dict(totals),linked=len(stacks),planting=landscape())

