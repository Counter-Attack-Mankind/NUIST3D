"""Support structures at the eastern avenue and Qunying river crossing."""
from model import *
from levels import smooth
def applygrid(s,name,decor=()):
    with gzip.open(ROOT/(name+'.json.gz'),'rt',encoding='utf8')as f:data=json.load(f)
    layout(s,name,targets=data['targets'],scales={k:4.31 for k in data['faces']},decor=decor)
    for k,(x,y,z,why) in data['trees'].items():
        o=S.objects[k]
        assert not o.parent,k
        o['r11FormerXYZ']=list(o.location)
        o.location=(x,y,z)
        log(o,s,why)
    return data['specs']

class Route:
    def __init__(self,data):
        p=np.array(data);self.p=p
        v=np.diff(p,axis=0)
        d=np.linalg.norm(v,axis=1)
        self.t=np.r_[0,np.cumsum(d)]
        v=v[:,::-1]*[-1,1]/d[:,None]
        n=np.vstack([v[0],(v[:-1]+v[1:])/2,v[-1]])
        self.n=n/(n*n).sum(1)[:,None]
    def at(self,t,d=0):
        x,y,u,v=(np.interp(t,self.t,q) for q in [*self.p.T,*self.n.T])
        return x+d*u,y+d*v,degrees(atan2(-u,v))
    def pose(self,q,other,t,d,z,extra=0):
        x,y,a=self.at(t,d)
        q.join(other,x,y,z,a+extra)

def rail(a,s):
    q=Shape()
    # A pair of carved openings per panel. Abutments share the roadway profile.
    for side in [1,-1]:
        def surface(t):
            x,y,ang=a.at(t,side*7.34)
            v=(x-668.78)*.9917+(y-235.92)*.128
            z=-9.959+.414*smooth((16.55-abs(v))/15.7)+.021+.132*smooth((abs(t-346)-3.93)/1.57)
            return (x,y,z,ang)
        for i,t in enumerate(np.linspace(319.61,344.52,18)):
            x,y,z,angle=surface(t)
            j=len(q.v)
            q.prism(clipped(.261,.274,.026),-.07,.2,'curb')
            q.prism(clipped(.202,.21,.014),.129,.784,'wall')
            q.box(0,0,.91,.225,.226,.057,'chalk')
            q.loft(clipped(.205,.205,.03),clipped(.137,.137,.031),.965,.092,'chalk')
            q.rotate(j,angle,x,y,z)
            if i:
                x0,y0,z0,_=surface(prev)
                r=dist((x,y),(x0,y0))
                j=len(q.v)
                q.box(r/2,0,-.08,r,.29,.155,'curb')
                q.box(r/2,0,.212,r-.187,.109,.266,'ivory')
                q.box(r/2,0,.472,r-.185,.133,.044,'wall')
                q.box(r/2,0,.741,r-.16,.129,.091,'wall')
                q.prism(move(clipped(r-.14,.18,.026),r/2,0),.832,.053,'chalk')
                for u in [r/2,.159,r-.159]:
                    q.box(u,0,.515,.108,.132,.237,'wall')
                    q.loft(rect(u,0,.112,.132),rect(u,0,.216,.132),.671,.069,'wall')
                for k in range(j,len(q.v)):
                    u,v,w=q.v[k]
                    q.v[k]=u,v,w+(z-z0)*u/r
                q.rotate(j,degrees(atan2(y-y0,x-x0)),x0,y0,z0)
            prev=t
    q.part(s,'群英河 · 主路桥石栏',target='桥栏 R971606037_0')

def lantern(banner=True):
    q=Shape()
    q.round(0,0,-.2,.118,.36,'graphite',.099,8)
    q.round(0,0,.16,.087,6.44,'graphite',.044,8)
    q.round(0,0,.62,.093,.036,'rail',n=8)
    for u,v in seg([(0,0,6.48),(0,-.22,6.86),(0,-.6,7.08),(0,-1.69,7.36)]):
        q.line(u,v,.036,'graphite')
    q.beam((0,-1.59,7.33),(0,-2.34,7.51),.203,'graphite',.084)
    q.beam((0,-1.67,7.288),(0,-2.33,7.438),.163,'chalk',.036)
    if banner:
        for h in [2.462,4.284]:q.box(0,0,h,.06,1.47,.039,'graphite')
        for sign in [-1,1]:
            y=sign*.398
            q.box(0,y,2.49,.037,.621,1.767,'redcloth')
            q.box(0,y,3.979,.047,.623,.269,'ivory')
            q.line((-.03,y,4.121),(.03,y,4.121),.096,'redcloth',10)
            for i in range(2):
                q.box(0,y+.153*sign*(i-.5),2.73+.16*i,.047,.054,1.02-.18*i,'gold')
    return q

def lighting(a,s,stations,offset,label,banner=True):
    l=lantern(banner)
    for side in [-1,1]:
        q=Shape()
        for t in stations:
            a.pose(q,l,t,side*offset,-9.821,0 if side>0 else 180)
        q.part(s,'R11.M · '+label+'路灯与灯箱',False)
def run():
    s=Site('R11-B','公交 20–115，迷路记 85–175，漫游 2171。群英河主道桥，东苑旗阵路',(0,0),0)
    spec=applygrid(s,'bus_east')
    a=Route(spec['boulevard']);b=Route(spec['flagstreet'])
    rail(a,s)
    lighting(a,s,[61,86,110,135,166,189,216,239,263,282,308,360,387,413,436,465,501,523],5.36,'东苑主道')
    lighting(b,s,[16,42,61,101.9,133.91],4.39,'旗阵路',False)
    from standards import reading
    reading(s,b,spec)

