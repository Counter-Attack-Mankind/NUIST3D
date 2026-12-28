"""水雲方. The origin is the NE glazed edge at the +0.846 forecourt datum."""
from kit import *
from applyplan import insert
from letter import words
L=63.65
W=40.25
DECK=.846
def shell(q,d,glass,inside):
    # A167 & A171: 35 full bays between two half-width end panels.
    mat=finish_material('pool glass','385865',.2,.19)
    bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Alpha'].default_value=.44
    mat.diffuse_color=(*mat.diffuse_color[:3],.44)
    mat.surface_render_method='BLENDED'
    finish_material('pool water','327a83',.21,.09)
    finish_material('pool mat','8b424a',.75)
    q.box(-L/2,W/2,-.948,L,W,.94,'aggregate')
    # Continuous inside paving and water plane separated by the pool's four coping edges.
    cx,cy=-L/2,W/2
    inside.prism(rect(cx,cy,L,W),-.008,.008,'paving',[rect(cx,cy,50.46,25.46)])
    inside.prism(rect(cx,cy,50.46,25.46),-.008,.026,'chalk',[rect(cx,cy,50,25)])
    inside.box(cx,cy,-.007,50,25,.003,'pool water')
    inside.box(cx,cy-13.55,0,50,1.57,.025,'pool mat')
    for i in range(1,10):
        y=cy-12.5+2.5*i
        for a,b,m in [(-25,-20,'pool mat'),(-20,20,'blue' if i%2 else 'frame'),(20,25,'pool mat')]:
            inside.line((cx+a,y,.043),(cx+b,y,.043),.055,m)
    def upper(y):return 10.39+3.72*4*y*(W-y)/W**2
    def lower(y):return 9.42-2.15*4*y*(W-y)/W**2
    def hoop(u,x,lo,y0,y1,height,mat,thick=.2):
        yy=np.linspace(y0,y1,max(3,ceil((y1-y0)/1.15)+1))
        poly=[(x,y,lo(y)+height)for y in yy]+[(x,y,lo(y)) for y in yy[::-1]]
        u.panel(poly,(thick,0,0),mat)
    # Standing seam aluminium, open clerestory and actual rolled end section.
    for a,b in [(-1.12,15.4),(24.84,W+1.12)]:
        hoop(q,-L-.82,upper,a,b,.235,'silver',L+1.64)
        for x in np.linspace(-L-.78,.78,76):
            hoop(d,x,lambda y:upper(y)+.22,a,b,.063,'frame',.043)
    # Rooflight ends are closed at each gable. Rooflight sits above the curved skin.
    for x in [-L-.82,-7.2]:
        hoop(q,x,upper,15.4,24.84,.235,'silver',8.02)
    for y in [15.4,24.84]:
        q.box(cx,y,upper(y)+.21,L-14.4,.13,1.69,'aqua')
        for x in np.linspace(-L+7.16,-7.16,42):
            d.box(x,y,upper(y)+.19,.085,.19,1.78,'frame')
        d.box(cx,y,upper(y)+1.63,L-14.3,.2,.068,'frame')
    for x in [-L+7.13,-7.13]:q.box(x,20.12,upper(15.4)+.225,.14,9.59,1.78,'aqua')
    hoop(q,-L+7,lambda y:upper(y)+1.67,15.2,25,.194,'silver',L-14)
    for x in [-L,-.03]:
        ys=np.linspace(0,W,41)
        q.panel([(x,y,upper(y)+.09)for y in ys]+[(x,y,lower(y))for y in ys[::-1]],(.03,0,0),'frost')
        outer=x+(.75 if x> -1 else -.88)
        for f,dy in [(upper,.05),(lower,-.11)]:
            hoop(q,outer,lambda y:f(y)+dy,-.44,W+.44,.222,'silver',.158)
        for i in range(1,40):
            y=ys[i]
            d.box(x+.015,y,lower(y),.064,.032,upper(y)-lower(y),'satin')
        hoop(q,x-.84 if x<-1 else x,lower,-.2,W+.2,.129,'frame',.87)
    # Clear height derived from the five visible transoms. No solid white block behind the glazing.
    for y in [0,W]:
        sign=-1 if y==0 else 1
        q.box(cx,y,9.38,L+.98,.46,1.0,'frame')
        q.box(cx,y+sign*.318,9.38,L+.72,.38,.19,'chalk')
        q.box(cx,y,.0,L,.22,.28,'aggregate')
        xlist=[-L,*np.linspace(-L+L/72,-L/72,36),0]
        for j,(a,b) in enumerate(seg(xlist)):
            glass.plate([(a,y,.28),(b,y,.28),(b,y,9.38),(a,y,9.38)][::(-sign)],'pool glass')
        for x in xlist:d.box(x,y+sign*.028,.264,.071,.13,9.12,'frame')
        for z in [2.96,5.48,6.71,8.07]:
            cut=18.57 if z==8.07 and y==0 else 0
            d.box(cx-cut/2,y+sign*.042,z-.044,L-cut,.125,.088,'frame')
        for x in np.linspace(-L+1.51,-1.51,8):
            q.box(x,y-sign*.55,0,.53,.75,10.18,'satin')
        for x in np.linspace(-L+4,-4,11):
            d.box(x,y-sign*.071,7.19,1.24,.17,.65,'shade')
            d.box(x,y+sign*.015,7.18,1.28,.13,.067,'rail')
    for x in (0,-L):
        q.box(x,W/2,0,.24,W,.29,'aggregate')
        for y0,y1 in seg(list(np.linspace(0,W,23))):
            pts=[(x,y0,.29),(x,y1,.29),(x,y1,lower(y1)),(x,y0,lower(y0))]
            glass.plate(pts if x==0 else pts[::-1],'pool glass')
            d.box(x,y0,.25,.12,.073,lower(y0)-.25,'rail')
        for z in [2.96,5.48]:d.box(x,W/2,z,.15,W,.092,'rail')
    # Lightweight triangular roof trusses behind the curtain wall.
    for x in np.linspace(-L+1.51,-1.51,8):
        yy=np.linspace(.35,W-.35,21)
        for j,(a,b) in enumerate(seg(list(yy))):
            z=lambda y:upper(y)-.30
            inside.beam((x,a,z(a)),(x,b,z(b)),.19,'frame')
            inside.beam((x,a,z(a)-1.07),(x,b,z(b)-1.07),.135,'frame')
            inside.beam((x,a,z(a)-(j%2)*1.07),(x,b,z(b)-(1-j%2)*1.07),.11,'frame')
    for y in np.linspace(1.46,W-1.46,14):inside.box(cx,y,upper(y)-.21,L,.12,.15,'frame')
    # Double service doors visible in the final part of the ground clip.
    d.box(-17.05,-.09,0,2.22,.18,.285,'aggregate')
    for x in [-18.16,-17.06,-15.96]:
        d.box(x,-.086,.21,.081,.156,2.78,'chalk')
        d.box(x+.19,-.22,1.07,.036,.04,.54,'rail')
    d.box(-17.06,-.156,2.91,2.29,.136,.088,'chalk')
    d.box(-17.06,-.154,1.54,2.24,.12,.063,'chalk')
