"""Photo-based exterior details. Run on the east5 copy. No save or export here."""
import bpy, runpy, json
from pathlib import Path
from math import sin,cos,pi,atan2
from mathutils import Matrix,Vector
root=Path(__file__).resolve().parents[1]
sc=bpy.context.scene
assert sc.get('east5') and not sc.get('photo26')
g=runpy.run_path(str(root/'scripts/geometry.py'))
Kit=g['Kit']
col=bpy.data.collections.new('实景 · 外观 06')
sc.collection.children.link(col)
g['C']['photo']=col
def find(prefix):
    return next(o for o in sc.objects if o.name.startswith(prefix) and not o.hide_render)
def mat(name,color,rough=.6,metal=.05):
    m=bpy.data.materials.new('P6 · '+name)
    m.use_nodes=True
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=m.diffuse_color=(*color,1)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    m['gltf_ready']=True
    g['M'][name]=m
mat('slate',(.045,.067,.096),.55,.37)
mat('stone',(.54,.495,.42))
mat('rim',(.74,.71,.64))
mat('steel',(.095,.125,.155),.41,.62)
mat('zinc',(.34,.39,.45),.37,.58)
mat('deep',(.014,.032,.044),.4,.18)
mat('pane',(.028,.087,.164),.23,.38)
mat('sky',(.065,.162,.28),.25,.32)
mat('gold',(.86,.48,.062),.34,.44)
def frame(x=0,y=0,a=0):
    return Matrix.Translation((x,y,0))@Matrix.Rotation(a,4,'Z')
def place(q,name,o,transform=None):
    t=q.finish('P6 · '+name,'photo')
    t.matrix_world=o.matrix_world @ (transform or Matrix.Identity(4))
    t['collision']=True
    t['reference']='data/environment/photo26.md'
    t['anchor']=o.name
    assert not t.data.validate(),name
    return t
def spin(q,start,x,y,a):
    for k in range(start,len(q.v)):
        u,v,z=q.v[k]
        q.v[k]=(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),z)
def panel(q,outline,y,depth,m):
    j=len(q.v)
    q.prism(outline,-y,depth,m)
    q.v[j:]=[(x,-v,z) for x,z,v in q.v[j:]]
# Gym: measured from the two end points of the old curtain wall in object space.
gym=find('W478388467')
base=frame(8.59,-61.62,atan2(12.59,78.4))
q=Kit()
for side in (-1,1):
    q.box(side*31.6,-.39,.02,16,.43,11.98,'zinc')
    for i in range(14):
        q.box(side*36.82,-.95,.55+i*.84,5.8,1.1,.125,'steel')
    for i in range(6):
        q.box(side*(24+1.8*i),-.63,.32,.052,.08,11.63,'steel')
    for i in range(6):
        q.box(side*28.93,-.635,.38+2*i,10.1,.07,.056,'steel')
