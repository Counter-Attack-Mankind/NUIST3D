"""Wenda ramp, abutments and eastern junction. B117–134, M65–75, R2162."""
from model import *
from terrain import coords,write
from letter import words
s=Site('R11-WD','B117–134 / M65–75 / R2162–2171，栏杆、墙面和警示标识按画面估算',(0,0),0)
W='文达地下通道 · 纵坡与挡墙'
x0,x1=350.528,355.718
def cut(bm,func,point,normal):
    group=[f for f in bm.faces if func(f)]
    if not group:return
    geom=[*{v for f in group for v in f.verts},*{e for f in group for e in f.edges},*group]
    bmesh.ops.bisect_plane(bm,geom=geom,plane_co=point,plane_no=normal,dist=.00014)
def close(o,bm):
    bm.normal_update()
    bm.to_mesh(o.data);bm.free();o.data.update()
    assert not o.data.validate(),o.name
    log(o,s,'ramp')
def delta(x,y):
    a=x<354.001
    y0=np.where(a,196.855+.11355*(x-354.001),196.855+.0801*(x-354.001))
    z0=np.where(a,-10.46+.02663*(x-354.001),-10.46+.03188*(x-354.001))
    w=np.clip((y-y0)/13.75,0,1)
    return z0+(w*w*(3-2*w))*(-9.928-z0)
def adjust(k,offset):
    o=S.objects[k];bm=bmesh.new();bm.from_mesh(o.data)
    for y in [198.6,201.8,205,208.2,211.2]:
        cut(bm,lambda f:any(346<v.co.x<357 and 196.3<v.co.y<211.35 and v.co.z<-9.5 for v in f.verts),(353,y,0),(0,1,0))
    close(o,bm)
    p=coords(o);x,y,z=p.T
    keep=(x>342)&(x<357)&(y>196.3)&(y<211.25)&(z<-9.5)
    new=delta(x,y)+offset
    z[keep]=np.where(z[keep]<-10.11,new[keep]-.209,new[keep])
    write(o,p)
    if offset:return
    # Retain exposed sides from the old lawn down to the new sloping surface.
    q=Shape()
    for sign,xx,yy in [(-1,x0,196.462),(1,x1,196.993)]:
        line=[]
        for y in [yy,198.6,201.8,205,208.2,211.2]:
            x=xx-.41349*(y-yy)
            line.append((x,y,delta(x,y)))
        for a,b in seg(line):
            for d,e,m in [(0,0,'aggregate'),(.151,.151,'curb')]:
                def v(r,z=0):return (r[0]+d*sign,r[1],min(-9.915,max(-10.013,r[2]+.052)) if z else r[2]-.14)
                q.plate([v(a),v(b),v(b,1),v(a,1)],m)
            q.plate([v(a,1),v(b,1),(*b[:2],v(b,1)[2]),(*a[:2],v(a,1)[2])],'curb')
    q.part(s,'文达 · 东口支路渐变侧石')
def align():
    o=S.objects[W];bm=bmesh.new();bm.from_mesh(o.data)
    def side(f):
        if f.material_index not in (2,3):return False
        a=f.calc_center_median()
        return 347<a.x<358 and a.y>196.11
    for x in (x0,x1):cut(bm,side,(x,196,0),(1,0,0))
    old=[f for f in bm.faces if f.material_index==4 or (side(f) and x0<f.calc_center_median().x<x1)]
    assert len(old)>100
    bmesh.ops.delete(bm,geom=old,context='FACES')
    close(o,bm)
    for idx,m in [(0,'West asphalt'),(1,'Yellow11'),(2,'tile'),(3,'stone'),(6,'paving'),(7,'stone')]:
        o.data.materials[idx]=M[m]
    uvmap(o.data,4.14)
    for k,dz in [('R1316175155_0 service',0),('交通 · 边缘白线',.013),('交通 · 中心黄线',.013)]:adjust(k,dz)
def barr(q,l,r,step=.244,h=1.03,foot=False):
    a,b=Vector(l),Vector(r)
    u=Vector((0,0,1));n=ceil((a-b).length/step)
    for j in range(n+1):
        p=a.lerp(b,j/n)
        q.line(p+u*(0 if j%6==0 else .18),p+u*h,.028 if j%6==0 else .016,'silver',6)
    for z in [.175,h]:
        q.line(a+u*z,b+u*z,.04 if z==h else .026,'silver',8)
    if foot:q.beam(a,b,.14,'tile',.16)

