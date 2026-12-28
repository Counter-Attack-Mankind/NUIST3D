"""Silhouette and sag of the one observed span across Wenyuan.
Multi-view visual estimates only. Endpoints in model space. No extension beyond the film.
"""
from model import *
a=(-1011.37,-52.09,33.87)
b=(-754.84,151.26,31.79)
ang=degrees(atan2(b[1]-a[1],b[0]-a[0]))
metal=color('V zinc','777676',.53,.46).name
cable=color('V cable','555559',.67,.27).name
porcelain=color('V insulator','919799',.32,.09).name
levels=[0,.72,3.73,6.86,9.92,12.97,15.741,18.37,20.25,22.61,24.07,25.66,27.4,28.75,30.79,32.1]
radii=[3.11,3.01,2.542,2.156,1.803,1.494,1.29,1.14,1.012,.931,.867,.757,.662,.602,.554,.46]
# The taller crown lies at the western end of the span.
arms=[(20.25,5.42,2.267),(25.66,4.91,2.224),(30.79,4.246,2.006),(33.27,3.047,0)]
ends=[]
for j,(x,y,height) in enumerate([a,b,(-1006.14,216.37,24.67)]):
    g=Front(x,y,ang if j<2 else 74,1)
    u=height/33.27
    # Only the tower silhouette is identified at 05:37–05:52. No invented downstream span.
    if j==2:radii=[r*.686 for r in radii]
    def bar(a,b,r,tier='B',m=metal):rod(g,m,a,b,r,tier,4)
    for i,(z,r) in enumerate(zip(levels,radii)):
        for sx in [-1,1]:
            for sy in [-1,1]:
                p=(sx*r,sy*r,z*u)
                if not i:
                    g.box('VBoundary',p[0],p[1],-.224,.776,.776,.96)
                    g.box('V slate tile',p[0],p[1],.736,.576,.576,.049,'M')
                elif i>1:
                    lo,r0=levels[i-1],radii[i-1]
                    last=(sx*r0,sy*r0,lo*u)
                    bar(last,p,.081 if i<7 else .057)
                    if sx==1:bar(p,(-r,p[1],p[2]),.04)
                    if sy==1:bar(p,(p[0],-r,p[2]),.04)
                    for d in [(-sx*r,sy*r,p[2]),(sx*r,-sy*r,p[2])]:
                        bar(last,d,.036)
                        z0=(lo+z)*.5
                        bar(((p[0]+last[0])/2,(p[1]+last[1])/2,z0*u),
                            ((last[0]+d[0])*.5,(last[1]+d[1])*.5,z0*u),.024,'M')
                    g.box(metal,p[0],p[1],p[2]-.091,.19,.19,.182,'M')
    anchors=[]
    for z,r,drop in arms:
        top=z*u
        root=min(32.1,z)
        radius=radii[levels.index(root)]
        for sign in (-1,1):
            tip=(0,r*sign,top)
            for side in (-1,1):
                foot=(side*radius,radius*sign,root*u)
                bar(foot,tip,.058)
                bar((foot[0],foot[1],(root+1.06)*u if drop else foot[2]-.9),tip,.042)
                for step in range(1,5):
                    f=step/5
                    start=Vector(foot).lerp(Vector(tip),f)
                    stop=Vector(foot).lerp(Vector(tip),f-.2)
                    stop.z+=((1.06 if drop else -.9)*(1-f+.2))*u
                    bar(start,stop,.022,'M')
            if drop:
                rod(g,cable,tip,(0,sign*r,top-drop),.063,'B',6)
                for k in range(9):
                    h=top-.177-k*(drop-.33)/8
                    lathe(g,porcelain,0,sign*r,[(h-.07,.068),(h,.14),(h+.034,.054)],8,'M')
            anchors.append(g.point(0,sign*r,top-drop))
    if j<2:ends.append(anchors)
    save(g,'lattice '+str(j))
# Keep the contact mesh close to the conductors. Split into short spatial cells.
def span(a,b,t,sag):
    p=Vector(a).lerp(Vector(b),t)
    p.z-=sag*(cosh(.4)-cosh(.8*t-.4))/(cosh(.4)-1.)
    return p
clearances=[]
for j in range(8):
    g=Front(0,0,0,1)
    for i,(p,q) in enumerate(zip(*ends)):
        sag=5.61 if i<6 else 4.72
        prev=span(p,q,j/8,sag)
        for k in range(1,9):
            point=span(p,q,(8*j+k)/64,sag)
            clearances.append(tuple(point))
            rod(g,cable,prev,point,.024 if i<6 else .017,'B',5)
            prev=point
    save(g,'conductors '+str(j))
(work/'conductors.json').write_text(json.dumps(clearances))

