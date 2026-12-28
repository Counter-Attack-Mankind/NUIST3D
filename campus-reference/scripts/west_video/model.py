"""Shared modelling operations for the incremental west-campus video pass. Metres."""
from pathlib import Path
from math import *
from mathutils import Vector
import bpy, json, sys, hashlib
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'scripts'))
from material_bake.blender_pbr import uv
from facade.modules import Front

work=root/'.work/vref'
scene=bpy.context.scene
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='12df96ad06fb572f6063ceffe093d829de2c245fc50d75c3ae37757b702323e7'
assert 'westVideo' not in scene
coll=bpy.data.collections.new('09 · 西苑实景路线')
scene.collection.children.link(coll)
O=scene.objects
materials=bpy.data.materials
def find(id):
    return next(o for o in O if o.name.split(' ·')[0]==id)
def color(name,value,r=.68,metal=0):
    m=materials.new(name)
    m.use_nodes=True
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    m.diffuse_color=tuple(((i/255+.055)/1.055)**2.4 for i in bytes.fromhex(value))+(1.,)
    bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Roughness'].default_value=r
    bs.inputs['Metallic'].default_value=metal
    m['gltf_ready']=True
    return m
for k,v in {'V enamel':'d0d2ce','V seal':'2c3130','V pale':'eeeae8','V frosted':'80949b',
            'V oxide':'8b6449','V ink':'222c35','V white':'e8e5de','V navy':'20376a','V cone':'d49f32',
            'V canteen':'90b29b','V mahogany':'62464a','V warm':'c4b592','V ochre':'ae8057',
            'V faded':'b5b2a4','V yellow':'c7a155','V cream':'d8cfb7','V stripe':'c1b6a4'}.items():
    color(k,v)
for i,t in enumerate(['52656e','637780','778991','46535b','71808a','839197']):
    color('V pane'+str(i),t,.23,.14)
def bake_materials():
    # Clone the project's glTF node topology. The packed maps are generated from metric recipes.
    for key,span in [('Block',2.4),('Paint',3.),('Tarmac',4.),('Walk',2.4),('Apron',2.4),('Boundary',2.4),('Stone',2.4),('Repair',5.),('Porcelain',2.4),('BlueStone',2.4)]:
        m=materials['NUIST_Skirting'].copy()
        m.name='NUIST_V'+key
        m['uv_m']=span
        for node in m.node_tree.nodes:
            if node.type!='TEX_IMAGE':continue
            kind=next(s for s in ['normal','orm','color'] if '_'+s in node.image.name.lower())
            node.image=bpy.data.images.load(str(work/f'{key}_{kind}.png'))
            if kind!='color':node.image.colorspace_settings.name='Non-Color'
            node.image.pack()
bake_materials()

def make(name,rows,old=None,drop=(),collision=True,axis=None):
    """Keep old object identity and metadata. Affected sources use metric world UVs."""
    o=old
    if old and not rows and len(drop)==len(old.data.polygons):
        old.hide_render=old.hide_viewport=True
        old['V9']='superseded'
        return
    mesh=bpy.data.meshes.new('V9 '+name)
    if old is None:
        o=bpy.data.objects.new(name,mesh)
        coll.objects.link(o)
        o['collision']=collision
    inv=o.matrix_world.inverted()
    slots={};vs=[];fs=[];ids=[];idx={}
    def face(mat,points):
        f=[]
        for p in points:
            k=tuple(round(x,5) for x in p)
            if k not in idx:idx[k]=len(vs);vs.append(tuple(p))
            if idx[k] not in f:f.append(idx[k])
        if len(f)<3:return
        if len(f)==3 and (Vector(vs[f[1]])-Vector(vs[f[0]])).cross(Vector(vs[f[2]])-Vector(vs[f[0]])).length<1e-8:return
        fs.append(f)
        ids.append(slots.setdefault(mat,len(slots)))
    if old:
        drop=set(drop)
        for p in old.data.polygons:
            if p.index not in drop:
                face(old.data.materials[p.material_index],[old.data.vertices[i].co for i in p.vertices])
    cache={}
    for k,points in rows:
        if k not in cache:cache[k]=materials.get('NUIST_'+k) or materials[k]
        face(cache[k],[inv@Vector(p) for p in points])
    assert fs,name
    mesh.from_pydata(vs,[],fs)
    for m in slots:mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index',ids)
    mesh.update()
    if mesh.validate():print('Validated',name)
    o.data=mesh
    o['V9']='参考视频.mp4 · derived / estimated'
    uv(o,axis)
    return o

