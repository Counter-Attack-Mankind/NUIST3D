"""Hipped mansards with individual cheeks, pediments and glass roof lanterns."""
from kit import *
def frieze(q,x,y,w,d,z):
    for dz,h,u,m in [(-.247,.256,.311,'shell'),(.009,.146,.517,'warm'),(.155,.155,.916,'pearl'),(.31,.077,1.079,'frame')]:
        q.box(x,y,z+dz,w+u,d+u,h,m)
def dormer(q,d,x,y,z,w=2.48,h=2.46,a=0):
    r=w/2
    main=Parts();thin=Parts()
    main.box(0,.57,.005,w,1.295,h,'shell')
    main.box(0,-.117,.081,w-.429,.166,h-.202,'lib attic')
    thin.box(0,-.238,.05,.061,.096,h-.166,'silver')
    thin.box(0,-.234,h*.594,w-.527,.091,.049,'frame')
    for i in [-1,1]:
        main.box(i*(r-.127),-.158,.035,.252,.262,h,'chalk panels')
    main.box(0,-.022,h-.104,w+.157,.728,.237,'shell')
    main.panel([(-r-.181,-.192,h+.128),(r+.181,-.192,h+.128),(0,-.192,h+.793)],(0,1.371,0),'chalk')
    for i in [-1,1]:
        main.beam((0,-.255,h+.784),((r+.273)*i,-.255,h+.134),.146,'pearl')
        thin.beam((0,-.301,h+.827),((r+.301)*i,-.301,h+.154),.071,'frame')
        main.panel([(0,-.286,h+.871),(i*(r+.283),-.286,h+.196),(i*(r+.283),1.467,h+.194),(0,1.467,h+.871)],(0,0,.061),'slate')
    q.join(main,x,y,z,a);d.join(thin,x,y,z,a)
def hip(q,d,x,y,w,depth,top,z=28.29,u=1.984):
    frieze(q,x,y,w,depth,z)
    q.loft(rect(x,y,w+.52,depth+.52),rect(x,y,w-2*u,depth-2*u),z+.353,top-z-.353,'indigo tile')
    q.box(x,y,top-.09,w-2*u+.147,depth-2*u+.147,.137,'aggregate')
    for a,b in seg(rect(x,y,w-2*u+.074,depth-2*u+.074),True):d.beam((*a,top+.037),(*b,top+.037),.109,'frame')
    for a,b in zip(rect(x,y,w+.568,depth+.568),rect(x,y,w-2*u,depth-2*u)):
        d.line((*a,z+.39),(*b,top),.08,'slate',7)
def roof(s):
    wings=Parts();hall=Parts();d=Parts()
    for sign in [-1,1]:
        x=35.019*sign
        for j in [-1,1]:
            y=(-25.77 if sign>0 else -25.34)if j<0 else 24.566
            z=34.043
            hip(wings,d,x,y,19.281,19.844,z)
            dormer(wings,d,x,y+j*9.99,28.696,2.692,2.539,180 if j>0 else 0)
            for k in [-1,1]:dormer(wings,d,x+k*9.681,y,28.676,2.48,2.434,k*90)
            # Continue the exposed side to the corner, leaving the original block behind.
            wings.box(x,y,27.473,19.217,19.472,.565,'pearl')
        hip(wings,d,x,-.162,18.123,32.212,33.496,u=1.863)
        for yy in [-9.311,-3.101,3.061,9.271]:
            dormer(wings,d,x+sign*9.14,yy,28.754,2.167,2.055,sign*90)
        for j in [-1,1]:
            y=-14.389 if j<0 else 22.624
            hip(hall,d,sign*20.369,y,11.959,13.223,33.105,u=1.552)
            dormer(hall,d,sign*20.369,y+j*6.681,28.751,2.45,2.131,180 if j>0 else 0)
        for y in [-.73,6.231]:
            hall.box(sign*20.311,y,28.074,9.913,5.352,.608,'pearl')
            for j in range(4):
                x=sign*20.311+1.321*(j-1.5)
                hall.box(x,y,28.654,1.081,1.777,1.249,'frame')
                d.round(x,y,29.89,.488,.047,'graphite',n=10)
                d.round(x,y,29.933,.181,.042,'rail',n=8)
    for j in [-1,1]:
        y=-15.772 if j<0 else 23.683
        hip(hall,d,0,y,29.143,11.038,33.898)
        for k in range(4):dormer(hall,d,(k-1.5)*3.678,y+j*5.713,28.748,2.506,2.33,180 if j>0 else 0)
    hall.box(0,3.886,27.752,27.612,25.697,.948,'chalk panels')
    hall.box(0,3.892,28.701,26.64,24.899,4.318,'lib attic')
    for i in range(16):
        x=-13.132+i*1.751
        d.box(x,3.891,28.732,.079,25.091,4.363,'rail')
    for j in [-1,1]:
        hall.box(0,3.892+j*12.452,29.278,26.766,.266,1.062,'chalk')
        hall.box(0,3.892+j*12.452,32.818,26.766,.266,.151,'rail')
    # Folded glass top. Opposing panels share a single ridge rail.
    for j in range(12):
        x=(j-5.5)*2.234
        hall.panel([(x-1.117,-8.453,33.014),(x+1.117,-8.453,33.014),(x,-8.453,34.083)],(0,24.819,0),'roofglass')
        for k in range(9):
            y=-8.453+3.099*k
            for i in [-1,1]:
                d.beam((x,y,34.1),(x+i*1.117,y,33.04),.066,'graphite')
        d.box(x,3.956,34.061,.108,24.933,.08,'rail')
    wings.create(s,replace='W862952701 四角坡顶及翼楼')
    hall.create(s,replace='W862952701 采光顶及中央坡屋面')
    d.create(s,'图书馆 · 瓦脊和顶窗压条',False)

