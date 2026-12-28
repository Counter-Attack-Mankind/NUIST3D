"""Wenyuan service building. Use one L-shaped shell, two separate frontage runs.
See 01:55–02:07 and 03:44–03:53 for split canopy and central palm bed.
"""
from model import *
from residences import wall_window

def palms(front):
    # The film resolves fan-shaped leaves; species and the number of stems are estimates.
    mats=[color('V fan leaf '+str(i),hex,.57).name for i,hex in enumerate(('37472d','506339','446533','627a41','8a8151'))]
    stem=color('V petiole','617137',.7).name
    bark=color('V palm bark','62503f',.92).name
    dead=color('V old fronds','826543',.89).name
    g=Front(0,0,0,1)
    lathe(g,bark,0,0,[(0,.184),(.39,.146),(1.29,.122),(1.85,.167),(2.19,.246),(2.37,.1)],13)
    for i in range(34):
        t=i*2.39996
        a,b=cos(t),sin(t)
        h=.16+.052*i
        rod(g,dead,(.08*a,.08*b,h),(.182*a,.182*b,h+.17),.046,'M',5,True)
    for i in range(34):
        t=i*2.39996
        pitch=radians(74-i*2.9+7*sin(t*.6))
        z=2.441-i*.015
        direction=Vector((cos(t)*cos(pitch),sin(t)*cos(pitch),sin(pitch)))
        side=Vector((-sin(t),cos(t),0))
        p=Vector((0,0,z))
        q=p+direction*(.836+.091*sin(t))
        rod(g,stem if i<30 else dead,p,q,.017,'M',5)
        def leaf(j,u,flex=0):
            a=(j-12)*.091
            span=(.98+.07*sin(2.01*i))*(1.-.13*a*a)
            point=q+(direction*cos(a)+side*sin(a))*span*u
            point.z-=.183*u*u+.03*(j%2)*u+.19*flex
            return point
        for j in range(0,24,2):
            paint=mats[4] if i>=31 else mats[(i+j//6)%4]
            r=.952+.103*sin(j*9.5+i)
            for k in (j,j+1):
                g.face(paint,[q,leaf(k,.54),leaf(k+1,.54)],'M')
                g.face(paint,[leaf(k,.54),leaf(k+.16,.79),leaf(k+.844,.79),leaf(k+1,.54)],'M')
                g.face(paint,[leaf(k+.16,.79),leaf(k+.49,r,.58+.377*sin(i+k)),leaf(k+.844,.79)],'M')
    for tier,rows in g.rows.items():
        proto=make('V9.'+tier+' service fans',rows,collision=tier=='B')
        for j,(x,d,scale) in enumerate([(13.91,1.05,.96),(16.09,1.34,.92),(18.81,1.17,1.05)]):
            o=proto if j==0 else proto.copy()
            if j:coll.objects.link(o)
            o.location=front.point(x,d,.691)
            o.scale=(scale,scale,scale)
            o.rotation_euler.z=j*2.39

def service(glazing):
    o=find('A02')
    g,L=frame(o,0)
    west,W=frame(o,5)
    q=g.box
    keep(o,lambda p:p.index not in (0,5) and (p.index<14 or min(abs(local(f,*(o.matrix_world@p.center)[:2])[1]) for f in [g,west])>.32))
    retire(find('WY-03'))
    color('V service blue','24678b',.56)
    color('V service wall','b0b2b4',.77)
    color('V service band','465057',.6)
    color('V service lime','4f9360',.52)
    color('V service gold','ba832c',.67)
    # Side elevation in the gap between the two buildings. Glazing starts above a solid plinth.
    for i in range(7):
        a,b=W*i/7,W*(i+1)/7
        for j in range(2):
            z=-.08+4.34*j
            wall_window(west,'VPaint',a,b,0,z,z+4.34,(a+b)*.5,1.306 if i<5 else 2.374,z+1.01,2.258,i+j)
        west.box('V service wall',a,.075,.11,.167,.184,8.524)
    def bays(a,b,n):
        w=(b-a)/n
        for i in range(n):
            x=a+w*(i+.5)
            panel(g,'V ink',x-w/2,x+w/2,-.077,.36,3.51)
            glazing(g,x,.064,.48,w-.346,3.11,4,i%2==0,'Frame_Aluminium')
            for z,h in [(.41,.99),(1.4,2.31)]:
                q('V service blue' if z<1 else 'V service band',x-w*.5,.525,z,.385,1.21,h)
            q('VPaint',x,.075,7.96,w,.31,.64)
            glazing(g,x,0,4.76,w,3.2,4,False,'Frame_Aluminium')
            if i!=n//2:
                for t in range(4):
                    u=x+w*((t+.5)/4-.5)
                    r=.109*w
                    for j in range(7):
                        l=pi*j/7;v=l+pi/7
                        g.face('VPorcelain',[(u+r*cos(angle),.23+r*sin(angle),z) for angle,z in [(l,4.73),(v,4.73),(v,8.582),(l,8.582)]])
                        for h in [5.75,6.69,7.64,8.574]:
                            rod(g,'V slate tile',(u+(r+.011)*cos(l),.23+(r+.011)*sin(l),h),
                                (u+(r+.011)*cos(v),.23+(r+.011)*sin(v),h),.019,'M',5)
                    for sign in (-1,1):
                        q('V service band',u+sign*r,.16,4.8,.025,.18,3.762,'M')
        x=(a+b)*.5
        q('V service band',x,.74,3.58,b-a,1.67,1.29)
        for j in range(3):
            q('VBoundary',x,2.78-j*.365,.04,b-a,.365,.147*(j+1))
        q('Granite_Pavement',x,1.02,.05,b-a,1.71,.43)
        q('VBoundary',x,.04,-.08,b-a,.17,.55)
        for z in [3.59,4.82]:q('V enamel',x,1.63,z,b-a,.079,.067,'M')
        for j in range(4):
            u=a+(b-a)*j/3
            q('V faded',u,1.603,3.59,.032,.074,1.29,'M')
            q('V service lime' if j in (0,2) else 'V service gold',u+(-.46 if j==3 else .46),1.605,3.64,.855,.089,1.158,'M')
        q('V service band',b-.172,.423,.479,.31,1.04,3.15)
    bays(.27,11.918,3)
    bays(22.89,L-.355,5)
    for a,b in ((0,.27),(L-.355,L)):
        panel(g,'VPaint',a,b,0,-.08,8.68)
    for j in range(5):
        u,v=[11.918+k*(22.89-11.918)/5 for k in [j,j+1]]
        wall_window(g,'VPaint',u,v,0,-.08,8.6,(u+v)*.5,1.068,1.193,6.13,j)
        for z in [3.31,5.42]:q('Frame_Aluminium',(u+v)*.5,.024,z,1.08,.093,.071,'M')
    for x in (12.01,22.73):
        q('V service wall',x,.176,-.07,.308,.411,8.75)
        rod(g,'V slate tile',(x,.407,4.77),(x,.407,8.727),.045,'M')
        rod(g,'V slate tile',(x,.407,8.727),(x,-.78,8.727),.045,'M')
    # Raised stone planter with continuous rim and recessed soil.
    q('VStone',16.453,2.11,.047,8.415,.207,.738)
    q('Soil',16.453,1.092,.081,8.33,1.844,.638)
    for x in (12.365,20.54):
        q('VStone',x,1.072,.047,.237,1.983,.731)
    for x in (12.41,16.45,20.49):
        q('V faded',x,2.232,.091,.017,.045,.674,'M')
    for x,d,z,w,h,text,mat in [
        (4.3,1.661,4.235,5.82,.683,'西苑学生社区','V service blue'),
        (29.09,1.662,4.191,7.999,.662,'红十字急救培训站','V service blue'),
        (37.94,1.662,4.191,4.66,.662,'红色驿站','V maroon local')]:
        q(mat,x,d,z-h/2,w,.092,h,'M')
        letters(g,text,x,d+.063,z,w-.39,h*.51)
    for i in range(3):
        q('V service blue',8.213+i*.868,1.67,4.002,.667,.053,.482,'M')
    replace(find('SERVICE'),g.rows.pop('B')+west.rows.pop('B'))
    save(g,'service')
    save(west,'service west')
    palms(g)
color('V maroon local','973644')

