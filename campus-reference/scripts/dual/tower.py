"""Longwang / Changwang radar tower. The upper bearing plane is at local 42 m."""
from kit import *
def dome(q,z,r,base_radius,mat='radome',n=56,rows=28):
    # spherical zone beginning exactly on the support ring
    h=sqrt(r*r-base_radius*base_radius)
    low=-acos(base_radius/r)
    angle=[low*(1-i/10)for i in range(10)]+[pi*.5*i/(rows-10) for i in range(rows-10)]
    start=len(q.v)
    for a in angle:
        q.v.extend((r*cos(a)*cos(2*pi*i/n),r*cos(a)*sin(2*pi*i/n),z+h+r*sin(a))for i in range(n))
    q.v.append((0,0,z+h+r))
    for j in range(rows):
        for i in range(n):
            a=start+j*n+i;b=start+j*n+(i+1)%n
            q.face((a,b,b+n,a+n) if j<rows-1 else (a,b,len(q.v)-1),mat)
    return z+h+r
def band(q,w,c,z,h,m):
    q.prism(clipped(w,w,c),z,h,m)
def run():
    site=Site('A11','a121–135 / w274–307 / NUIST 2020-04-22',angle=10.2)
    q=Parts();d=Parts()
    band(q,10.22,2.68,-.08,1.88,'stone')
    band(q,10.36,2.72,1.8,.13,'aggregate')
    for i in range(11):
        q.box(5.18+(.5+i)*.335,0,-.035,.335,5.03,1.965-i*1.93/11,'stone')
    for side in [-1,1]:
        y=2.515*side
        q.panel([(5.14,y,-.03),(8.866,y,-.03),(8.866,y,.45),(5.14,y,2.25)],(0,.23*side,0),'wall')
        q.beam((5.16,2.63*side,2.267),(8.85,2.63*side,.48),.265,'stone',.082)
    ring=clipped(10.09,10.09,2.63)
    ring=ring[2:]+ring[:2]
    d.rail([(x,y,1.93)for x,y in ring],.91,1.35,.032,'coated',2)
    for a,b in seg(ring):
        for i in range(1,10):
            x,y=Vector(a).lerp(Vector(b),i/10)
            d.box(x,y,1.94,.023,.023,.87,'rail')
    # Octagonal shaft with recessed strips on the chamfers. Short windows above the shoulder.
    shaft_start=len(q.v);trim_start=len(d.v)
    width=6.32;cut=1.43
    band(q,width,cut,1.93,28.52,'shell')
    band(q,6.35,1.44,1.93,.36,'warm')
    band(q,6.49,1.33,27.06,3.39,'shell')
    for j in range(4):
        k=len(d.v)
        for z in [5.34,10.6,14.7,18.3,21.58,24.99,27.02]:
            d.box(0,-3.163,z,3.46,.012,.026,'seam')
        d.box(0,-3.165,2.29,.021,.011,24.76,'seam')
        d.box(0,-3.25,27.06,.021,.012,3.39,'seam')
        d.rotate(k,j*90)
        k=len(d.v)
        y=-(width-cut)/sqrt(2)
        d.box(0,y-.023,3.94,.88,.058,21.95,'shade')
        for x in [-.442,.442,0]:d.box(x,y-.071,3.94,.046,.048,21.96,'graphite')
        for side in [-1,1]:
            d.box(.504*side,y-.052,2.3,.067,.116,24.75,'warm')
        for i in range(19):
            z=3.94+i*(21.94/18)
            if i<18:
                d.box(-.2,y-.064,z+.043,.345,.026,1.134,'pane' if i%3 else 'blue')
            d.box(0,y-.106,z,.91,.047,.05,'coated')
        y=-(6.49-1.33)/sqrt(2)
        d.box(0,y-.018,28.24,.89,.052,1.22,'shade')
        d.box(.09,y-.062,28.24,.048,.055,1.22,'coated')
        d.box(0,y-.095,28.18,1.02,.2,.06,'rail')
        d.rotate(k,j*90+45)
    q.rotate(shaft_start,-45)
    d.rotate(trim_start,-45)
    # Eastern ground-level opening, lintel and visible lateral jambs.
    q.box(3.479,0,1.93,.144,1.68,2.67,'dark')
    q.box(3.861,0,4.6,1.24,2.52,.17,'stone')
    for y in [-.42,.42]:
        d.box(3.592,y,1.96,.056,.74,2.35,'bronze')
        d.box(3.628,y,2.64,.027,.59,1.52,'shade')
        d.box(3.683,.19*(1 if y>0 else -1),2.68,.05,.04,.52,'rail')
    # Two independent galleries, a reduced support, ventilated perimeter and dome seat.
    qa=len(q.v);da=len(d.v)
    band(q,8.93,1.22,30.45,2.86,'shell')
    band(q,8.65,1.2,33.31,.162,'dark')
    band(q,8.93,1.22,33.472,.32,'shell')
    band(q,9.03,1.26,33.792,.058,'rail')
    band(q,6.31,1.13,33.85,1.97,'warm')
    band(q,10.91,1.47,35.82,1.13,'shell')
    band(q,10.64,1.43,36.95,2.21,'shade')
    band(q,10.91,1.47,39.16,1.73,'shell')
    band(q,11.03,1.5,40.89,.11,'rail')
    q.round(0,0,41,3.56,.66,'warm',n=40)
    q.round(0,0,41.66,3.87,.155,'coated',n=40)
    q.round(0,0,41.815,3.54,.185,'rail',n=40)
    for i in range(14):
        poly=clipped(10.98,10.98,1.48)
        for a,b in seg(poly,True):
            z=36.95+(i+.5)*2.21/14
            d.beam((*a,z),(*b,z),.068,'coated',.162)
    for a,b in seg(clipped(10.95,10.95,1.48),True):
        a,b=Vector(a),Vector(b)
        count=round((b-a).length/.99)
        for k in range(count):
            x,y=a.lerp(b,k/count)
            d.box(x,y,36.95,.061,.061,2.21,'graphite')
    for a,b in seg(clipped(8.84,8.84,1.22),True):
        a,b=Vector(a),Vector(b)
        for k in range(5):
            x,y=a.lerp(b,k/5)
            d.box(x,y,33.31,.061,.061,.162,'rail')
    for j in range(4):
        k=len(d.v)
        for i in range(6):
            d.box(-3.7+1.48*i,-5.28,41,.17,.15,.101,'graphite')
        d.box(4.05,-5.6,40.59,.195,.56,.13,'graphite')
        d.rotate(k,90*j)
    q.rotate(qa,-45);d.rotate(da,-45)
    highest=dome(q,42,5.75,3.54)
    d.round(0,0,highest-.015,.021,.61,'rail',r2=.01,n=8)
    d.round(0,0,highest-5.75-.014,5.755,.028,'tile',n=56)
    # Meridional seams follow the spherical surface.
    for j in range(0,360,45):
        def point(t):
            a=radians(j)
            return (5.751*cos(t)*cos(a),5.751*cos(t)*sin(a),highest-5.75+5.751*sin(t))
        for a,b in seg(list(np.linspace(-acos(3.54/5.75),pi*.487,34))):
            d.beam(point(a),point(b),.017,'tile')
    o=q.create(site)
    for p in o.data.polygons:
        if M['radome']==o.data.materials[p.material_index]:p.use_smooth=True
    o['height_m']=highest
    o['shaft_height_m']=42.
    o['radome_diameter_m']=11.5
    o['basis']='校方雷达史塔身净高与天线罩直径，支座与截球交线按航拍推算，顶部细针单列'
    o['design']='八角塔身、两层平台、百叶与截球天线罩'
    d.create(site,'长望塔 · 槽窗百叶及栏杆',False)