def annex(q,d):
    # Sand-coloured stone cladding, recessed doors and orange return wall.
    b=[(-L,-24.8),(-22.35,-24.8),(-22.35,-7.55),(-18.71,-7.55),(-18.71,-.13),(-L,-.13)]
    q.prism(b,-.934,6.21,'sand',top='aggregate')
    q.prism(b,5.276,.107,'rail',top='paving')
    for a,c in seg(b,True):
        d.beam((*a,5.402),(*c,5.402),.085,'graphite')
    for x,a,b in [(-22.35,-24.8,-7.55),(-18.71,-7.55,-.13)]:
        for z in np.linspace(.18,5.25,7):
            d.box(x+.0035,(a+b)/2,z,.008,b-a,.021,'coated')
        for y in np.arange(a,b,1.34):
            d.box(x+.004,y,0,.009,.017,5.3,'coated')
    for z in np.linspace(.18,5.25,7):
        d.box(-43,-24.805,z,41.1,.012,.021,'coated')
    for x in np.arange(-L,-22.4,1.34):
        d.box(x,-24.807,-.73,.018,.018,5.97,'coated')
    # Corner wrap and side window.
    for x,y,a,w,n in [(-22.35,-22.91,90,3.63,4),(-28.05,-24.8,0,10.94,10),(-18.71,-5.77,90,2.95,3)]:
        i=len(d.v)
        d.box(0,-.065,1.09,w,.12,1.73,'graphite')
        for j in range(n):
            d.box(-w/2+(j+.5)*w/n,-.128,1.18,w/n-.085,.05,1.53,'pane')
        d.box(0,-.156,1.075,w+.05,.245,.068,'coated')
        d.rotate(i,a,x,y)
    for y in [-16.28,-7.55]:
        q.box(-20.13,y,4.064,4.494,.101,.38,'orange')
    q.box(-20.12,-11.92,3.873,4.51,8.86,.58,'orange')
    q.box(-20.12,-11.92,3.855,4.49,8.82,.018,'umber')
    q.box(-20.12,-11.92,4.453,4.51,8.86,.062,'rail')
    q.box(-20.12,-7.69,.04,4.51,.41,3.833,'orange')
    for y in np.linspace(-16.19,-7.6,9):
        d.box(-17.858,y,3.873,.018,.017,.577,'umber')
    for x in np.linspace(-22.31,-17.92,6):
        d.box(x,-7.906,.13,.019,.011,3.742,'umber')
        d.box(x,-16.355,3.88,.02,.022,.555,'umber')
    for z in [.18,1.02,1.85,2.69,3.53]:
        d.box(-20.12,-7.907,z,4.43,.018,.02,'umber')
    d.box(-20.22,-7.937,1.12,3.71,.059,1.32,'shell')
    for z in [1.3,1.73,2.06]:d.box(-20.22,-7.98,z,3.46,.034,.048,'seam')
    d.box(-20.22,-7.98,2.37,3.61,.04,.13,'umber')
    for x in [-21.79,-20.87,-19.95,-19.03]:
        for y in [-14.47,-10.61]:d.round(x,y,3.84,.075,.034,'chalk',n=10)
    for j in range(2):
        q.box(-21.619+.345*j,-11.872,0,.345,7.53,.32-.16*j,'warm')
    q.box(-22.071,-11.872,0,.558,7.52,.32,'warm')
    q.box(-22.23,-11.9,.32,.24,7.95,3.554,'shade')
    for j in range(8):
        y=-15.78+(j+.5)*.969
        d.box(-22.101,y,.39,.095,.898,2.66,'aqua')
        d.box(-22.025,y,1.76,.09,.93,.055,'frame')
        d.box(-22.01,y-.334,1.06,.056,.059,.61,'rail')
        d.box(-22.03,y,3.15,.064,.94,.62,'blue')
    q.box(-18.699,-2.26,0,.21,1.32,2.69,'graphite')
    q.box(-18.36,-2.26,0,.7,1.63,.17,'warm')
    q.box(-18.37,-2.26,3.43,.89,1.88,.127,'orange')
    for y in [-14.21,-11.86,-9.51]:
        d.box(-18.48,y,4.503,.058,.061,.54,'rail')
    for char,y in zip('水雲方',(-14.21,-11.86,-9.51)):
        words(d,char,-18.39,y,5.17,1.044,1,'sign',90,'msyhbd.ttc' if char=='雲' else 'STXINGKA.TTF')
    # The roof behind the parapet is partly screened; keep a short visible service rail only.
    d.rail([(-L+.6,-24.34,5.39),(-22.97,-24.34,5.39),(-22.97,-17.0,5.39)],.34,2.4,.014,'rail',1)
def run():
    tag='a166–179 / w883–958 / NSIG 2019'
    temp=Site('W1114843838',tag)
    ground=insert(temp,'court',{'泳馆前庭':3.68,'泳馆踏步':2.81,'泳馆铺砖':1.47,'泳馆草地':7.2})
    site=Site(temp.key,tag,ground.p[:2],ground.angle,DECK)
    q,d,g,I=[Parts()for i in range(4)]
    shell(q,d,g,I)
    annex(q,d)
    o=q.create(site)
    o['design']='水雲方 · 弧形屋面与角厅'
    o['height_m']=max(z for x,y,z in q.v)+DECK
    o['basis']='2024 OSM 长边与公开泳池尺度约束，屋面高程按透视估算'
    o['forecourt_z_m']=DECK
    g.create(site,'水雲方 · 玻璃幕墙')
    d.create(site,'水雲方 · 分格肋条、门窗及题字',False)
    I.create(site,'水雲方 · 泳道与三角桁架',False)
    from pool_detail import run as decorate
    decorate(site,ground)

