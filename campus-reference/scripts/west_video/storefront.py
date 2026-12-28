"""Changwang lane: the recessed stair at 05:21, a glazed shop and the low arched enclosures.
Retain separate W6 detail and collision objects. Do not use the recording as a texture.
"""
from model import *
from street import station
from dining import glazing
row=Front(-957,301,-4.35)
shop=Front(-948.8,294.8,-3.98,1)
pitch=102/18
# The upper canopy, signage and jambs stay in place. Make a real recess instead of a decal.
bays=[pitch*6.5,pitch*14.5,pitch*16.5]
def affected(o,p):
    v=o.matrix_world@p.center
    x,d=local(row,v.x,v.y)
    return (.089<v.z<2.671 and .034<d<.456 and min(abs(x-c) for c in bays)<2.174)
for k in ['CW-N','W6.M CW-N','W6.F CW-N']:
    o=O.get(k)
    if o:keep(o,lambda p:not affected(o,p))
def east_stair(x):
    # P8's reference annotation, also visible at 05:11, shows the box between the
    # shops, recessed from the facade. Retain the 28 treads, handrails and upper landing.
    o=O['P8 CW stair']
    rows=[];drop=set()
    for p in o.data.polygons:
        v=o.matrix_world@p.center
        t,d=local(row,v.x,v.y)
        if not (d>.689 and t<94.76):continue
        points=[]
        for i in p.vertices:
            pt=o.matrix_world@o.data.vertices[i].co
            s,r=local(row,pt.x,pt.y)
            points.append(row.point(x+1.67-r,s-94.94,pt.z+.028))
        rows.append((o.data.materials[p.material_index].name,points))
        drop.add(p.index)
    assert len(drop)>168
    make(o.name,rows,o,drop,axis=row.axis)
    q=row.box
    q('VStone',x,-.009,.027,4.332,.66,.064)
    for side in (-1,1):
        q('VStone',x+side*1.617,-.059,.091,1.106,.737,2.582)
        q('VPaint',x+side*1.15,-5.174,.069,.128,9.776,7.089)
    q('V umber',x,-10.314,.049,2.35,.171,6.964)
    q('V faded',x,-5.034,7.064,2.2,10.32,.227)
    q('V ink',x,.264,2.572,2.248,.162,.098)
    q('V telecom',x-.596,.465,2.334,.683,.13,.265,'M')
    letters(row,'二楼',x-.596,.544,2.475,.523,.18,'V pale')
    q('V bronze',x+5.631,.435,2.394,4.446,.138,.732)
    letters(row,'超市入口   ENTRANCE',x+5.631,.523,2.759,3.873,.28,'V white')
    q('V teal',x+5.631,.499,2.341,4.446,.122,.058)
    for dx in (-1.12,1.12):
        q('V seal',x+5.631+dx,.386,.094,.051,.073,2.306,'M')
east_stair(bays[2])
def stairwell(x):
    g=row;q=g.box
    w=pitch-1.32
    for sign in (-1,1):
        u=x+sign*(w/2+.027)
        q('VPaint',u,-4.096,.09,.061,8.79,5.309)
        hand=u-sign*.138
        rod(g,'V umber',(hand,.068,1.02),(hand,-6.51,5.06),.037)
        for i in range(6):
            t=i/5
            rod(g,'V ink',(hand,-6.51*t,1.034+4.04*t),(u,-6.51*t,1.034+4.04*t),.023,'M')
    q('V shadow',x,-8.488,.033,w,.11,5.94)
    q('V pale',x,-7.54,4.191,w,1.86,.21)
    q('V faded',x,-4.12,6.713,w,8.711,.169)
    q('VStone',x,.093,-.08,w,.38,.171)
    rise=(4.401-.09)/24
    for j in range(24):
        q('VBoundary',x,-.098-.271*(j+.5),.026,w,.271,.064+(j+1)*rise)
        q('V slate',x,-.125-.271*j,.084+rise*(j+1),w,.054,.009,'M')
    q('V ink',x,.408,2.595,w+.04,.114,.069)
    q('V faded',x,.282,2.681,w-.093,.611,.133)
    for u in (x-2.131,x+2.131):
        q('V pale',u,-.197,.14,.092,.892,2.535)
    q('V teal',x-1.57,-2.82,2.28,.76,.091,.89,'M')
    q('V navy',x+1.471,.374,1.862,1.11,.062,.381,'M')
    letters(g,'上楼',x+1.47,.426,2.056,.731,.224,'V white')
    q('V navy',x-2.07,-.612,1.519,.038,.39,.671,'M')
    for i in range(7):
        q('V pale',x-2.049,-.617,1.591+i*.08,.023,.31,.018,'F')
