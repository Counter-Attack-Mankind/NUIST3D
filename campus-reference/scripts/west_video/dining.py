"""Canteen street. Reference times 01:56–02:26, 03:24–04:06 and 06:22."""
from model import *
from residences import window,wall_window
from street import station,ball
from mathutils.geometry import tessellate_polygon

def facade(o,sides):
    frames={i:frame(o,i) for i in sides}
    def keep_face(p):
        if p.index<8:return p.index not in sides
        v=o.matrix_world@p.center
        if v.z>16.4:return True
        return all(abs(local(g,v.x,v.y)[1])>.53 for g,L in frames.values())
    keep(o,keep_face)
    return frames

def glazing(g,x,d,z,w,h,n=4,door=False,frame='V enamel'):
    q=g.box
    pitch=w/n
    for i in range(n):
        u=x-w/2+pitch*i
        panel(g,'V pane'+str([3,0,1,3,0,4][i%6]),u,u+pitch,d,z,h)
        if i:q(frame,u,d+.037,z,.052,.083,h,'M')
    for u in [x-w*.5,x+w*.5]:q(frame,u,d+.046,z,.096,.107,h)
    for v in [0,h-.066,h*.726]:
        q(frame,x,d+.055,z+v,w,.109,.068,'M')
    if door:
        for i in [-1,1]:
            rod(g,'Metal_Railing',(x+i*.111,d+.246,z+.83),(x+i*.111,d+.246,z+1.57),.023,'F')
            for v in [.86,1.53]:
                rod(g,'Metal_Railing',(x+i*.111,d+.047,z+v),(x+i*.111,d+.246,z+v),.018,'F')
            q('V canteen',x+i*w*.25,d+.092,z+1.23,w*.5,.025,.102,'M')
def stair(g,x,d,z,w,n,run,rise):
    for i in range(n):
        g.box('Granite_Grey',x,d-(i+.5)*run,z-.10,w,run,.10+(i+1)*rise)
        g.box('V faded',x,d-i*run-.033,z+(i+1)*rise-.008,w,.067,.016,'M')
    for side in [-1,1]:
        u=x+side*(w/2-.094)
        rod(g,'Metal_Railing',(u,d,z+1),(u,d-n*run,z+1+n*rise),.04)
        for i in range(0,n,3):
            rod(g,'Metal_Railing',(u,d-i*run,z+i*rise),(u,d-i*run,z+i*rise+1),.025)
def diagonal(g,m,a,b,d,z,h,w,thick):
    g.face(m,[(a-w/2,d,z),(b-w/2,d,z+h),(b+w/2,d,z+h),(a+w/2,d,z)])
    for s in [-1,1]:
        g.face(m,[(a+s*w/2,d,z),(a+s*w/2,d-thick,z),(b+s*w/2,d-thick,z+h),(b+s*w/2,d,z+h)][::s])

def return_wall(g,L,old):
    # 06:20–06:29. Muted service elevation behind the trees, small barred
    # windows at grade and the blue-grey skirt. Exact bay rhythm is unresolved.
    n=9 if old else 8
    rise=5.14 if old else 4.026
    cap=16.2 if old else 12.4
    mat='VPaint' if old else 'VPorcelain'
    for i in range(n):
        a=i*L/n;b=(i+1)*L/n
        x=(a+b)/2
        panel(g,'VBlock',a,b,0,-.08,.604 if old else .548)
        for j in range(3):
            lo=rise*j if j else (.524 if old else .468)
            hi=(j+1)*rise
            if i in (0,n-1) and not j:
                panel(g,mat,a,b,0,lo,hi-lo)
            else:
                width=2.183 if old else 3.693
                wall_window(g,mat,a,b,0,lo,hi,x,width,lo+.618,2.367,i+j,old and not j)
            if j:g.box('V faded',x,.028,lo,L/n,.06,.076,'M')
        panel(g,mat,a,b,0,3*rise,cap-3*rise)
        if i in [1,5,7]:
            rod(g,'V enamel',(a,.063,.02),(a,.063,cap-.12),.067,'M')
    g.box('V slate tile',L*.5,.074,cap-.231,L,.148,.181)
    body=g.rows.pop('B')
    save(g,'canteen west',False)
    return body
