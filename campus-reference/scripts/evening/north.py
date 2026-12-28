"""Binjiang north. R1716 to R1724, public preview 116 t=210, mark 15.
The forward (south) front, passage and court retain the original R11 vertices.
"""
from core import *
import binjiang as previous
from binjiang import glaze
s=Site('W862959375','R1716–1724、详拍大学校园116约210秒、标记15。北廊净跨和六层均按立面比例推估')
p=previous.outline
def detach():
    # Derive the previous generation's exact contiguous rear section. Never
    # assume a face count or delete neighbouring edits based on a bounding box.
    wall,foundation,detail,bars,truss=[Shape()for _ in range(5)]
    for sign in (-1,1):previous.south(sign,p,wall,foundation,detail,bars,truss)
    outputs=[wall,detail,bars]
    starts=[(len(q.v),len(q.f))for q in outputs]
    previous.rear(p,*outputs)
    for k,q,(vi,fi) in zip(['W862959375 · 滨江楼','R11 · 滨江楼 · 深窗、长窗与连廊栏杆','R11.M 滨江楼 · 窗挺、灯具与压顶'],outputs,starts):
        o=S.objects[k];m=o.data
        v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
        assert np.max(np.abs(v[vi:len(q.v)]-q.v[vi:]))<.00002,k
        assert all(tuple(m.polygons[i].vertices)==q.f[i] for i in range(fi,len(q.f))),k
        omit(o,s,fi,len(q.f))
    main=S.objects['W862959375 · 滨江楼']
    main['level_basis']='北部两翼六排短带窗、五层外廊与双塔，南面维持R11。高程为模型估计'
    main['northRoof']=21.36

def band(q,r,n,doors=False):
    # Window ribbons are shorter on the teaching-room side and have 
    # four narrow metal casements. Recess the ends between the towers.
    length=dist(q,r)
    if length<2.56:return
    a=degrees(atan2(r[1]-q[1],r[0]-q[0]))
    count=max(1,round((length-.64)/3.81));pitch=(length-.68)/count
    f=E();d=E()
    for j in range(n):
        for i in range(count):
            x=.34+pitch*(i+.5)
            h=1.09+3.47*j
            w=min(pitch-.49,3.17)
            pane=['frost','pane','shade','pane','frost','pane'][(i*5+j*2)%6]
            glaze(f,d,x,0,h,w,1.16 if n==6 else 1.77,4,pane,.059,head=.76 if n==5 else None)
            f.box(x,-.101,h-.079,w+.156,.244,.085,'tile')
            if count>=4 and (i==1 or i==count-2) and (j+2*i)%4==1:
                d.box(x+.24*w,-.13,h+.069,.48,.146,1.007,'shade')
    if length>9.2 and n==6:
        for x in [pitch+.3,length-pitch-.3]:
            d.round(x,-.145,.04,.064,20.76,'silver',n=7)
            for h in [1.9,5.6,8.9,12.1,15.8,19.2]:d.box(x,-.109,h,.17,.212,.057,'rail')
    trim.join(f,*q,a=a)
    fine.join(d,*q,a=a)

def wings():
    # Split the historic notch into independent stair cores and a genuine void.
    left=[(-8.65,-5.98),(-8.65,23.85),(-13.5,23.85),(-13.5,30.43),*p[34:],*p[:4],(-13.07,-5.98)]
    right=[(8.65,-5.98),*p[14:23],(13.76,29.73),(13.76,23.85),(8.65,23.85)]
    for g in [left,right]:
        structure.prism(g,-.16,20.96,'chalk panels',top='slate')
        for a,b in seg(g,True):
            structure.segment(a,b,.211,20.80,.57,'chalk')
            trim.segment(a,b,.329,21.37,.098,'tile')
            if max(a[1],b[1])>14:
                if min(a[1],b[1])>27:trim.segment(a,b,1.27,20.21,.25,'ivory')
                if dist(a,b)>4:band(a,b,6)
    for i in (5,6,10,11):
        a,b=p[i],p[i+1];band(a,b,5)
        structure.segment(a,b,.19,18.01,.59,'chalk')
        trim.segment(a,b,.27,18.60,.09,'tile')
    # Top-lit end cores and the stone plinth. The two roofs are set back.
    for x in [-41.2,42.68]:
        structure.box(x,24.2,20.76,7.7,6.52,1.89,'pearl')
        trim.box(x,24.2,22.65,8.03,6.78,.211,'tile')
        for i in range(4):glaze(trim,fine,x-2.59+1.72*i,20.943,21.21,1.52,.946,2,head=None)

