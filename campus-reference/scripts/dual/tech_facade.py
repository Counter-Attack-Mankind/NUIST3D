"""Information technology tower, west-facing long wall, twin projecting wings."""
from kit import *
def strip_old(s):
    # Remove only standard ribbon glazing on the photographed elevations.
    # Keep the V9 glazing at +X and -Y, P8 stair, school signs, eaves and roof outside this mask.
    o=OLD[s.key]
    bm=bmesh.new();bm.from_mesh(o.data)
    seen=set();drop=[]
    local={v:s.local(o.matrix_world@v.co)for v in bm.verts}
    for v in bm.verts:
        if v in seen:continue
        pending=[v];seen.add(v);block=[]
        while pending:
            p=pending.pop();block.append(p)
            for e in p.link_edges:
                n=e.other_vert(p)
                if n not in seen:seen.add(n);pending.append(n)
        mats={o.data.materials[f.material_index].name for p in block for f in p.link_faces}
        if not mats.issubset({'Stone','Inset','Trim'}):continue
        xyz=np.array([local[v]for v in block]);a=xyz.min(0);b=xyz.max(0)
        x,y,z=(a+b)/2
        if x<-89.3 or (y>18.806 and np.ptp(xyz[:,1])<1.12):continue
        if (x<49.366 and y<18.95 and z<24.6) or (45<x<49.568 and z>24.6 and y<18.9 and y>-38.34):
            drop.extend(block)
    print('Rework LIN',len(drop),'vertices')
    bmesh.ops.delete(bm,geom=drop,context='VERTS')
    bm.to_mesh(o.data);bm.free();o.data.update()
    assert o.data.color_attributes.get('WestVisibility') is not None
    mark(o,s.key,s.ref)