def old_hall():
    # Positive x northward along the east wall. Keep the old south sign and planted stair.
    o=find('W1114843839')
    (g,L),(back,B),(side,S)=facade(o,[2,3,0]).values()
    # Keep the south glazing, reveal it below the old canopy proxy at the corner.
    south=find('OLD-FACADE')
    keep(south,lambda p:p.material_index not in (5,6))
    for i,m in enumerate(list(south.data.materials)):
        if m.name=='052 Ivory':south.data.materials[i]=materials['NUIST_VPaint']
        if m.name=='052 Glass':south.data.materials[i]=materials['V pane1']
    uv(south)
    outer=find('OLD-COVER')
    outer.data.materials[0]=color('V stair vine','466c2d',.88)
    outer.data.materials[4]=color('V stair young leaves','698541',.79)
    q=g.box
    for key in ['OLD-P','DROP-OLD']:retire(find(key))
    mat='VPaint';foot=.088
    # Stair to the second floor inside a deep amber reveal.
    panel(g,mat,0,L,0,-.08,foot+.08)
    panel(g,mat,0,2,0,foot,4.63)
    q('V ochre',5.32,-3.45,4.41,6.68,9.9,.346)
    for x in [2.23,8.42]:
        q('V ochre',x,-3.37,foot,.46,9.7,4.33)
        for j in range(10):
            q('V warm',x-.21+j*.047,1.502,foot,.016,.062,4.315,'M')
    stair(g,5.32,1.41,foot,5.71,26,.287,.163)
    q('Granite_Grey',5.32,-7.18,4.058,5.71,2.29,.268)
    panel(g,'V ink',2,8.66,-8.32,foot,7.38)
    # Continuous storey beams, recessed entrance doors and slanted supports.
    panel(g,'V ink',8.65,32,-1.49,foot,4.41)
    for i in range(5):
        x=8.65+4.67*(i+.5)
        glazing(g,x,-1.34,foot,3.77,3.44,4,True)
        q(mat,x,-1.22,3.547,4.67,.34,.91)
        if i<4:q(mat,x+2.335,-1.10,foot,.55,.81,3.58)
    q('V white',20.32,-.133,3.38,23.37,3.05,1.184)
    for x in (8.91,15.48,24.52,31.76):
        q('V enamel',x,1.164,foot,.477,.589,.15,'M')
    for x in (10.57,14.05,17.53,21.01,24.49,27.97,31.45):
        q('V enamel',x,.24,3.32,.737,.21,.061,'M')
    for a,b in [(8.92,8.92),(15.48,16.78),(24.52,23.22),(31.76,31.76)]:
        diagonal(g,'V white',a,b,1.36,foot,3.36,.367,.48)
    g.face('V canteen',[(10,1.406,4.52),(18.8,1.406,3.39),(27,1.406,3.39),(31.97,1.406,4.52)])
    q('V white',5.32,1.388,4.748,6.68,.26,.448)
    q('V ochre',5.32,1.525,4.191,6.68,.112,.56)
    q('V faded',5.32,1.621,4.175,6.72,.113,.041)
    for j in range(64):
        q('V warm',2.04+.104*j,1.583,4.211,.016,.017,.519,'F')
    letters(g,'二楼风味餐厅',5.32,1.613,4.492,5.8,.375,'V cone')
    label=color('V tea green','6f903c').name
    q('V white',21.04,1.418,3.734,5.91,.104,.799)
    letters(g,'西苑食堂',21.06,1.486,4.12,4.7,.583,label)
    q('V ink',1.22,.45,3.76,2.66,1.33,1.82)
    # Vertical slit windows and high clerestory.
    panel(g,mat,0,32,0,4.54,.57)
    for i in range(5):
        a=i*6.4
        for j in range(4):
            lo=a+1.6*j
            wall_window(g,mat,lo,lo+1.6,0,5.11,9.96,lo+.8,.742,6.1,2.86,j)
        wall_window(g,mat,a,a+6.4,0,9.96,15.13,a+3.2,5.75,11.65,3.05,i)
        q(mat,a+.13,.175,4.45,.37,.42,10.88)
        q('Granite_Grey',a+3.2,.055,14.69,5.88,.236,.14,'M')
    panel(g,mat,0,L,0,15.13,1.07)
    q(mat,32.31,.26,0,.63,.64,15.21)
    for x in (6.54,19.34,31.91):
        rod(g,'V faded',(x,.447,4.54),(x,.447,15.65),.056,'M')
        for h in [5.57,8.86,12.37,15.01]:
            q('Metal_Railing',x,.26,h,.156,.544,.051,'F')
    panel(g,mat,32,L-6,0,foot,15.08)
    for j in range(5):
        panel(g,'V faded',32,L-6,.016,1.88+j*2.61,.019,'M')
    # North-east stairwell is seen through two stacked openings under the corner frame.
    panel(g,'V ink',L-6,L,-3.63,foot,15.06)
    q(mat,L-.31,.13,0,.62,.85,15.19)
    for j in range(3):
        q(mat,L-3,-1.71,4.51+j*4.86,5.9,3.68,.54)
        diagonal(g,'V faded',L-5.75,L-.42,-1.22,.37+j*4.86,4.34,.92,1.47)
        rod(g,'Metal_Railing',(L-5.7,-.59,1.2+j*4.86),(L-.48,-.59,5.54+j*4.86),.047,'M')
    q('V enamel',37.88,.096,5.828,4.88,.139,2.363)
    letters(g,'梅 花 餐 饮',37.88,.188,7.291,4.24,.681,'Sign_Red')
    letters(g,'二   楼',37.88,.188,6.434,2.415,.599,'Sign_Red')
    for x in [35.8,39.96]:
        for h in [5.98,8.015]:
            q('Metal_Railing',x,.176,h,.065,.061,.065,'F')
    rod(g,'V faded',(40.79,.128,.049),(40.79,.128,14.5),.076,'M')
    for j in range(2):
        z=4.927+4.86*j
        q('V enamel',L-3,.109,z,5.46,.148,.803)
        rod(g,'Metal_Railing',(L-5.68,.142,z+1.033),(L-.23,.142,z+1.033),.034,'M')
        for i in range(17):
            rod(g,'Metal_Railing',(L-5.68+i*.338,.142,z+.793),(L-5.68+i*.338,.142,z+1.03),.016,'F')
    for i in range(10):
        a=B*i/10;b=B*(i+1)/10;x=.5*(a+b)
        panel(back,mat,a,b,0,-.08,.83)
        for j in range(3):
            lo=.75+4.75*j
            wall_window(back,mat,a,b,0,lo,lo+4.75,x,b-a-1.12,lo+.53,2.72,i)
        panel(back,mat,a,b,0,15,1.2)
        back.box(mat,a+.13,.24,.1,.43,.58,15.17)
    replace(find('OLD'),g.rows.pop('B')+back.rows.pop('B')+return_wall(side,S,True))
    save(g,'OLD');save(back,'OLD north')
    # A fabric shelter with curved ribs beside the east forecourt.
    g=station('west',139,-6.34)
    for x in [-7,0,7]:
        rod(g,'V enamel',(x,1,.055),(x,1,2.86),.083)
        rod(g,'V enamel',(x,1,2.03),(x,-1.42,2.94),.059)
    for i in range(9):
        a=-1.62+i*.39;b=a+.39
        def z(v):return 3.11-.057*v*v
        g.face('V warm',[(-7.74,a,z(a)),(-7.74,b,z(b)),(7.74,b,z(b)),(7.74,a,z(a))])
        g.face('V faded',[(-7.74,a,z(a)-.048),(7.74,a,z(a)-.048),(7.74,b,z(b)-.048),(-7.74,b,z(b)-.048)])
        for x in [-7.75,0,7.75]:rod(g,'V enamel',(x,a,z(a)),(x,b,z(b)),.061,'M')
    for d in [-1.62,1.89]:g.box('V enamel',0,d,2.84,15.55,.083,.14)
    for x in [-5.1,-1.3,2.5]:
        g.box('V faded',x,-.21,.12,3.73,1.17,.95)
        g.box('V enamel',x,-.21,1.07,3.76,1.22,.066)
    save(g,'shelter')
    g=station('food',113.28,-7.6)
    for x in (-6.43,0,6.43):
        rod(g,'V enamel',(x,1.165,.088),(x,1.165,2.93),.088)
        rod(g,'V enamel',(x,1.165,2.164),(x,-1.494,3.033),.056)
    for i in range(10):
        a=-1.842+i*.376;b=a+.376
        def h(d):return 3.15-.048*d*d
        g.face('V warm',[(-7.34,a,h(a)),(-7.34,b,h(b)),(7.34,b,h(b)),(7.34,a,h(a))])
        g.face('V faded',[(-7.34,a,h(a)-.052),(7.34,a,h(a)-.052),(7.34,b,h(b)-.052),(-7.34,b,h(b)-.052)])
        for x in (-7.34,-6.43,0,6.43,7.34):rod(g,'V enamel',(x,a,h(a)),(x,b,h(b)),.046,'M')
    for d in (-1.842,1.918):g.box('V enamel',0,d,h(d)-.117,14.746,.119,.159)
    for x in (-4.794,-1.598,1.598,4.794):
        g.box('V faded',x,.04,.086,3.184,1.24,.852)
        g.box('V enamel',x,.04,.94,3.188,1.29,.071)
    save(g,'crossing shelter')

