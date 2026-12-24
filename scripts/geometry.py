# Shared primitives retained from model, pilot.parts and west.kit
import bpy, json
from mathutils import Vector,geometry
from math import *
from pathlib import Path
R=Path(__file__).resolve().parents[1]
L=R/'.work'
S=bpy.context.scene
M={m.name:m for m in bpy.data.materials}
C={}
for m in list(M.values()):
    if m.name.startswith(('052 ','053 ')): M[m.name[4:]]=m
M['Panel']=M['Outline']=M['Trim']
def read(path):return json.loads(path.read_bytes())
def save(path,v):path.write_text(json.dumps(v,ensure_ascii=False),encoding='utf8')
def frame(p,a,x,y):
    c,s=cos(radians(a)),sin(radians(a))
    return p[0]+x*c-y*s,p[1]+x*s+y*c
def seg(p,closed=False):return list(zip(p,p[1:]+(p[:1] if closed else [])))
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
class Mesh:
    def __init__(self):
        self.v=[];self.f=[];self.m=[]
    def face(self,idx,m):
        self.f.append(idx);self.m.append(m)
    def prism(self,ring,z,t,m,holes=(),top=None):
        loops=[]
        for i,p in enumerate([ring,*holes]):
            q=list(map(Vector,p))
            if (sum(a.cross(b) for a,b in seg(q,True))>0)==bool(i):q.reverse()
            loops.append(q)
        points=sum(loops,[])
        k=len(self.v);n=len(points)
        self.v.extend((p.x,p.y,z) for p in points)
        if t:
            self.v.extend((p.x,p.y,z+t) for p in points)
            j=k
            for loop in loops:
                for i in range(len(loop)):
                    a,b=j+i,j+(i+1)%len(loop)
                    self.face((a,b,b+n,a+n),m)
                j+=len(loop)
        for a,b,c in geometry.tessellate_polygon(loops):
            if cross(points[a],points[b],points[c])<0:b,c=c,b
            if t:self.face((k+c,k+b,k+a),m)
            off=k+(n if t else 0)
            self.face((off+a,off+b,off+c),top or m)
    def strip(self,path,w,z,m,closed=False):
        p=list(map(Vector,path))
        edges=seg(p,closed)
        normals=[Vector((a.y-b.y,b.x-a.x)).normalized() for a,b in edges]
        start=len(self.v)
        for i,u in enumerate(p):
            a=normals[i-1] if i or closed else normals[0]
            b=normals[min(i,len(normals)-1)]
            t=(a+b)*(.5*w/max(.45,1+a.dot(b)))
            self.v.extend([(*(u-t),z),(*(u+t),z)])
        for i in range(len(edges)):
            a=start+2*i;b=start+2*((i+1)%len(p))
            self.face((a,b,b+1,a+1),m)
    def finish(self,n,c,origin=(0,0)):
        mesh=bpy.data.meshes.new(n)
        x,y=origin
        mesh.from_pydata([(u-x,v-y,z) for u,v,z in self.v],[],self.f)
        mats=list(dict.fromkeys(self.m))
        for m in mats:mesh.materials.append(M[m])
        mesh.polygons.foreach_set('material_index',[mats.index(m) for m in self.m])
        mesh.update()
        obj=bpy.data.objects.new(n,mesh);C[c].objects.link(obj)
        obj.location=(x,y,0)
        return obj
def rect(x,y,w,d):
    return [(x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2)]

class Detail(Mesh):
    def box(self,x,y,z,w,d,h,mat='White'):
        self.prism(rect(x,y,w,d),z,h,mat)
    def loft(self,lower,upper,z,h,mat):
        i=len(self.v);n=len(lower)
        self.v.extend((x,y,z) for x,y in lower)
        self.v.extend((x,y,z+h) for x,y in upper)
        self.face(tuple(range(i+n-1,i-1,-1)),mat)
        for j in range(n):
            a=i+j;b=i+(j+1)%n
            self.face((a,b,b+n,a+n),mat)
        self.face(tuple(range(i+n,i+2*n)),mat)
    def round(self,x,y,z,r,h,m='White',r2=None,n=16):
        def circle(radius):return [(x+radius*cos(2*pi*i/n),y+radius*sin(2*pi*i/n)) for i in range(n)]
        self.loft(circle(r),circle(r2 or r),z,h,m)
class Kit(Detail):
 def beam(self,a,b,w,m='Rail',d=None):
    u=Vector(a);v=Vector(b)-u;start=len(self.v)
    self.box(0,0,0,w,d or w,v.length,m)
    rot=Vector((0,0,1)).rotation_difference(v)
    for i in range(start,len(self.v)):self.v[i]=tuple(u+rot@Vector(self.v[i]))
 def screen(self,x,y,z,w,h,n):
    self.box(x,y,z,w,.13,h,'Glass')
    for i in range(n+1):self.box(x+w*(i/n-.5),y-.095,z,.092,.12,h,'Outline')
    self.box(x,y-.1,z+.77*h,w,.13,.11,'Panel')
 def guard(self,u,v,h=1.08,spacing=1.8,rows=2):
    a,b=Vector(u),Vector(v);n=max(1,ceil((b-a).length/spacing))
    for j in range(n+1):
        x,y,z=a.lerp(b,j/n);self.round(x,y,z,.046,h,'Rail',n=6)
    for j in range(1,rows+1):
        up=Vector((0,0,j*h/rows));self.beam(a+up,b+up,.064 if j==rows else .032)
