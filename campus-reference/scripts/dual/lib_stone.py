"""Segmental surrounds, flutes and spandrel roundels, close and middle detail."""
from kit import *
def rosette(d,x,y,z):
    # Raised circular ornaments on the stone keys below each window.
    for radius,r,mat in [(.278,.043,'warm'),(.204,.049,'ivory')]:
        ring=arc(x,z,radius,0,360,12)
        for a,b in seg(ring):d.beam((a[0],y,a[1]),(b[0],y,b[1]),r,mat)
    for k in range(4):
        a=k*pi/4
        d.beam((x+.183*cos(a),y-.022,z+.183*sin(a)),(x-.183*cos(a),y-.022,z-.183*sin(a)),.054,'shell')
    d.line((x,y,z),(x,y-.061,z),.065,'chalk',7)
def order(q,d,x,y,z,h,r,major=False):
    # Recessed longitudinal channels, two bases and a square capital block.
    n=24 if major else 12
    def flutes(fr):
        return [(x+fr*mul*cos((i+k*.25)*2*pi/n),y+fr*mul*sin((i+k*.25)*2*pi/n))
                for i in range(n)for k,mul in enumerate([1,.965,.954,.966])]
    q.round(x,y,z,1.318*r,.214*r,'pearl',n=n*2)
    q.round(x,y,z+.213*r,1.264*r,.224*r,'chalk',1.162*r,n*2)
    q.round(x,y,z+.437*r,1.168*r,.096*r,'tile',n=n*2)
    q.round(x,y,z+.533*r,1.112*r,.141*r,'chalk',r,n*2)
    q.loft(flutes(r),flutes(r*.933),z+.674*r,h-1.441*r,'chalk')
    q.round(x,y,z+h-.767*r,.933*r,.147*r,'pearl',1.098*r,n*2)
    q.round(x,y,z+h-.62*r,1.114*r,.08*r,'chalk',n=n*2)
    q.round(x,y,z+h-.54*r,1.12*r,.28*r,'ivory',1.261*r,n*2)
    q.box(x,y,z+h-.26*r,2.551*r,2.553*r,.26*r,'pearl')
def arch(q,d,x,z,w,h,arched,variant):
    r=w/2
    head=z+h-(r if arched else 0)
    path=[(x-r,z),(x+r,z)]+(arc(x,head,r,0,180,18) if arched else [(x+r,head),(x-r,head)])
    glass=['lib slate','lib curtains','lib slate','lib dark','blue','pane','lib slate'][variant%7]
    q.panel([(u,-.098,v)for u,v in path],(0,.154,0),glass)
    if arched:
        cap=[(a,-.292,b) for a,b in [*arc(x,head,r,0,180,18),(x-r,z+h+.154),(x+r,z+h+.154)]]
        q.panel(cap,(0,.323,0),'ivory')
        for a,b in seg(arc(x,head,r+.007,0,180,18)):d.beam((a[0],-.293,a[1]),(b[0],-.293,b[1]),.077,'pearl')
        d.box(x,-.184,head-.016,w,.135,.066,'frame')
        d.box(x,-.187,head,.064,.138,r,'rail')
        for side in [-1,1]:
            d.box(x+side*r*.502,-.169,head,.036,.078,r*.843,'rail')
    for k in [-1,1]:
        q.box(x+k*(r+.075),-.172,z,.153,.341,head-z,'shell')
        d.box(x+k*r,-.327,z,.052,.046,head-z,'chalk')
    for k in [-1,0,1]:
        d.box(x+k*(r-.053),-.154,z,.062,.128,head-z,'frame')
    level=min(head-z-.216,1.503)
    d.box(x,-.172,z+level,w,.067,.06,'frame')
    d.box(x,-.165,z+.521,w,.06,.032,'rail')
    q.box(x,-.234,z-.079,w+.282,.466,.099,'pearl')
    if variant%5==1:
        for k in [-.341,.304,.43]:d.box(x+.353+k,-.107,z,.072,.024,level-.03,'frost')
