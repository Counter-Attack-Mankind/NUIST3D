from parts import Detail
from math import ceil
from mathutils import Vector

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
 def wheels(self,x,y,z,w):
    for i in (-1,1):
        self.round(x+i*w,y,z,.22,.1,'Stone')
        self.round(x+i*w,y,z+.1,.21,.32,'Stone',.16)
