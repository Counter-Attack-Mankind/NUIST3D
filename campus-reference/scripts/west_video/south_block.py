"""Local transverse controls for the two-way 02:29–03:25 dorm lane.
The unobserved far ends of the buildings are held fixed. Rebuild the roof, apron and
link bodies together with their daylight openings. All dimensions are local estimates.
"""
from model import *
axis=Front(-922.8,-116,7.6,1)
def warp(o,move):
    # Original building, ridge, window shell and entrance objects have distinct origins.
    if o.data.users>1:o.data=o.data.copy()
    inv=o.matrix_world.inverted()
    for v in o.data.vertices:
        p=o.matrix_world@v.co
        x,y=local(axis,p.x,p.y)
        xx,yy,z=move(x,y,p.z)
        v.co=inv@Vector(axis.point(xx,yy,z))
    o.data.update()
    o['V9']='02:29–03:25 · controlled end wall correction'
    uv(o)
def prepare(buildings):
    # Local x is the signed distance across the lane. Do not translate an entire
    # building onto the other side of its grass or alter the eave height.
    for num,near,far,target in [(1,-18.04,-59.8,-6.57),(2,-14.08,-60.9,-6.86),
           (3,16.65,56.1,6.94),(19,8.49,56.12,6.67)]:
        def transform(x,y,z):
            w=max(0,min(1,(x-far)/(near-far)))
            return x+(target-near)*w,y,z
        for o in [find(buildings[num]),find('WY%02d'%num),O['Ridge-%02d'%num]]:warp(o,transform)
    for name,x0,dx,target in [('WY1-2',-19.70,.0331,-10.35),
            ('WY19-3',9.004,.19165,9.96),('WY3-4',18.30,.0045,10.41)]:
        for o in list(O):
            if o.name!=name and not o.name.startswith((name+'-stairs',name+'-body')):continue
            def move(x,y,z):
                xx=x-(x0+y*dx)+target
                if o.name.startswith(name+'-stairs'):return xx,y,z
                # The balcony rail sits above the ceiling. Preserve the opening under WY19-3.
                return xx,y,z-2.5*max(0,min(1,(z-3.33)/3.25))
            warp(o,move)
def stair_core(g,L,num):
    from residences import wall_window
    # Left and right cores each have a blank masonry side, a green stairwell strip
    # and a recessed window pair. The short high basement light faces the road.
    # Core is closer to the south end at WY1 & WY19, north end at WY2 & WY3.
    near=(num in (1,3))
    front=min(.579*L,8.28)
    a,b=(0,front) if near else (L-front,L)
    u,v=(b,L) if near else (0,a)
    d=.61 if num in (1,19) else .43
    slit=b-.52 if near else a+.52
    sign=1 if near else -1
    light=a+front*.261 if near else b-front*.261
    base='VBlock'
    q=g.box
    for j in range(6):
        lo=3*j if j else -.11
        hi=3*j+3 if j<5 else 18.2
        m=base if not j else 'VPaint'
        for x in [a,b]:
            g.face(m,[(x,0,lo),(x,d,lo),(x,d,hi),(x,0,hi)][::1 if x==a else -1])
        l,r=(a,slit-.33) if near else (slit+.33,b)
        if not j:
            wall_window(g,m,l,r,d,lo,hi,light,.834,1.32,.504,num,True,True)
        else:
            panel(g,m,l,r,d,lo,hi-lo)
        for seg in range(3):
            z=lo+seg*(hi-lo)/3
            panel(g,'V green glass',slit-.33,slit+.33,d-.11,z,(hi-lo)/3)
            q('V enamel',slit,d-.058,z,.69,.104,.042,'M')
        for x in [slit-.348,slit+.348]:
            q('V enamel',x,d-.061,lo,.073,.156,hi-lo,'M')
        l,r=(slit+.33,b) if near else (a,slit-.33)
        panel(g,'VStone',l,r,d,lo,hi-lo)
        # Return wing. Stagger the narrow lights with the main double windows.
        for k in (0,1):
            l=u+(v-u)*k/2;r=l+(v-u)/2
            wall_window(g,m,l,r,0,lo,hi,(l+r)/2,1.47 if k==int(near) else 1.18,
                        j*3+.92,1.41,j+k+num,not j)
        for h in [j*3+1.5,j*3+2.998]:
            if j:panel(g,'V faded',a,b,d+.004,h,.015,'F')
    q('VPaint',(a+b)*.5,d*.5,18.2,b-a,d,1.45)
    q('V enamel',(a+b)*.5,d*.5,19.65,b-a+.087,d+.092,.088)
    # The two roof-level rectangular openings are visible directly in the return view.
    for x in [u+.177,v-.177]:
        q('VPaint',x,-.098,18.19,.354,.351,1.99)
    for h in [18.41,19.94]:
        q('VPaint',(u+v)/2,-.105,h,v-u,.36,.257)
    x=a+.827 if near else b-.827
    q('V navy',x,d+.028,3.08,1.22,.068,.64,'M')
    q('V white',x+.378,d+.074,3.08,.451,.029,.64,'M')
    letters(g,'文园',x-.237,d+.092,3.433,.581,.28)
    letters(g,str(num),x+.374,d+.102,3.41,.46,.43,'Sign_Red')
    for i in range(2):
        x=slit-sign*(1.09+.51*i)
        rod(g,'V ink',(x,d+.16,.07),(x,d+.16,.56),.076,'M')
        rod(g,'V ink',(x,d+.16,.56),(x,d-.03,.56),.076,'M')
        q('V oxide',x,d+.16,.186,.167,.163,.07,'M')
def terrace(g,L,high,label):
    # Open roof rail. Sparse vertical intermediate posts, continuous cap and transverse beams.
    q=g.box
    count=max(1,round(L/7.8))
    for j in range(count+1):
        x=.13+(L-.26)*j/count
        q('VPaint',x,.028,high+.22,.264,.28,1.56)
        if j in (0,count):
            q('VPaint',x,-2.4,high+1.53,.239,5.1,.266)
    for h in [.76,1.55]:
        q('VPaint',L/2,.018,high+h,L,.229,.234)
        q('V faded',L/2,.012,high+h+.234,L,.252,.048,'M')
    q('V faded',L/2,.071,high-.132,L,.189,.107)
    for j in range(1,count):
        x=j*L/count+.1
        rod(g,'V enamel',(x,.139,.21),(x,.139,high-.11),.046,'M')
    if label in ['19-3','3-4'] and L>10:
        middle=L*(.42 if label=='19-3' else .5)
        for s in (-1,1):
            rod(g,'V seal',(middle+s*1.82,.087,high+.41),(middle+s*1.82,2.084,3.31),.028,'M')
        q('V enamel',middle,2.094,3.176,5.354,.062,.136)
        for i in range(-2,3):
            q('V pane1',middle+1.034*i,1.09,3.316,1.017,1.945,.019,'M')
color('V green glass','418660',.26,.15)