def south(q,d,l,count,upper=False,wing=False,seed=1):
    # Outside front face y=0. Window openings backed by individual glass panels.
    span=l/count
    w=2.694 if wing else 1.971
    h=28.188
    base=16.186 if upper else 1.44
    q.box(l/2,.174,base,l,.329,h-base,'pearl')
    for j in range(count):
        x=(j+.5)*span
        if not upper:
            arch(q,d,x,1.448,w,2.564,False,seed+j)
        for k in range(6):
            if k<3 and upper:continue
            z=4.912+(k%3)*3.914+(11.892 if k>=3 else 0)
            arch(q,d,x,z,w,3.354 if k%3==2 else 2.644,k%3==2,seed+2*k+j)
            if k%3:
                q.box(x,-.173,z-1.104,w+.365,.389,1.024,'pearl')
                rosette(d,x,-.396,z-.562)
    for j in range(count+1):
        x=j*span
        if wing:
            width=span-w-.346
            if j in (0,count):
                width*=.67
                x+=width*(.492 if j==0 else -.492)
            q.box(x,-.327,1.418,width,.698,26.658,'chalk panels')
            for k in range(5):
                d.box(x+(k-2)*width*.175,-.689,4.62,.057,.096,23.479,'ivory')
        else:
            if j in (0,count):x+=.144*(1 if j==0 else -1)
            q.box(x,-.138,base,.867,.333,h-base,'pearl')
            if not upper:
                for z0,z1 in [(1.44,4.231),(4.529,15.994)]:order(q,d,x,-.371,z0,z1-z0,.382)
            order(q,d,x,-.372,16.519,11.394,.382)
    for z in ([4.233,16.004,27.923] if not upper else [16.004,27.923]):
        q.box(l*.5,-.311,z-.133,l+.092,.731,.249,'travertine')
        q.box(l*.5,-.419,z+.099,l+.194,1.021,.185,'shell')
        q.box(l*.5,-.514,z+.281,l+.21,1.164,.083,'tile')
def facade(s):
    q,d=Parts(),Parts()
    for x,y,l,n,a,upper,wing in [(-25.644,-20.336,11.041,3,0,False,False),(14.603,-20.336,11.041,3,0,False,False),
                (-14.604,-20.624,29.208,8,0,True,False),
                (-44.553,-35.189,18.957,3,0,False,True),(25.596,-35.609,18.951,3,0,False,True),
                (-25.519,-35.074,14.81,3,90,False,True),(25.514,-20.309,15.19,3,-90,False,True)]:
        u,v=Parts(),Parts()
        south(u,v,l,n,upper,wing,int(x+38))
        q.join(u,x,y,0,a);d.join(v,x,y,0,a)
    for sign in [-1,1]:
        x=sign*35.065
        y=-35.188 if sign<0 else -35.606
        q.box(x,y+1.702,1.44,18.96,3.362,26.482,'pearl')
        q.box(x,y+.147,-.038,18.998,.603,1.464,'dressed')
        q.box(x,y-.186,1.324,19.037,.389,.115,'tile')
        for k in range(13):
            for t in range(2):
                d.box(x+(k-6)*1.454+(t-.5)*.297,y-.237,.078+t*.616,1.39,.202,.566,'dressed')
    q.create(s,replace='P6 · 图书馆 · 南翼拱窗与石线脚')
    d.create(s,'图书馆 · 石窗套、窗格、涡饰与垂直线脚',False)
def hall(s):
    q,d=Parts(),Parts()
    for i in [-3,-2,-1,1,2,3]:
        order(q,d,i*3.648,-21.635,1.44,14.466,.796,True)
    q.box(0,-21.08,15.914,29.22,3.132,.294,'pearl')
    q.box(0,-21.196,16.199,29.76,3.273,.237,'shell')
    q.box(0,-21.254,16.431,29.921,3.382,.102,'tile')
    q.create(s,replace='W862952701 内凹式柱廊')
    q=Parts()
    for i in range(-9,10):
        x=i*1.515
        q.box(x,-20.061,1.454,1.514,.143,14.417,'LIB-SOUTH · 04 阅览厅玻璃' if i%4 else 'blue')
        d.box(x+.749,-20.198,1.443,.042,.113,14.444,'LIB-SOUTH · 04 深灰窗框')
    for h in [1.514,3.724,5.827,8.124,10.198,12.354,14.218]:
        d.box(0,-20.172,h,28.78,.093,.047,'rail')
    q.box(0,-20.223,8.635,28.99,.374,.741,'alu')
    q.box(0,-20.233,12.571,28.99,.374,.747,'alu')
    for i in [-2,-1,0,1,2]:
        d.box(i*5.445,-20.312,8.589,.183,.362,7.421,'frame')
    q.box(0,-20.269,1.443,6.153,.312,2.46,'pane')
    q.box(0,-20.803,3.882,6.507,1.672,.229,'alu')
    for i in range(-3,4):d.box(i*.978,-20.475,1.44,.092,.119,2.43,'rail')
    for k in [.213,1.004,2.14]:d.box(0,-20.467,1.441+k,6.097,.089,.064,'satin')
    for j in range(-3,3):
        d.round(j*.978+.506,-20.621,2.078,.021,.864,'silver',n=7)
    q.create(s,replace='LIB-03 · 门廊方柱包面与台阶边带').name='LIB-03 · 图书馆南门幕墙与挑檐'
    d.create(s,replace='LIB-SOUTH · 04 南窗竖梃与窗台',solid=False)

