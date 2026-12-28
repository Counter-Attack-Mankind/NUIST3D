"""Continuous bank hardware and openings south of the main road."""
from riverside import *
import toe

def stations(row,start,end):
    x,y=np.asarray(row)[:,:2].T
    def point(v):
        return (float(np.interp(v,y[::-1],x[::-1])),v)
    return [point(start)]+[(u,v)for u,v in zip(x,y)if start>v>end]+[point(end)]
def edging(s,spec):
    for name,side,intervals in [('hydroL',-1,[(226.11,141.56),(129.02,106.1)]),('hydroR',1,[(225.7,204.92),(192.38,108.2)])]:
        q=Shape();row=spec[name]
        for start,end in intervals:
            pts=stations(row,start,end)
            for a,b in seg(pts):
                if dist(a,b)<.472:continue
                curb,rail,angle=guard(a,b,side)
                q.join(curb,*a,0,angle)
                q.join(rail,*a,0,angle)
        q.v=[(x,y,z-toe.drop(y))for x,y,z in q.v]
        q.part(s,'群英河 · 南段'+('东岸'if side>0 else '西岸')+'弧形栏柱',target='E-501 · 群英河步道铺装、侧石及岸栏' if side<0 else None)
        # Reuse the existing sets of matching deck bays.
        y=135.3 if side<0 else 198.65
        x=np.interp(y,*np.asarray(row)[::-1,1::-1].T)
        a=(104.6 if side>0 else -75.642)
        t=Site(s.key,s.ref,(x+1.913*side,y),a,-10.76)
        for k in ['群英河 · 临水步道平台','E5 · 群英河 · 平台木栏与承台','R7 · 群英河平台接坡阶梯']:
            o=S.objects[k]
            dst=instance(s,o.data,t.p,t.angle,'南河'+('东岸' if side>0 else '西岸')+k.split(' · ')[-1],scale=(1,1,.849),solid=True)
            dst['bankReference']=o.name
    # Keep the pair of lamps out of the ramp and register their bases on the lawn.
    o=S.objects['E-502 · 群英河步道灯']
    for v in o.data.vertices:
        x,y,z=v.co+o.location
        x+=((677.295-9.91)-666.055) if y>160 else ((686.143-9.91)-674.766)
        v.co=Vector((x,y,z-.082))-o.location
    o.data.update()
    log(o,s,'步道灯落地')
    # Additional stairs seen from opposite the viewing deck.
    q=Shape()
    y=168.84;x=np.interp(y,*np.asarray(spec['hydroL'])[::-1,1::-1].T)
    for j in range(7):
        q.box(2.022+.336*(j+.5),0,-10.046,.336,2.83,.086+1.039*(j+1)/7,'E5 · 桥面细石')
    for side in [-1,1]:
        r=1.42*side
        slab(q,2,4.45,r-.099,r+.099,-10.042,lambda x:-9.64+1.04*(x-2)/2.45,'E5 · 芝麻灰')
    q.v=[(u,v,-10.76+(z+10)*.849) for u,v,z in q.v]
    q.part(Site(s.key,s.ref,(x,y),195.33),'气象楼 · 分段步梯')
def bridge(s,spec):
    # Retain the Z shape of the narrow road at the small crossing. Free the walking loop at both ends.
    a=Route(spec['adminBridge'])
    q=Shape()
    def pt(t,side):
        x,y,d=a.at(t,side*2.574)
        h=-9.953+.216*smooth((8.535-abs(y+.30*(x-766.6)-63.54))/7.943)
        return x,y,float(h),d
    for side in [-1,1]:
        prev=None
        for t in np.linspace(22.73,40.103,13):
            x,y,z,d=pt(t,side)
            j=len(q.v)
            q.prism(clipped(.173,.182,.012),-.102,.987,'风化汉白石')
            q.round(0,0,.874,.117,.192,'风化汉白石',.105,n=8)
            q.rotate(j,d,x,y,z)
            if prev:
                a0,b0,c0=prev
                j=len(q.v)
                r=dist((x,y),(a0,b0))
                for h,w,k in [(.01,.246,.195),(.4,.117,.137),(.815,.127,.127)]:
                    slab(q,0,r,-w*.5,w*.5,lambda t:c0-z+(z-c0)*t/r+h-k/2,lambda t:c0-z+(z-c0)*t/r+h+k/2,'E5 · 芝麻灰' if h<.3 else '风化汉白石')
                for u in [.38*r,.62*r]:q.box(u,0,(c0-z)*(1-u/r)+.464,.091,.115,.304,'风化汉白石')
                q.rotate(j,degrees(atan2(y-b0,x-a0)),a0,b0,z)
            prev=(x,y,z)
    q.part(s,'行政楼南 · 桥侧石栏',target='桥栏 R971606041_0')