for i in range(24):
    u=-23+2*i
    for j in range(6):
        q.box(u,-.41,.02+2*j,2,.25,1.99,'sky' if (j+i//4)%3 else 'pane')
    q.box(u-1,-.57,0,.072,.115,12,'steel')
for i in range(7):
    q.box(0,-.59,2*i,48,.105,.08,'steel')
for i in range(12):
    x=-11+2*i
    q.box(x,-.67,2.24,1.96,.12,3.03,'deep')
    q.box(x-.98,-.77,2.24,.081,.11,3.06,'zinc')
    q.box(x,-.79,3.45,1.96,.08,.07,'zinc')
q.box(0,-3.1,7.08,54,6.35,.17,'zinc')
for i in range(28):
    x=-27+i*2
    q.beam((x,-.5,6.65),(x,-6.25,7.06),.09,'rim')
    if i<27:
        q.beam((x,-6.22,7.04),(x+1,-6.22,6.64),.06,'rim')
        q.beam((x+1,-6.22,6.64),(x+2,-6.22,7.04),.06,'rim')
q.box(0,-6.22,6.6,54,.1,.09,'rim')
# Cantilever roof follows the existing barrel crown.
def crown(x):return 16.4-4.4*(x/40)**2
for j in range(20):
    x=-40+j*4
    a,b=crown(x),crown(x+4)
    panel(q,[(x,a-.32),(x+4,b-.32),(x+4,b+.15),(x,a+.15)],.12,8.55,'slate')
    q.beam((x,-8.47,a),(x+4,-8.47,b),.28,'zinc',.51)
    q.box(x,-4.1,a-.63,.13,8.45,.33,'steel')
for x in range(-24,25,8):
    q.round(x,-1.21,2.24 if abs(x)<12 else .08,.33,8 if abs(x)<12 else 10.16,'steel')
    for dx in [-3,3]:
        q.beam((x,-1.21,9.7),(x+dx,-7.61,crown(x+dx)-.23),.21,'steel')
        q.beam((x,-1.21,9.7),(x+dx,-.64,crown(x+dx)-.23),.16,'steel')
for x in (-24,-16,-8,0,8,16,24):
    q.box(x,-1.14,9.31,.22,1.32,.25,'steel')
q.box(0,-.85,11.95,66,.73,.28,'steel')
place(q,'体育馆 · 南幕墙百叶和悬挑桁架',gym,base)
font=bpy.data.fonts.load('C:/Windows/Fonts/simhei.ttf')
curve=bpy.data.curves.new('馆名','FONT')
curve.font=font
curve.body='体   育   馆'
curve.align_x=curve.align_y='CENTER'
curve.size=3.22
curve.extrude=.06
tmp=bpy.data.objects.new('馆名制作',curve)
col.objects.link(tmp)
bpy.context.view_layer.update()
mesh=bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
bpy.data.objects.remove(tmp,do_unlink=True)
bpy.data.curves.remove(curve)
o=bpy.data.objects.new('P6 · 体育馆题名',mesh)
col.objects.link(o)
mesh.materials.append(g['M']['gold'])
o.matrix_world=gym.matrix_world@base@Matrix.Translation((0,-1.7,9.42))@Matrix.Rotation(pi/2,4,'X')
o['collision']=False
# East teaching block. Roof seams and two inset trays above the existing eave.
q=Kit()
for side in (-1,1):
    q.box(side*5.16,-18.78,28.22,10.16,5.4,.07,'sky')
for x in (-10.52,0,10.52):
    q.box(x,-18.82,28.23,.55,5.7,.22,'rim')
for i in range(17):
    q.box(-10.8+i*1.35,-21.84,27.38,.055,.095,.92,'steel')
for i in range(4):
    q.box(0,-18.75+(i-1.5)*1.3,28.29,20.65,.06,.045,'zinc')
for side in (-1,1):
    for level in range(7):
        y0=side*(23.83 if level%2==0 else 27.77)
        y1=side*51.6-y0
        z=.23+3.7*level
        q.beam((y0,-20.38,z),(y1,-20.38,z+3.7),.31,'rim',.42)
        q.beam((y0,-20.37,z+.9),(y1,-20.37,z+4.6),.07,'zinc')
        for k in range(1,8):
            q.box(y0+(y1-y0)*k/8,-20.38,z+3.7*k/8,.04,.04,.9,'zinc')
for x in (-9,-3,3,9):
    q.box(x,-17.34,9.6,.42,.125,17.95,'rim')
place(q,'文德楼 · 挑檐顶板与包边',find('W478391045'),frame(a=pi/2))
# Weather building, dark transom and soffit perimeter under existing canopy.
q=Kit()
q.box(-1,-14.78,6.4,7.13,.26,1.42,'rim')
q.box(-1,-14.86,6.21,7.16,.23,.19,'steel')
for i in range(4):
    q.box(-1,-14.94,6.61+i*.26,6.7,.07,.044,'zinc')
for i in range(4):
    q.round(-14+i*8.667,-19.7,1.1,.393,1.84,'zinc')
for i in range(17):
    q.box(-15.4+1.8*i,-20.66,8.49,.044,.06,.47,'steel')
place(q,'气象楼 · 门楣和柱套',find('W478390591'))
# Library. Align to the actual oblique south faces, preserve column clearances.
lib=find('W862952701 ·')
q=Kit()
for x0,y0,x1,y1,n,h in [(-44.447,-34.42,-26.001,-34.42,3,26.4),
                        (25.999,-34.63,44.009,-35.161,3,26.4),
                        (-26,-20.032,26,-20.032,13,27.6)]:
    start=len(q.v)
    w=((x1-x0)**2+(y1-y0)**2)**.5
    bay=w/n
    for i in range(n):
        x=(i+.5)*bay
        lo=4 if n==13 and 4<=i<=8 else 0
        r=bay*.278
        for k in range(lo,7):
            z=k*h/7+.63
            top=(k+1)*h/7-.32
            arch=k in (3,6)
            cap=top-(r*.78 if arch else 0)
            q.box(x,-.354,z,2*r,.156,cap-z,'pane')
            if arch:
                panel(q,[(x+r*cos(t*pi/14),cap+.78*r*sin(t*pi/14)) for t in range(15)],-.277,.155,'pane')
                for t in range(14):
                    def arc(j):return (x+r*cos(j*pi/14),-.53,cap+.78*r*sin(j*pi/14))
                    q.beam(arc(t),arc(t+1),.145,'stone',.18)
            for side in (-1,1):
                q.box(x+side*(bay/2+r)/2,-.3,z-.25,bay/2-r,.42,cap-z+.25,'rim')
                q.box(x+side*r,-.53,z,.15,.21,cap-z,'stone')
                q.box(x+side*r*.39,-.46,z,.059,.08,top-z-(.12 if arch else 0),'zinc')
            q.box(x,-.47,z+.84,2*r,.09,.062,'zinc')
            q.box(x,-.4,z-.26,bay,.49,.25,'stone')
            if arch:
                for sign in (-1,1):
                    edge=[(x+sign*r*cos(t*pi/24),cap+.78*r*sin(t*pi/24)) for t in range(13)]
                    panel(q,edge+[(x,top+.18),(x+sign*bay/2,top+.18),(x+sign*bay/2,cap)],-.31,.18,'rim')
        q.box(x-bay/2+.19,-.37,lo*h/7,.38,.54,h-lo*h/7,'rim')
    for z in (h/7,h*4/7,h):
        if n==13 and z<h*.56:continue
        q.box(w/2,-.47,z,w+.19,.76,.22,'stone')
        q.box(w/2,-.5,z+.22,w+.24,.83,.1,'rim')
    spin(q,start,x0,y0,atan2(y1-y0,x1-x0))
place(q,'图书馆 · 南翼拱窗与石线脚',lib)
# Four gables following the original clock axis and apex.
q=Kit()
for side in range(4):
    start=len(q.v)
    for sign in (-1,1):
        q.box(4.84*sign,-5.33,27.05,1.08,.35,6.18,'slate')
        q.beam((4.98*sign,-5.52,33.02),(0,-5.52,41.28),.72,'slate',.55)
        q.beam((4.26*sign,-5.65,33.02),(0,-5.65,40.1),.34,'rim',.35)
        q.box(sign*2.95,-5.24,27.06,.087,.1,6.2,'steel')
    q.box(0,-5.19,27.08,9.3,.022,6.21,'slate')
    panel(q,[(-5.18,33.28),(5.18,33.28),(0,41.82)],-.12,5.34,'slate')
    panel(q,[(-3.75,33.27),(3.75,33.27),(0,39.6)],-5.47,.055,'deep')
    q.box(0,-5.33,20.18,.77,.16,5.38,'deep')
    for j in range(8):
        q.box(0,-5.415,20.18+j*.68,.77,.06,.055,'zinc')
    spin(q,start,29,0,side*pi/2)
place(q,'逸夫楼 · 钟塔尖拱',find('逸夫楼 · 柱廊'))
# The four studio footprints retain their IDs, orientation, ridge and eave heights.
for hall in json.loads((root/'data/central/lakeside.json').read_bytes())['halls']:
    o=find(hall['id']+' ·')
    w,l=hall['size']
    h=hall['eave']
    high=h+hall['rise']+.12
    q=Kit()
    q.box(0,0,-.08,w,l,.48,'stone')
    q.box(0,0,.4,w,l,h-.4,'rim')
    a,b=min(w,l)/2,max(w,l)/2
    pitch=(high-h-.12)/(a+.32)
    start=len(q.v)
    panel(q,[(-a,h),(a,h),(0,high-.12)],b,2*b,'rim')
    for sign in [-1,1]:
        panel(q,[(0,high-.19),(sign*(a+.32),h-.07),(sign*(a+.32),h+.12),(0,high)],b+.28,2*b+.56,'slate')
        for i in range(int(b*2)):
            y=-b+.4+i
            q.beam((0,y,high),(sign*(a+.32),y,h+.12),.038,'steel')
    # Narrow vertical lights, spaced symmetrically around each end wall.
    for side in range(4):
        j=len(q.v)
        u,v=(a,b) if side%2==0 else (b,a)
        count=max(3,round(u*2/3))
        for k in range(count):
            x=2*u*((k+.5)/count-.5)
            height=h-2.15+((a-abs(x))*pitch if side%2==0 else 0)
            q.box(x,-v-.042,1.16,.89,.09,height,'deep')
            for sign in [-1,1]:
                q.box(x+sign*.48,-v-.072,1.11,.084,.15,height+.09,'stone')
            q.box(x,-v-.102,1.09,1.03,.22,.08,'zinc')
            q.box(x,-v-.093,1.16+height*.62,.89,.058,.052,'steel')
        spin(q,j,0,0,side*pi/2)
    if w>l:spin(q,start,0,0,pi/2)
    temp=q.finish('P6 · '+hall['id'],'photo')
    assert not temp.data.validate()
    o.data=temp.data
    o['reference_photo']='data/environment/photo26.md'
    bpy.data.objects.remove(temp,do_unlink=True)
sc['photo26']='exterior-1'
bpy.context.view_layer.update()