def new_hall():
    o=find('W862959377')
    (g,L),(side_wall,S)=facade(o,[1,0]).values()
    q=g.box
    # The central space is open under a slotted canopy, with a round sky opening at either end.
    cladding='VPorcelain'
    for key in ['NEW-P','DROP-NEW']:retire(find(key))
    for i in range(10):
        a=L*i/10;b=L*(i+1)/10
        for j in range(3):
            base=.088+j*4.05
            if j==0 and i in (6,7):
                glazing(g,(a+b)*.5,.02,base,b-a-.19,3.62,6,True,'Metal_Railing')
                panel(g,cladding,a,b,0,base+3.62,.43)
            else:
                n=3 if i in (2,8,9) else 1
                for k in range(n):
                    u=a+(b-a)*k/n;v=u+(b-a)/n
                    wall_window(g,cladding,u,v,0,base,base+4.05,(u+v)*.5,(v-u)*(.56 if n>1 else .91),base+.61,2.86,2*i+j)
        panel(g,cladding,a,b,0,12.238,.162)
        panel(g,cladding,a,b,0,-.08,.168)
    # Roof frame in local facade coordinates. Polygon with real holes and cylindrical returns.
    c=42.59
    for x in [c-19.23,c+19.23]:
        q(cladding,x,5.82,.088,2.65,11.75,14.95)
        for j in range(1,11):panel(g,'V faded',x-1.326,x+1.326,11.707,j*1.385,.038,'M')
        for j in range(12):
            q('V slate tile',x-1.249+j*.227,11.714,7.01,.017,.024,7.99,'M')
        for h in (7.01,8.398,9.776,11.16,12.558,13.943,14.946):
            q('V slate tile',x,11.739,h,2.656,.082,.046,'M')
    for x in [c-11.25,c-3.75,c+3.75,c+11.25]:
        lathe(g,'Wall_Concrete',x,10.66,[(.088,.51),(.28,.51),(.34,.414),(14.44,.414)],24)
        for h in [3.5,7.2,11.4]:lathe(g,'V faded',x,10.66,[(h,.418),(h+.025,.418)],24,'M')
    q(cladding,c,11.34,14.287,38.58,.71,1.18)
    q(cladding,c,.37,14.287,38.58,.8,1.18)
    for i in range(-6,7):q('Wall_Concrete',c+i*1.82,5.88,14.45,.59,10.32,.64)
    for side in [-1,1]:
        x=c+15.22*side;r=1.96
        ring=[Vector((x+r*cos(tau*i/36),5.86+r*sin(tau*i/36),0)) for i in reversed(range(36))]
        outer=[Vector((x+a,5.86+b,0)) for a,b in [(-3.38,-5.12),(3.38,-5.12),(3.38,5.12),(-3.38,5.12)]]
        pts=outer+ring
        for tri in tessellate_polygon([outer,ring]):
            for z,rev in [(14.46,-1),(15.12,1)]:
                a,b,u=[pts[i] if isinstance(i,int) else i for i in tri]
                sign=1 if (b-a).cross(u-a).z>0 else -1
                g.face('Wall_Concrete',[(v.x,v.y,z) for v in (a,b,u)][::rev*sign])
        for a,b in zip(ring,ring[1:]+ring[:1]):
            g.face('Wall_Concrete',[(a.x,a.y,14.46),(b.x,b.y,14.46),(b.x,b.y,15.12),(a.x,a.y,15.12)])
    q('Granite_Grey',c,2.12,3.866,12.67,4.31,.235)
    for k in ('SIG-NEW','NAME-NEW'):
        obj=find(k)
        delta=Vector(g.point(c,4.42,obj.location.z))-Vector(g.point(37.08,4.42,obj.location.z))
        obj.location+=delta
        obj['V9']='03:43 · entrance canopy'
    replace(find('NEW'),g.rows.pop('B')+return_wall(side_wall,S,False))
    save(g,'NEW')

from service import service
color('V slate tile','798189',.49)
old_hall()
new_hall()
service(glazing)
