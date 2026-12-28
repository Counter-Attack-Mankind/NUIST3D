"""数理楼 / 藕舫楼. A106–120 and west-facing entrance in the school panorama."""
from kit import *
from letter import words
from applyplan import insert
from pool_detail import place
from of_garden import border,parapet,patio,plaza
X=-32.096
B=3.837
Y=2.766
F=-23.083
T=-14.082
def grid(q,d,x,y,width,count,first,last):
    pitch=width/count
    h=first*4.02+.116
    cap=last*4.02+.116
    white=last==8
    end=cap-(4.018 if white else 0)
    for i in range(count+1):
        a=x+pitch*i
        w=.467 if i not in (0,count) else .2335
        p=a+(.116 if i==0 else -.116 if i==count else 0)
        q.box(p,y+.395,h,w,.825,end-h-.038,'travertine')
        if white:q.box(p,y+.395,end,w+.18,.793,2.923,'chalk panels')
        if i==count:break
        a+=pitch*.5
        for j in range(first,last):
            z=.116+j*4.02
            if j!=7:
                d.box(a,y+.397,z+.402,pitch-.445,.548,.429,'travertine')
                d.box(a,y+.539,z-.009,pitch-.46,.22,.445,'sand')
            lower=z+(.781 if j!=7 else .043)
            d.box(a,y+.697,lower,pitch-.411,.065,2.76,'pane' if (i+j)%5 else 'coolglass')
            if (5*i+3*j)%13 in (0,1,3,5,7):
                d.box(a,y+.646,lower+.094,.933,.028,2.631,'frost' if (i-j)%8==5 else 'blue')
            if (i+j*7)%18==3:
                st=len(d.v)
                d.box(a,0,-1.069,.934,.078,1.083,'aqua')
                for k in [-1,1]:d.box(a+.453*k,-.048,-1.073,.064,.069,1.091,'rail')
                r=Matrix.Rotation(radians(-24),3,'X')
                d.v[st:]=[tuple(r@Vector(p)+Vector((0,y+.592,lower+1.994)))for p in d.v[st:]]
            for k in (.889,1.986):
                d.box(a,y+.587,lower+k,pitch-.453,.087,.058,'ink')
    for j in range(first,last):
        z=.116+j*4.02
        if j!=7:q.box(x+width*.5,y+.377,z+3.489,width,.638,.511,'travertine')
    if white:q.box(x+width*.5,y+.328,31.087,width,.838,2.131,'chalk panels')
def lightwall(q,d,x,y,l,n,first,last,ang=0,mat='chalk panels',trim=False):
    p,r=Parts(),Parts()
    wid=l/n
    for j in range(first,last):
        z=.116+j*4.02
        p.box(l*.5,.182,z+2.934,l,.392,1.086,mat)
        for i in range(n):
            a=(i+.5)*wid
            w=wid*.48
            r.box(a,.183,z+.153,w,.123,2.791,'pane' if (2*i+5*j)%7 else 'blue')
            for off in [.783,2.16]:
                r.box(a,.058,z+off,w+.014,.073,.061,'rail')
            if trim:r.box(a,.084,z+.15,.091,.147,2.803,'rail')
            for sign in [-1,1]:
                p.box(a+sign*.369*wid,.184,z,.261*wid,.372,2.935,mat)
            r.box(a,.149,z-.007,w,.305,.171,'tile')
    q.join(p,x,y,0,ang);d.join(r,x,y,0,ang)