def window(q,d,x,z,w=1.314,h=2.359,k=0,face=0,vertical=False):
    mat=['lin grey','lin teal','lin slate','ac tint','lin grey','lin slate'][(k*7+k//3)%6]
    q.box(x,face-.057,z,w,.183,h,mat)
    for j in [-1,1]:
        q.box(x+j*(w+.093)/2,face-.162,z-.016,.126,.383,h+.07,'lin stone')
        d.box(x+j*(w-.042)/2,face-.18,z,.043,.139,h,'graphite')
    q.box(x,face-.221,z-.073,w+.306,.529,.097,'pearl')
    d.box(x,face-.172,z+h*.729,w,.143,.071,'rail')
    d.box(x,face-.217,z+h-.059,w,.282,.067,'graphite')
    if vertical or w>1.618:d.box(x,face-.18,z,.062,.135,h,'rail')
    if k%17==2:
        d.panel([(x+u,face-.204-gap,z+v)for u,gap,v in [(-w*.485,.224,.032),(w*.485,.224,.032),(w*.485,.012,.713*h),(-w*.485,.012,.713*h)]],(0,-.027,0),'lin teal')
def curtain(q,d,x,y,z,w,h,n,v):
    for i in range(n):
        panel=x-w/2+(i+.5)*w/n
        q.box(panel,y-.078,z,w/n+.0002,.164,h,['lin teal','lin grey','ac tint','lin slate'][i%4])
    for i in range(n+1):
        d.box(x-w/2+i*w/n,y-.22,z,.069,.171,h,'rail')
    for j in range(v):
        for k in [.223,.721,.989]:
            d.box(x,y-.194,z+(j+k)*h/v,w+.102,.099,.067,'frame' if k>.9 else 'graphite')
def tower(s):
    # +u faces the lake. Local -Y becomes global (site -X) after clockwise rotation.
    q=Parts();d=Parts()
    # Work in facade coords. x=-site.y, y=site.x - 48.92
    q.box(13.784,.143,.001,48.626,.527,76.913,'lin stone')
    q.box(-13.251,-.028,24.006,5.98,.594,52.903,'lin stone')
    q.box(35.274,-.231,10.538,5.574,.991,66.426,'lin stone')
    q.box(-12.389,.047,.024,6.423,.598,23.974,'lin stone')
    curtain(q,d,-4.893,-.211,5.315,10.537,19.475,6,5)
    curtain(q,d,13.537,-.235,5.373,27.258,4.947,17,1)
    curtain(q,d,30.327,-.461,5.385,5.468,9.075,4,2)
    # Eighteen narrow lights, fourteen upper courses. The east tip steps in above the access landing.
    for j in range(14):
        z=10.515+3.939*j
        for i in range(19):
            if (j<4 and i<2) or (j==0 and i>=16):continue
            x=-5.418+i*2.045
            window(q,d,x,z+.717,1.217,2.316,j*21+i,-.344,True)
            q.box(x,-.267,z+.08,1.29,.147,.543,'chalk')
    for i in range(19):
        x=-4.477+i*2.045
        d.box(x,-.171,10.362,.035,.125,55.152,'tile')
    for j in range(15):
        d.box(13.113,-.131,10.466+3.942*j,41.185,.061,.036,'warm')
    # Two upper bands behind the existing independent wordmark at x≈48.2.
    for i in range(10):
        x=-3.611+3.655*i
        q.box(x,-.297,66.067,2.596,.299,6.975,'lin blue')
        for j in [-1,0,1]:d.box(x+j*1.218,-.514,66.092,.084,.162,6.932,'graphite')
        for j in [68.812,69.974,71.253]:d.box(x,-.482,j,2.594,.135,.102,'graphite')
    q.box(10.691,-.453,76.19,55.016,.409,.557,'chalk')
    q.box(10.691,-.344,76.707,55.874,.956,.219,'tile')
    a=Parts();b=Parts()
    a.join(q,48.915,0,0,-90);b.join(d,48.915,0,0,-90)
    a.create(s,'临江楼 · 塔楼西南窄窗、檐口与校名背窗')
    b.create(s,'临江楼 · 侧窗、开启扇与幕墙分格',False)
def wingface(q,d,length,main=True,alt=False):
    L=length
    # Upper perimeter follows the high glass ribbon and pale coping.
    q.box(L/2,-.088,-.044,L,.289,24.021,'lin stone')
    curtain(q,d,L/2,-.239,.462,L-.762,3.756,round(L/1.9),1)
    curtain(q,d,L/2,-.254,5.468,L-.201,3.44,round(L/1.8),1)
    q.box(L/2,-.438,4.224,L+.023,.861,1.233,'lin stone')
    q.box(L/2,-.351,8.872,L+.058,.795,.821,'pearl')
    q.box(L/2,-.27,9.551,L+.096,.62,10.281,'lin stone')
    if main:
        # Full-height border and six vertical pairs in a recessed opening.
        q.box(L*.556,-.613,10.854,L*.661,.192,7.438,'lin slate')
        for i in range(6):
            x=L*(.273+i*.112)
            q.box(x,-.733,11.073,L*.082,.166,6.978,'lin teal' if i%2 else 'ac tint')
            q.box(x-.05*L,-.926,10.567,.771,.709,7.971,'pearl')
            q.box(x,-.908,13.945,L*.087,.457,.924,'lin stone')
            for z in [11.069,13.427,15.384,17.391]:
                d.box(x,-.893,z,L*.081,.187,.081,'frame')
            d.box(x,-.883,11.024,.069,.117,7.072,'rail')
        for z in [10.197,18.194]:q.box(L*.554,-.738,z,L*.702,1.352,.489,'pearl')
        for x in [L*.211,L*.897]:q.box(x,-.774,10.603,.665,1.278,7.623,'lin stone')
    else:
        count=9 if alt else 10
        for j in range(count):
            x=(j+.5)*L/count
            if j in (0,count-1):
                curtain(q,d,x,-.577,10.172,L/count-.357,8.764,2,2)
            else:
                for level in [0,1]:
                    window(q,d,x,10.635+level*4.357,1.431,3.058,level*13+j,-.629,True)
        q.box(L/2,-.501,14.073,L,.46,.243,'pearl')
    curtain(q,d,L/2,-.447,19.853,L-.03,2.694,round(L/1.67),1)
    q.box(L/2,-.586,22.548,L+.124,1.293,1.345,'lin stone')
    q.box(L/2,-.583,23.891,L+.15,1.33,.171,'pearl')
    q.box(L/2,-.645,19.74,L+.082,1.327,.174,'tile')
def place(q,d,a,b,func,*argv):
    u,v=Parts(),Parts()
    func(u,v,dist(a,b),*argv)
    t=degrees(atan2(b[1]-a[1],b[0]-a[0]))
    q.join(u,*a,0,t);d.join(v,*a,0,t)
def inner(q,d,L):
    q.box(L/2,-.128,-.026,L,.338,23.968,'lin stone')
    curtain(q,d,L/2,-.358,.461,L-.248,4.463,round(L/1.59),1)
    curtain(q,d,L/2,-.331,5.527,L-.294,3.358,round(L/1.57),1)
    q.box(L/2,-.373,8.831,L+.021,.898,1.889,'lin stone')
    for z in [11.288,15.598,20.312]:
        for j in range(9):
            x=(j+.5)*L/9
            window(q,d,x,z,1.793,2.573,j*7+round(z),-.322)
    q.box(L/2,-.452,23.599,L+.033,1.221,.393,'pearl')
