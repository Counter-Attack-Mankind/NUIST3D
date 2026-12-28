"""W881–891, W959–991 and the two-storey west background in W923–926."""
from kit import *
from pool_detail import shrubs,place
def lights(d,x,y,z,w,h,bars=True,shade='aqua',cols=3,frame='frame'):
    d.box(x,y-.045,z,w,.105,h,'graphite')
    d.box(x,y-.104,z+.072,w-.12,.035,h-.15,shade)
    for j in range(1,cols):
        d.box(x+w*(j/cols-.5),y-.141,z+.07,.032,.05,h-.14,frame)
    for v in (.23,.73):
        d.box(x,y-.149,z+h*v,w-.089,.058,.042,frame)
    d.box(x,y-.133,z-.058,w+.13,.24,.067,'rail')
    if bars:
        n=max(4,round(w/.151))
        for j in range(n):
            d.box(x+w*((j+.5)/n-.5),y-.19,z+.03,.018,.031,h-.01,'rail')
        for t in (.13,.6):d.box(x,y-.185,z+t*h,w,.043,.028,'rail')
def gable(q,d,y,w):
    # Four full vertical strips. A circular louver occupies the peak.
    poly=[(-w/2,y,8.65),(-w/2,y,10.12),(-4.9,y,10.28),(-1.49,y,11.4),(-1.49,y,11.75),(1.49,y,11.75),(1.49,y,11.4),(4.9,y,10.28),(w/2,y,10.12),(w/2,y,8.65)]
    q.panel(poly,(0,.42,0),'chalk')
    for a,b in seg(poly[1:-1]):
        d.beam(a,b,.096,'rail',.36)
    d.line((0,y,9.86),(0,y-.083,9.86),.476,'graphite',28)
    for z in np.linspace(-.4,.4,8):
        d.box(0,y-.101,9.836+z,2*sqrt(.47**2-z*z),.065,.053,'silver')
    for i,x in enumerate([-5.1,-2.82,-.54,4.75]):
        d.box(x,y-.038,.31,1.88,.091,7.54,'coated')
        d.box(x,y-.103,.51,1.73,.059,7.11,'chalk')
        for j in range(2):lights(d,x,y-.108,.76+4.27*j,1.73,2.58,True,'frost')
    for x in (-w/2+.19,w/2-.19):
        d.box(x,y-.099,0,.39,.24,9.56,'ivory')
        d.box(x,y-.12,8.5,.48,.29,.38,'chalk')
def climate(d,x,y,z):
    d.box(x,y-.27,z,.91,.53,.64,'ivory')
    d.line((x-.082,y-.543,z+.32),(x-.082,y-.567,z+.32),.247,'rail',16)
    for i in range(5):d.box(x-.09,y-.578,z+.156+.082*i,.42,.011,.022,'chalk')
def microwave():
    # West parking replaces the westernmost 5.4 m of the estimated rectangular extrusion.
    site=Site('A06','w881–889 / 959–989',angle=-81.646)
    q=Parts();d=Parts()
    w=14.83;y=-8.23;end=13.69
    q.box(0,(y+end)/2,-.079,w,end-y,8.73,'chalk')
    q.box(0,(y+end)/2,8.65,w-.2,end-y-.19,.183,'stone')
    gable(q,d,y,w)
    for side in (-1,1):
        s=Parts()
        for i in range(5):
            x=2.02+4.42*i
            for j in range(2):
                if j==0 and i==1 and side==1:continue
                lights(s,x,0,1.07+4.05*j,1.83,2.34,True,'pane')
            if i in (0,3):climate(s,x-.52,0,4.22)
        s.box((end-y)/2,-.12,8.55,end-y,.34,.32,'rail')
        d.join(s,w*.5*side,y if side==1 else end,0,90*side)
    q.box(w/2+.61,-2.69,3.55,1.59,4.71,.34,'frame')
    q.box(w/2+.058,-2.69,.64,.129,2.06,2.7,'shade')
    for x in [-.5,0,.5]:d.box(w/2+.15,-2.69+x,.68,.038,.052,2.64,'frame')
    # Side ramp alongside the shrubs in w970.
    q.panel([(w/2,-8.2,.025),(w/2,-4.16,.025),(w/2,-4.16,.64),(w/2,-8.2,.08)],(1.38,0,0),'aggregate')
    q.box(w/2+.69,-2.76,.025,1.38,2.8,.615,'aggregate')
    d.rail([(w/2+1.35,-8.19,.08),(w/2+1.35,-4.16,.64),(w/2+1.35,-1.4,.64)],.95,1.6,.03,'rail',2)
    for j in range(4):q.box(w/2+.69,-1.18+.345*j,.025,1.38,.345,.615*(4-j)/4,'stone')
    o=q.create(site);o['height_m']=11.75;o['design']='两层竖窗、圆形百叶与折线山墙'
    o['basis']='临街端按泊位后退约5.46 m，东端沿用校图位置，高度由窗列估读'
    d.create(site,'微波楼 · 格窗与檐下支架',False)