def save(g,name,collision=True):
    for tier,rows in g.rows.items():
        if rows:
            make('V9.'+tier+' '+name,rows,collision=collision and tier=='B',axis=g.axis)

def replace(o,rows):
    return make(o.name,rows,o,range(len(o.data.polygons)))
def retire(o):
    o.hide_render=o.hide_viewport=True
    o['V9']='superseded'
def keep(o,predicate):
    drop={p.index for p in o.data.polygons if not predicate(p)}
    if drop:make(o.name,[],o,drop)

def edge(v,w):
    return Front(v[0],v[1],degrees(atan2(w[1]-v[1],w[0]-v[0]))),dist(v[:2],w[:2])
def frame(o,i):
    p=o.data.polygons[i]
    a,b=[o.matrix_world@o.data.vertices[v].co for v in p.vertices[:2]]
    return edge(a,b)
def local(g,x,y):
    return g.axis(x,y),g.side*((y-g.y)*g.c-(x-g.x)*g.s)
def panel(g,m,a,b,d,z,h,tier='B'):
    if b-a<.0001 or h<.0001:return
    g.face(m,[(a,d,z+h),(b,d,z+h),(b,d,z),(a,d,z)],tier)

def rod(g,m,a,b,r,tier='B',n=8,cap=False):
    a,b=Vector(a),Vector(b)
    u=(b-a).normalized();v=u.orthogonal().normalized()*r;w=u.cross(v)
    def p(i,x):return x+v*cos(tau*i/n)+w*sin(tau*i/n)
    for i in range(n):g.face(m,[p(i,a),p(i+1,a),p(i+1,b),p(i,b)],tier)
    if cap:
        g.face(m,[p(i,a) for i in reversed(range(n))],tier)
        g.face(m,[p(i,b) for i in range(n)],tier)
def lathe(g,m,x,d,profile,n=16,tier='B'):
    for i in range(n):
        a,b=tau*i/n,tau*(i+1)/n
        for (z0,r0),(z1,r1) in zip(profile,profile[1:]):
            g.face(m,[(x+r*cos(t),d+r*sin(t),z) for t,z,r in [(a,z0,r0),(b,z0,r0),(b,z1,r1),(a,z1,r1)]],tier)
font=bpy.data.fonts.load('C:/Windows/Fonts/msyhbd.ttc')
glyphs={}
def letters(g,text,x,d,z,w,h,mat='V white',tier='M'):
    if text not in glyphs:
        c=bpy.data.curves.new('video-lettering','FONT')
        c.font=font;c.body=text;c.align_x='CENTER';c.align_y='CENTER';c.resolution_u=3
        o=bpy.data.objects.new('video-type',c);coll.objects.link(o)
        bpy.context.view_layer.update()
        mesh=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        glyphs[text]=(o.dimensions.x,o.dimensions.y,[[tuple(mesh.vertices[i].co) for i in p.vertices] for p in mesh.polygons])
        bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(mesh);bpy.data.curves.remove(c)
    width,height,rows=glyphs[text]
    scale=min(w/width,h/height)
    for row in rows:
        g.rows[tier].append((mat,[g.point(x+a*scale,d,z+b*scale) for a,b,c in row]))
def save_file():
    scene['westVideo']='V9.1'
    scene['westVideoSource']='references/参考视频.mp4 · 392 whole-second samples'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(work/'candidate.blend'),compress=True)
