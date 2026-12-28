"""Front and side fenestration survey. Preserve the body and east/west plinths."""
from kit import *
def front(site):
    q,d,frame=Parts(),Parts(),Parts()
    finish_material('met glass','365368',.238,.41)
    finish_material('cool','53697b',.31,.18)
    for s in [-1,1]:
        # Offset wall piers and central glass strip. Redented top row behind the brise-soleil.
        for j in range(7):
            x=-1+s*(3.75+4.01*j)
            q.box(x,-14.48,.19,.699,1.09,42.16,'pearl')
            q.box(x,-14.435,42.35,.25,.93,.232,'chalk')
            q.box(x,-14.14,42.55,.21,.42,3.95,'wall')
            d.box(x,-15.046,.18,.105,.084,41.91,'warm')
        q.box(-1+s*29.26,-14.17,8.21,.33,.46,34.24,'pearl')
        for j in range(6):
            x=-1+s*(5.755+4.01*j)
            for h in [41.09,41.39,41.68]:
                d.box(x,-14.67,h,3.35,.841,.092,'frame')
            d.box(x,-14.72,27.3,.047,.324,14.62,'frame')
            for row in range(10):
                z=9.235+row*3.84
                mat=('cool' if (2*j+row*s)%7==0 else 'pane' if (row*4+j+s)%8==0 else 'frost')
                if row==9:z+=.071
                q.box(x,-14.061,z,3.265,.15,2.129,mat)
                d.box(x,-14.185,z-.064,3.356,.426,.085,'frame')
                d.box(x,-14.159,z+2.121,3.362,.279,.106,'silver')
                d.box(x,-14.177,z+1.557,3.331,.136,.052,'frame')
                for dx in [-1.59,-.804,0,.804,1.59]:
                    d.box(x+dx,-14.153,z,.066,.125,2.092,'frame')
                if row<9:
                    d.box(x,-14.391,z-.238,.084,.673,2.99,'silver')
                    if (j+row)%4==2:
                        d.box(x-s*.566,-14.151,z+1.81,.879,.13,.042,'ivory')
        sx=-1+s*30.5
        # Narrow single-window bays on the end walls, visible during the eastern turn A78.
        for row in range(10):
            z=9.266+row*3.84
            q.box(-1+s*28.51,-14.069,z,1.117,.162,2.12,'frost')
            d.box(-1+s*28.51,-14.207,z,1.194,.327,.124,'frame')
            q.box(sx+s*.094,-3.14,z-.13,.25,3.36,2.66,'pane')
            d.box(sx+s*.193,-3.14,z-.09,.06,.101,2.6,'frame')
            d.box(sx+s*.19,-3.14,z+1.8,.071,3.37,.088,'frame')
            for dx in [6.63,11.04,15.45,19.86,24.27,28.68]:
                q.box(-1+s*dx,6.04,z,.95 if dx>28 else 2.96,.154,2.162,'cool')
                d.box(-1+s*dx,6.14,z-.07,1.1 if dx>28 else 3.07,.326,.094,'silver')
        q.box(sx+s*.14,-3.11,42.56,.296,11.82,3.855,'pearl')
        q.box(sx+s*.278,-3.11,42.53,.431,11.89,.192,'satin')
        for y in [-13.59,5.72]:
            q.box(sx+s*.063,y,8.19,.59,.62,34.276,'pearl')
    # Aluminium corner returns and deep-blue central curtain wall with paired opening lights.
    q.box(-1,-14.61,8.213,7.196,.453,38.452,'met glass')
    for x in np.linspace(-4.58,2.58,8):
        d.box(x,-14.858,8.24,.068,.09,38.35,'graphite')
    for j in range(10):
        z=8.254+3.84*j
        for dz in [0,1.431,2.891]:d.box(-1,-14.867,z+dz,7.224,.08,.047,'graphite')
        if j in [1,3,5,7]:
            for i in ([0,2,4,6]if j<5 else [2,4]):
                x=-4.06+i*1.022
                d.box(x,-14.859,z+.004,.984,.094,.79,'shade')
                for dx in [-.499,0,.499]:d.box(x+dx,-14.923,z,.042,.053,.803,'frame')
                for dz in [.01,.78]:d.box(x,-14.923,z+dz,1.02,.053,.039,'frame')
    # Upper parapet with a narrow coping.
    frame.box(-1,-13.819,46.55,61.103,.501,.25,'pearl')
    frame.box(-1,5.876,46.55,61.1,.54,.25,'pearl')
    for x in [-31.33,29.33]:frame.box(x,-4,46.58,.483,19.53,.24,'pearl')
    for off in [-2.45,0,2.45]:
        q.box(-.274+off,-20.478,8.897,.07,.086,1.088,'coated')
    q.create(site,replace='气象楼 · 竖肋、蓝色中轴与校名支架')
    d.create(site,solid=False,replace='E5 · 气象楼 · 铝合金窗台与竖梃')
    frame.create(site,replace='W478390591 主楼0 · 分层')
    o=S.objects['楼名 · NUIST']
    o.location=site.point(29.902,-4,44.38);o.scale.x*=1.31
    mark(o,site.key,site.ref,False)