def safety(main,detail):
    p=np.array(read(R/'data/central/relief.json')['crossings']['文达']['profile'])
    d=np.diff(p[:,:2],axis=0)
    n=d[:,::-1]*[-1,1]/np.linalg.norm(d,axis=1)[:,None]
    n=np.vstack([n[0],(n[:-1]+n[1:])/2,n[-1]])
    n/=np.sum(n**2,axis=1)[:,None]
    for sign in [-1,1]:
        for i in range(0,8):
            a,b=p[i:i+2]
            def pos(t,offset,z=None):
                x,y,level,w=a+t*(b-a)
                return (*(np.array([x,y])+sign*(w+offset)*(n[i]+t*(n[i+1]-n[i]))),level if z is None else z)
            if i in [1,2,3,4]:
                # Match the existing landings and flights. Two rails with vertical pickets.
                for t,u,dz,h in [(0,.56,a[2]+.16,a[2]+.16),(.56,1,a[2]+.16,b[2]+.16)]:
                    barr(detail,pos(t,.082,dz),pos(u,.082,h),foot=True)
                barr(detail,pos(0,4.10,.05),pos(1,4.10,.05),.292)
            if i<5:
                start=pos(0,-.059,a[2]+.005)
                end=pos(1,-.059,b[2]+.005)
                if i>0:
                    main.plate([start,end,pos(1,-.191,b[2]+.005),pos(0,-.191,a[2]+.005)] if sign<0 else
                          [end,start,pos(0,-.191,a[2]+.005),pos(1,-.191,b[2]+.005)],'中苑 · chalk')
        if sign<0:continue
        for u in (5,6):
            a=p[u]
            detail.beam((*a[:2]-4.79*n[u],a[2]+.016),(*a[:2]+4.79*n[u],a[2]+.016),.047,'joint')
def nameboard():
    # Fascia aligned to the actual western soffit edge. No recreation of a seal/logo.
    basis=np.array([330.580,172.580])
    tangent=np.array([315.630,207.55])-basis
    tangent/=np.linalg.norm(tangent)
    normal=tangent[::-1]*[-1,1]
    centre=basis+tangent*((188.45-basis[1])/tangent[1])+normal*.134
    loc=Site('R11-WD',s.ref,centre,degrees(atan2(-tangent[1],-tangent[0])))
    q=Shape();fine=Shape()
    q.box(0,.035,-5.79,11.05,.095,1.42,'blue')
    q.pane(0,-.016,-5.725,10.95,1.29,'indigo board')
    for h in [-5.79,-4.425]:q.box(0,-.016,h,11.17,.13,.058,'silver')
    words(q,'明德格物 立己达人',.023,-.046,-5.074,.705,.988,'chalk',font='simkai.ttf')
    for sign in (-1,1):
        # Garden walls have dark coping and repeating inset ornamental medallions.
        q.box(sign*7.716,.019,-5.77,4.28,.20,1.735,'wall')
        q.box(sign*7.716,.021,-4.035,4.38,.32,.131,'shade')
        for x in [sign*6.55,sign*8.74]:
            q.pane(x,-.086,-5.13,.496,.496,'stone')
            for angle in np.arange(0,360,45):
                a=radians(angle);b=radians(angle+45)
                fine.beam((x+.259*cos(a),-.107,-4.882+.259*sin(a)),(x+.259*cos(b),-.107,-4.882+.259*sin(b)),.038,'coated')
                fine.beam((x,-.107,-4.882),(x+.254*cos(b),-.107,-4.882+.254*sin(b)),.019,'ink')
    q.part(loc,'文达 · 西侧校训匾与花格',False)
    fine.part(loc,'R11.M 文达 · 格心',False)
def run():
    C['dual']=C['route']
    board=finish_material('indigo board','51437a',.62);board.name='R11 indigo board'
    align()
    nameboard()
    main=Shape();detail=Shape()
    safety(main,detail)
    main.part(s,'文达 · 车道边线',False)
    detail.part(s,'文达 · 台阶不锈钢栏杆')

