from kit import *
from pool_detail import place
from applyplan import insert
import reading_hall
def windows(w,count,levels=4,split=4,inner=False,connector=False,end=False):
    q=Parts()
    h=3.68
    width=w/count
    for i in range(count):
        x=-w*.5+(i+.5)*width
        l=width-(.41 if inner else .88)
        if end:l=1.72
        for j in range(levels):
            z=.85+j*h
            # Head, sill and coarse panes, with a separate top light.
            u='reefgreen' if (j+3*i)%7 in (1,3) else 'frost' if (i+2*j)%8 else 'pane'
            q.box(x,-.047,z,l,.116,2.36,u if not end else 'pane')
            for k in range(split+1):
                q.box(x-l/2+l*k/split,-.131,z,.072,.117,2.41,'chalk')
            for dz in [0,1.714,2.31]:
                q.box(x,-.143,z+dz,l+.08,.102,.102,'chalk')
            if inner and not connector and not end:
                if (i+j*3)%5 in [0,2]:
                    # Boxes observed on the interior sill. Keep them off the passage.
                    a=x+(-.4 if i%3 else 1.02)
                    q.box(a,-.41,z-.35,.91,.48,.662,'ivory')
                    q.line((a-.073,-.636,z-.022),(a-.073,-.686,z-.022),.251,'joint',10)
                    for dx in [-.168,-.084,0,.084,.168]:
                        q.box(a-.073+dx,-.69,z-.223,.015,.021,.405,'frame')
        if inner and not connector:
            q.box(x,-.12,14.95,width-.34,.24,.28,'silver')
    if not end:
        for j in range(levels):
            z=j*h
            q.box(0,-.217,z+.292,w,.485,.166,'pearl')
            if inner and not connector:
                q.box(0,-.106,z+.517,w,.221,.081,'warm')
                q.box(0,-.106,z-.107,w,.222,.068,'warm')
                q.box(0,-.106,z+.037,w,.222,.068,'warm')
    return q
def wing(s,site):
    q=Parts();d=Parts()
    x0=15.55*s;x1=-41.38 if s<0 else 44.48
    x=(x0+x1)*.5;w=abs(x1-x0)
    a=-29.87;b=30.1 if s<0 else 43.66
    y=(a+b)*.5;l=b-a
    q.box(x,y,-.128,w,l,15.13,'porcelain')
    q.box(x,y,14.99,w+.35,l+.41,.3,'chalk')
    # A7 roof is a grille above the two wings, not a featureless concrete lid.
    q.box(x,y,15.23,w-.4,l-.8,.094,'basalt')
    q.box(x,y,15.302,w*.41,l-9.22,2.2,'pearl')
    q.box(x,y,17.478,w*.43,l-9.15,.146,'warm')
    for i,(X,sgn) in enumerate([(x0,-s),(x1,s)]):
        inside=i==0
        n=(15 if s<0 else 18) if inside else (12 if s<0 else 15)
        d.join(windows(l-.56,n,inner=inside,split=4 if inside else 3),X,y,0,90*sgn)
        q.box(X-.53*sgn,y,17.56,3.14,l+.86,.282,'chalk')
        q.box(X-.66*sgn,y,15.30,.24,l,.52,'pearl')
        q.box(X-.91*sgn,y-.56,15.6,.32,l*.42,1.97,'porcelain')
        for z in np.linspace(a+.31,b-.31,9 if s<0 else 11):
            q.box(X-.77*sgn,z,15.28,.28,.29,2.43,'chalk')
        for t in np.linspace(-.18*l,.18*l,8):
            d.box(X-.72*sgn,y+t,16.26,.089,l/32,.78,'pane')
            for dy in [-.38,0,.38]:d.box(X-.67*sgn,y+t+dy,16.26,.074,.042,.78,'chalk')
    for t in np.linspace(x-w*.5+2.1,x+w*.5-2.1,6):
        q.box(t,y,17.49,.27,l,.34,'chalk')
    for j,t in enumerate(np.linspace(a+.35,b-.35,16 if s<0 else 20)):
        q.box(x,t,17.33,w,.3,.37,'chalk')
    for yy,r in [(a,0),(b,180)]:
        e=Parts()
        for slot in [-1,1]:
            e.join(windows(w*.32,2,split=2,end=True),slot*w*.238,0)
        d.join(e,x,yy,0,r)
    if s>0:
        q.box(x1+.507,6.66,.056,1.124,10.8,14.428,'blue')
        q.box(x1+.87,6.66,3.73,2.52,9,.258,'chalk')
        for z in [4.4,8.47,12.1]:
            q.box(x1+1.06,6.66,z,.34,11.08,.27,'frame')
        q.box(x1+.57,6.66,14.44,1.12,9,1.456,'graphite')
        o=S.objects['楼名 · 培训楼']
        o.location=site.point(x1+1.236,6.66,15.13)
        o.rotation_euler=(pi/2,0,radians(site.angle+90))
        mark(o,site.key,site.ref,False)
    body=q.create(site)
    body['dualPriorHeight']=body['height_m']
    body['height_m']=17.842
    body['dualFloorNote']='a42–51 四排大窗，屋面局部小窗与挑檐，顶层用途未核'
    d.create(site,'雷丁 · '+('北'if s<0 else '南')+'翼窗扇和外机',False)
