"""One shared variant of the existing plane-tree asset for the mature avenue trees."""
from model import *
from levels import smooth
s=Site('R11-AVE','B45–115、148–181，M38–63 与 R2171，树冠接合、涂白、修剪高度按影像覆盖估计',(0,0),0)
def variant():
    original=bpy.data.meshes['Tevy · plane-tree']
    m=original.copy()
    m.name=original.name+' · R11'
    m['r11TreeOrigin']=original.name
    # Change the upper spread, retaining real branch connections, alpha cards
    # and the original width near the pedestrian envelope.
    bm=bmesh.new();bm.from_mesh(m)
    for v in bm.verts:
        r=v.co.xy.length
        u=min(1,max(0,(r-.028)/.158));u=u*u*(3-2*u)
        a=1+.55*u
        v.co.x*=a
        v.co.y*=a
    bm.normal_update()
    # Lime coating is a material on split bark faces, not a second cylinder.
    mat=bpy.data.materials.new('R11 lime bark')
    mat.use_nodes=True
    p=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    mat.diffuse_color=(*color('d6d3c5'),1)
    p.inputs['Base Color'].default_value=mat.diffuse_color
    p.inputs['Roughness'].default_value=.9
    m.materials.append(mat)
    cut=.09076
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.000001,plane_co=(0,0,cut),plane_no=(0,0,1))
    for f in bm.faces:
        if f.calc_center_median().z<cut:
            assert f.material_index==0
            f.material_index=2
    bm.normal_update()
    bm.to_mesh(m);bm.free();m.update()
    assert not m.validate()
    return m
def line(xy):
    xyz=np.array(xy)
    v=np.diff(xyz,axis=0);d=np.linalg.norm(v,axis=1)
    length=np.r_[0,np.cumsum(d)]
    def near(o):
        w=np.array(o.location.xy)-xyz[:-1]
        ratio=np.clip(np.sum(w*v,axis=1)/d**2,0,1)
        off=np.linalg.norm(w-ratio[:,None]*v,axis=1)
        index=np.argmin(off)
        return length[index]+ratio[index]*d[index],off[index]
    return near
def info(stem):
    with gzip.open(ROOT/(stem+'.json.gz'),'rt',encoding='utf8')as f:return json.load(f)['specs']
def run():
    data=info('bus_central');east=info('bus_east')
    v=variant()
    items=[(line(east['boulevard']),46,483,8.02,15.04),
           (line(east['flagstreet']),73,141,10.78,12.36),
           (line(data['rise']),11,171,7.21,13.21),
           (line(data['mingde']),209,327,7.97,14.3),
           (line(data['central']),583,673,8.11,12.83)]
    n=0
    for o in list(S.objects):
        if o.type!='MESH' or o.hide_render or o.data.name!='Tevy · plane-tree' or o.parent:continue
        if o.location.x<-42 or o.location.x>858 or o.location.y<-65 or o.location.y>271:continue
        for i,(fn,start,end,w,h) in enumerate(items):
            t,d=fn(o)
            if start<t<end and d<w:break
        else:continue
        hh=h+min(1,max(-1,(o.scale.z-10)*.195))+.57*sin(t*.187)
        factor=(.893+.049*sin(.71*t)) if i==0 else (.848+.042*cos(.7*t))
        if i==4:factor=.732
        o['r11OriginalScale']=list(o.scale)
        o.scale=(hh*factor,hh*factor*1.029,hh)
        o.data=v
        log(o,s,'行道树冠幅、涂白')
        n+=1
    print('Mature plane-tree instances',n)
    for j,p in enumerate(data['fresh']):
        instance(s,v,p,18+j*71,'明德坡 · 树池悬铃木',(11.89,11.42,13.64+j*.493),True)

