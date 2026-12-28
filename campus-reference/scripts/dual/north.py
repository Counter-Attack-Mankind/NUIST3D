from kit import *
from applyplan import insert
from pool_detail import place
def parapet(key,a,b,n):
    distance=dist(a,b)
    angle=degrees(atan2(b[1]-a[1],b[0]-a[0]))
    s=Site(key,'w480–488、517–525 / '+key,a,angle)
    q=Parts();d=Parts()
    for sign in [1,-1]:
        y=7.773*sign
        q.box(distance/2,y,.16,distance,.41,.165,'dressed')
        # Sloped relief on both sides of each opening and a narrow lower gap.
        for j in range(n+1):
            x=.37+(distance-.74)*j/n
            q.prism(move(clipped(.274,.273,.021),x,y),.316,1.207,'pearl')
            q.box(x,y,.312,.364,.369,.104,'pearl')
            d.box(x,y,1.284,.299,.295,.037,'chalk')
            d.box(x,y,1.493,.308,.306,.079,'ivory')
            d.loft(rect(x,y,.311,.305),rect(x,y,.21,.194),1.571,.054,'pearl')
            if j==n:continue
            w=(distance-.74)/n
            q.box(x+w*.5,y,.419,w-.255,.132,.453,'pearl')
            q.box(x+w*.5,y,1.139,w-.222,.188,.137,'pearl')
            for u in [x+.219,x+w/2,x+w-.219]:
                d.loft(rect(u,y,.239,.136),rect(u,y,.137,.137),.869,.286,'ivory')
            for i in [.25,.75]:
                u=x+w*i
                for k in [-1,1]:d.box(u,y+k*.068,.527,.717,.018,.242,'ivory')
        for x,k in [(.266,-1),(distance-.266,1)]:
            # Short rounded terminal ramp within the paved width.
            q.panel([(x,y-.151,.305),(x+k*.335,y-.151,.305),(x+k*.335,y-.151,.519),(x,y-.151,1.138)],(0,.302,0),'dressed')
    q.create(s,replace='桥栏 '+key)
    d.create(s,'沿湖石桥 · 透空栏板与压顶 '+key,False)
def run():
    s=Site('R971606033_0','w470–527 / 中西苑北侧两桥及连路',(0,0),0)
    insert(s,'north',replace={k:k+' service' for k in ['R971606033_0','R971606034_0','R971606044_0','R586028701_0','R1245446547_0']})
    import avenue
    avenue.run(s)
    parapet('R971606034_0',(-502.261,73.099),(-468.253,75.605),14)
    parapet('R971606044_0',(-680.548,70.582),(-634.52,70.072),19)
    pool=['Tree 0.'+str(k)for k in range(709,718)]+['Tree 1.'+str(k)for k in range(709,718)]+['西苑 · 行道.154','西苑 · 行道.155','中苑 · 行道.202','中苑 · 行道.203','中苑 · 行道.204','中苑 · 行道.046','中苑 · 行道.053','Tree 0.776']
    slots=read(ROOT/'north-trees.json')
    for key in pool:
        o=S.objects[key]
        j=min(range(len(slots)),key=lambda i:dist(o.location[:2],slots[i][:2]))
        x,y,side=slots.pop(j)
        o['dualFormerXYZ']=list(o.location)
        o.location=s.point(x,y,.136)
        h=13.83+1.763*sin(x*2)
        o.data=bpy.data.meshes['Tevy · plane-tree']
        o.scale=(.901*h,.926*h,h)
        mark(o,s.key,s.ref,True)
    for j,(x,y,side) in enumerate(slots):
        h=14.156+1.263*sin(x*2)
        place(s,'Tevy · plane-tree','D10 · 北路悬铃木',x,y,.136,53*j,[h*.888,h*.948,h],True)
    # Roadside lamp and direction plate just east of the long span.
    q=Parts();d=Parts()
    for x,y in [(-632.45,76.38),(-594.28,76.36),(-557.093,77.403),(-518.77,78.904),(-466.94,81.681)]:
        q.round(x,y,.155,.105,7.128,'silver',.052,9)
        d.line((x,y,7.033),(x,y-1.731,7.612),.041,'frame')
        d.box(x,y-1.965,7.588,.346,.822,.135,'rail')
    q.box(-632.35,76.537,2.248,.122,.964,1.187,'azur')
    d.box(-632.269,76.537,2.536,.056,.051,.621,'chalk')
    for a in [1,-1]:d.beam((-632.265,76.537,3.188),(-632.265,76.537+a*.215,2.947),.067,'chalk')
    q.create(s,'沿湖石桥 · 东侧路灯和指示牌')
    d.create(s,'沿湖石桥 · 灯臂和导向箭头',False)
