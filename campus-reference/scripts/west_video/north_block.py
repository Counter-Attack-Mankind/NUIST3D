"""Northbound return, 04:07–04:53. Local west/east end-wall and stair measurements."""
from model import *
f=Front(-788.14,74.45,-5.77,1)
def move(o,transform):
    if o.data.users>1:o.data=o.data.copy()
    inv=o.matrix_world.inverted()
    for v in o.data.vertices:
        p=o.matrix_world@v.co
        x,t=local(f,p.x,p.y)
        v.co=inv@Vector(f.point(*transform(x,t,p.z)))
    o.data.update()
    o['V9']='04:07–04:53 · north gate run'
    uv(o)
def prepare(buildings):
    # Flat end walls at the pavement, recessed paired galleries in between.
    # Keep the far end, eaves and rear courtyard undisturbed.
    for num,near,far,target in [(12,-8.78,-65.94,-6.55),(13,8.77,63.3,6.388),
            (14,10.49,62.3,6.56),(15,-11.63,-65.1,-6.53),(16,-11.14,-70.15,-6.51),
            (18,19.41,86.43,9.86)]:
        def transform(x,t,z):
            w=max(0,min(1,(x-far)/(near-far)))
            return x+w*(target-near),t,z
        for o in [find(buildings[num]),find('WY%02d'%num),O['Ridge-%02d'%num]]:move(o,transform)
    for name,x0,dx,target in [('WY15-16',-14.597,-.06635,-10.73),('WY13-14',12.8,.0185,10.51)]:
        for o in list(O):
            if o.name!=name and not o.name.startswith((name+'-body',name+'-stairs')):continue
            def warp(x,t,z):
                if not o.name.endswith('-stairs'):z-=2.587*max(0,min(1,(z-3.43)/3.31))
                return x-(x0+(t-155)*dx)+target,t,z
            move(o,warp)

def end(g,L,num):
    from residences import wall_window
    # Blank flank toward the street, recessed light wells on the side of the open gallery.
    q=g.box
    if num in [12,13,15]:
        for a,b,mat in [(-.08,3,'VBlock'),(3,18.2,'VPaint')]:
            panel(g,mat,0,L,0,a,b-a)
        for j in range(4,18):
            q('V faded',L*.5,.004,j+.006,L,.013,.017,'M')
        x=L-.958 if num in (12,15) else 1.093
        q('V navy',x,.057,3.04,1.46,.106,.567,'M')
        q('V white',x+.401,.124,3.04,.611,.045,.567,'M')
        letters(g,'文园',x-.31,.143,3.321,.67,.291)
        letters(g,str(num),x+.401,.158,3.32,.511,.436,'Sign_Red')
        return
    # Long high-level lights at each stair half-landing. The masonry of 16 is
    # visibly more mottled than that across the road at 04:46.
    width=min(8.04,.48*L)
    a,b=(0,width) if num==14 else (L-width,L)
    u,v=(b,L) if num==14 else (0,a)
    x=(a+b)/2
    for j in range(6):
        lo=j*3 if j else -.08
        hi=j*3+(3.2 if j==5 else 3)
        mat='VPaint' if j else ('VBlueStone' if num==16 else 'VBlock')
        panel(g,mat,u,v,0,lo,hi-lo)
        for d in [-1,1]:
            t=x+d*width/2
            g.face(mat,[(t,0,lo),(t,.197,lo),(t,.197,hi),(t,0,hi)][::d])
        wall_window(g,mat,a,b,.197,lo,hi,x,1.459,j*3+1.746,.422,j+num,not j,True)
        if j:q('V faded',x,.206,j*3+1.447,width,.013,.022,'M')
    q('VPaint',x,.107,18.197,width,.215,1.876)
    q('V enamel',x,.11,20.071,width+.053,.33,.09)
    for t in [u+.14,v-.14]:q('VPaint',t,0,18.2,.28,.29,1.951)
    q('VPaint',(u+v)*.5,0,19.991,v-u,.31,.249)
    q('VPaint',(u+v)*.5,0,18.18,v-u,.31,.323)

def lobby(g,L,door):
    q=g.box
    # Rain shelter, handrails and three above-grade steps.
    for sign in (-1,1):
        x=door+sign*2.519
        for i in range(4):
            d=1.026+i*.376
            z=.506-max(0,i-1)*.117
            rod(g,'Metal_Railing',(x,d,z),(x,d,z+.839),.035)
        for h in (.39,.78):
            rod(g,'Metal_Railing',(x,1.026,.506+h),(x,2.19,.243+h),.028)
        rod(g,'V ink',(x,.044,4.675),(x,2.488,3.335),.027,'M')
        q('V ink',x,.044,4.49,.222,.243,.285,'M')
        q('V enamel',x,1.05,.083,.173,2.095,.389)
    q('V faded',door,2.494,3.163,5.606,.127,.162)
    for j in range(-3,4):
        x=door+.798*j
        q('V pane2',x,2.291,3.249,.792,.375,.041,'M')
        q('V ink',x-.395,1.281,3.195,.043,2.45,.051,'M')

