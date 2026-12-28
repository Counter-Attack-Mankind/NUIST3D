"""Wenchang. Inside face lines follow the station mesh. Dimensions inferred from R 677–731."""
from model import *
from letter import words
s=Site('R11-WC','R681–731，尤其 R695.2、R701.4、R709.55 / 相对标高与地面假设见 R11 记录',(0,0),0)
W='文畅地下通道 · 纵坡与挡墙'

def mat(name,colour,rough,light=0):
    m=finish_material(name,colour,rough)
    m.name='R11 '+name
    if light:
        n=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        n.inputs['Emission Color'].default_value=m.diffuse_color
        n.inputs['Emission Strength'].default_value=light

def pos(r,d,h=None):
    return (r[1]+r[5]*d,r[2]+r[6]*d,r[3] if h is None else h)
def flat(q,a,b,offset1,offset2,m,dh=0):
    q.plate([pos(r,fn(r[4]),r[3]+dh) for r,fn in ((a,offset1),(b,offset1),(b,offset2),(a,offset2))],m)

def strip(q,a,b,sign,d,z1,z2,m,off=0):
    def v(r,i):
        z=z1 if i==0 else z2
        return pos(r,sign*(r[4]+d+i*off),z(r) if callable(z) else z)
    pts=[v(a,0),v(b,0),v(b,1),v(a,1)]
    q.plate(pts if sign==1 else pts[::-1],m)