def electro():
    site=Site('A07','w884–890 / 959–982 / dxy.nuist 2025',angle=-82.085)
    q=Parts();d=Parts()
    w=14.05;D=27.05
    q.box(0,0,-.079,w,D,11.97,'chalk')
    q.box(0,0,11.89,w+.6,D+.57,.31,'graphite')
    # Dark tiled hipped eaves and end caps.
    q.loft(rect(0,0,w+.63,D+.61),rect(0,0,w-3.1,D-3.41),12.2,.86,'graphite')
    q.box(0,0,13.06,w-3.1,D-3.41,.061,'stone')
    for side in range(4):
        width,depth=(w,D)if side%2==0 else(D,w)
        n=4 if side%2==0 else 7
        u=Parts();b=Parts()
        for j in range(n):
            x=(j+.5-n/2)*width/n
            door=(side==0 and j==n-1)or(side==3 and j==1)
            for k in range(3):
                if k==0 and door:
                    b.box(x,-.105,.22,1.83,.21,3.06,'shade')
                    b.box(x,-.27,.22,.061,.071,3.04,'frame')
                    b.box(x,-.65,3.63,2.91,1.68,.19,'chalk')
                    b.loft(rect(x,-.7,3.09,1.87),rect(x,-.7,2.3,1.1),3.82,.27,'graphite')
                    b.box(x,-.478,.037,2.41,.88,.183,'stone')
                else:
                    lights(u,x,0,1.05+3.81*k,1.56,2.02,k<2,'pane')
                    u.box(x,-.07,3.064+3.81*k,1.72,.151,.11,'warm')
                    if (k,j)in [(1,1),(2,2),(1,5)]:climate(u,x+.31,0,.38+3.81*k)
        for x in [-width/2+.224,0,width/2-.224]:
            b.box(x,-.058,-.08,.417,.289,13.16,'ivory')
            u.box(x,-.093,13.08,.57,.38,.108,'rail')
            b.loft(rect(x,-.064,.62,.49),rect(x,-.064,.115,.08),13.188,.224,'graphite')
            u.box(x,-.16,3.61,.548,.188,.17,'graphite')
        for j in range(25 if side%2==0 else 52):
            u.box((j+.5)*width/(25 if side%2==0 else 52)-width/2,-.38,12.14,.042,.11,.096,'rail')
        for x in [-width/2+.66,width/2-.66]:u.line((x,-.174,0),(x,-.174,12.11),.056,'frame',8)
        x,y=frame((0,0),side*90,0,-depth/2)
        q.join(b,x,y,0,side*90);d.join(u,x,y,0,side*90)
    o=q.create(site);o['levels_est']=3;o['height_m']=13.412
    o['level_basis']='2025 年电信院答辩地点与视频窗列'
    o['basis']='三层按可见开间和层高比推算'
    d.create(site,'电磁楼 · 深灰窗套、空调及落水管',False)
    # Glazed stair landing appearing at the east end of the micro-wave lab court.
    q=Parts();d=Parts()
    q.box(-w/2-4.35,13.09,-.079,8.7,3.8,12.23,'chalk')
    q.box(-w/2-4.35,13.09,12.151,8.93,4.12,.31,'graphite')
    lights(d,-13.59,11.19,3.72,3.14,7.15,False,'frost',5)
    for i in range(1,9):d.box(-13.59,11.024,3.72+.8*i,3.09,.04,.035,'rail')
    q.box(-13.59,11.08,.11,2.21,.27,2.89,'aqua')
    q.box(-13.59,10.7,3.07,3.51,1.04,.25,'coated')
    for j in range(3):
        for x in [-10.33,-9.32,-8.31]:lights(d,x,11.19,.71+j*3.69,.69,2.65,False,'pane',2)
    q.create(site,'实验楼内院 · 东端楼梯间')
    d.create(site,'实验楼内院 · 楼梯窗格',False)
def north():
    # N01 identification remains disputed. Do not infer a new school name from the candidate wings.
    xy=read(ROOT/'court.json')['origin']
    site=Site('N01','a166–173 / w902–930',xy,97.524)
    q=Parts();d=Parts()
    poly=[(27.65,32.05),(22.71,31.72),(22.08,38.91),(6.92,38.51),
          (6.51,18.3),(6.81,8.04),(22.27,8.38),(22.27,17.5),(28.14,17.92)]
    q.prism(poly,-.078,9.47,'shell',top='stone')
    q.prism(poly,9.392,.113,'rail')
    for i,(a,b) in enumerate(seg(poly,True)):
        l=dist(a,b);heading=degrees(atan2(b[1]-a[1],b[0]-a[0]))
        u=Parts()
        n=max(1,round(l/3.07))
        for j in range(n):
            x=(j+.5)*l/n
            u.box(x,-.057,.42,1.69,.13,7.352,'coated')
            u.box(x,-.143,3.19,1.55,.093,1.753,'frame')
            for z in [.54,4.97]:lights(u,x,-.146,z,1.58,2.71,True,'pane')
        d.join(u,*a,0,heading)
    # Aerial view shows daylight below the connection; keep a clear span.
    q.box(3.35,22.32,4.36,6.56,4.01,3.36,'shell')
    q.box(3.37,22.32,7.72,6.51,4.13,.148,'rail')
    lights(d,3.4,20.313,4.95,4.87,2.12,False,'blue',7)
    o=q.create(site);o['levels_est']=2;o['height_m']=9.505;o['basis']='东侧可见面两层，背侧未定'
    d.create(site,'泳馆北邻 · 双层格窗',False)
def run():
    microwave();electro();north()
    xy=read(ROOT/'court.json')['origin']
    site=Site('A06','w885–891 / w961–987',xy,97.524)
    shrubs(site,[(1.82,-55.35,.84),(1.76,-54.26,.78),(1.6,-53.18,.9),(1.51,-52.01,.83),(.86,-51.21,.88),(.53,-50.24,.82)],.165)
    for j,(x,y) in enumerate([(-3.87,-49.89),(-4.45,-52.75),(-4.65,-60.46)]):
        for tier in 'BMF':
            place(site,'V9 V9.'+tier+' cycle-'+str(2-j%2),'D10.'+tier+' 实验楼电车',x,y,.03612,171-(j%2)*10,1,tier=='B')

