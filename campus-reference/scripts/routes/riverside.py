"""Two promenades, stair, jetties, handrail, riprap and low stone sill."""
from boulevard import *
from juxian import slab
import quarry

def guard(a,b,i,z=0):
    q=Shape();g=Shape()
    length=dist(a,b);angle=degrees(atan2(b[1]-a[1],b[0]-a[0]))
    q.box(length/2,.192*i,-10.025,length,.405,.158,'E5 · 芝麻灰')
    q.loft(rect(length/2,.192*i,length,.408),rect(length/2,.192*i,length,.375),-9.868,.031,'E5 · 桥面细石')
    count=round(length/1.92)
    for x in np.linspace(.102,length-.102,count+1):
        # Cant over the water below the handrail, return to the walkway at hand height.
        def rim(w,t):return move(clipped(.16,w,.016),x,t*i)
        for j,((z,w,v),(h,u,d))in enumerate(seg([(.0,.28,.179),(.11,.235,.157),(.48,.163,.139),(.86,.157,.176),(1.02,.158,.21),(1.05,.122,.215)])):
            g.loft(rim(w,v),rim(u,d),-9.842+z,h-z,'风化汉白石')
        g.box(x,.175*i,-9.841,.193,.291,.052,'E5 · 芝麻灰')
    for j in range(8):
        h=.167+j*.116
        v=.053+.062*((h-.38)/.62)**2
        g.line((.039,v*i,h-9.841),(length-.039,v*i,h-9.841),.023 if j<7 else .039,'E5 · 拉丝钢',6 if j<7 else 8)
    return q,g,angle
def banking(s):
    # Keep the rail identities so that the same approach and collision tests can be used.
    east=[(635.653,400.976),(644.569,366.656),(655.026,326.751),(661.715,302.077),(675.466,253.677)]
    def pt(y):return (613.0305+(404.628-y)*(657.221-613.0305)/(404.628-241.791),y)
    rail=Shape()
    for a,b,i,name in [
        (pt(401),pt(339.36),-1,'401 西'),(pt(326.64),pt(268.77),-1,'326 西'),
        (pt(268.77),pt(245.04),-1,'255 西'),(east[0],east[1],1,'400.976 东'),
        (east[1],east[2],1,'400.976 东'),(east[2],east[3],1,'326.751 东'),
        (east[3],(663.681,295.16),1,'302.077 东'),((667.34,282.29),east[4],1,'282 东'),(east[4],(677.558,246.83),1,'253.677 东')]:
        if i==1 and a==east[0]:edgeb=Shape()
        q,g,angle=guard(a,b,i)
        trg='群英河 · 驳岸 '+name
        t=Site(s.key,s.ref,a,angle)
        if name=='400.976 东':
            edgeb.join(q,*a,0,angle)
            if a==east[1]:edgeb.part(s,target=trg)
        else:q.part(t,trg,target=trg if trg in S.objects else None)
        if i==1:rail.join(g,*a,0,angle)
        else:
            k='群英河 · 西岸护栏 '+name.split()[0]
            g.part(t,k,target=k if k in S.objects else None)
    rail.part(s,target='R7 · 群英河东侧岸栏')

def landing(s):
    q=Shape()
    for path,side in [([(600.445,459.803),(600.953,460.684),(601.71,465.84),(601.534,467.51),(596.41,485.7)],1),
                      ([(616.956,463.911),(611.323,463.381),(610.304,463.514),(609.528,464.133),(609.117,465.326),(604.314,487.79)],-1)]:
        for a,b in seg(path):
            curb,rail,angle=guard(a,b,side)
            for o in (curb,rail):q.join(o,*a,-.005,angle)
    q.part(s,'群英河 · 北段沿河栏杆')
def platform(s):
    # Map east10p4 shows the downstream of the two upper platforms at the park.
    # Use the same stair, boardwalk and concrete supports. Keep the other original assembly intact.
    y=288.73
    x=661.715+(302.077-y)*(675.466-661.715)/(302.077-253.677)
    a=90+degrees(atan2(13.751,48.4))
    t=Site(s.key,s.ref,(x+1.924,y),a,-10)
    for name in ['群英河 · 临水步道平台','E5 · 群英河 · 平台木栏与承台','R7 · 群英河平台接坡阶梯']:
        obj=S.objects[name+'.001']
        place(obj,t)
        log(obj,s,'按校图移至东岸绿地')

def stair(s):
    # Centre the concrete stair opposite the existing western overlook.
    q=Shape()
    z=-9.96
    for j in range(7):
        q.box(2.452+.349*(j+.5),0,z-.068,.349,3.047,.068+1.039*(j+1)/7,'E5 · 桥面细石')
    for side in [-1,1]:
        a=1.536*side
        slab(q,2.43,4.948,a-.123,a+.123,z-.091,lambda x:z+.277+1.04*(x-2.43)/2.518,'E5 · 芝麻灰')
        slab(q,2.43,4.948,a-.135,a+.135,lambda x:z+.277+1.04*(x-2.43)/2.518,lambda x:z+.324+1.04*(x-2.43)/2.518,'E5 · 桥面细石')
    y=341.38;x=644.569+(366.656-y)*10.457/39.905
    q.part(Site(s.key,s.ref,(x,y),14.69),'群英河 · 东岸下水步梯')

def boulder(q,rng,x,y,z,rx,ry,h,m):
    n=rng.integers(5,9);yaw=rng.random()*.64
    t=np.arange(n)*2*pi/n+yaw+rng.uniform(-.13,.13,n)
    p=rng.uniform(.83,1.16,n)*rx*np.cos(t);u=rng.uniform(.86,1.13,n)*ry*np.sin(t)
    j=len(q.v)
    for k,r in enumerate([.76,1.,.699]):
        for i in range(n):
            v=(0,rng.uniform(.42,.825),.986)[k]
            q.v.append((x+r*p[i],y+r*u[i],z+h*v))
        if k:
            for i in range(n):
                a=j+(k-1)*n+i;b=j+(k-1)*n+(i+1)%n
                q.face((a,b,b+n,a+n),m)
    q.face(tuple(range(j+2*n,j+3*n)),m)
    q.face(tuple(reversed(range(j,j+n))),m)
def sill(s):
    # The reference shows individual cap stones with flowing water between them.
    # Local crest heights are inferred. No synthetic elevation step in the water mesh.
    q=Shape();f=Shape()
    rng=np.random.default_rng(497)
    for u in np.linspace(1.416,19.05,24):
        boulder(q,rng,u,rng.uniform(-.065,.106),-11.68,rng.uniform(.372,.471),rng.uniform(.343,.5),rng.uniform(.317,.462),rng.choice(['E5 · 芝麻灰','E5 · 桥面细石','桥拱灰石']))
        for sign in [-1,1]:
            for j in range(2):
                boulder(f,rng,u+j*.28,sign*rng.uniform(.34,.705),-11.625,rng.uniform(.151,.331),rng.uniform(.162,.282),rng.uniform(.173,.284),rng.choice(['潮痕','桥拱灰石']))
    x=613.0305+(404.628-318.61)*.27138
    t=Site(s.key,s.ref,(x,318.61),15.19)
    q.part(t,'群英河 · 低堰块石')
    f.part(t,'R11.M 群英河 · 两坡碎石',False)
def run():
    s=Site('R11-QY','群英河纵向与平台、沿岸斜看栏杆、平台支脚与跌水、聚贤桥',(0,0),0)
    quarry.riprap()
    spec=applygrid(s,'embankments')
    banking(s);landing(s);stair(s);sill(s);platform(s)

