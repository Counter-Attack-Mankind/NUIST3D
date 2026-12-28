"""The hall is raised above the western entrance platform and opens onto lateral galleries."""
from kit import *
from letter import words
X,Y=8.75,17.02
Z=.0357
def point(t,z=0,delta=0):
    u=radians(t)
    return ((X+delta)*sin(u),-(Y+delta)*cos(u),z)
def text(q):
    # The handwriting is a visual approximation. Retain kerning and descenders.
    ft=bpy.data.fonts.load('C:/Windows/Fonts/LCALLIG.TTF')
    cu=bpy.data.curves.new('D10 temporary','FONT')
    cu.body='Reading Academy';cu.font=ft;cu.resolution_u=3
    temp=bpy.data.objects.new('D10 letters',cu)
    C['dual'].objects.link(temp)
    bpy.context.view_layer.update()
    mesh=bpy.data.meshes.new_from_object(temp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    x0=min(p.co.x for p in mesh.vertices);x1=max(p.co.x for p in mesh.vertices)
    start=len(q.v)
    for p in mesh.vertices:
        x,y,z=p.co
        u=(x-.5*(x0+x1))*4.48/(x1-x0)
        q.v.append((u,-(Y+.112)*sqrt(1-(u/X)**2),6.542+.726*y-.18*u*u))
    for p in mesh.polygons:
        if p.area>2e-8:q.face(tuple(start+k for k in p.vertices),'champagne')
    bpy.data.objects.remove(temp,do_unlink=True)
    bpy.data.curves.remove(cu);bpy.data.meshes.remove(mesh)
    i=len(q.v)
    words(q,'雷丁学院',0,0,4.246,.94,1.704,'champagne',font='STXINGKA.TTF')
    q.v[i:]=[(x,-(Y+.086)*sqrt(1-(x/X)**2),z)for x,y,z in q.v[i:]]
def entry(q,r,d):
    # Curved, three-stone risers and a ramp at the left of the portal.
    for i in range(3):
        rx=6.42-.35*i;ry=6.17-.37*i
        ring=arc(0,-11.22,rx,-degrees(acos(-5.195/rx)),0,44,ry)
        ring+=[(rx,-9.25),(-5.195,-9.25)]
        q.prism(ring,Z+i*.135,.135,'paving')
    for sign in [-1,1]:
        for x,y in [(3.98,-13.58),(4.92 if sign<0 else 5.65,-11.84),(6.97,-9.46)]:
            q.round(x*sign,y,Z+.395 if x<5 else Z,.319,2.79 if x<5 else 3.14,'silver',n=16)
            d.round(x*sign,y,2.273,.324,.026,'rail',n=16)
    ramp=[(-17.53,Z-.02),(-17.53,Z+.015),(-12.6,.4407),(-10,.4407),(-10,Z-.02)]
    q.panel([(-6.49,y,z)for y,z in ramp],(1.29,0,0),'stone')
    for x in (-6.43,-5.31):
        r.rail([(x,-17.45,Z+.012),(x,-12.6,.445),(x,-10.15,.445)],.89,1.31,.023,'rail',2)
    q.box(0,-9.74,.43,11.42,2.43,2.88,'shade')
    q.box(0,-10.987,.455,2.66,.18,2.26,'dark')
    for j in range(11):
        x=(j-5)*1.096
        d.box(x,-11.084,.447,.068,.058,2.67,'graphite')
        if abs(x)>1.1:
            d.box(x*.919,-11.011,.612,.98,.092,.757,'sign')
            for k in range(5):d.box(x*.919+(k-2)*.16,-11.069,.633,.13,.03,.16+.12*((j+k)%3),'umber')
    for s in [-1,1]:
        d.round(s*.196,-11.269,1.348,.025,.68,'satin',n=8)
        d.box(s*2.65,-11.042,1.68,.637,.092,1.05,'ivory')
        for i in range(4):d.box(s*2.65,-11.108,1.813+i*.213,.49,.042,.025,'joint')
def run(site):
    q=Parts();d=Parts();r=Parts()
    finish_material('smoke','242831',.147,.42)
    finish_material('copper','393335',.155,.47)
    finish_material('champagne','d3b882',.29,.64)
    entry(q,r,d)
    # Split the elliptical shell along glass and stone joints. The non-structural seams use no decals.
    outline=[point(t)[:2]for t in np.arange(0,360,4)]
    inner=[point(t,0,-.55)[:2] for t in np.arange(0,360,4)]
    # Leave the entrance porch open underneath the projecting floor.
    rear=[point(t,0,-.65)[:2]for t in np.linspace(53,307,64)]
    q.prism(rear,Z-.128,3.28,'pane')
    q.prism(outline,3.073,.154,'joint')
    d.prism(inner,3.034,.046,'coated')
    for x in [-3.15,-1.72,0,1.72,3.15]:
        for y in [-14.76,-12.5]:
            if (x/8.2)**2+(y/16.5)**2<.989:d.round(x,y,3.012,.054,.04,'ivory',n=8)
    q.prism(outline,3.214,2.202,'chalk')
    # First and last broad panes span about 27 degrees per side. Side windows are interrupted by bands.
    for a,b in seg(list(np.arange(-28,332+1,4))):
        flag=-28<=a<28 or 152<=a<208
        window=50<=a<82 or 98<=a<130 or 230<=a<262 or 278<=a<310
        mat='smoke' if flag else 'chalk'
        def section(lo,hi,m):
            q.plate([point(a,lo),point(b,lo),point(b,hi),point(a,hi)],m)
        if flag:
            section(5.416,12.79,mat if a%16 else 'copper')
            d.beam(point(a,5.416,.016),point(a,12.78,.016),.042,'graphite')
        elif window:
            for low,high,mm in [(5.416,5.97,'chalk'),(5.97,7.87,'frost'),(7.87,9.63,'chalk'),(9.63,11.61,'frost'),(11.61,12.79,'chalk')]:
                section(low,high,mm)
                if mm=='frost':d.beam(point(a,low,.025),point(a,high,.025),.071,'chalk')
        else:section(5.416,12.79,mat)
        for h in ([6.67,8.16,9.68,10.34,11.54] if flag else [7.25,10.2]):
            d.beam(point(a,h,.012),point(b,h,.012),.026,'graphite' if flag else 'warm')
    q.prism(outline,12.79,.23,'basalt')
    q.prism([point(t,0,-.288)[:2]for t in np.arange(0,360,4)],13.02,.04,'warm')
    for x in np.linspace(-8.3,8.3,36):
        y=16.53*sqrt(1-(x/8.42)**2)
        d.box(x,0,13.047,.055,2*y,.064,'rail')
    for s in [-1,1]:
        d.line((s*1.66,-5.14,13.13),(s*1.66,5.14,13.13),.065,'rail')
        d.line((-1.66,s*5.14,13.13),(1.66,s*5.14,13.13),.065,'rail')
    text(d)
    q.create(site,replace='培训楼 · 椭圆连接厅（候选）')
    r.create(site,'雷丁 · 门前坡道扶手')
    d.create(site,'雷丁 · 双语题字、玻璃压条与门扇',False)

