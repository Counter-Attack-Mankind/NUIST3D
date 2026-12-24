import bpy,bmesh
from math import *
from mathutils import Vector
from model import Mesh,C,M,S,seg

def generate(code,params,collection):
    global cfg,key,destination
    cfg,key,destination=params,code,collection
    masses()
    dict(met=weather,wen=wende,lib=library)[key]()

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
        self.face(tuple(range(i+n,i+2*n)),'Trim')
    def round(self,x,y,z,r,h,m='White',r2=None,n=16):
        def circle(radius):return [(x+radius*cos(2*pi*i/n),y+radius*sin(2*pi*i/n)) for i in range(n)]
        self.loft(circle(r),circle(r2 or r),z,h,m)
    def sphere(self,x,y,z,r):
        bm=bmesh.new()
        bmesh.ops.create_icosphere(bm,subdivisions=3,radius=r)
        bm.verts.index_update();off=len(self.v)
        self.v.extend((v.co.x+x,v.co.y+y,v.co.z+z) for v in bm.verts)
        for f in bm.faces:self.face([off+v.index for v in f.verts],'Trim')
        bm.free()
    def line(self,a,b,z,w,h,m='Trim'):
        u,v=Vector(a),Vector(b)
        t=(v-u).normalized()
        d=Vector((-t.y,t.x))*w/2
        self.prism([u-d,v-d,v+d,u+d],z,h,m)
    def stairs(self,x,y,z,w,d,n,east=False):
        for j in range(n):
            ds=d*(1-j/n)
            if east:self.box(x+ds/2,y,0,ds,w,z*(j+1)/n,'Stone')
            else:self.box(x,y-ds/2,0,w,ds,z*(j+1)/n,'Stone')

def place(q,name):
    o=q.finish(cfg['id']+' '+name,destination)
    o.location=(*cfg['centre'],0)
    o.rotation_euler.z=radians(cfg['angle'])
    o['source_id']=cfg['id']
    o['detail']=True
    o['status']='2025 形态验证 · 尺寸估算'
    return o

def masses():
    for part in cfg['parts']:
        rings=part['rings'];z=part['z'];h=part['h'];count=part['levels']
        mass=Detail()
        mass.prism(rings[0],z,h,'White',rings[1:],'Roof')
        obj=place(mass,part['name'])
        obj['detail']=False
        obj['body_h_m']=h
        trim=Detail()
        for ring in rings:
            for a,b in seg(ring,True):
                length=dist(a,b)
                if length<.4:continue
                trim.line(a,b,z+h-.12,.48,.58)
                for j in range(1,count):trim.line(a,b,z+j*h/count-.1,.34,.21,'Stone')
                if length<7:continue
                # Shallow recess strips and pilasters give scale without mapped textures.
                for j in range(count):
                    trim.line(a,b,z+(j+.28)*h/count,.065,h/count*.52,'Inset')
                n=max(1,round(length/(3.7 if key=='met' else 4.2)))
                for j in range(n+1):
                    x,y=Vector(a).lerp(Vector(b),j/n)
                    trim.box(x,y,z,.54,.54,h,'Trim')
        place(trim,part['name']+' · 分层')

def weather():
    r=cfg['radome_r'];h=cfg['roof'];y=-4
    q=Detail()
    q.box(-1,-14.22,0,7,.58,h-.6,'Shadow')
    for x in (-4.75,2.75):q.box(x,-14.6,0,.6,.7,h,'Trim')
    q.stairs(-1,-14,3.65,22,8.1,19)
    q.box(-1,-17,8.5,29,7.1,.46,'Trim')
    for x in (-14,-5.4,3.4,12):q.round(x,-19.7,0,.32,8.5)
    for x in (-13.1,11.1):
        for i in range(9):q.box(x,-21.6+i*.9,0,1.8,.92,.8+i*.4,'Stone')
    place(q,'正门 · 台阶与雨棚')
    q=Detail()
    q.round(-1,y,h,4,5,'Stone',3)
    q.round(-1,y,h+5,3,3.1,'Inset',5.6)
    q.round(-1,y,h+8.1,5.7,.7)
    q.sphere(-1,y,h+8.8+r-.3,r)
    for i in range(36):
        def pt(t):return (-1+19*cos(t),y+7.7*sin(t))
        a=pt(i*pi/18);b=pt((i+1)*pi/18)
        q.round(*a,h,.12,4.8,'White',n=6)
        for level in (1,3,4.7):q.line(a,b,h+level,.19,.18)
    place(q,'雷达平台与球罩')

