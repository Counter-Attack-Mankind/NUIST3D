from kit import *
def booth(q,d,x,y,angle):
    a=Parts();b=Parts()
    a.prism(clipped(1.698,2.337,.17),0,1.137,'graphite')
    a.prism(clipped(1.644,2.311,.163),1.137,1.307,'shade')
    a.prism(clipped(1.748,2.352,.199),2.444,.161,'ink')
    a.prism(clipped(1.81,2.443,.218),2.605,.037,'rail')
    for i in [-1,1]:
        b.box(.821*i,0,1.08,.093,2.075,.091,'coated')
        b.box(.821*i,.255,1.116,.068,.075,1.387,'ink')
        for j in [-1,1]:
            b.box(.781*i,.993*j,1.119,.124,.156,1.339,'ink')
            b.box(.69*i,1.087*j,1.119,.092,.139,1.339,'ink')
    q.join(a,x,y,.141,angle);d.join(b,x,y,.141,angle)
def canopy(q,d,x,y):
    q.round(x,y,.033,.036,2.86,'coated',n=8)
    q.round(x,y,.03,.288,.156,'stone',n=12)
    for i in range(10):
        pts=[]
        for j in range(5):
            a=tau*(i+j/4)/10
            r=1.422-.069*sin(pi*j/4)
            u,v=x+r*cos(a),y+r*sin(a)
            pts.append((u,v,2.215-.027*sin(pi*j/4)))
        for a,b in seg(pts):
            d.plate([a,b,(x,y,2.81)],'umbrella')
            d.plate([(*a[:2],a[2]-.114),(*b[:2],b[2]-.114),b,a],'umbrella')
        d.line((x,y,2.789),pts[0],.013,'rail',5)
def house(q,d,x,y):
    # The perimeter wall terminates at the rear wall. Upper part glazed on three sides.
    q.box(x,y,-.131,4.06,4.29,1.537,'dressed')
    q.box(x,y,1.406,4.237,4.41,.188,'stone')
    q.box(x,y,1.594,3.96,4.134,1.937,'pane')
    q.box(x,y,3.531,4.169,4.348,.294,'dressed')
    q.box(x,y,3.825,4.442,4.681,.168,'stone')
    q.box(x,y,3.993,4.17,4.334,.474,'dressed')
    q.box(x,y,4.467,4.218,4.41,.078,'warm')
    for a in [-1,1]:
        for i in range(7):
            d.box(x+(i-3)*.657,y+2.067*a,1.547,.081,.094,1.995,'coated')
            d.box(x+a*1.98,y+(i-3)*.688,1.547,.094,.081,1.996,'coated')
        for z in [2.867,3.109,3.406]:
            d.box(x,y+2.058*a,z,3.982,.143,.081,'coated')
            d.box(x+1.974*a,y,z,.125,4.138,.081,'coated')
        d.box(x+a*2.007,y,4.05,.168,4.338,.082,'warm')
        d.box(x,y+2.119*a,4.05,4.23,.161,.082,'warm')
    d.box(x,y-2.197,4.09,.668,.107,.333,'dark')
    for j in range(3):
        for k in range(5):d.box(x+(k-2)*.11,y-2.263,4.126+j*.091,.067,.029,.067,'gold')
def barrier(q,d,path):
    for x,y in path:
        q.loft(rect(x,y,.373,.392),rect(x,y,.231,.241),.032,.112,'orange')
        q.box(x,y,.144,.108,.147,.448,'blue paint')
        d.box(x,y-.084,.201,.052,.022,.279,'gold')
    for a,b in seg(path):
        for z in [.262,.526]:q.line((*a,z),(*b,z),.03,'rail',6)
def run(s):
    q=Parts();d=Parts()
    finish_material('umbrella','76213f',.84)
    finish_material('blue paint','284777',.49,.228)
    for side in [-1,1]:
        house(q,d,side*24.634,-.174 if side>0 else -.603)
        if side<0:q.box(-22.595,-4.355,-.02,.621,3.94,2.373,'dressed')
        else:q.box(22.518,1.312,-.03,.554,1.269,2.325,'dressed')
        booth(q,d,8.454*side,4.161,side*7)
        canopy(q,d,19.083*side,-.955 if side>0 else -.28)
        for k in [0,1,2,3]:
            x=side*(18.47+1.166*k)
            q.box(x,.814,.031,.224,.968,.915,'satin')
            d.box(x,.721,.946,.249,.912,.078,'graphite')
            d.box(x,.551,1.015,.153,.19,.31,'ink')
            d.box(x,.448,1.125,.116,.024,.133,'blue')
        for x,y in [(11.68,-1.988),(16.926,-1.241),(14.485,2.269)]:
            q.box(side*x,y,.031,.387,.359,.16,'basalt')
            q.box(side*x,y,.191,.271,.327,1.067,'orange')
            d.box(side*x,y,1.258,.273,.33,.362,'ink')
            d.box(side*x,y-.185,1.41,.169,.084,.091,'blue')
        # Fixed guards. Keep the lanes open and omit people, cones, vehicles and swinging arms.
        barrier(q,d,[(side*x,y) for x,y in [(18.282,-13.86),(17.622,-10.37),(17.45,-6.851),(17.5,-3.412),(17.499,-1.176)]])
        barrier(q,d,[(side*x,y) for x,y in [(17.389,.346),(17.042,3.28),(16.343,6.41),(15.287,9.63),(13.727,12.685)]])
        barrier(q,d,[(side*14.274,-9.39+j*3.789)for j in range(4)])
        barrier(q,d,[(side*(13.996-.955*j),3.386+j*3.383)for j in range(4)])
        for k in range(9):
            x=side*(9.12+.155*k)
            q.box(x,1.996,.131,.035,.044,1.348,'graphite')
            if k:
                for j in [-1,1]:d.line((x,1.996,1.033+j*.349),(x-side*.155,1.996,1.033-j*.349),.017,'rail',5)
    q.create(s,'东大门 · 门房岗亭及分车栏')
    d.create(s,'东大门 · 窗格与闸机',False)
