from kit import *
from pool_detail import place
from applyplan import insert
import numpy as np
def seating(s):
    q,d=Parts(),Parts()
    # Stand faces east. Two continuous slots cross below the landings at +/-43.
    modules=[(-71.875,-44.159),(-41.838,-12.387),(12.387,41.838),(44.159,71.875)]
    for a,b in modules+[(-12.387,12.387)]:
        central=a<0<b
        x=(a+b)*.5;w=b-a
        for j in range(12):
            y=-5.704+j*.752
            top=.813+j*.355
            mat='pearl'if central else 'basalt'
            for l,r in ([(a,a+1.723),(b-1.723,b)]if central else [(a,b)]):
                q.box((l+r)*.5,y+.376,-.08,r-l,.752,top+.08,mat)
                d.box((l+r)*.5,y+.019,top-.055,r-l,.064,.061,'seam' if not central else 'chalk')
                if not central:
                    for u in [l+1.525,r-1.525]:d.box(u,y+.392,top,.088,.666,.008,'tile')
        q.box(x,-5.639,-.081,w,.244,.882,'plaster')
        q.box(x,3.817,4.138,w,.994,.58,'plaster')
        q.box(x,3.325,-.081,w,.284,4.419,'plaster')
        if not central:
            q.box(x,3.941,4.713,w,.191,.178,'frame')
            q.rail([(a,3.943,4.835),(b,3.943,4.835)],.944,1.474,.024,'graphite',3)
        else:
            # Central glazed announcer room and projecting platform.
            q.box(0,-1.144,-.08,w-3.441,8.994,4.814,'porcelain')
            for j in range(4):q.box(0,-5.54+j*.672,.728+j*.491,w-3.421,.686,.538,'pearl')
            q.box(0,.78,4.435,w-3.42,6.389,.321,'tile')
            q.box(0,1.825,4.702,24.766,5.53,3.916,'plaster')
            for a1 in [-1,1]:
                q.box(a1*11.687,1.045,4.711,1.361,6.684,3.94,'pearl')
                d.rail([(a1*10.606,-5.427,.885),(a1*10.606,3.26,4.862)],.954,1.689,.036,'rail',2)
            q.box(0,-.984,5.026,18.488,.199,2.966,'pane')
            q.box(0,-1.851,4.778,18.811,.136,.547,'pearl')
            for u in np.linspace(-9.223,9.223,17):d.box(u,-1.138,5.093,.092,.141,2.913,'graphite')
            d.box(0,-1.134,7.288,18.447,.143,.071,'graphite')
            q.box(0,1.199,8.607,w,7.132,.262,'pearl')
            d.box(0,-2.378,8.611,w,.097,.069,'joint')
            for i in [-1,0,1]:d.box(i*1.18,-5.797,1.176,.847,.082,.53,'shade')
            continue
        # Long barred windows at the rear. Solid spandrels above and below the glass.
        q.box(x,3.733,.042,w,.583,1.064,'plaster')
        q.box(x,3.759,3.733,w,.568,.531,'plaster')
        q.box(x,3.461,1.087,w,.182,2.685,'shade')
        n=round(w/3.92)
        for i in range(n):
            X=a+(i+.5)*w/n
            q.box(a+i*w/n,3.797,1.079,.263,.581,2.662,'porcelain')
            for j in range(16):d.box(X+(j-7.5)*w/n/16,3.962,1.094,.031,.062,2.628,'rail')
            for z in [1.144,2.377,3.535]:d.box(X,3.972,z,w/n-.198,.065,.042,'rail')
        q.box(b-.145,3.814,1.079,.264,.561,2.663,'porcelain')
    for x in [-43,43]:
        q.box(x,-.588,2.975,2.351,10.014,.582,'porcelain')
        q.box(x,-5.412,3.539,2.454,.336,.249,'pearl')
        for k in [-1,1]:q.box(x+k*1.079,-.702,-.058,.161,9.981,3.431,'plaster')
    for x in [-71.751,71.751]:q.rail([(x,-5.317,.839),(x,3.143,4.78)],.929,1.648,.027,'rail',2)
    # Rear double gate at w864/1013. Open centre below a ventilated band.
    q.box(0,4.191,3.714,24.626,1.311,.691,'plaster')
    q.box(0,4.692,4.432,21.934,.145,3.201,'frost')
    for x in np.arange(-10.924,11.451,1.147):d.box(x,4.801,4.39,.066,.079,3.348,'frame')
    for x in [-9.614,9.614]:
        q.box(x,4.254,.026,5.641,1.243,3.997,'porcelain')
        q.box(x,4.981,1.103,3.817,.237,2.165,'blue')
    for x in [-6.325,6.325]:q.box(x,4.269,.071,1.013,1.387,3.641,'pearl')
    q.box(0,3.777,.076,11.811,.763,3.446,'shade')
    for x in [-1.01,0,1.01]:
        d.box(x,4.191,.496,.927,.066,2.489,'aqua')
        d.box(x-.471,4.234,.412,.053,.084,2.686,'graphite')
        d.box(x+.371,4.282,1.273,.039,.091,.603,'silver')
    d.box(0,4.283,2.942,3.111,.126,.079,'frame')
    d.box(0,4.283,1.155,3.11,.071,.091,'jd dark')
    for i in range(3):q.box(0,5.627-i*.446,.042,11.892,.446,.128*(i+1),'dressed')
    for j in [-1,1]:
        for i in range(22):
            x=j*(1.667+.196*i)
            d.box(x,4.971,.386,.038,.047,3.183,'rail')
            if i<20:
                for row in [0,1,2,3]:
                    z=.49+row*.689
                    d.beam((x,4.994,z),(x+j*.392,4.994,z+.695),.026,'satin')
                    d.beam((x,4.994,z+.695),(x+j*.392,4.994,z),.026,'satin')
        for i in range(6):d.box(j*(i+.53)*.251,4.998,2.993,.041,.045,.596,'rail')
        q.box(j*5.671,4.239,.198,.976,.917,.512,'jd dark')
    q.create(s)
    d.create(s,'主田径场 · 铁栅格、门扇和主席台细部',False)