def towers():
    for sign in [-1,1]:
        x=11.1*sign;y=31.33 if sign<0 else 31.04
        w=4.9
        structure.box(x,(y+23.77)*.5,-.12,w,y-23.77,24.74,'pearl')
        trim.box(x,(y+23.77)*.5,24.62,w+.16,y-23.61,.138,'tile')
        f=E();d=E()
        glaze(f,d,0,0,21.28,3.6,2.65,3,'frost',.104,.51)
        for j in range(5):
            h=4.41+3.43*j
            for k in range(4):
                d.box(.36,-.029,h+k*.146,1.12,.062,.079,'seam')
            d.box(-1.51,-.035,h,.056,.082,1.13,'tile')
            d.box(1.52,-.035,h,.056,.082,1.13,'tile')
        for j in range(14):
            h=-.02+.239*j
            f.box(0,-.036,h,w+.097,.134,.237,'stone' if j%2==0 else 'warm')
            for side in [-1,1]:
                f.box(side*(w*.5+.02),2.67,h,.114,5.37,.237,'stone' if j%2==0 else 'warm')
            for k in range(3):d.box(-1.94+1.59*k+(j%2)*.59,-.108,h,.017,.019,.231,'seam')
        trim.join(f,x,y,a=180);fine.join(d,x,y,a=180)
        for j in range(5):
            f=E();d=E()
            glaze(f,d,0,0,4.18+j*3.44,1.35,1.18,2,'pane',head=None)
            trim.join(f,sign*8.65,28.5,a=-90*sign)
            fine.join(d,sign*8.65,28.5,a=-90*sign)

