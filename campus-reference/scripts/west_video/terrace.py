"""05:34–05:41 western end of dorm 21. The recessed door, concrete frame
and stair core are visible together on the final turn. Local +x points east.
"""
from model import *
axis=Front(-986.1,260.2,-3.437,1)
def prepare(buildings):
    # Anchor just the west end of WY21 to the visible corner. WY20's SE/NW
    # correspondence has much weaker parallax, so keep its original footprint.
    for o in [find(buildings[21]),find('WY21'),O['Ridge-21']]:
        inv=o.matrix_world.inverted()
        if o.data.users>1:o.data=o.data.copy()
        for v in o.data.vertices:
            p=o.matrix_world@v.co
            x,y=local(axis,p.x,p.y)
            shift=max(0,min(1,(115.47-x)/(115.47-23.97)))
            v.co=inv@Vector(axis.point(x+8.61*shift,y-.766*shift,p.z))
        o['V9']='05:35–05:38 west end control, far end held'
        o.data.update()
        uv(o)
def core(g,L,num):
    # Only the terminal 7.1 m bay is different from the regular dorm windows.
    # Local x increases to the west on the northern wall.
    from residences import wall_window
    q=g.box
    m='V cream'
    for j in range(6):
        lo=j*3 if j else -.088
        hi=3*j+3 if j<5 else 18.2
        mat=m if j else 'VBlock'
        a=L-7.36
        b=L-3.46
        if j or num==20:
            wall_window(g,mat,a,b,.41,lo,hi,(a+b)/2,1.862,3*j+.796,1.586,j)
        else:
            for u,v in [(a,a+.879),(b-.879,b)]:panel(g,mat,u,v,.41,lo,hi-lo)
            panel(g,mat,a+.879,b-.879,.41,lo,.431-lo)
            panel(g,'V pane0',a+.879,b-.879,.204,.431,2.251)
            for offset in (-1.032,0,1.032):
                q('V enamel',(a+b)*.5+offset,.259,.431,.074,.126,2.251)
            for z in [.466,2.22,2.641]:
                q('V enamel',(a+b)*.5,.274,z,2.142,.12,.06)
            for offset in [-.131,.131]:
                u=(a+b)*.5+offset
                rod(g,'V enamel',(u,.373,1.166),(u,.373,1.888),.018,'F')
                for z in [1.176,1.868]:rod(g,'V enamel',(u,.205,z),(u,.373,z),.016,'F')
            panel(g,m,a+.879,b-.879,.41,2.682,.318)
            q(m,(a+b)*.5,1.,2.789,3.286,1.842,.323)
            q('V enamel',(a+b)*.5,1.924,2.809,2.124,.035,.23,'M')
            for i in range(3):
                q('Granite_Grey',(a+b)*.5,1.505-i*.335,-.086,2.78,.335,.249+.134*i)
            q('Granite_Pavement',(a+b)*.5,.511,-.086,2.78,.644,.517)
        wall_window(g,mat,b,L,0,lo,hi,L-.974,1.129,3*j+1.587,.898,j+1,small=True)
        for x in (a,b):
            g.face(mat,[(x,0,lo),(x,.41,lo),(x,.41,hi),(x,0,hi)][::1 if x==a else -1])
        panel(g,'V faded',b,L,.004,3*j+.012,.016,'M')
        if j:panel(g,'V faded',a,b,.414,3*j+.013,.015,'M')
    q(m,L-3.68,0,18.2,7.36,.881,.729)
    for u in [L-.19,L-3.5,L-7.07]:q(m,u,0,18.929,.273,.59,1.905)
    for h in [19.578,20.803]:q(m,L-3.68,0,h,7.36,.48,.23)
    q('V seal',L-5.42,.445,18.24,3.7,.059,.47)