def annex():
    # Low tiled utility annex: the single tall gridded light over the east door
    # and the deep horizontal courses distinguish this block in 04:10–04:20.
    from dining import glazing
    o=find('WY-02')
    move(o,lambda x,t,z:(x+8.527*max(0,min(1,(x+50.2)/32.)),t-3.566,z*1.201))
    (g,L),(e,w)=frame(o,0),frame(o,1)
    body=[]
    for p in o.data.polygons:
        if p.index in (2,3,4,5,6,7):
            body.append(('VPaint' if p.index<4 else 'V faded',[o.matrix_world@o.data.vertices[i].co for i in p.vertices]))
    for i in range(8):
        x=L*(i+.5)/8;u=L/8
        panel(g,'VPorcelain',x-u/2,x+u/2,0,-.09,1.18)
        panel(g,'VPorcelain',x-u/2,x+u/2,0,4.811,1.11)
        for sign in (-1,1):
            panel(g,'VPorcelain',x+sign*1.36 if sign>0 else x-u/2,x+u/2 if sign>0 else x-1.36,0,1.09,3.721)
            g.box('VPorcelain',x+sign*(u/2-.16),.097,0,.331,.354,5.733)
        glazing(g,x,-.118,1.09,2.72,3.721,4,False,'V ink')
        for j in range(3):g.box('V ink',x,.022,2.016+j*.909,2.72,.06,.038,'M')
        g.box('VPorcelain',x,.11,4.84,u,.34,.177)
    panel(e,'VPorcelain',0,w,0,-.08,6.042)
    q=e.box
    door=w*.51
    q('V faded',door,.061,.078,1.752,.085,2.568)
    q('V ink',door,.11,.093,.025,.024,2.474,'M')
    q('V slate tile',door,.446,2.702,2.262,1.009,.153)
    q('V ink',door,.056,2.9,1.631,.081,1.856)
    for dx in [-.787,0,.787]:q('V faded',door+dx,.109,2.911,.045,.055,1.876,'M')
    for h in [2.929,3.83,4.781]:q('V faded',door,.111,h,1.614,.06,.045,'M')
    q('V navy',door-1.378,.079,.43,.437,.084,1.629,'M')
    for j in range(11):q('V pale',door-1.378,.123,.56+j*.126,.218,.018,.048,'F')
    for h in [1.65,4.46]:
        q('V slate tile',door-2.46,.056,h,1.932,.075,.487)
        for j in range(7):q('V faded',door-2.46,.117,h+.058*j,1.883,.076,.026,'M')
    for sign in (-1,1):
        rod(e,'V faded',(door+sign*.065,.148,1.055),(door+sign*.065,.148,1.307),.021,'F')
    for r,m in [(g,L),(e,w)]:
        for h,d in [(5.27,.197),(5.48,.226),(5.873,.327)]:
            r.box('VPaint',m/2,0,h,m+.273,d*2,.163)
        body.extend(r.rows.pop('B'))
        save(r,'annex',False)
    replace(o,body)
    # Reuse fronds and trunks at the small lawn group, removing the old ball-shaped proxies.
    retire(find('WY-07'))
    for i in range(7):
        x,t,z=f.point(-11.23-i*3.82,36.53+.84*cos(i*2.04),-.093)
        scale=(.69+.12*cos(i*3.33))*(1 if i<5 else .92)
        for tier in 'BM':
            template=O['V9.'+tier+' service fans']
            obj=template.copy()
            coll.objects.link(obj)
            obj.location=x,t,z
            obj.rotation_euler.z=i*1.973
            obj.scale=(scale,scale,scale)
def stair18(g,a,b):
    # 04:10 stairs at the south-west entrance of 18 and a dark recessed landing.
    x=(a+b)*.5;w=b-a
    for i in range(6):
        g.box('VBoundary',x,2.575-i*.364,-.11,w,.364,.25+.151*(i+1))
    g.box('VStone',x,-.24,-.085,w,1.634,1.131)
    for v in (a+.086,b-.086):g.box('VBlock',v,-.411,.073,.172,1.13,2.931)
    g.box('V ink',x,-.975,1.041,w,.17,1.961)
    g.box('VPaint',x,-.11,2.876,w,1.654,.132)
    for u in [x-.937,x+.937]:
        g.box('V pane3',u,-.859,1.055,1.84,.098,1.769)
        g.box('V enamel',u,-.8,1.113,.038,.036,1.698,'M')
    g.box('V enamel',x,-.79,2.803,w,.136,.07,'M')