def core(q,d):
    # Main volume. Glazing is set back from the stone reveals.
    q.box((B+X)/2,12.578,-.114,B-X-.579,18.116,32.834,'shell')
    q.box((B+23.98)/2,4.037,-.103,19.536,35.12,32.865,'chalk panels')
    q.box((23.98+X)/2,12.368,32.662,23.98-X,19.184,.236,'pearl')
    q.box((23.98+B)/2,-5.602,32.601,23.98-B,16.756,.302,'pearl')
    grid(q,d,X,Y,B-X,24,2,8)
    lightwall(q,d,B,Y,Y-T,8,2,8,-90)
    lightwall(q,d,X,22,22-Y,12,0,8,-90,'travertine')
    lightwall(q,d,23.98,22,23.98-X,26,0,8,180,'chalk panels',True)
    lightwall(q,d,23.98,T,22-T,16,0,8,90,'chalk panels',True)
    # South wing with a clear access bay under the low end.
    q.box(-19.617,-20.69,3.711,7.106,5.383,.622,'shell')
    q.box(-19.617,-15.765,-.107,7.106,4.517,4.436,'shell')
    for s in [-1,1]:
        d.box(-19.62+s*.617,-18.134,.05,1.191,.336,2.428,'graphite')
        d.box(-19.62+s*.617,-18.321,.326,1.066,.045,1.77,'frost')
    q.box(3.958,-18.417,-.071,40.052,8.541,4.388,'chalk panels')
    for j in range(5):
        x=-23.17+9*j
        w=9 if j<4 else 11.15
        height=12.213+j*4.02
        q.box(x+w/2,-18.152,4.125,w,8.247,height-4.187,'travertine')
        grid(q,d,x,F,w,6 if j<4 else 7,1,3+j)
        if j<4:
            q.box(x+w/2,-18.301,height-.586,w,8.383,.276,'tile')
        else:
            q.box(x+w/2,-18.601,height-.182,w,8.972,.323,'chalk panels')
            lightwall(q,d,23.98,F,9.001,5,1,7,90)
        if j<3:lightwall(q,d,x+w,T,w,5,2,3+j,180)
    q.box(8.335,-14.517,24.214,9.051,.883,8.211,'chalk panels')
    lightwall(q,d,3.837,-15,9,5,6,8)
    q.box(18.403,-14.722,28.192,11.154,1.322,4.535,'chalk panels')
    lightwall(q,d,12.868,-15.667,11.114,6,7,8)
    q.box(-14.085,-5.662,-.122,35.752,16.94,8.005,'chalk panels')
    q.box(-27.661,-18.609,-.129,8.954,8.928,8.012,'chalk panels')
    q.box(-27.65,F+.038,-.104,8.884,.373,8.31,'chalk panels')
    for x in [-26.954,-25.315]:
        d.box(x,F-.158,1.94,1.104,.164,.81,'pane')
        d.box(x,F-.22,1.913,1.213,.369,.079,'shell')
    for i in range(9):
        x=-13.689+4.404*i
        q.box(x,-23.017,.026,2.701,.462,3.536,'warm')
        d.box(x,-23.232,.156,1.956,.174,2.576,'tile'if i%3 else 'frost')
        d.box(x,-23.359,.138,.046,.093,2.68,'coated')
        for side in [-1,1]:
            d.round(x+.127*side,-23.395,.905,.023,.354,'graphite',n=6)
        q.box(x,-23.79,3.372,2.034,1.587,.142,'chalk panels')
        d.box(x,-23.79,3.51,.023,1.588,.014,'rail')
        if i==8:continue
        q.box(x+2.17,-24.177,.009,2.232,2.241,.248,'curb')
        d.box(x+2.17,-24.177,.257,2.089,2.118,.067,'soil')