def downstream(s,spec):
    # Lower stone coping following the broad bend leading to the boundary culvert.
    q=Shape()
    for side,name in [(1,'hydroR'),(-1,'hydroL')]:
        line=spec[name]
        for a,b in seg(line):
            if a[1]>108 or a[0]>962:continue
            if max(a[0],b[0])>761 and min(a[0],b[0])<773:
                if b[0]-a[0]<.6:continue
                parts=[]
                if a[0]<761:parts.append((a,(761,np.interp(761,*np.asarray([a,b]).T))))
                if b[0]>773:parts.append(((773,np.interp(773,*np.asarray([a,b]).T)),b))
            else:parts=[(a,b)]
            for u,v in parts:
                r=dist(u,v)
                if r<.067:continue
                count=max(1,round(r/2.276));j=len(q.v)
                q.box(r/2,side*.147,-10.114,r,.32,.132,'E5 · 芝麻灰')
                for t in np.linspace(.025,r-.025,count+1)[:-1]:
                    q.prism(move(clipped(.119,.168,.013),t,side*.117),-10.01,.988,'风化汉白石')
                for m in range(7):
                    q.box(r/2,.027*side,-9.838+.123*m,r,.046,.036 if m<6 else .069,'E5 · 拉丝钢')
                q.rotate(j,degrees(atan2(v[1]-u[1],v[0]-u[0])),*u)
    q.part(s,'群英河 · 入校段水边护栏')
def run():
    with gzip.open(ROOT/'embankments.json.gz','rt',encoding='utf8')as f:spec=json.load(f)['specs']
    s=Site('R11-QS','气象楼、校训广场与河边、行政楼南段、校图 eastbp1 及 eastcp4',(0,0),0)
    edging(s,spec);bridge(s,spec);downstream(s,spec);shade(s,spec)



def shade(s,spec):
    # R985 to R1004. Clear the convex mirror at the turn, retain visibility across
    # the sloped walk. Upper crowns overhang both the white line and running path.
    q=Shape()
    road=np.array(spec['service140'])
    right=np.array(spec['hydroR'])
    def x(p,y):return np.interp(y,*p[::-1,::-1].T)
    stems=bpy.data.meshes['Tevy · plane-tree · R11']
    for i,y in enumerate([114.9,122.4,130.3,138.2,146.6,154.1,162.2,170.4,178.5,188.8,200.3,211.2]):
        u=x(road,y)-3.153
        h=10.99+.57*sin(i*2.1)
        instance(s,stems,(u,y,-10.097),53*i+18,'行政楼西 · 涂白树列',(10.34+.28*cos(i),10.8,h),solid=True)
    willow=bpy.data.meshes['E5 · 西岸 · 垂枝柳']
    for j,(row,y)in enumerate([('hydroR',101.22),('hydroR',129.49),('hydroR',166.45),('hydroR',214.12),
                               ('hydroL',116.14),('hydroL',149.3),('hydroL',181.47),('hydroL',213.22)]):
        onright=row=='hydroR'
        d=(2.58 if onright else -2.771)
        if y<108:d=1.391
        u=x(np.array(spec[row]),y)+d
        instance(s,willow,(u,y,-10.056-toe.drop(y)+(.165 if y>108 else 0)),126*j+195,'群英河南 · 柳树',(.971,1.026,1.121-.1*cos(j*1.731)))
    shrub=bpy.data.meshes['Tevy · hazel-shrub']
    for i in range(24):
        y=110.8+.783*i;u=x(road,y)+3.042
        instance(s,shrub,(u,y,-10.11),31+48*i,'行政楼西墙 · 绿篱',(.673,.747,.987+.086*cos(2.48*i)))
    # A road mirror at the turn. Its convex face has a blue-grey daylight tint.
    x0=714.887;y0=92.765
    q.round(x0,y0,-10.092,.064,2.74,'azur',n=10)
    q.round(x0,y0,-10.034,.134,.244,'curb',n=12)
    aim=(.972,-.234)
    for u,v,r,tone in [(0,.063,.531,'orange'),(.062,.089,.483,'satin'),(.087,.118,.443,'frost')]:
        q.line((x0+u*aim[0],y0+u*aim[1],-7.521),(x0+v*aim[0],y0+v*aim[1],-7.521),r,tone,24)
    q.part(s,'行政楼 · 弯道凸面镜')