def galleries():
    # Five open walkways. Keep the roof opening and daylight between them.
    for j in range(5):
        h=2.88+3.47*j
        structure.box(0,23.63,h,17.3,3.53,.72,'chalk panels')
        trim.box(0,25.37,h-.057,17.31,.208,.079,'tile')
        trim.box(0,25.48,h+.524,11.34,.47,.39,'pearl')
        trim.box(0,25.67,h+.903,11.46,.234,.063,'tile')
        for y in (21.964,25.3):
            for k in range(15):fine.box(-8.54+k*1.22,y,h+.715,.045,.056,1.068,'satin')
            for off in [.18,.478,.77,1.027]:
                fine.box(0,y,h+.72+off,17.22,.077,.041 if off<.99 else .067,'silver')
        for x in [-6.33,-2.11,2.11,6.33]:
            fine.box(x,23.63,h-.073,1.13,.233,.093,'frame')
        # Return landing on either side of each flight. Frame the open stairwell.
        for x,w in [(-8.105,1.09),(5.215,6.87)]:
            structure.box(x,18.31,h+.434,w,7.11,.286,'ivory')
            fine.rail([(x-w*.5,14.81,h+.72),(x+w*.5,14.81,h+.72)],.98,1.32,.026,'silver',3)
        structure.box(-2.89,19.72,h+.434,9.34,1.83,.286,'ivory')
        fine.rail([(-7.57,18.89,h+.72),(1.79,18.89,h+.72)],.98,1.32,.026,'silver',3)
        if j<4:
            a=(-7.56,15.92,h+.72);b=(1.78,15.92,h+4.19)
            trim.beam(a,b,.21,'pearl',2.16)
            for k in range(21):
                t=k/21
                fine.box(-7.34+9.34*t,15.92,h+.72+3.47*t,.451,2.08,.169,'tile')
            fine.rail([(-7.56,17.03,h+.72),(1.78,17.03,h+4.19)],.94,1.26,.026,'silver',3)
    # A pair of gallery stringers connects to the cores, no freestanding steps.
    for x in (-7.76,2.05):
        trim.box(x,14.96,3.46,.238,.255,14.06,'ivory')
    structure.box(0,23.58,19.83,17.3,3.55,1.35,'chalk panels')
    trim.box(0,25.53,20.19,11.36,.52,1.21,'pearl')
    trim.box(0,25.65,21.40,11.53,.495,.074,'tile')
    # Through court, with a short flight up to the retained south podium.
    structure.box(0,11.20,-.17,17.3,40.84,.297,'paving')
    for i in range(12):
        structure.box(0,-9.22-(i+.5)*2.90/12,-.16,17.30,2.90/12,.287+(i+1)*(2.17-.127)/12,'stone')
    for x in [-8.42,-4.26,4.26,8.42]:
        trim.rail([(x,-9.16,.127),(x,-12.07,2.17)],1.02,1.24,.029,'silver',2)
    # Inner face of the existing south lobby. R11 included only its outward-facing glass.
    back=E();splits=E()
    for i in range(6):
        x=(i-2.5)*2.862
        glaze(back,splits,x,0,2.21,2.79,2.44,2,'frost' if i in (1,4) else 'pane',.073,.813)
        for sign in (-1,1):
            splits.box(x+sign*.151,-.139,3.004,.037,.059,.526,'silver')
            splits.box(x+sign*.72,-.094,3.126,1.36,.034,.083,'silver')
    for sign in (-1,1):back.box(8.766*sign,0,2.17,.4,.48,2.67,'stone')
    trim.join(back,0,-12.15,a=180);fine.join(splits,0,-12.15,a=180)
    # Mid-flight at the old stair makes the south vestibule a destination, not a black back wall.
    for h in [2.17,5.92,9.67]:
        trim.box(.84,-9.78,h-.116,1.29,4.69,.116,'tile')
        fine.rail([(1.454,-11.83,h),(1.454,-7.51,h)],.996,1.12,.026,'silver',3)
    for side in [-1,1]:
        for i in range(6):
            y=1.86+3.28*i
            local=E();d=E()
            glaze(local,d,0,0,.52,2.91,1.98,3,'shade')
            trim.join(local,side*8.65,y,a=-90*side);fine.join(d,side*8.65,y,a=-90*side)
        for x in [4.92,7.59]:
            structure.box(x*side,13.82,-.11,.408,.46,3.74,'chalk')
    structure.box(0,15.76,3.24,17.3,12.25,.35,'tile')
    for x in [-5.84,0,5.84]:
        for y in [11,18.32]:
            fine.box(x,y,3.199,1.26,.26,.058,'ivory')

def run():
    global trim,fine,structure
    trim=E();fine=E();structure=E()
    detach();wings();towers();galleries()
    structure.add(s,'滨江楼北 · 双塔、架空穿堂和五道外廊',bake=True)
    trim.add(s,'滨江楼北 · 短带窗、石脚和压顶',False,bake=True)
    fine.add(s,'滨江楼北 · 栏片、百叶与水落管',False)

    patch('BIN-N',s.ref,'north12')
    # R1716. Parking in two rows leaves a 5.6 m clear walk, no collision proxies on the open path.
    for sign in [-1,1]:
        for r,(length,y) in enumerate([(13,34.55),(6,55.18)]):
            for i in range(length):
                x=sign*(3.46+.831*i)
                bike=[0,0,1,2,0,3,1,0][(i+sign+2*r)%8]
                for group in 'BMF':
                    mesh=bpy.data.meshes[f'V9 V9.{group} cycle-{bike}']
                    o=clone(s,mesh,s.point(x,y+.092*sin(i*2.13+sign),.127 if r==0 else .103),
                           s.angle+sign*(91+7*cos(i*1.73)),f'滨江北门 {group} cycle-{bike}',solid=group=='B')
                    o['eveningPark']=bike
        for j in range(13):
            x=sign*(7.79+.082*sin(j))
            y=38.42+j*1.036
            clone(s,bpy.data.meshes['Tevy · hazel-shrub'],s.point(x,y,-.031),j*115,'滨江北门低篱',(1.41,1.29,.867))
