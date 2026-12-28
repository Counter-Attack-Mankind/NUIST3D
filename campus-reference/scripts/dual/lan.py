"""A203.4–210.6. Add the second and third approaches; preserve old southern steps."""
from lan_glass import *
from pool_detail import place
from ac_stone import units
def stair(q,d,x,y,w,angle,count,h,depth,platform):
    a,b=Parts(),Parts()
    # Wide entrance with one intermediate landing.
    y0=0;level=.062
    path=[(0,-.075)]
    nosings=[(0,.071)]
    for i in range(count):
        level=.062+(h-.062)*(i+1)/count
        path.append((y0,level))
        d0=.982 if i==count//2-1 else 0
        if d0:nosings.extend([(y0+depth,level),(y0+depth+d0,level)])
        b.box(0,y0+.033,level,w,.039,.005,'tile')
        y0+=depth+d0
        path.append((y0,level))
    y0+=platform
    nosings.extend([(y0-platform,h),(y0,h)])
    path.extend([(y0,h),(y0,-.075)])
    a.panel([(-w/2,Y,Z)for Y,Z in path],(w,0,0),'dressed')
    for k in [-1,1]:
        side=[(0,-.098)]+[(Y,Z+.328)for Y,Z in nosings]+[(y0,-.098)]
        a.panel([(k*w/2,Y,Z)for Y,Z in side],(k*.392,0,0),'lin stone')
        b.rail([(k*(w/2+.193),Y,Z+.327)for Y,Z in nosings],.669,1.543,.033,'rail',2)
        for i in range(3):
            b.box(k*(w/2+.406),y0-1.226-i*1.099,h*.287,.089,.689,h*.366,'lin slate')
    q.join(a,x,y,0,angle);d.join(b,x,y,0,angle)
def roof(q,d):
    for x,y,l,w,z,col in [(-71.367,2.053,29.195,50.838,24.791,'lan roof'),
        (-119.117,2.976,16.493,51.246,24.442,'lan flat'),
        (-165.143,3.182,23.898,54.523,27.586,'lan roof')]:
        if z>26:
            q.box(x,y,24.003,l,w,3.488,'lan wall')
            for i in range(12):
                yy=-21.727+i*4.209
                q.box(x+l*.5,yy,24.673,.227,3.114,2.415,'lin grey')
                d.box(x+l*.5+.133,yy,24.661,.092,.087,2.441,'frame')
                d.box(x+l*.5+.137,yy,26.353,.111,3.172,.124,'frame')
            q.box(x,y+5.548,z,11.157,17.434,3.227,'lin stone')
            q.box(x,y+5.548,z+3.216,11.426,17.727,.225,'graphite')
            units(q,d,x+5.021,y-12.339,z,9,90)
        q.box(x,y,z-.449,l+.545,w+.668,.465,col)
        for u,v in seg(rect(x,y,l+.346,w+.423),True):
            q.beam((*u,z+.092),(*v,z+.092),.235,'graphite')
        for i in range(5):
            for j in range(8):
                d.round(x+l*(i-2)*.197,y+w*(j-3.5)*.121,z+.012,.063,.262,'rail',n=6)
        if z>26:d.rail([(*p,z)for p in rect(x,y,l-.578,w-.578)+[rect(x,y,l-.578,w-.578)[0]]],1.073,2,.032,'frame',3)
    for a,b in [(-154.06,-127.36),(-110.796,-85.65)]:
        mid=(a+b)/2
        for y in [-16.863,22.841]:
            w=12.978 if y<0 else 11.765
            q.box(mid,y,24.002,b-a,w,.325,'lan roof')
            d.rail([(a+.075,y-w*.5+.131,24.341),(b-.076,y-w*.5+.131,24.341),
                (b-.076,y+w*.5-.131,24.341),(a+.075,y+w*.5-.131,24.341),(a+.075,y-w*.5+.131,24.341)],
                1.183,1.881,.037,'rail',4)
    x,y=-59.12,-18.28
    d.round(x,y,24.83,.046,6.497,'graphite',.018,8)
    q.box(x,y,24.781,1.17,1.164,.242,'tile')
    for t in range(3):d.line((x,y,27.272),(x+2.236*cos(t*2.094),y+2.236*sin(t*2.094),24.814),.018,'graphite',5)
