"""Stone returns, slit windows and curtain walls of Yuejiang."""
from kit import *
from letter import words
def light(q,d,x,z,w,h,top,seq):
    m=['lin slate','lin teal','lin grey','pane','ac tint','ac tint','lib curtains','ac teal'][seq%8]
    q.box(x,-.081,z,w,.18,h,m)
    g='graphite' if top else 'pearl'
    for k in [-1,1]:
        d.box(x+k*(w-.048)*.5,-.182,z,.052,.108,h,'graphite')
    d.box(x,-.189,z+h*.614,w,.075,.047,'rail')
    if w>1.37:d.box(x,-.188,z,.052,.102,h,'frame')
    if (top and seq%5==2)or(not top and seq%19==2):
        w2=w*.472 if w>1.37 else w*.944
        u=x-w*.25 if w>1.37 else x
        a,b=z+.046,z+h*.596
        q.panel([(u+j*w2*.5,y,t)for j,y,t in [(-1,-.704,a),(1,-.704,a),(1,-.227,b),(-1,-.227,b)]],(0,-.056,0),'lin sky')
        for k in [-1,1]:
            u2=u+k*w2*.5
            d.beam((u2,-.757,a),(u2,-.279,b),.047,'rail')
        d.box(u,-.765,a,w2,.07,.066,'silver')
def elevation(q,d,L,count,a,b,first=0,wide=False,banner=False):
    # Face of the recessed glazing is the bottom of each 0.54 m deep opening.
    step=(b-a)/count
    levels=[(.883,4.423),(6.781,2.757),(10.575,2.754),(14.333,2.754),(18.06,2.736),(21.97,2.991)]
    start=.005 if first==0 else 6.086
    q.box(L/2,.143,start,L,.263,25.621-start,'lin stone')
    for i,(z,h) in enumerate(levels):
        if i<first:continue
        top=i==5
        z0=levels[i-1][0]+levels[i-1][1] if i>first else start
        w=step*(.709 if top else (.584 if wide else .471))
        q.box(L/2,-.246,z0,L,.593,z-z0,'pearl')
        q.box(a/2,-.278,z,a,.614,h,'pearl')
        q.box((b+L)/2,-.279,z,L-b,.616,h,'pearl')
        for j in range(count):
            x=a+(j+.5)*step
            light(q,d,x,z,w,h,top,j*7+i*5)
            for k in [-1,1]:
                g=(step-w)/2
                q.box(x+k*(w+g)*.5,-.273,z,g,.633,h,'pearl')
                if top and k==-1:
                    q.box(x-step*.5,-.579,z,.156,.447,3.624,'graphite')
        if not wide:
            for k in range(1,count+1):
                d.box(a+k*step,-.592,z,.015,.014,h,'tile')
            for j in range(1,4):
                d.box(a/2,-.584,z+j*h/4,a,.019,.013,'tile')
                d.box((L+b)/2,-.592,z+j*h/4,L-b,.015,.02,'warm')
    q.box(L/2,-.273,24.961,L,.645,.676,'pearl')
    q.box(L/2,-.412,25.602,L+.198,.948,.158,'rail')
    if banner:
        for i,c in enumerate('阅江楼'):
            words(d,c,L-6.911,-.877,17.126-1.686*i,1.369,1.42,'graphite',font='STXINGKA.TTF')
            words(d,c,L-6.88,-.909,17.18-1.686*i,1.334,1.42,'chalk',font='STXINGKA.TTF')
            for k in [-1,1]:
                q.box(L-6.923+k*.254,-.723,16.75-1.686*i,.109,.411,.669,'rail')
def side(q,d,start,end,n,first=0,wide=False,banner=False):
    l=dist(start,end)
    u,v=Parts(),Parts()
    elevation(u,v,l,n,1.389,l-(8.197 if banner else 1.398),first,wide,banner)
    angle=degrees(atan2(end[1]-start[1],end[0]-start[0]))
    q.join(u,*start,0,angle);d.join(v,*start,0,angle)