def landscaping(s):
    q,d=Parts(),Parts()
    for i,x in enumerate([-67.815,-59.922,-51.578,-38.021,-29.739,-21.033,-15.054,15.318,22.988,31.17,38.061,47.294,56.013,64.55]):
        y=5.267 if x<50 else 5.081
        h=9.616+1.719*sin(i*3.489)
        q.box(x,y,.043,4.04,1.19,.102,'curb')
        q.box(x,y,.144,3.889,1.066,.041,'soil')
        place(s,'Tevy · european-beech','D10 · 看台后排乔木',x,y,.165,83*i,[h*.964,h*.954,h],True)
        for dx in [-1.215,-.432,.636,1.373]:
            place(s,'Tevy · hazel-shrub','D10 · 看台后窗低篱',x+dx,y,.168,i*43+dx,[1.321,1.138,1.147])
    # Eastern walk interrupted by the opening in the hedge, facing the west grandstand.
    for name,x,y in [('中苑 · 林带.181',75.442,-120.94),('沁园西组团 · 1133',-6.462,-121.153)]:
        o=S.objects[name];o.location=s.point(x,y,-.055);mark(o,s.key,s.ref)
    for i,x in enumerate(np.arange(8.247,89.651,1.13)):
        if 61.21<x<69.024:continue
        place(s,'Tevy · hazel-shrub','D10 · 中苑跑道东缘绿篱',x,-120.961,-.052,i*58,[2.391,2.204,2.804+.212*sin(i)])
    for i,x in enumerate([13.76,22.56,31.26,40.29,49.151,57.776,72.49,81.371,90.226]):
        y=-124.053+(.039 if x<50 else -.611)
        h=6.97+1.013*sin(i)
        place(s,'Tevy · plane-tree','D10 · 东侧支架行道树',x,y,.034,122*i,[h*.741,h*.797,h],True)
        for ang in [0,120,240]:
            u,v=frame((x,y),ang,.623,0)
            d.line((u,v,.054),(x,y,2.14),.046,'bronze',6)
        q.round(x,y,1.891,.162,.171,'joint',n=9)
    q.create(s,'主田径场 · 路侧树池')
    d.create(s,'主田径场 · 三脚支撑',False)
def run():
    s=Site('A08','w844–885，997–1043，1114–1150 / 中苑田径场',(-434.188,-266.9555),98.355)
    field='中苑田径场 1057165401'
    insert(s,'field',replace={field:field})
    seating(s)
    landscaping(s)

