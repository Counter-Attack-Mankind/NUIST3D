"""Partial piling and details of park shores. Distinct grass, timber and masonry edges."""
from boardwalk import *
def swan(s,spec):
    q=Shape()
    a=Route(spec['park'])
    profile=np.array(spec['profile'])
    for side in [-1,1]:
        prev=None
        for i,t in enumerate(np.linspace(.167,a.t[-1]-.167,65)):
            w=np.interp(t,*profile.T)
            x,y,yaw=a.at(t,(w-.104)*side)
            if i%2==0:
                q.round(x,y,-1.57,.142,1.451,'stone',n=8)
                a0,b0,_=a.at(t,(-w+.04)*side)
                if side==1:q.segment((a0,b0),(x,y),.198,-.266,.159,'coated')
            if side==1 and (t<3.721 or 62<t<68.61 or t>96.7):
                prev=None
                continue
            q.round(x,y,-.103,.033,1.168,'satin',n=7)
            if prev is not None:
                for h in [.212,.61,1.042]:
                    q.line((*prev,h),(x,y,h),.035 if h>1 else .019,'satin',6)
            prev=x,y
    q.part(s,'见山园 · 沿湖木栈道圆钢手栏、桩与承梁')
    # Existing object is a rounded 3.4 m lookout. Keep the original footprint.
    q=Shape()
    rails(q,[(5.673,1.55),(14.27,1.55),(15.02,1.296),(15.576,.702),(15.768,0),(15.57,-.717),(15.009,-1.29),(14.27,-1.55),(-5.94,-1.55)],True)
    for station in [1.27,5.92,10.56,14.042]:
        for d in [-1.27,1.27]:
            q.round(station,d,-1.72,.175,1.42,'stone',n=9)
        q.box(station,0,-.351,.28,3.282,.18,'dressed')
    for d in [-1.16,1.16]:q.box(7.3,d,-.28,14.7,.233,.109,'dressed')
    site=Site(s.key,s.ref,(-624.19,11.074),-140.066)
    q.part(site,'天鹅湖 · 北汊原有观景台支座')
def supports(s):
    q=Shape()
    # Span the actual water. Avoid repeating a solid wall under footbridges.
    for x,y,yaw,length,w,level,stations in [
             (-659.12,70.344,-.635,20.04,15.515,-.195,[-5.86,0,5.86]),
             (-491.75,73.897,4.215,7.18,15.536,-.195,[-2.495,2.495]),
             (-582,-224.46,30.088,29.55,12.127,-.142,[-9.384,-.125,9.231]),
             (-543.42,-422.312,6.973,22.45,4.02,.174,[-6.1,0,6.1])]:
        i=len(q.v)
        for d in [-w/2+.289,w/2-.289]:
            q.box(0,d,level-.226,length,.36,.242,'桥拱灰石')
        for u in stations:
            q.box(u,0,level-.363,.63,w-.14,.244,'stone')
            for v in np.linspace(-w/2+.708,w/2-.708,4 if w>8 else 2):
                q.round(u,v,-1.81,.251,1.81+level-.36,'桥拱灰石',.312,12)
                q.round(u,v,-1.16,.292,.151,'潮痕',.29,12)
        q.rotate(i,yaw,x,y)
    q.part(s,'中西苑 · 四桥承梁与桥墩')
def edge(s,spec):
    q=Shape()
    # Leaves fan out from a crown near the water line. Fold down the tips and
    # vary blade length and spin. A shared mesh avoids repetitive geometry.
    for j in range(38):
        a=2.4*j
        u=Vector((cos(a),sin(a),0))
        v=Vector((-u.y,u.x,0));z=Vector((0,0,1))
        start=.102*cos(j*7.78)*u
        h=.711+.264*cos(4.184*j)
        r=.233+.142*sin(3.913*j)
        prev=None
        for t in [0,.5,.79,1]:
            point=start+u*(r*t**1.56)+z*h*(1.24*t-.339*t**4)
            size=.023*(1-.969*t**3)
            pair=point+v*size,point-v*size
            if prev:q.plate([prev[0],prev[1],pair[1],pair[0]],'E5 · 柳叶'if j%4 else 'E5 · 柳梢')
            prev=pair
    for i,pt in enumerate(spec['tufts']):
        if not i:
            o=q.part(s,'水缘 · 叶丛',False)
            o.location=pt
        else:instance(s,o.data,pt,137.27*i,'水缘 · 叶丛',(.917+.3*sin(i),1.253,.887+.319*cos(i*1.518)))
    # Aerators. Only the circular floats are geometric, spray is a single web draw.
    q=Shape()
    for x,y in [(-562.735,-294.31),(-552.93,-333.65)]:
        q.round(x,y,-1.203,.651,.162,'graphite',.618,n=16)
        q.round(x,y,-1.047,.31,.187,'satin',.246,n=12)
        q.round(x,y,-.872,.143,.137,'coated',.094,n=10)
    q.part(s,'临江楼 · 湖面两处喷泉浮体')
def run():
    s=Site('R11-LAKE','校方 2023-09-15 图组、天鹅湖 a22 至 26、R1750 至 1793、既有折桥',(0,0),0)
    spec=applygrid(s,'park_plan')
    for k,ids in spec['openBridges'].items():
        o=S.objects[k]
        assert o.data.users==1
        bm=bmesh.new();bm.from_mesh(o.data)
        bm.faces.ensure_lookup_table()
        faces=[bm.faces[i]for i in ids]
        assert all(abs(min((o.matrix_world@v.co).z for v in f.verts)+1.156)<.0001 for f in faces)
        bmesh.ops.delete(bm,geom=faces,context='FACES')
        bm.to_mesh(o.data);bm.free();o.data.update()
        log(o,s,'移除旧封板，保留桥柱及顶点环境光')
    swan(s,spec);supports(s);edge(s,spec)