def wende():
    q=Detail()
    q.stairs(15.6,0,3.6,24,10,19,True)
    q.box(15.6,0,3.6,.24,19,5.4,'Shadow')
    for y in (-9,-3,3,9):q.box(16.4,y,3.6,1.6,.7,6)
    q.box(12,0,cfg['roof'],13.8,23,.65,'Trim')
    for sign in (-1,1):
        y=sign*45.8
        q.box(37,y,cfg['wing_h'],15,17,1.1,'Stone')
        q.box(37,y,cfg['wing_h']+1.1,16,18,.45,'Trim')
        q.box(-39,sign*64,cfg['wing_h'],6,8,3.4)
        q.box(-39,sign*64,cfg['wing_h']+3.4,6.4,8.4,.45,'Trim')
        q.box(16.35,sign*21,19.7,2,22,.55,'Trim')
    place(q,'正门及屋面退台')
    q=Detail()
    for sign in (-1,1):
        y=sign*25.8
        for x in (16.3,20.3):
            for yy in (y-2,y+2):q.box(x,yy,0,.44,.44,30.2)
        for n in range(9):
            z=3.7*n
            q.box(18.3,y-2,z,4.5,.42,.38)
            q.box(18.3,y+2,z,4.5,.42,.38)
            for x in (16.3,20.3):q.box(x,y,z,.42,4,.38)
            if n<6:
                # Stair flight in the open frame, alternating direction.
                for j in range(10):
                    q.box(18.3,y+(-1.8+j*.4)*(-1)**n,z+j*.37,3.6,.42,.23,'Stone')
    place(q,'连廊两侧开放框架')

def library():
    q=Detail()
    for sx in (-1,1):
        x=sx*35
        for sy in (-1,1):
            y=sy*25.1
            q.box(x,y,0,18.8,18.6,28.5)
            q.box(x,y,28,19.6,19.2,.65,'Trim')
            q.loft(rect(x,y,19,18.6),rect(x,y,14,13.6),28.65,cfg['cap_h'],'Inset')
            q.box(x,y,28.65+cfg['cap_h'],14.5,14,.4,'Trim')
            for j in range(7):
                q.box(x,y,3.98*j,18.9,18.5,.33,'Trim')
                for off in (-5.5,0,5.5):
                    q.box(x+off,y+sy*9.32,1+j*3.98,3,.14,2.32,'Inset')
                    q.box(x+sx*9.42,y+off,1+j*3.98,.14,3,2.32,'Inset')
            for off in (-8.6,-2.8,2.8,8.6):
                q.box(x+off,y+sy*9.3,0,.6,.68,28,'Trim')
                q.box(x+sx*9.4,y+off,0,.68,.6,28,'Trim')
        q.loft(rect(x,0,18,32),rect(x,0,12.5,31.8),26.4,4.3,'Roof')
    place(q,'四角坡顶及翼楼')
    q=Detail()
    q.loft(rect(0,-13.8,52,12.6),rect(0,-13.8,50,7),27.6,4.6,'Inset')
    q.loft(rect(0,22,52,13.6),rect(0,22,50,8),27.6,4.6,'Inset')
    for x in (-19,-9,-3,3,9,19):
        q.box(x,-19,27.6,3.3,3.5,2.8)
        q.loft(rect(x,-19,3.9,4),rect(x,-19,.5,3.8),30.4,1.25,'Roof')
    q.box(0,6,27.6,24,16,1.4,'Stone')
    q.loft(rect(0,6,23,15),rect(0,6,20,12),29,1.5,'Inset')
    for i in range(-5,6):q.box(i*1.95,6,30.5,.24,12,.18)
    for i in range(-3,4):q.box(0,6+i*1.95,30.51,20,.24,.16)
    place(q,'采光顶及中央坡屋面')
    q=Detail()
    y=-34+cfg['recess']
    q.stairs(0,y,1.55,32,6,10)
    for x in (-13,-8,-3,3,8,13):
        q.box(x,y-2.7,0,1.65,1.65,2)
        q.round(x,y-2.7,2,.61,11.8,'Trim',.5)
        q.box(x,y-2.7,13.8,1.45,1.45,.55)
    q.box(0,y-.26,1.5,28,.5,12.5,'Shadow')
    q.box(0,y-2,14.25,30,4.8,.82,'Trim')
    place(q,'内凹式柱廊')