def landscape(s,q,d):
    # Existing instance IDs are reused at the outer verge and beyond the paved gap.
    for name,x,y in [('T0608',-48.923,23.369),('T0665',-53.451,-30.998),('T0957',-47.524,-12.723),
         ('T0131',-94.924,-31.447),('T0133',-129.628,-31.317),('T0134',-134.833,-31.102)]:
        o=S.objects[name]
        o['dualFormerXYZ']=list(o.location)
        o.location=s.point(x,y,-.027 if y<0 else .059)
        mark(o,s.key,s.ref)
    # Planting pits and strip beds outlined in both views of the north entrance.
    for x,y in [(-47.524,-12.723),(-48.923,23.369)]:
        q.box(x,y,.059,2.076,2.076,.176,'curb')
        q.box(x,y,.235,1.888,1.888,.077,'soil')
    for x,y,l,leaf in [(-98.143,-28.619,7.416,'reed'),(-89.576,-28.618,7.184,'redcloth'),
                        (-123.677,-30.212,3.393,'redcloth'),(-109.441,-30.212,3.393,'redcloth')]:
        q.box(x,y,.046,l,1.292,.269,'curb')
        q.box(x,y,.317,l-.214,1.111,.051,'soil')
        for i in range(round(l/.194)-1):
            u=x-l/2+.184+i*.194
            for j in range(3):
                v=y+.314*(j-1)
                for k in range(6):
                    t=k*1.047+j*.349
                    tip=(u+.241*cos(t),v+.211*sin(t),.578+.091*cos(k+i))
                    d.plate([(u,v,.344),(u+.096*cos(t)-.11*sin(t),v+.094*sin(t)+.105*cos(t),.563),tip,
                        (u+.115*cos(t)+.108*sin(t),v+.085*sin(t)-.107*cos(t),.557)],leaf)
    for y,n in [(-17.37,9),(11.245,11)]:
        for i in range(n):
            for tier in 'BMF':
                place(s,'V9 V9.'+tier+' cycle-'+str(i%3),'D10.'+tier+' 揽江楼单车',-54.03+.216*sin(i),y+i*.873,.069,2+(i%3)*6,1,tier=='B')
        for x in [-55.6,-52.59]:
            d.box(x,y+(n-1)*.44,.064,.081,n*.871,.005,'chalk')
        for u in [-.49,n*.871-.41]:
            d.box(-54.069,y+u,.064,3.04,.089,.006,'chalk')
def run():
    s=Site('W685183294','a203.4–210.6 / 阅江楼一侧与沿街双入口',(-813.48592744,-405.26658395),120.001)
    for name,c in [('lan wall','929faa'),('lan roof','584f53'),('lan flat','786e70')]:finish_material(name,c,.822)
    for name,c in [('lan green','4e636b'),('lan screen','2c3343'),('lan stripe','34374a')]:finish_material(name,c,.244,.311)
    q=Parts();d=Parts()
    ring=[s.local((*p,0))[:2]for p in BUILD[s.key]['footprint']]
    holes=[rect(x,3.271,l,27.426)for x,l in [(-140.713,26.513),(-98.173,25.015)]]
    q.prism(ring,-.084,24.127,'lin stone',holes,top='lan flat')
    roof(q,d)
    # Maintain the original object pivot and ID used by the navigation and audits.
    p=Site(s.key,s.ref)
    u=Parts();u.join(q,*p.local(s.p),s.angle-p.angle);u.create(p)
    q=Parts()
    for (a,b),style in zip(seg(ring,True),['rear','south','street','end']):
        wall(q,d,a,b,style)
    for h in holes:
        for a,b in seg(h,True):wall(q,d,b,a,'court')
    stair(q,d,-43.291,4.342,10.1,90,30,4.786,.331,3.311)
    stair(q,d,-116.56,-32.677,10.154,0,21,3.752,.301,2.329)
    landscape(s,q,d)
    q.create(s,'揽江楼 · 北门与东门台阶、深窗套及玻璃端墙')
    d.create(s,'揽江楼 · 楼名、百叶、屋顶护栏和窗格',False)