def run():
    note='a7 / a41.2–51.4 · 雷丁学院门前及两翼'
    site=Site('W478391050',note,(824.33341753,201.01938912),-82.8,-10)
    south=Site('W1316175146',note,site.p[:2],site.angle,-10)
    finish_material('parking','326c58',.84)
    finish_material('reefgreen','5c776d',.41,.1)
    insert(site,'reading')
    reading_hall.run(site)
    for s in [-1,1]:wing(s,site if s<0 else south)
    q,d=Parts(),Parts()
    for s in [-1,1]:
        q.box(s*11.954,2.41,-.109,7.188,5.07,11.844,'pearl')
        q.box(s*11.96,2.41,11.712,7.206,5.12,.132,'basalt')
        for y,theta in [(-.114,0),(4.94,180)]:
            d.join(windows(6.91,2,3,5,True,True),s*12.001,y,0,theta)
            q.round(s*13.42,y,.038,.31,11.68,'chalk')
            d.box(s*11.986,y,11.857,7.015,.058,.916,'frost')
            d.box(s*11.986,y,12.762,7.06,.122,.091,'rail')
            for t in np.linspace(9.13,15.43,5):d.box(s*t,y,11.837,.047,.144,.952,'rail')
    q.create(site,'雷丁 · 三层连廊')
    d.create(site,'雷丁 · 连廊玻璃与窗框',False)
    # Parked cycles are grouped into rows shown from above. The number is illustrative.
    rows=[(8.92,-14.88,14,4),(12.63,-14.91,14,6),(14.31,-13.71,11,0),
          (-14.57,-12.95,10,2),(-7.84,-15.31,7,2),(-9.65,-8.12,6,1)]
    for j,(x,y,n,f) in enumerate(rows):
        for i in range(n):
            if (i,j) in [(6,3),(7,1),(3,4),(4,3),(5,3),(3,2)]:continue
            xx=x+.074*sin(i*2.65+j)
            yy=y+.935*i
            if 0<=xx<13 and (xx/9.72)**2+(yy/17.5)**2<1:continue
            if x<0 and (xx/10.1)**2+(yy/17.5)**2<1:continue
            for tier in 'BMF':
                place(site,'V9 V9.'+tier+' cycle-'+str(0 if j<3 else (1+((i+j)%2))),'D10.'+tier+' 雷丁院内单车',xx,yy,.0357,174+f+i%4*3+(180 if j==3 else 0),1,tier=='B')
    for k,x,y in [('Tree 1.405',5.93,23.48),('Tree 1.404',-9.61,19.52),('东苑 · 灌木.026',-10.47,22.43)]:
        o=S.objects[k]
        o['dualFormerXYZ']=list(o.location)
        o.location=site.point(x,y,-.08)
        mark(o,site.key,site.ref)