def entry(s,q,d):
    x=-31.907;y=-5.232
    u=Parts();p=Parts()
    rise=.146*7+.014
    path=[(-4.683,-.11)]
    for i in range(7):
        a=-4.683+i*.357
        z=.014+.146*(i+1)
        if i:path.append((a,z-.146))
        path.append((a,z))
        p.box(0,a-.004,z-.038,7.463,.034,.031,'tile')
    path+=[(.117,rise),(.117,-.11)]
    u.panel([(-3.731,b,c)for b,c in path],(7.462,0,0),'dressed')
    for k in [-1,1]:
        u.box(5.849*k,-1.172,-.109,4.236,2.492,1.144,'paving')
        u.panel([(3.731*k,b,z)for b,z in [(-4.75,-.129),(-4.75,.224),(-2.38,1.127),(.16,1.127),(.16,-.129)]],(k*.268,0,0),'pearl')
        p.rail([(3.881*k,-4.703,.236),(3.881*k,-2.368,1.137),(3.881*k,-.318,1.137)],.912,1.29,.033,'umber',1)
        parapet(p,[(3.86*k,-4.721),(8.139*k,-4.721),(8.139*k,-.811)],.194,'umber',.985)
        u.box(7.913*k,-1.623,rise,.53,3.584,3.629,'travertine')
    u.box(0,-1.621,4.234,16.431,3.578,.918,'travertine')
    u.box(0,-.109,rise,15.41,.388,3.35,'pane')
    for i in range(-10,11):
        p.box(.748*i,-.356,rise,.064,.116,3.179,'graphite')
    for h in [.163,2.224,3.133]:
        p.box(0,-.353,rise+h,15.41,.118,.077,'graphite')
    for i in range(-2,3):
        p.box(i*.741,-.409,rise,.073,.142,2.246,'gold' if i else 'coated')
    for k in [-1,1]:
        for i in [0,1]:
            p.round(k*(1.301-i*1.118),-.531,1.731,.021,.74,'gold',n=7)
    p.box(0,-.401,3.247,3.071,.166,.094,'gold')
    for i in range(-6,7):p.box(i*1.19,-1.667,4.226,.016,3.439,.016,'rail')
    for word,en,c in [('数学与统计学院','School of Mathematics and Statistics',-2.341),('物理与光电工程学院','School of Physics and Optoelectronic Engineering',2.743)]:
        words(p,word,c,-3.424,4.812,.451,.601,'navy',font='simkai.ttf')
        words(p,en,c,-3.426,4.421,.148,.114,'navy')
    for j in range(4):
        for k in range(3):
            p.box(-7.644,-.734-k*.84,1.668+j*.464,.069,.778,.323,'azur')
    q.join(u,x,y,0,-90)
    d.join(p,x,y,0,-90)
    for name,xx,yy in [('Tree 1.890',-38.752,-1.231),('中苑 · 林带.153',-37.74,-10.964),('Tree 0.851',26.168,-37.934)]:
        o=S.objects[name]
        o['dualFormerXYZ']=list(o.location)
        o.location=s.point(xx,yy,-.089)
        mark(o,s.key,s.ref)
    x=-38.032;y=-9.37
    for k in [-.058,.058]:
        q.box(x,y+k,-.122,.083,.059,2.714,'graphite')
    q.box(x,y,2.591,.261,.187,.873,'ivory')
    for i in [-1,1]:
        d.box(x+i*.119,y,2.584,.034,.256,.882,'graphite')
        d.box(x,y+i*.112,2.582,.05,.056,.881,'graphite')
    d.box(x,y,3.463,.281,.244,.084,'coated')
    d.box(-37.37,-10.597,-.115,.732,1.651,.476,'stone')
    for j in range(5):d.box(-33.476-.76*j,-10.402,-.12,.585,.646,.155,'paving')
def roof(q,d):
    for x,y,w,h,z in [(-15.357,15.428,14.244,5.552,35.324),(-24.009,15.636,3.425,5.016,35.127),(9.514,-7.313,6.243,3.676,35.624)]:
        q.box(x,y,32.781,w,h,z-32.781,'travertine')
        q.box(x,y,z-.011,w+.197,h+.198,.147,'pearl')
        d.box(x-1.664,y-h/2,33.181,1.059,.099,1.173,'rail')
    q.box(-17.71,6.113,32.849,23.139,3.139,.303,'rail')
    d.rail([(-32.021,3.212,33.136),(-31.98,21.86,32.908),(23.881,21.86,32.917),(23.841,-13.798,32.902),(3.904,-13.912,32.917),(3.895,3.023,33.046),(-31.961,3.067,33.193)],.771,1.511,.025,'rail',1)
    for i in range(12):
        x=-28.028+1.834*i;y=6.617
        q.box(x,y,33.145,1.197,1.667,1.769,'chalk')
        d.box(x,y,33.453,1.214,1.702,1.376,'ink')
        for sign in [-1,1]:
            d.box(x+sign*.519,y,33.427,.182,1.753,1.448,'silver')
            d.box(x,y+sign*.822,33.518,.134,.143,1.384,'silver')
            d.round(x,y+sign*.392,34.899,.363,.084,'graphite',n=12)
            d.round(x,y+sign*.392,34.971,.127,.023,'rail',n=10)
        for k in range(3):
            st=len(d.v)
            d.box(0,0,34.983,.706,.034,.023,'rail')
            d.rotate(st,k*60,x,y-.392)
        d.line((x,y-.817,33.724),(x,4.264,33.312),.088,'rail')
    for k in range(3):d.line((-29.594,3.569,33.249+.303*k),(-4.183,3.569,33.249+.303*k),.142,'satin')
def run():
    s=Site('W1114839562','a106.4–120.2 / 全景 藕舫楼西入口')
    for n,c in [('lane ochre','cfaf72'),('navy','183653'),('redcloth','8a2631')]:finish_material(n,c)
    finish_material('roofglass','334c56',.26,.34)
    insert(s,'oufang')
    q,d=Parts(),Parts()
    plaza(s)
    core(q,d)
    roof(q,d)
    entry(s,q,d)
    q.create(s)
    d.create(s,'藕舫楼 · 竖向分格与设备',False)

