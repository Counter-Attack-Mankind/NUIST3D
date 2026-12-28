from wen_entry import *
def sash(q,x,y,z,w,h,n,m='pane',b=.749,a=0,light=True):
    k=len(q.v)
    q.box(0,-.034,z,w,.137,h,m)
    q.box(0,-.097,z-.088,w+.053,.216,.093,'satin')
    q.box(0,-.131,z+b,w+.009,.071,.064,'frame')
    for i in range(n+1):
        u=w*(i/n-.5)
        q.box(u,-.127,z,.054,.064,h,'frame')
    if light:
        for i in range(0,n,3):q.box(w*((i+.5)/n-.5),-.104,z+.075,w/n-.074,.019,min(.47,b-.136),'shade')
    q.rotate(k,a,x,y,0)
def upper(site):
    q,d,cover,roof=Parts(),Parts(),Parts(),Parts()
    q.box(0,-2.223,10.961,19.82,26.295,15.916,'pearl')
    q.box(0,0,H,19.82,22,10.98-H,'pearl')
    q.box(0,0,-.132,19.82,22,H+.132,'stone')
    q.box(0,26.51,-.129,18.4,36.8,27.089,'pearl')
    q.box(-4.37,46.699,-.109,11.37,4.018,27.07,'pearl')
    for x in [-9.7,-3.246,3.246,9.7]:
        d.box(x,F+.116,11.203,.708,.627,15.61,'pearl')
    for j,z in enumerate([11.929,15.489,19.234,23.827]):
        for x in [-6.45,0,6.45]:
            sash(d,x,F+.161,z,5.755,2.394 if j<3 else 2.414,8,'pane' if j<3 else 'frost',.789 if j<3 else 1.91,light=j<3)
    awning(cover,roof,0,-8.027,22.23,19.566,28.63,10)
    cover.box(0,-7.23,26.877,20.35,16.44,1.787,'chalk')
    cover.box(0,22.85,26.963,18.707,43.977,.371,'basalt')
    for s in [-1,1]:
        cover.box(s*9.21,23.01,27.328,.258,43.974,.722,'tile')
        for j in range(7):
            z=1.049+3.824*j
            for k in range(5):sash(d,9.226*s,14.582+k*6.633,z,4.611,2.026,5,'coolglass',1.182,90*s,False)
            sash(d,9.911*s,3.54,z,3.83,2.264,5,'frost',1.436,90*s,False)
            if j>=5:sash(d,9.919*s,-8.811,z,10.826,2.116,13,'frost',1.433,90*s,False)
            if s<0:sash(d,-4.371,48.725,z,4.417,2.115,6,'frost',1.519,180,False)
            if s>0:sash(d,5.249,44.941,z,4.677,2.003,6,'frost',1.6,180,False)
    # Rooftop radio masts as visible behind the projecting roof.
    for x,y,h in [(-1.93,7.75,11.5),(2.16,10.07,8.5),(-5.63,9.74,7.36)]:
        cover.round(x,y,27.322,.133,h,'graphite',.069,n=10)
        for s in [-1,1]:
            roof.line((x,y,27.332+h*.41),(x+s*3.436,y-1.084,27.384),.04,'rail',6)
            roof.box(x+s*.626,y,27.332+h*.73,.369,.224,1.627,'chalk')
            roof.box(x+s*.307,y,27.346+h*.768,.684,.14,.092,'rail')
    roof.rail([(-8.85,2.549,27.35),(-8.85,13.19,27.35),(8.85,13.19,27.35),(8.85,2.549,27.35)],1.06,1.37,.049,'graphite',2)
    q.create(site,replace='W478391045 中部教学翼0')
    d.create(site,replace='W478391045 中部教学翼0 · 分层',solid=False)
    cover.create(site,replace='P6 · 文德楼 · 挑檐顶板与包边')
    roof.create(site,'文德楼 · 中翼铝面与天线',False)
