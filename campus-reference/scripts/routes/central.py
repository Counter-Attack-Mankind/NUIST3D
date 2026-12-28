"""Retaining walls at Qinyuan, boarding area and staged street details."""
from model import *
from boulevard import Route,applygrid
s=Site('R11-C','B134–264 / M8–61 / R620–670，明德楼坡、风云剧场和中苑车行道',(0,0),0)
def run():
    data=applygrid(s,'bus_central')
    c,m,h=(Route(data[k])for k in ('central','mingde','rise'))
    q=Shape()
    for a,b in seg(data['west'][:-4]):
        t,w,z=a;u,v,y=b
        x0,y0,_=h.at(t,3.543)
        x1,y1,_=h.at(u,3.543)
        q.line((x0,y0,z-.068),(x0,y0,z+1.042),.042,'rail',9)
        for dz in [1.034,.69,.345]:
            q.line((x0,y0,z+dz),(x1,y1,y+dz),.054 if dz>1 else .026,'silver',9)
    q.line((x1,y1,y-.028),(x1,y1,y+1.04),.044,'rail',9)
    q.part(s,'风云剧场 · 坡顶不锈钢护栏')


    street(s,data,c,m,h)
def street(s,data,c,m,h):
    def elev(name,t):
        return np.interp(t,*np.array(data[name]).T)
    hand=Shape()
    for d in [3.857,7.423]:
        arr=[]
        for i in [0,5,10]:
            x,y,_=h.at(26.421+i*.34,d)
            z=-.412+(i+1)*1.696/11
            hand.round(x,y,z-.019,.034,1.041,'rail',n=8)
            arr.append((x,y,z+1.02))
        for k in [0,.485]:
            hand.line(np.array(arr[0])-[0,0,k],np.array(arr[2])-[0,0,k],.048 if k==0 else .023,'silver',8)
    hand.part(s,'风云剧场 · 台阶护栏',False)
    signs=Shape()
    for i,t in enumerate([37.91,42.29,51.03,55.69,60.34,64.99,69.64,74.27]):
        q=Shape()
        for u in [-1.838,1.838]:
            q.box(u,0,-.12,.091,.144,2.57,'rail')
            q.box(u,0,.76,.125,.199,1.72,'silver')
        q.box(0,0,.715,3.59,.14,1.71,'graphite')
        q.box(0,0,2.424,4.18,.43,.106,'bronze')
        q.box(0,.078,.81,3.495,.031,1.148,['ivory','sign','redcloth','ivory'][i%4])
        q.box(0,.078,2.04,3.502,.026,.281,'redcloth')
        for dz in [.355,.469,.582]:q.box(0,0,dz,3.592,.052,.052,'silver')
        for j in range(3):q.box(-.86+.872*j,.104,1.007,.748,.018,.727,['ivory','azur','buff'][j])
        h.pose(signs,q,t,-7.074,elev('sidegrade',t))
    signs.part(s,'理政楼旁 · 宣传栏')
    # Pairs of tapered planter boards with a recessed earth bed (B168–176).
    q=Shape()
    for t in [39.7,53.75,63.2,72.1,95.56,107.35,121.18,135.18,151.17]:
        box=Shape()
        box.loft(clipped(.868,.843,.027),clipped(1.025,.961,.025),-.018,.639,'umber')
        box.prism(clipped(1.09,1.019,.039),.62,.093,'bronze',holes=[clipped(.954,.898,.024)])
        box.prism(clipped(.957,.898,.026),.622,.03,'soil')
        for j in [-1,1]:
            for side in [-1,1]:box.box(.46*j,.43*side,0,.096,.096,.666,'umber')
        z=elev('east',t)
        h.pose(q,box,t,-4.39,z)
        x,y,angle=h.at(t,-4.39)
        instance(s,bpy.data.meshes['Tevy · hazel-shrub'],(x,y,z+.592),t*15.2,'明德坡 · 箱栽灌丛',(1.146,1.19,.706))
    q.part(s,'明德坡 · 木花箱')
    def bollard(q,x,y,z):
        q.round(x,y,z-.052,.19,.113,'curb',.16,n=11)
        q.round(x,y,z+.06,.169,.051,'paving',.131,n=11)
        k=len(q.v);n=11
        for a in np.linspace(-pi/2+.36,pi/2-.114,8):
            q.v.extend((x+.226*cos(a)*cos(t),y+.226*cos(a)*sin(t),z+.299+.226*sin(a))for t in np.arange(n)*2*pi/n)
        for i in range(7):
            for j in range(n):
                u=k+i*n+j;v=k+i*n+(j+1)%n
                q.face((u,v,v+n,u+n),'paving')
        q.face(tuple(range(k+7*n,k+8*n)),'paving')
    stone=Shape()
    for t,d in [(9,-4.3),(11.3,-4.3),(14.2,-4.29),(17.4,-4.29),(20.3,-4.28),(23.1,-5.77),
                (31.6,-5.67),(32,-4.25),(37,-4.23),(45,-4.27),(135,4.16),(145,4.16),(155,4.16),(165,4.16)]:
        x,y,_=h.at(t,d);bollard(stone,x,y,elev('east',t))
    stone.part(s,'理政楼旁 · 车止石')
    for i in range(10):
        t=9.81+i*.907;x,y,ang=h.at(t,-5.76-.19*cos(i*2.43));z=elev('east',t)
        for part in 'BMF':
            mesh=bpy.data.meshes['V9 V9.'+part+' cycle-'+str(i%3)]
            instance(s,mesh,(x,y,z-.012),ang+81+12*sin(i),'理政楼 · 非机动车',solid=part=='B').name='R11.'+part+' 理政楼旁电车'
    # M20–24 and R648, leave the marked pedestrian crossing open.
    q=Shape()
    for t in np.linspace(686.18,714.71,11):
        j=len(q.v)
        q.box(0,0,.028,.368,.293,.134,'graphite')
        q.box(0,0,.156,.066,.07,.861,'chalk')
        q.box(0,0,.91,.076,.078,.069,'gold')
        if t<714:
            r,u=c.at(t)[:2],c.at(t+2.853)[:2]
            l=dist(r,u)
            for dz in [.227,.88,.989]:q.box(l/2,0,dz,l,.05,.044,'chalk')
            for dx in np.arange(.169,l-.11,.18):
                q.box(dx,0,.264,.024,.025,.629,'chalk')
            theta=degrees(atan2(u[1]-r[1],u[0]-r[0]))
        else:r=c.at(t)[:2];theta=c.at(t)[2]
        q.rotate(j,theta,*r,0)
    q.part(s,'风云剧场南 · 隔离栏')