def assembly(q,d,rows,cut,extra):
    begin,end=cut
    soff=-5.97
    for i,(a,b) in enumerate(seg(rows)):
        dt=b[0]-a[0];u=a[0]+.5*dt
        inside=begin<u<end
        stop= lambda w:w
        edges=[lambda w:-w,lambda w:-w+.235,lambda w:-w+.346,lambda w:-.066,lambda w:.066,
               lambda w:w-.346,lambda w:w-.235,stop]
        for j,(left,right) in enumerate(seg(edges)):
            m='Yellow11' if j==3 else '中苑 · chalk' if j in [1,5]else 'West asphalt'
            if j in (0,6) and 2<u<138:m='basalt'
            if (b[0]==begin or a[0]==end) and dt>.17 and j in [2,3,4]:
                marks=[0,.10,.15,.19,.24,1]
                for k,(l,r) in enumerate(seg(marks)):
                    flat(q,a+l*(b-a),a+r*(b-a),left,right,'graphite' if k in (1,3) else m)
            else:flat(q,a,b,left,right,m)
        for sign in [-1,1]:
            z0=lambda r:r[3]
            top=lambda r:max(r[7 if sign<0 else 8]+.105,r[3]+.18)
            foot=lambda r:min(r[3]+.75,top(r))
            if u<1.6 or u>144:
                strip(q,a,b,sign,0,lambda r:r[3]-.19,lambda r:r[3],'curb')
                continue
            strip(q,a,b,sign,0,lambda r:r[3]-.19,z0,'curb')
            strip(q,a,b,sign,0,z0,foot,'aggregate',.114)
            # Thin tile reveals and the glazed blue ceramic band.
            if inside:
                for lo,hi,m in [(.75,1.96,'tunnel tile'),(1.96,2.52,'tunnel blue'),(2.52,3.67,'chalk')]:
                    strip(q,a,b,sign,.114,lambda r:r[3]+lo,lambda r:r[3]+hi,m)
                strip(q,a,b,sign,.114,lambda r:r[3]+3.67,soff,'dark')
                strip(q,a,b,sign,.114,soff,top,'tile')
                x=sign*(a[4]-.43)
                extra.beam(pos(a,x,soff-.047),pos(b,sign*(b[4]-.43),soff-.047),.054,'graphite')
                if i%4==1:
                    x,y,z=pos(a,x,soff-.18)
                    d.box(x,y,z,.32,.27,.153,'graphite')
                    d.box(x,y,z-.036,.28,.239,.043,'tunnel lamp')
                if i%6==0:
                    x,y,z=pos(a,sign*(a[4]+.026),a[3]+.42)
                    extra.box(x,y,z,.091,.107,.061,'chalk')
            else:
                if max(top(a)-foot(a),top(b)-foot(b))>.0001:
                    # Leave the first row slightly above the concrete base.
                    strip(q,a,b,sign,.114,lambda r:min(top(r)-.006,foot(r)),top,'wall')
                strip(q,a,b,sign,.114,top,top,'stone',.29)
                if 3.2<u<60:
                    def guard(r,dz):return pos(r,sign*(r[4]+.248),top(r)+dz)
                    if i%2==0:extra.line(guard(a,0),guard(a,1.04),.041,'rail',6)
                    for h in [.48,1.04]:extra.line(guard(a,h),guard(b,h),.034,'rail',6)
                if (16<u<65 or 96<u<115) and i%2==1:
                    x,y,z=pos(a,sign*(a[4]+.682),top(a)-.158)
                    instance(s,bpy.data.meshes['Tevy · hazel-shrub'],(x,y,z),degrees(atan2(-a[5],a[6]))+180*(i%3==1),'文畅 · 坡顶绿带',(1.58,.785,.89+.14*cos(i)))
            # Delineate full-height tile seams and horizontal panel courses.
            if min(top(a)-a[3],top(b)-b[3])>1.03:
                limit=lambda r:soff if inside else top(r)
                extra.beam(pos(a,sign*(a[4]+.107),a[3]+.75),pos(a,sign*(a[4]+.107),limit(a)),.013,'joint')
                for h in ([1.96,2.52] if inside else [1.54,2.33,3.12,3.91,4.7,5.49,6.28]):
                    if min(limit(a)-a[3],limit(b)-b[3])<=h:continue
                    extra.beam(pos(a,sign*(a[4]+.108),a[3]+h),pos(b,sign*(b[4]+.108),b[3]+h),.014,'joint')
        if inside:
            q.plate([pos(r,sign*(r[4]+.114),soff) for r,sign in ((a,1),(b,1),(b,-1),(a,-1))],'dark')
            # The top fill ends at the existing street shoulders rather than
            # intersecting the existing deck.

    for u,forward in [(begin,1),(end,-1)]:
        a=min(rows,key=lambda r:abs(r[0]-u))
        n=Vector(a[5:7])*forward
        ang=degrees(atan2(n.y,n.x))-180
        x,y=a[1:3]
        z=min(a[7:])+.105
        w=a[4]+.114
        # Camera approaches from local -Y. Front-facing normal is against travel.
        role=Shape();fine=Shape()
        role.pane(0,0,soff,2*w,z-soff,'tile')
        for off in np.linspace(-w,w,16):
            fine.box(off,-.006,soff,.012,.012,z-soff,'joint')
        for h in np.linspace(soff,z,5):
            fine.box(0,-.006,h,w*2,.013,.012,'joint')
        words(role,'文畅',0,-.032,(z+soff)/2,.81,1.68,'tunnel gilt',font='simkai.ttf')
        d.join(role,x,y,a=ang)
        extra.join(fine,x,y,a=ang)
        if forward==1:
            for j in range(-5,6):
                x1,y1=frame((x,y),ang,j*.754,.29)
                instance(s,bpy.data.meshes['Tevy · hazel-shrub'],(x1,y1,z-.11),ang+180*(j%2),'文畅 · 洞顶藤丛',(.97,.95,.4+.11*sin(j*1.3)))


def run():
    C['dual']=C['route']
    mat('tunnel blue','3279ab',.34)
    mat('tunnel tile','d4cbb3',.51,.18)
    mat('tunnel gilt','f1bd55',.42,.28)
    mat('tunnel lamp','fffbf1',.45,2.95)
    layout(s,'south_grade',scales={'文畅 · 路边与坡沿':4.16,'文畅 · 文德楼侧路':4.34})
    with gzip.open(ROOT/'south_grade.json.gz','rt',encoding='utf8')as f:data=json.load(f)
    q=Shape();d=Shape();extra=Shape()
    rows=np.array(data['profile'])
    assembly(q,d,rows,data['roof'],extra)
    o=q.part(s,W,True,4.6,target=W)
    o['profileR11']=json.dumps([list(r[1:7])for r in rows],separators=(',',':'))
    d.part(s,'文畅 · 题字与双排灯具',False)
    extra.part(s,'R11.M 文畅 · 灰缝与栏杆',False)