def sides(site):
    towers=Parts();equipment=Parts()
    for j,s in enumerate([-1,1]):
        q,d,t=Parts(),Parts(),Parts()
        # Allow the two open corridors seen either side of the stairs to carry through.
        q.box(s*23.965,-9.694,-.141,14.984,11.596,4.557,'stone')
        q.box(s*13.11,-9.696,3.817,6.419,11.59,.599,'pearl')
        q.box(s*20.65,-9.694,7.869,21.49,11.591,11.824,'pearl')
        for x in [10.01,16.748,23.433,30.76]:
            for y in [F+.129,-3.959]:
                q.box(s*x,y,-.145,.663,.674,23.746,'pearl')
                q.box(s*x,y,-.146,.68,.694,.519,'basalt')
        for x in [13.343,20.094,26.839]:
            for y in [F+.067,-3.961]:
                a=0 if y<-5 else 180
                for z in [8.422,11.982,15.51]:
                    sash(d,s*x,y,z,6.067,2.537,8,'coolglass',.751,a)
                if x>16:sash(d,s*x,y,.982,6.079,2.32,8,'pane',.737,a)
                for z in [4.41,19.698]:
                    d.rail([(s*(x-3.25),y,z),(s*(x+3.25),y,z)],1.03,1.42,.034,'coated',4)
        for y in [-3.944,F+.071]:
            for z in [3.678,7.287,10.92,14.518,18.192]:
                q.box(s*20.723,y,z,21.409,.516,1.031 if z>10 else .702,'pearl')
            q.box(s*20.679,y,23.032,21.432,.716,.662,'pearl')
        q.box(s*20.615,F+1.63,23.059,21.562,4.173,.736,'tile')
        q.box(s*20.685,F-.441,23.52,21.47,.122,.201,'coated')
        for x in [10.05,16.724,23.454,30.76]:q.box(s*x,-9.694,23.002,.623,11.284,.689,'pearl')
        q.create(site,replace='W478391045 连廊'+str(j))
        d.create(site,replace='W478391045 连廊'+str(j)+' · 分层',solid=False)
        x=s*27.115
        for a in [-1,1]:
            for y in [-19.426,-15.113]:
                t.box(x+a*3.031,y,-.127,.683,.674,31.784,'pearl')
            for z in [4.233,7.839,11.447,15.055,18.663,22.27,26.062,30.07]:
                t.box(x+a*3.031,-17.193,z-.713,.631,4.288,.792,'pearl')
        for i,z in enumerate([4.152,7.76,11.368,14.976,18.584,22.192,26.04,30.14]):
            t.box(x,-19.423,z-.588,6.121,.655,.771,'pearl')
            if i<5:
                u,v=(x-2.89*s,x+2.89*s)if not i%2 else (x+2.89*s,x-2.89*s)
                t.panel([(u,-19.701,z+2.381),(v,-19.701,z+.024),(v,-19.701,z+.732),(u,-19.701,z+3.092)],(0,.523,0),'pearl')
            if i<6:
                equipment.box(x,-19.48,z+.227,5.267,.053,.041,'rail')
            if i<5 and (i+j)%2:
                equipment.box(x+s*1.768,-16.026,z+.13,1.113,.807,.749,'chalk')
                equipment.line((x+s*1.722,-16.42,z+.492),(x+s*1.722,-16.479,z+.492),.264,'rail',10)
        for a in [-1,1]:
            for y in [-18.945,-15.597]:
                t.box(x+a*2.036,y,30.212,.578,.612,6.846,'pearl')
            for z in [32.596,36.261]:
                t.box(x+a*2.036,-17.281,z,.596,3.489,.799,'pearl')
                t.box(x,-17.283+a*1.673,z,4.083,.609,.798,'pearl')
        towers.join(t)
    towers.create(site,replace='W478391045 连廊两侧开放框架')
    equipment.create(site,'文德楼 · 塔架横杆与空调',False)

