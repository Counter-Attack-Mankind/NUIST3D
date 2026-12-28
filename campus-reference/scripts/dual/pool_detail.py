from kit import *
from letter import words,glyph
def place(site,mesh,name,x,y,z,yaw,size=1,solid=False):
    o=bpy.data.objects.new(name,bpy.data.meshes[mesh])
    C['dual'].objects.link(o)
    o.location=site.point(x,y,z)
    o.rotation_euler.z=radians(site.angle+yaw)
    o.scale=(size,)*3 if isinstance(size,(int,float))else size
    mark(o,site.key,site.ref,solid)
    return o
def shrubs(site,pts,z):
    for i,(x,y,s) in enumerate(pts):
        place(site,'Tevy · hazel-shrub','D10 · 池边阔叶灌木',x,y,z,(17,101,213,305,62)[i%5],s)
def run(site,ground):
    q=Parts();d=Parts()
    # W895 freestanding dark-edged type. Three plinth-mounted characters are separate from the roof sign.
    q.box(-14.24,-6.42,0,.11,.11,3.75,'silver')
    q.box(-14.24,-6.22,3.73,.17,.49,.105,'rail')
    q.box(-14.24,-6.12,3.69,.142,.256,.046,'chalk')
    a=42
    g=Parts()
    g.box(0,0,.038,4.43,.32,.174,'graphite')
    for x in [-1.52,0,1.52]:
        g.box(x,0,.22,.09,.16,.49,'graphite')
    q.join(g,-8.29,-33.96,0,a)
    i=len(d.v)
    for j,c in enumerate('游泳馆'):
        v,f=glyph(c,'STXINGKA.TTF')
        edges=set()
        start=len(d.v)
        for side in [-.099,.099]:
            d.v.extend(((j-1)*1.55+x*1.48,side,1.065+y*1.48)for x,y in v)
        for face in f:
            d.face([start+i for i in face],'sign')
            d.face([start+len(v)+i for i in face[::-1]],'azur')
            for u,w in seg(list(face),True):
                if (w,u)in edges:edges.remove((w,u))
                else:edges.add((u,w))
        for u,w in edges:
            k,l=start+u,start+w
            if dist(d.v[k],d.v[l])>.00001:d.face((k,k+len(v),l+len(v),l),'azur')
    d.rotate(i,a,-8.29,-33.96)
    # A167 and W901 share the bike pocket. Use a partly occupied row as in the ground clip.
    for i,y in enumerate([-9,-9.91,-10.87,-12.26,-13.35,-14.43,-15.46,-16.53,-17.51,-18.72,-19.83,-21.51,-22.59,-23.58,-25.66,-26.83,-27.99,-29.31,-30.42,-31.64]):
        variant=(1 if i in (3,11,14) else 2 if i in (6,17)else 0)
        x=5.64+.075*sin(i*2.4)-max(-y-30,0)*.28
        for tier in 'BMF':
            place(ground,'V9 V9.'+tier+' cycle-'+str(variant),'D10.'+tier+' 水雲方单车',x,y,.03612,166+(i%4)*4,1,tier=='B')
    # Litter sorting bins from W933, no brand or changing notice text.
    for i,(width,m) in enumerate([(.47,'chalk'),(.54,'aquabin'),(.61,'azur'),(.58,'graphite')]):
        if i==0:finish_material('aquabin','367767',.66)
        y=-19.07+i*.66
        q.box(-21.95,y,.015,.56,width,.68+.069*i,m)
        d.box(-21.934,y,.695+.069*i,.61,width+.05,.063,'graphite')
        d.box(-21.655,y,.41,.01,.18,.133,'frame')
        if i>0:d.box(-21.62,y,.65+.069*i,.042,width*.56,.12,'dark')
    # Vertical joints in the paving caps. Small strips stand proud of the riser by 2 mm.
    for step in range(5):
        z=-step*(.846-.03612)/5
        x=-1.15+step*.37
        for y in np.linspace(-9.34,-29.27,24):
            d.box(x+.001,y,z-.051,.004,.011,.05,'joint')
        for a in np.arange(-90,-1,5):
            t=radians(a)
            r=8.7+step*.37
            d.box(-9.85+r*cos(t),-29.35+r*sin(t),z-.051,.011,.011,.05,'joint')
    q.create(site,'游泳馆 · 指示底座与垃圾分类')
    d.create(site,'游泳馆 · 立体字与踏步接缝',False)
    # Retain the pre-existing tree records. Move only the seven stems on the court, annex or approach.
    for key,x,y,z,height,crown in [('Tree 0.427',-12.08,-4.47,1.234,9.6,6.06),('Tree 0.428',-4.29,-3.77,1.234,10.15,6.72),
        ('Tree 1.426',-28.82,-27.97,-.08,5.25,6.64),('Tree 1.427',-40.15,-31.2,-.08,9.22,13.22),
        ('Tree 1.428',8.8,-20.75,-.08,4.33,5.15),('中苑 · 行道.106',-59.13,-31.43,-.08,10.7,10.85),('中苑 · 行道.109',8.22,-11.77,-.08,5.43,6.16)]:
        o=S.objects[key]
        o['dualFormerXYZ']=list(o.location)
        o.location=ground.point(x,y,z)
        o.scale=(crown,crown,height)
        mark(o,site.key,site.ref)
    shrubs(site,[(-13.84,-4.86,1.45),(-12.36,-4.98,2.04),(-10.96,-4.61,1.35),(-8.89,-2.89,1.09),(-6.46,-3.12,1.52),
            (-4.91,-4.28,2.25),(-3.32,-4.93,1.21),(-2.07,-4.46,1.55),(-1.91,-3.18,1.2),(-4.22,-5.7,.96),
            (-25.6,-27.14,1.12),(-22.76,-26.56,1.87),(-21.13,-23.67,1.3),(-22.34,-28.54,1.35),(-24.32,-27.43,1.3)],.389)
    # Low border visible below the lettering. Fit each row to the island instead of the walkway.
    for j in range(11):
        x=-10.48+.43*j
        for i in range(2):
            y=-33.7-.5*(x+8.3)+.38*i
            place(site,'Tevy · juniper-shrub','D10 · 题字草丛',x,y,.045,j*61+i*19,(.69,.74,.4+.06*(j%3)))
    shrubs(site,[(-10.2,-34.38,.44),(-9.81,-33.95,.48),(-9.36,-33.85,.37),(-8.88,-33.44,.42),(-8.45,-33.25,.39),
                   (-7.95,-32.9,.47),(-7.53,-32.72,.36),(-7.18,-32.54,.44),(-6.76,-32.18,.41)],.048)

