"""Small local-coordinate mesh builder, metre scale. All transforms are in Blender XYZ."""
import sys,os,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from geometry import *
import numpy as np
from mathutils import Matrix
import bmesh
ROOT=R/'.work/dual'
BUILD={b['id']:b for b in read(R/'data/campus/buildings.json')}
OLD={o.get('id'):o for o in S.objects if o.get('id') and o.type=='MESH' and not o.hide_render}
effects=[]
def seg(p,closed=False):
    return list(zip(p[:-1],p[1:]))+([(p[-1],p[0])] if closed and len(p)>1 else [])
def color(hexcode):
    return tuple((t/12.92 if t<=.04045 else ((t+.055)/1.055)**2.4) for t in (int(hexcode[i:i+2],16)/255 for i in (0,2,4)))
def finish_material(n,hexcode,rough=.7,metal=.0):
    name='D10 '+n
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=(*color(hexcode),1)
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    M[n]=m
    return m
def prepare():
    assert not S.get('dualFilm')
    C['dual']=bpy.data.collections.new('D10 · 航拍和随拍校准')
    S.collection.children.link(C['dual'])
    for n,s,rough,metal in [
      ('shell','d2c4b7',.82,0),('chalk','dddcd6',.76,0),('warm','b2a499',.84,0),
      ('rail','969795',.46,.52),('frame','bcc3c3',.41,.34),('joint','595652',.85,0),
      ('dark','272831',.8,.08),('graphite','373b40',.63,.36),('coated','655f54',.53,.38),
      ('silver','ccced2',.38,.38),('satin','adc1c4',.44,.56),('radome','e1ded7',.73,0),
      ('pane','34444c',.25,.28),('shade','202632',.29,.13),('aqua','38606b',.28,.25),
      ('blue','3c5166',.24,.24),('frost','5e787e',.33,.17),('sign','6c95aa',.28,.45),
      ('gold','d2a451',.36,.48),('orange','d6822c',.54,.21),('umber','894b2c',.57,.22),
      ('sand','b59a7e',.63,.09),('bronze','493631',.43,.47),('azur','39617d',.48,.21),
      ('basalt','5e6267',.9,0),('buff','a29183',.75,0),('tile','afa8a0',.85,0),
      ('seam','938f88',.94,0),('ink','282d2d',.75,.13),('ivory','d6cfc4',.9,0)]:
        finish_material(n,s,rough,metal)
    for n,s in [('stone','Granite_Grey'),('paving','Granite_Pavement'),('wall','Wall_Ivory'),('plaster','VPaint'),
                ('walk','VWalk'),('asphalt','Asphalt_Aged'),('block','Paving_Block'),('brick','VBlock'),
                ('grass','Grass'),('aggregate','Concrete_Path'),('curb','Kerbstone'),('soil','Soil')]:
        M[n]=M['NUIST_'+s]
def mark(o,key,ref,collision=None):
    o['dualFilm']=ref
    if not o.get('id'):o['source_id']=key
    if collision is not None:o['collision']=collision
    effects.append([key,o.name,ref,bool(o.get('collision',True))])
    return o
def uvmap(mesh,size=3.6):
    # Box projection in the local building frame. Height stays vertical on facades.
    v=np.empty((len(mesh.vertices),3),'f')
    mesh.vertices.foreach_get('co',v.ravel())
    idx=np.empty(len(mesh.loops),'i')
    mesh.loops.foreach_get('vertex_index',idx)
    pts=v[idx]
    norm=np.empty((len(mesh.polygons),3),'f')
    mesh.polygons.foreach_get('normal',norm.ravel())
    n=np.empty(len(norm),'i');mesh.polygons.foreach_get('loop_total',n)
    axis=np.repeat(np.abs(norm).argmax(1),n)
    x,y,z=pts.T
    if any(m.get("dualSpan") for m in mesh.materials):
        index=np.empty(len(n),"i");mesh.polygons.foreach_get("material_index",index)
        size=np.repeat(np.array([m.get("dualSpan",size)for m in mesh.materials])[index],n)[:,None]
    uv=np.stack([np.where(axis==0,y,x),np.where(axis==2,y,z)],1)/size
    layer=mesh.uv_layers.active or mesh.uv_layers.new()
    layer.data.foreach_set('uv',np.float32(uv).ravel())
    mesh.update()
def clipped(w,d,c):
    a,b=w*.5,d*.5
    return [(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c)]
def move(points,x,y):
    return [(u+x,v+y)for u,v in points]
