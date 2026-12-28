"""A192–203.2, Yuejiang. Six floors including the deep open entrance."""
from yue_wall import *
from tech_facade import curtain
import applyplan
def steps(s):
    a,b=-4.877,36.457
    for j in range(6):
        q=Parts()
        top=min(5,j+1)*.145+.07
        q.box((a+b)*.5,-31.68+.377*(j+.5),-.083,b-a,.377,top+.083,'dressed')
        q.create(s,replace='YUE-S_step_'+str(j+1))
    q=Parts()
    q.box((a+b)*.5,-27.667,.005,b-a,3.502,.79,'dressed')
    q.box(16.231,-22.891,.005,35.291,6.052,.79,'dressed')
    q.create(s,replace='YUE-P')
def entrance(s,d,ring,hole):
    q=Parts()
    # The outer wall retreats behind the pier line. The courtyard remains open from above.
    r=ring[:3]+[(-1.5,-25.99),(-1.5,-19.865),(33.89,-19.865),(33.89,-25.99)]+ring[3:]
    q.prism(r,-.11,6.211,'pearl',[hole])
    q.create(s,replace='YUE · 柱廊下部')
    q=Parts()
    q.box(15.84,-26.565,5.982,37.918,2.453,.174,'pearl')
    d.box(15.84,-27.793,6.033,37.95,.083,.116,'tile')
    for x in [-1.165,7.549,16.263,24.977,33.691]:
        q.box(x,-25.393,.789,.958,2.325,5.301,'pearl')
        q.box(x,-25.391,.792,1.009,2.387,.226,'tile')
        for i in range(1,8):
            d.box(x,-26.561,.853+i*.623,.943,.027,.011,'seam')
    curtain(q,d,16.202,-19.879,.782,34.516,5.299,24,2)
    for x in [7.541,16.22,24.92]:
        q.box(x,-20.387,.793,4.794,.84,3.088,'ac tint')
        q.box(x,-20.491,3.868,4.846,1.112,.258,'alu')
        for j in range(-2,3):
            d.box(x+j*1.147,-20.873,.789,.081,.113,3.079,'satin')
            if j!=2:d.box(x+j*1.147+.495,-20.965,1.512,.036,.087,1.06,'silver')
    for j in range(16):
        x=-41.013+j*2.346
        window=Parts()
        window.box(0,-.111,.881,1.203,.189,4.203,'lin grey')
        for k in [-1,1]:window.box(k*.733,-.233,.869,.253,.563,4.231,'pearl')
        q.join(window,x,-25.988)
        d.box(x,-26.216,3.181,1.221,.061,.045,'rail')
    q.box(-3.701,-26.61,.786,1.427,1.161,3.465,'pearl')
    q.box(-3.701,-26.94,4.155,1.889,1.83,.204,'pearl')
    q.create(s,replace='YUE · 阅江楼入口构件')
    palms(s,d,6.408,-27.196);palms(s,d,24.033,-27.191)
    badge(s)
def lawn(s):
    # Campus image shows a tree group at the far half and an open paved entrance.
    for name,x,y in [('T1113',-40.491,-31.562),('T0122',38.947,-33.451),('T0123',32.114,-47.946),('T0124',-11.416,-31.431),
          ('T0125',-21.138,-31.388),('T0126',-31.255,-30.982),('T1110',-37.463,-30.22),
          ('西苑 · 行道.070',-16.552,-31.717),('西苑 · 行道.071',-26.104,-31.275)]:
        o=S.objects[name]
        o['dualFormerXYZ']=list(o.location)
        o.location=s.point(x,y,-.026)
        mark(o,s.key,s.ref)
def court(s,d):
    q=Parts()
    # Long gallery on the south end. Clearance and rail heights estimated from the doors.
    for j in range(5):
        z=2.491+4.365*j
        q.box(-28.761,1.231,z,3.305,26.621,.316,'dressed')
        d.rail([(-27.283,-11.951,z+.311),(-27.283,14.305,z+.311)],1.136,1.633,.038,'frame',3)
    q.box(-7.27,1.736,-.043,46.009,28.525,.147,'slab court')
    q.box(-7.277,1.737,.103,44.333,26.193,.04,'court jade')
    # The green strip and pale central roundel are visible at the bottom of a203.
    q.round(-7.236,1.782,.14,4.612,.024,'ivory',n=32)
    q.round(-7.236,1.782,.164,4.349,.009,'court rust',n=32)
    q.create(s,'阅江楼 · 中庭露台与露天场地')
def run():
    s=Site('W1114843833','a192–203.2 / 阅江楼六层 / 2023-06-06 基建处')
    for name,c in [('lin sky','688898'),('slab court','b2afaa'),('court jade','376049'),('court rust','a57062')]:
        finish_material(name,c,.665)
    q=Parts();d=Parts()
    ring=[s.local((*p,0))[:2]for p in BUILD[s.key]['footprint']]
    hole=rect(-7.16,1.141,47.076,28.622)
    q.prism(ring,6.095,19.285,'pearl',[hole])
    for i,(a,b)in enumerate(seg(ring,True)):
        side(q,d,a,b,[31,19,32,19][i],first=int(i==2),banner=i==2)
    for i,(a,b)in enumerate(seg(hole,True)):
        side(q,d,b,a,[16,10,16,10][i],wide=True)
    roof(s,q,d,ring,hole)
    q.create(s)
    o=S.objects['YUE-A · 阅江楼入口铺地']
    o.data.materials[0]=M['dressed']
    uvmap(o.data)
    mark(o,s.key,s.ref)
    steps(s)
    entrance(s,d,ring,hole)
    court(s,d)
    lawn(s)
    d.create(s,'阅江楼 · 线脚、字牌与外开扇',False)
    applyplan.insert(s,'west')
