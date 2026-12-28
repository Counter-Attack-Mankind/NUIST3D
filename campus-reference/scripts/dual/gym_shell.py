from kit import *
def crown(y):
    t=y-19.35
    return 29.48-.00253*t*t-.00000335*t**3
def low(y):return 18.25+.167*(y-89)+.0018*(y-89)**2
def arch(q,a,b,func,x,w,h,mat):
    yy=np.linspace(a,b,max(3,ceil((b-a)/2)+1))
    zz=[(x,y,func(y))for y in yy]
    vv=[(x,y,(func(y)-h if h else -.13))for y in yy[::-1]]
    q.panel(zz+vv,(w,0,0),mat)
def roof(site,q,d):
    for func,a,b,w,m in [(crown,-11.35,74.45,39.69,'standing'),(low,88.96,117.42,32.45,'standing')]:
        arch(q,a,b,func,-w,w*2,.38,m)
        for x in [-w-.08,w-.07]:
            arch(q,a,b,lambda y:func(y)+.062,x,.15,.78,'silver')
        for y in [a,b]:
            q.box(0,y,func(y)-.73,w*2+.1,.14,.8,'silver')
        for y in ([-8.5,45.44] if func==crown else [91.55,115.86]):
            d.box(0,y,func(y)-.09,2*w,.21,.212,'chalk')
        for y in np.linspace(a+.38,b-.36,ceil((b-a)/1.28)):
            for x in [w+.079,-w-.09]:
                d.box(x,y,func(y)-.68,.02,.029,.72,'graphite')
    for s in [-1,1]:
        x0=32.51 if s>0 else -39.69
        arch(q,74.45,112,crown,x0,7.18,.41,'standing')
        arch(q,74.45,112,lambda y:crown(y)+.07,39.61 if s>0 else -39.77,.16,.78,'silver')
        arch(q,74.45,111,lambda y:crown(y)-.33,32.41 if s>0 else -35.68,3.27,None,'alu')
    # A41 recessed services, a band of condensers and pipes between the two halls.
    q.box(0,81.75,-.16,64.97,14.61,15.02,'basalt')
    for x in [-32.4,32.4]:q.box(x,81.75,14.85,.3,14.5,.62,'chalk')
    for t in range(11):
        x=-28+t*5.62
        y=85.3 if t%4 else 82.6
        d.box(x,y,14.86,4.25,2.29,1.92,'chalk')
        d.box(x,y-1.179,15,3.88,.103,1.53,'graphite')
        for k in [-1.04,1.04]:
            d.round(x+k,y,16.74,.917,.083,'rail',n=10)
            d.round(x+k,y,16.81,.77,.032,'dark',n=10)
        for dy in [-1.83,-2.44]:
            d.line((x-2.32,y+dy,15.08),(x+2.32,y+dy,15.08),.144,'silver')
    for y in [76.46,77.05]:d.line((-31.94,y,15.12),(32,y,15.12),.18,'frame')
