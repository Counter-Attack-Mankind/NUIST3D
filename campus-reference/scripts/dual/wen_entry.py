"""A79–96 east approach. Two flights, stone cheek walls and through-walks."""
from kit import *
from pool_detail import place
from letter import words
Y=-33.30
X=9.22
F=-15.52
gap=3.09
tread=.343
step=.138
L=15*tread
P=L+gap
Z=.07
H=Z+32*step
def landing(site):
    q,cheek,face,d=Parts(),Parts(),Parts(),Parts()
    edge=[(Y,-.155)]
    for j in range(2):
        y=Y+j*P
        for i in range(16):
            h=Z+(i+1+16*j)*step
            if i+j:edge.append((y+i*tread,h-step))
            edge.append((y+i*tread,h))
            d.box(0,y+i*tread-.013,h-.044,2*X-.045,.025,.037,'tile')
    edge.extend([(-11,H),(-11,-.158)])
    q.panel([(-X,y,z)for y,z in edge],(X*2,0,0),'dressed')
    for s in [-1,1]:
        path=[(Y,Z+.682),(Y+L,H-2.208+.65),(Y+P,H-2.208+.65),(Y+L+P,H+.633),(F-.3,H+.633),(F-.299,H+.12),(-11,H+.12)]
        cheek.panel([(X*s,y,z)for y,z in [(Y,-.16),*path,(-11,-.158)]],(s*.84,0,0),'stone')
        edge=[(y,h-.089)for y,h in path[:5]]+[(y,h+.012)for y,h in path[:5][::-1]]
        cheek.panel([((X-.029)*s,y,z) for y,z in edge],(.898*s,0,0),'paving')
    q.box(0,-11.23,H,18.494,.63,6.617,'shade')
    for i in range(-6,7):
        d.box(1.531*i,-11.604,H,.083,.206,6.435,'graphite')
        if i%2:
            for dx in [-.109,.108]:d.round(i*1.531+dx,-11.782,H+.72,.028,.97,'satin')
    for z in [H+.25,H+2.77,H+3.46,H+5.96]:d.box(0,-11.611,z,18.441,.255,.122,'silver')
    for x in [-9.663,-3.247,3.247,9.663]:
        q.box(x,F,H,.824,.912,6.83,'pearl')
        q.box(x,F,H,.859,.971,.18,'basalt')
        if abs(x)<7:
            d.box(x,F-.493,H+1.412,.736,.104,1.258,'sand')
            d.box(x,F-.501,H+1.346,.399,.118,.179,'bronze')
    q.box(0,F+.077,10.73,19.46,.508,1.164,'pearl')
    title=Parts()
    words(title,'文德楼',0,F-.245,11.28,1.031,2.25,'ink',font='simkai.ttf')
    title.create(site,solid=False,replace='E5 · 题字 文德楼')
    face.box(0,F+1.952,10.779,19.673,4.116,.36,'tile')
    face.box(0,F+2.051,10.763,18.512,3.731,.112,'warm')
    q.create(site,replace='E5 · 文德楼 · 门前广阶与金属挑檐')
    cheek.create(site,replace='E5 · 文德楼 · 台阶侧墙')
    face.create(site,replace='W478391045 正门及屋面退台')
    d.create(site,'文德楼 · 锁边、门拉手与铜牌',False)
def drives(site):
    curb=Parts()
    for s in [-1,1]:
        curb.box(5.70*s,-46.68,-.117,.22,12.94,.289,'curb')
        curb.box(10.201*s,-36.652,-.129,.188,6.69,.307,'curb')
        curb.box(7.896*s,-40.055,-.11,4.212,.176,.285,'curb')
    curb.create(site,replace='WEN-02 · 文德楼东入口两侧铺地与侧石')
    # Preserve the two ball-stops at the junction. Apply to the changed kerb line.
    q=Parts()
    for x in [-1.5,1.5]:
        q.round(x,-39.533,.07,.245,.097,'stone',.201,16)
        q.round(x,-39.533,.167,.197,.149,'paving',.25,16)
        q.round(x,-39.533,.316,.25,.114,'paving',.218,16)
        q.round(x,-39.533,.43,.218,.109,'paving',.133,16)
        q.round(x,-39.533,.539,.133,.04,'paving',.052,16)
    q.create(site,replace='WEN-01 · 文德楼东入口边梁、集散面及球墩')
    o=S.objects['E5 · 文德楼 · 两侧非机动车']
    o['dualFormerXYZ']=list(o.location)
    dv=Vector(site.point(0,-7.31))-Vector(site.p)
    o.location+=dv
    mark(o,site.key,site.ref)
    # Place existing plants outside the apron and satellite stairs.
    for key,x,y in [('E5 · 植被 european-beech.011',-12.618,-39.77),('E5 · 植被 european-beech.024',13.94,-39.99),
        ('东苑 · 林带.111',-75.279,-46.884),('文德楼东侧绿地 · 阔叶代理.038',-53.68,-49.66)]:
        o=S.objects[key];o['dualFormerXYZ']=list(o.location);o.location=site.point(x,y,-.11)
        mark(o,site.key,site.ref)
    for i in [0,1,2,8,9,10]:
        o=S.objects['R7 · 文德楼坛边'+(f'.{i:03d}' if i else '')]
        o['dualFormerXYZ']=list(o.location);o.location=site.point((-1 if i<8 else 1)*10.999,-38.84+1.44*(i%8),-.115)
        mark(o,site.key,site.ref)
def awning(q,d,x,y,w,depth,z,k=8):
    # Metal fascia in alternating folded panels. Open shallow pan of standing-seam sheet.
    q.box(x,y,z,w-.62,depth-.36,.497,'standing')
    q.box(x,y,z+.479,.349,depth,.209,'silver')
    for i in range(k):
        a=x-w/2+w*i/k+.014
        t=0 if i in [0,k-1] else .19*(i%2)
        front=y-depth/2
        q.panel([(a,front+.94,z-2.03),(a,front-t,z+.424),(a,front-t,z+1.112),(a,front+1.54,z+1.112),(a,front+1.54,z-2.017)],(w/k-.028,0,0),'frost')
        d.box(a+w/k*.5,front+.73-t*.5,z+1.111,w/k-.017,1.572+t,.054,'chalk')
        d.beam((a,front+.895,z-2.03),(a,front-t-.038,z+.414),.052,'graphite')
        for dx in [.333,.667]:
            xx=a+dx*w/k
            d.beam((xx,front+.921,z-2.03),(xx,front-t-.015,z+.414),.026,'graphite')
    for s in [-1,1]:
        q.box(x+s*(w/2-.631),y+.701,z-.053,1.257,depth-1.44,1.164,'pearl')
        d.box(x+s*(w/2-.631),y+.698,z+1.105,1.273,depth-1.442,.069,'chalk')
    d.box(x,y+depth/2-.173,z+.435,w-1.99,.497,.54,'tile')
    for v in np.arange(y-depth/2+1.67,y+depth/2-.26,.475):
        d.box(x,v,z+.481,w-2.49,.064,.089,'frame')