def badge(s,x=35.31,y=-26.577,z=19.501):
    # Reuse the already-packed local study asset. Retain the project's branding switch.
    if S.get('branding')=='omitted':return
    old=S.objects['LIN · south · 校徽底盘']
    for src,tag in [(old,'底盘'),(S.objects['LIN · south · 南京信息工程大学'],'图案')]:
        mesh=src.data.copy()
        bm=bmesh.new();bm.from_mesh(mesh)
        if src==old:
            for v in bm.verts:
                if v.co.y<-.61 and abs(v.co.x+16.34)<.444 and .31<abs(v.co.z-68.8)<.461:
                    v.co.y=-.594
        else:
            bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.x>-14.745],context='VERTS')
        bm.to_mesh(mesh);bm.free();mesh.update()
        assert len(mesh.polygons)>50
        o=bpy.data.objects.new('D10 · 阅江楼 · 入口校徽'+tag,mesh)
        o['notice']='仅本地复原，公开分发前须核实授权'
        C['dual'].objects.link(o)
        r=.549
        o.rotation_euler.z=radians(s.angle)
        o.scale=(r,.538,r);o.location=s.point(x+16.34*r,y,z-68.8*r)
        mark(o,s.key,s.ref,False)
def roof(s,q,d,ring,hole):
    q.prism(ring,25.347,.339,'pearl',[hole],top='dressed')
    for polygon in [ring,hole]:
        for p,r in seg(polygon,True):q.beam((*p,25.749),(*r,25.749),.181,'rail')
    for x in range(-36,41,6):
        spans=[(-25.89,25.213)] if x<-31 or x>17 else [(-25.924,-13.754),(15.941,25.26)]
        for a,b in spans:d.box(x,(a+b)/2,25.686,.066,b-a,.012,'chalk')
    for y in range(-24,25,6):
        spans=[(-41.063,41.249)] if y<-14 or y>16 else [(-41.16,-31.182),(17.305,41.239)]
        for a,b in spans:d.box((a+b)/2,y,25.687,b-a,.064,.013,'chalk')
    for x,y,w,a in [(-10.726,-17.027,11.564,0),(-29.774,21.225,6.871,-90),(36.465,3.282,5.777,90)]:
        p=Parts()
        p.box(0,0,25.678,w,5.336,3.441,'pearl')
        p.box(0,0,29.114,w+.321,5.543,.187,'dressed')
        p.box(w/2,0,25.687,.164,1.594,2.367,'ac tint')
        p.box(w/2+.287,0,28.047,.942,2.029,.114,'tile')
        q.join(p,x,y,0,a)
def palms(s,d,x,y):
    # Paired potted cycads at two of the rectangular piers.
    q=Parts()
    q.round(x,y,.795,.278,.413,'bronze',.428,14)
    q.round(x,y,1.205,.451,.107,'coated',.46,14)
    d.round(x,y,1.306,.392,.033,'soil',n=12)
    d.round(x,y,1.326,.122,.393,'wood deck',.175,10)
    for i in range(21):
        t=i*2.39996
        a=Vector((cos(t),sin(t),0));b=Vector((-sin(t),cos(t),0))
        start=Vector((x,y,1.642))
        def point(u):
            return start+a*u*(.857-i*.018)+Vector((0,0,(1.241+.017*i)*u-1.364*u*u*(1-i*.036)))
        for j in range(4):d.line(point(j/4),point((j+1)/4),.015,'reed',4,.011)
        for j in range(1,16):
            u=j/16;r=point(u)
            width=.166*sin(pi*u)**.47
            for k in [-1,1]:
                d.plate([tuple(r),tuple(r+b*.4*width*k+a*.055+Vector((0,0,.019))),tuple(r+b*width*k+a*.129),tuple(r+b*.26*width*k+a*.089)][::k],'banana' if (j+i)%7 else 'reed')
    q.create(s,'阅江楼 · 门外盆栽')

