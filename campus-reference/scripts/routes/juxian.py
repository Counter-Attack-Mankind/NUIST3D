"""E-495. Recut deck and open a continuous channel underneath the span."""
from boulevard import *
import quarry

def deck(x):
    # C1 raccord to the existing 2.4 m paths. Relative to the original -10 plane.
    t=min(1.,abs(x)/10.045)
    return .067+1.253*(1-t*t)**2
def soffit(x):
    return max(-1.86,.588-.0288*x*x-.000116*x**4)
def slab(q,a,b,l,r,za,zb,mat,side=None,cap=(True,True)):
    lo,hi=za,zb
    if not callable(lo):lo=lambda _:za
    if not callable(hi):hi=lambda _:zb
    t=[(x,y,hi(x))for x,y in [(a,l),(b,l),(b,r),(a,r)]]
    u=[(x,y,lo(x))for x,y,z in t]
    q.plate(t,mat);q.plate(u[::-1],side or mat)
    for j in [0,2]+([3] if cap[0] else [])+([1] if cap[1] else []):
        i=(j+1)%4
        q.plate([u[j],u[i],t[i],t[j]],side or mat)
def arch(s):
    q=Shape();f=Shape()
    xs=np.linspace(-10.045,10.045,81)
    for i,(a,b)in enumerate(seg(xs)):
        slab(q,a,b,-1.816,1.816,soffit,lambda x:deck(x)-.163,'桥拱灰石',cap=(i==0,i==79))
        slab(q,a,b,-1.891,1.891,lambda x:deck(x)-.163,deck,'E5 · 芝麻灰','E5 · 芝麻灰',(i==0,i==79))
        for sign in [-1,1]:
            y=sign*1.677
            slab(q,a,b,y-.213,y+.213,deck,lambda x:deck(x)+.175,'E5 · 芝麻灰',cap=(i==0,i==79))
    # Recessed joints separate radial voussoirs in the facing ring.
    for sign in (-1,1):
        y=sign*1.818
        for j in range(-17,18):
            center=j*.427;span=.206 if j else .212
            a=center-span;b=center+span
            lift=.443 if j==0 else .351
            def pts(x,h):return (x+h*x*.069,y,soffit(x)+h)
            f.panel([pts(a,.008),pts(b,.008),pts(b,lift),pts(a,lift)],(0,sign*.072,0),'风化汉白石')
        for j in range(-6,7):
            x=j*1.521
            f.box(x,sign*1.891,deck(x)-.15,.009,.003,.306,'joint')
    q.part(s,target='E-495 · 聚贤桥分栏石柱与镂空栏板',scale=3.16)
    f.part(s,'R11.M 聚贤桥 · 拱券和压顶拼接',False)

def balustrade(s):
    q=Shape();f=Shape()
    stone='风化汉白石'
    for d in [-1,1]:
        y=d*1.707
        columns=np.linspace(-9.906,9.906,12)
        for i,x in enumerate(columns):
            z=deck(x)+.174
            r=.211 if i in (0,11) else .191
            q.prism(move(clipped(r,r,.015),x,y),z-.044,.898,stone)
            q.prism(move(clipped(r+.031,r+.037,.014),x,y),z-.017,.116,stone)
            q.round(x,y,z+.853,.125,.06,stone,.11,n=12)
            q.round(x,y,z+.913,.107,.192,stone,.114,n=12)
            q.round(x,y,z+1.105,.124,.048,stone,.109,n=12)
            for side in [-1,1]:
                f.box(x,y+side*(r*.5+.0025),z+.192,r-.059,.012,.53,stone)
            for h in [.937,1.042]:
                f.round(x,y,z+h,.115,.023,stone,.118,n=10)
            if i==11:continue
            u=columns[i+1]
            a=x+r/2-.006;b=u-.088;mid=(x+u)/2
            def z0(t):return deck(x)+(deck(u)-deck(x))*(t-x)/(u-x)
            def bar(l,r,bot,top,width):
                slab(q,l,r,y-width/2,y+width/2,lambda t:z0(t)+bot,lambda t:z0(t)+top,stone)
            bar(a,b,.843,.967,.142)
            bar(a,b,.967,.998,.157)
            if i!=5:
                bar(a,b,.303,.407,.097);bar(a,b,.616,.714,.097)
                for j in [a,b-.194]:bar(j,j+.194,.407,.616,.097)
                for h in [.359,.669]:
                    for face in [-1,1]:
                        f.beam((a,y+face*.049,z0(a)+h),(b,y+face*.049,z0(b)+h),.012,'E5 · 芝麻灰')
                for j in [a+.396,b-.396]:
                    q.round(j,y,z0(j)+.174,.052,.066,stone,.084,n=8)
                    q.round(j,y,z0(j)+.24,.084,.066,stone,.052,n=8)
            else:
                bar(a,b,.289,.711,.129)
                for j in [.29,.68]:bar(a,b,j,j+.031,.148)
            q.round(mid,y,z0(mid)+.71,.046,.071,stone,.096,n=8)
            q.round(mid,y,z0(mid)+.781,.096,.065,stone,.049,n=8)
    q.part(s,target='聚贤桥 · 石栏与题名板',scale=2.9)
    f.part(s,'R11.F 聚贤桥 · 浮雕边饰',False)
    # The original front lettering faces the pedestrian from the south parapet.
    o=S.objects['E5 · 题字 聚贤桥']
    o.location=s.point(0,-1.648,deck(.9)+.51)
    log(o,s,'align inscription to retained central panel')
def run():
    s=Site('E-495','聚贤桥桥顶 / 群英河纵向与平台 / 估计拱腹',(623.41,407.45),9,-10)
    quarry.marble()
    arch(s)
    balustrade(s)

