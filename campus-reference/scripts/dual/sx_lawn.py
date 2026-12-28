from kit import *
from pool_detail import place
from letter import words
from met_entry import ball
def figure(s):
    x,y=8.966,-53.57
    q,d=Parts(),Parts()
    q.loft(rect(x,y,4.546,3.808),rect(x,y,3.778,3.04),.035,.175,'black sand')
    q.box(x,y,.21,1.3,1.3,1.6,'black sand')
    q.box(x,y,1.81,.973,.91,.19,'patina')
    q.create(s,'尚贤楼南广场 · 竺可桢先生像基座')
    words(d,'竺可桢先生',x,y-.654,1.324,.196,.211,'gold',font='STXINGKA.TTF')
    words(d,'1890.3.7–1974.2.7',x,y-.654,1.124,.047,.034,'gold',font='msyhbd.ttc')
    d.create(s,'竺可桢先生像 · 题字',False)
    mesh=np.load(R/'data/reconstruction/dual/zhuke.npz')
    q=Parts()
    q.v=[(x+a,y+b-.017,z+2)for a,b,z in mesh['v'].tolist()]
    g=np.random.default_rng(191118)
    for f in mesh['f'].tolist():q.face(f,'bronze' if g.uniform()>.23 else 'patina')
    o=q.create(s,'尚贤楼南广场 · 竺可桢先生像')
    for p in o.data.polygons:p.use_smooth=True
def lawn(s):
    figure(s)
    q=Parts()
    # Keep the objects which constituted the previous provisional rows for later review.
    for n in ['Tree 0.153','Tree 0.154','Tree 1.124','Tree 1.125','Tree 0.125','Tree 0.124','Tree 0.155','Tree 1.152','Tree 1.153','中苑 · 行道.061']:
        o=S.objects[n]
        o['dualOldRow']=True
        o.hide_render=o.hide_viewport=True
        mark(o,s.key,s.ref,False)
    for n,x,y,h,w in [
        ('Tree 0.123',-41.09,-20.66,5.04,4.89),('Tree 1.123',-26.21,-12.124,4.36,3.34),
        ('中苑 · 林带.168',-10.04,-12.14,4.33,3.07),('中苑 · 行道.065',27.74,-12.21,5.71,3.94),
        ('Tree 1.126',38.45,-9.71,10.54,7.02),('Tree 0.126',49.56,-21.202,11.36,7.54),
        ('Tree 1.143',49.06,-27.73,10.43,7.82),('Tree 1.144',49.4,-34.09,11.31,7.54),
        ('中苑 · 行道.058',48.96,-39.68,9.032,6.842),('Tree 0.151',-30.03,-52.16,6.14,7.751),
        ('Tree 1.154',-30.72,-33.6,6.716,8.137),('Tree 0.152',-15.748,-56.17,12.76,11.24),
        ('中苑 · 行道.064',-9.58,-56.09,10.89,9.6)]:
        o=S.objects[n]
        o['dualFormerXYZ']=list(o.location)
        z=.012 if n in ['Tree 0.151','Tree 1.154']else -.113
        o.location=s.point(x,y,z)
        bounds=np.ptp(np.array(o.bound_box),axis=0)
        o.scale=(w/bounds[0],.964*w/bounds[1],h/bounds[2])
        mark(o,s.key,s.ref)
    for x1,x2 in [(-35.85,-.249),(19.675,34.22)]:
        for i,x in enumerate(np.linspace(x1,x2,round((x2-x1)/1.19))):
            place(s,'Tevy · hazel-shrub','D10 · 尚贤楼窗下绿篱',x,-10.731,-.118,(i*53)%360,[1.979,1.518,.967+.084*sin(i)])
    for x,y in [(-3,-12.84),(-5.68,-11.91),(-12.6,-11.84),(24.88,-12.68),(32.834,-12.84),(35.209,-11.51)]:
        place(s,'Tevy · hazel-shrub','D10 · 尚贤楼窗下球灌',x,y,-.102,120+x,[1.64,1.8,1.392])
    # Low lanterns along the road and on each side of the approach.
    for x,y in [(-25.19,-21.58),(-17.338,-21.46),(-1.32,-21.25),(15.43,-21.23),(32.99,-20.939),(.17,-59.611),(17.017,-59.126)]:
        q.round(x,y,-.105,.063,3.128,'graphite',.046,7)
        q.round(x,y,-.123,.098,.587,'coated',n=9)
        q.round(x,y,3.021,.072,.111,'coated',.171,9)
        q.round(x,y,3.132,.168,.233,'ivory',.259,9)
        q.round(x,y,3.361,.292,.046,'coated',n=10)
        q.round(x,y,3.407,.292,.091,'graphite',.061,10)
    for i in range(7):ball(q,45.655-i*.072,-16.65-i*3.692)
    for x,y in [(-19.601,-20.36),(-23.288,-20.539)]:ball(q,x,y)
    q.create(s,'尚贤楼 · 南广场庭灯和石球')