def lit_bay(x):
    g=row;q=g.box
    w=pitch-1.32
    warm=color('V shop light','efb877',.44).name
    cold=color('V shop tint','856255',.34,.14).name
    n=next(n for n in materials[warm].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    n.inputs['Emission Color'].default_value=(.99,.49,.16,1)
    n.inputs['Emission Strength'].default_value=.48
    q('V umber',x,-2.199,0,w,.19,3.1)
    q('VStone',x,-1.033,.03,w,2.29,.073)
    q('V bronze',x,-1.033,2.714,w,2.29,.127)
    for s in (-1,1):
        q('V cherry',x+s*(w/2-.056),-1.059,.078,.124,2.28,2.816)
        q('V umber',x+s*(w/2-.056),.11,.092,.076,.159,2.519)
        q(cold,x+s*1.469,.066,.098,1.23,.061,2.247)
        q('V bronze',x+s*.818,.225,.093,.049,.132,2.389)
        q(warm,x+s*.943,-1.302,2.63,1.801,.265,.054,'M')
    q('V warm',x,-1.713,.093,3.44,.63,.946)
    green=color('V light strip','63cf84').name
    bs=next(n for n in materials[green].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Emission Color'].default_value=(.02,.43,.07,1)
    bs.inputs['Emission Strength'].default_value=1.24
    q(green,x,.528,2.326,w,.053,.049,'M')
    for i in range(8):
        q(warm,x-1.7+.48*i,-2.043,1.497,.425,.106,.655,'M')
    # One leaf standing open. The flight hull can enter the alcove.
    a=g.point(x-.794,.134,0)
    leaf=Front(a[0],a[1],-75.1)
    for u in (0,1.071):
        leaf.box('V ink',u,0,.11,.052,.078,2.35)
    for h in (.11,1.09,2.389):leaf.box('V ink',.538,0,h,1.121,.075,.056)
    for tier,rr in leaf.rows.items():g.rows[tier].extend(rr)
    q('V umber',x,.24,2.385,w,.189,.306)
    q('V shadow',x+1.775,.641,.095,.403,.12,1.169,'M')
    q('V warm',x+1.775,.713,.577,.326,.057,.524,'M')
stairwell(bays[0])
lit_bay(bays[1])
save(row,'CW reveals')
# Low curved covers between W17 windows, steel ribs and grey block cladding.
rust=color('V roof oxide','9c7564',.67).name
for a,b in [(24.38,30.77),(56.29,62.19),(124.25,137.15)]:
    # Keep face clear of the lower edges and the transverse dorm entrance.
    d=-5.636 if b<100 else -5.38
    width=2.241 if b<100 else 2.138
    g=shop
    q=g.box
    q('VBlock',(a+b)*.5,d,-.067,b-a,width,1.728)
    def point(x,t):
        return (x,d+.5*(width+.18)*cos(t),1.654+.496*sin(t))
    for j in range(16):
        t=j*pi/16;u=t+pi/16
        g.face(rust,[point(a,t),point(b,t),point(b,u),point(a,u)])
        for x in (a,b):
            g.face('V slate',[point(x,t),point(x,u),(x,d,1.62)])
        for k in range(1,ceil((b-a)/.861)):
            x=a+.86*k
            rod(g,'V faded',point(x,t),point(x,u),.014,'F',4)
    for side in [-1,1]:
        q('V slate',(a+b)*.5,d+side*width*.5,1.627,b-a,.097,.077,'M')
# Worn paving at the laundry strip and lamp heads facing the lane.
for t,d in [(6.2,-4.06),(31.56,-3.42),(67.47,-3.22)]:
    q=shop.box
    q('V faded',t,d,-.09,.106,.136,4.36)
    q('V white',t,d,-.04,.127,.156,1.608,'M')
    q('V slate',t,d+.487,4.192,.164,1.102,.082)
    q('V pale',t,d+.6,4.163,.121,.699,.031,'M')
save(shop,'CW curved covers')