def flank(site,q,d):
    arch(q,0,74.46,lambda y:crown(y)-1.76,-35.65,71.3,None,'graphite')
    arch(q,88.93,116.74,lambda y:low(y)-.55,-30.36,60.72,None,'alu')
    # Rear and west elevations partly hidden. Continue only the shared bay rhythm.
    q.box(0,116.84,17.78,60.72,.21,4.74,'aqua')
    for x in np.linspace(-29.91,29.91,26):d.box(x,116.97,17.82,.14,.31,4.97,'rail')
    for s in [-1,1]:
        # Flank coordinates are longitudinal X, inwards Y, vertical Z. Both gables on the same datum.
        u,v=Parts(),Parts()
        for a,b in [(0.15,9.72),(75.07,82.1)]:
            for z in np.arange(.78,26,.733):
                if z<crown(b)-3:u.box((a+b)/2,-.63,z,b-a,1.81,.106,'rail')
        # Ground entrances, upper ribbon glazing and the curved band below the steelwork.
        def roofline(y):return crown(y)-4.13
        xx=np.linspace(9.58,75.05,10)
        for j,(a,b) in enumerate(seg(xx)):
            z0=roofline(a);z1=roofline(b)
            u.box((a+b)/2,-.208,.22,b-a-.02,.422,14.02,'aqua' if j in [0,8]else 'pane')
            u.panel([(a,-.412,14.24),(b,-.412,14.24),(b,-.412,z1),(a,-.412,z0)],(0,.154,0),'aqua' if j in [3,4]else 'pane')
            for x in np.linspace(a,b,5)[1:-1]:
                v.box(x,-.521,.59,.112,.216,roofline(x)-.62,'rail')
            for z in [3.84,7.91,11.69,15.27,19.13]:
                if z>z1-.45:continue
                u.box((a+b)/2,-.542,z,b-a-.061,.34,.61,'satin')
            for z in [12.38,12.6,12.82,13.04,16.51,16.73,16.95,17.17]:
                if z<z1:v.box((a+b)/2,-.644,z,b-a,.15,.057,'rail')
            v.beam((a,-.56,z0),(b,-.56,z1),.61,'frame')
            v.beam((a,-.43,z0+.57),(b,-.43,z1+.57),.38,'rail')
        for x in xx:
            u.box(x,-.44,-.118,.83,1.04,roofline(x)+.11,'satin')
            u.box(x,-.522,3.74,1.37,1.13,.53,'silver')
        for x in np.linspace(1.16,74,23):
            for dx in [-1.32,1.32]:
                v.beam((x,-.33,roofline(x)+.67),(x+dx,-3.89,crown(x+dx)-.5),.126,'graphite')
        # Cable-hung projecting glass awning along the east flank, glazed upper back and stone steps.
        if s>0:
            for a,b in seg(xx):
                u.panel([(a,-.59,14.29),(a,-8.76,7.33),(b,-8.76,7.33),(b,-.59,14.29)],(0,0,-.16),'gym screen')
            for x in xx:
                v.line((x,-.62,14.98),(x,-8.77,7.48),.041,'frame')
                v.beam((x,-.68,14.32),(x,-8.85,7.29),.116,'rail')
            for t in np.linspace(0,1,8):
                v.box(42.33,-.65-t*8.13,14.19-t*6.96,65.48,.15,.162,'rail')
            for t in np.linspace(0,1,6):
                u.box(42.32,-8.33+7.37*t,7.12,.58+65.1,.094,.14,'satin')
            for x in [14.06,70.21]:
                for i in range(11):
                    u.box(x,-7.76+.334*i,-.13,7.2,.334,.303+.143*i,'dressed')
                u.box(x,-2.12,-.121,7.2,4.24,1.724,'paving')
                u.box(x,-.62,1.602,5.02,.21,2.724,'shade')
                for a in [-2.51,-1.255,0,1.255,2.51]:v.box(x+a,-.77,1.61,.094,.15,2.74,'frame')
                for a in [-3.61,3.61]:
                    u.beam((x+a,-7.84,.27),(x+a,-4.21,1.87),.23,'stone')
        for x in [85.4,87.72,92,94.32,98.66,100.98,105.25]:
            h=min(crown(x-1.01),crown(x+1.01))-2.38
            u.box(x,-.14,1.62,1.66,.24,h-1.63,'aqua')
            for z in np.arange(4.14,h,3.61):v.box(x,-.27,z,1.67,.13,.155,'frame')
        if s>0:
            # Blue round plate and two rim bands. The school emblem is not reproduced.
            u.line((4.86,-1.35,19.15),(4.86,-1.75,19.15),2.47,'chalk',40)
            u.line((4.86,-1.76,19.15),(4.86,-1.82,19.15),2.18,'azur',40)
            u.line((4.86,-1.83,19.15),(4.86,-1.84,19.15),1.93,'satin',40)
            u.line((4.86,-1.85,19.15),(4.86,-1.86,19.15),1.83,'azur',40)
        for p,target in [(u,q),(v,d)]:
            if s<0:
                p.v=[(-x,y,z)for x,y,z in p.v];p.f=[tuple(f[::-1])for f in p.f]
            target.join(p,s*35.65,0,0,s*90)
def create(site):
    mat=finish_material('gym screen','466168',.26,.28)
    bs=next(t for t in mat.node_tree.nodes if t.type=='BSDF_PRINCIPLED')
    bs.inputs['Alpha'].default_value=.76
    mat.diffuse_color=(*mat.diffuse_color[:3],.76);mat.surface_render_method='BLENDED'
    q,d=Parts(),Parts()
    roof(site,q,d)
    flank(site,q,d)
    q.create(site)
    d.create(site,'体育馆 · 侧窗、屋缘和冷机',False)