def turn(points,angle,x=0,y=0):
    return [frame((x,y),angle,u,v)for u,v in points]
def arc(x,y,r,start,end,count,ry=None):
    return [(x+r*cos(radians(start+(end-start)*j/count)),y+(r if ry is None else ry)*sin(radians(start+(end-start)*j/count))) for j in range(count+1)]
class Parts(Kit):
    def plate(self,pts,m):
        i=len(self.v);self.v.extend(pts);self.face(tuple(range(i,i+len(pts))),m)
    def panel(self,path,depth,mat):
        # Extrude a ring in an arbitrary plane. Front and back may be concave.
        norm=geometry.normal([Vector(p)for p in path])
        if norm.dot(Vector(depth))<0:path=list(reversed(path))
        i=len(self.v);n=len(path)
        self.v.extend(tuple(p) for p in path)
        self.v.extend(tuple(Vector(p)+Vector(depth)) for p in path)
        self.face(tuple(range(i+n-1,i-1,-1)),mat)
        self.face(tuple(range(i+n,i+2*n)),mat)
        for j in range(n):
            a=i+j;b=i+(j+1)%n
            self.face((a,b,b+n,a+n),mat)
    def line(self,a,b,r,m,n=8,s=None):
        u=Vector(a);v=Vector(b)-u;start=len(self.v)
        self.round(0,0,0,r,v.length,m,s,n)
        rot=Vector((0,0,1)).rotation_difference(v)
        for i in range(start,len(self.v)):self.v[i]=tuple(u+rot@Vector(self.v[i]))
    def rail(self,path,h=.98,space=1.4,r=.024,m='rail',rows=2):
        for a,b in seg(path):
            a,b=Vector(a),Vector(b)
            num=max(1,ceil((b-a).length/space))
            for k in range(num):
                p=a.lerp(b,k/num)
                self.line(p,p+Vector((0,0,h)),r,m)
            for k in range(rows):
                dz=Vector((0,0,h*(1-k/rows)))
                self.line(a+dz,b+dz,r*(1.28 if k==0 else .8),m)
        self.line(b,b+Vector((0,0,h)),r,m)
    def rotate(self,start,theta,x=0,y=0,z=0):
        c,s=cos(radians(theta)),sin(radians(theta))
        self.v[start:]=[(x+c*u-s*v,y+s*u+c*v,z+h) for u,v,h in self.v[start:]]
    def join(self,q,x=0,y=0,z=0,a=0):
        i=len(self.v)
        self.v.extend(q.v)
        self.rotate(i,a,x,y,z)
        self.m.extend(q.m)
        self.f.extend([tuple(i+j for j in f) for f in q.f])
    def create(self,site,name=None,solid=True,scale=3.6,replace=None):
        o=self.finish('D10 · '+(name or site.key),'dual')
        mesh=o.data
        assert not mesh.validate(),o.name
        zero=[p.index for p in mesh.polygons if p.area<=1e-10]
        assert not zero,(o.name,len(zero),zero[:10])
        uvmap(mesh,scale)
        if name is None or replace:
            target=S.objects[replace] if replace else OLD[site.key]
            old=target.data
            assert old.users==1,target.name
            target.data=mesh
            bpy.data.objects.remove(o,do_unlink=True)
            bpy.data.meshes.remove(old)
            o=target
        children=[(obj,obj.matrix_world.copy()) for obj in o.children]
        if o.parent:
            o.matrix_world=site.matrix()
        else:
            o.location=site.p
            o.rotation_euler=(0,0,radians(site.angle))
            o.scale=(1,1,1)
        if children:
            bpy.context.view_layer.update()
            for child,world in children:child.matrix_world=world
            bpy.context.view_layer.update()
        o['dualOrigin']=site.p
        o['dualAngle']=float(site.angle)
        return mark(o,site.key,site.ref,solid)
class Site:
    def __init__(self,key,ref,p=None,angle=None,z=0):
        self.key=key;self.ref=ref
        self.p=(*(p if p is not None else BUILD[key]['centre']),z)
        self.angle=angle if angle is not None else BUILD[key]['angle_deg']
    def point(self,x,y,z=0):
        return (*frame(self.p,self.angle,x,y),z+self.p[2])
    def local(self,p):
        x,y,*z=p
        return (*frame((0,0),-self.angle,x-self.p[0],y-self.p[1]),*([z[0]-self.p[2]] if z else []))
    def matrix(self):
        return Matrix.Translation(self.p)@Matrix.Rotation(radians(self.angle),4,'Z')

