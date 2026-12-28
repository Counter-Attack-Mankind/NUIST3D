"""South elevation of Shangxian. A96.4–106.0, thirty frames/s. Local X east, Y north."""
from kit import *
from letter import words
from applyplan import insert
from pool_detail import place
from tower import dome
from sx_lawn import lawn
BAY=3.384
X=9.612
F=-8.91
def windows(q,d):
    # Twelve bays, a three-bay inset and six more bays. A105 shows independent dark sashes under a transom.
    for i in range(22):
        x=X+(i-13.5)*BAY
        if i in [13,14]:continue
        q.box(x,F-.513,-.061,.261 if i not in [0,21]else .551,1.198,29.979,'quartz')
        if i in [12,15,21]:continue
        x+=BAY*.5
        for j in range(8):
            z=1.835+j*3.675
            q.box(x,F-.11,z-.099,3.102,.419,1.31,'quartz')
            q.box(x,F-.211,z+1.304,3.153,.633,.77,'quartz')
            for off in [1.14,1.942]:
                d.box(x,F-.623,z+off,3.138,1.094 if off<1.2 else .71,.095,'tile')
            for k in range(3):
                a=x+(k-1)*.791
                shade='pane' if (i+j*3+k)%6 else 'coolglass'
                if j in [2,3,5] and (2*i+k)%7:shade='shade'
                if (i+3*k+5*j)%13==2:shade='frost'
                mover=(k==2 and ((3*i+j*5)%11==3 or i+j*4==19))
                d.box(a,F-.554,z+1.314,.779,.081,.582,'frost' if j>=5 else 'aqua')
                if mover:
                    n=len(d.v)
                    d.box(.383,0,z,.769,.067,1.094,shade)
                    for dx in [0,.742]:d.box(dx,-.064,z,.072,.068,1.081,'graphite')
                    d.rotate(n,-36,a-.388,F-.513)
                else:d.box(a,F-.385,z,.767,.086,1.099,shade)
            for off in [-1.192,-.582,.583,1.193]:d.box(x+off,F-.457,z,.091,.065,1.121,'ink')
            for off in [-1.19,-.381,.38,1.19]:d.box(x+off,F-.616,z+1.329,.067,.051,.551,'ink')
            d.box(x,F-.406,z-.027,2.467,.157,.071,'ink')
            d.box(x,F-.442,z+1.08,2.464,.132,.057,'ink')
            if j==0 and i in [0,2,3,6,9,17,20]:
                d.box(x,F-.507,z+.36,.263,.012,.367,'ivory')
def centre(q,d):
    y=-10.497
    q.box(X,-9.343,4.224,10.198,2.091,25.784,'shell')
    for s in [-1,1]:
        q.box(X+s*5.064,y+.266,4.415,.322,.788,25.701,'chalk')
        q.box(X+s*5.112,y+.126,-.051,.414,.42,4.539,'pearl')
    for j in range(7):
        z=5.243+3.686*j
        for x in (X-BAY,X,X+BAY):
            d.box(x,y+.044,z,3.066,.191,2.141,'sxglass' if j>1 else 'pine glass')
            for dx in [-1.509,-.512,.512,1.509]:
                d.box(x+dx,y-.077,z,.046,.069,2.124,'graphite')
            for h in [0,1.291,2.114]:d.box(x,y-.073,z+h,3.075,.088,.042,'graphite')
            if j in (1,2,3):
                d.box(x,y-.094,z+.887,2.987,.046,.024,'rail')
        q.box(X,y+.129,z-.732,9.974,.392,.733,'travertine')
        q.box(X,y+.173,z+2.146,9.937,.523,.776,'warm')
        q.box(X,y+.043,z-.781,9.875,.657,.102,'tile')
    q.box(X,-9.984,29.981,11.184,3.071,1.851,'satin')
    q.box(X,-10.173,31.789,11.214,2.809,.218,'tile')
    q.box(X,-5.289,31.65,10.885,11.89,1.984,'coolglass')
    q.loft(rect(X,-5.271,11.511,12.425),rect(X,-5.271,10.881,11.84),33.559,1.826,'satin')
    for i in range(17):d.box(X+(i-8)*.672,-11.272,32.008,.067,.119,1.57,'graphite')
    for i in [0,2,3,7,11,12,15]:d.box(X+(i-7.5)*.672,-11.241,32.013,.589,.048,1.512,'frost')
def entry(site,q,d):
    # Six treads above the short granite apron. An unstepped strip reaches the lower service entry on either side.
    h=.038;w=5.218
    path=[(-15.196,-.12)]
    for i in range(6):
        y=-15.196+i*.365
        if i:path.append((y,h))
        h+=.147
        path.append((y,h))
        d.box(X,y-.008,h-.039,2*w,.031,.026,'tile')
    path.extend([(-8.778,h),(-8.778,-.119)])
    q.panel([(X-w,y,z)for y,z in path],(2*w,0,0),'dressed')
    for sign in [-1,1]:
        x=X+w*sign
        q.panel([(x,y,z)for y,z in [(-15.197,-.146),(-15.197,.182),(-13.152,1.222),(-8.736,1.222),(-8.736,-.147)]],(sign*.341,0,0),'paving')
        d.box(X+sign*5.02,-10.168,h,.556,1.047,3.642,'warm')
        d.box(X+sign*1.607,-9.372,h,.356,.429,3.613,'quartz')
    q.box(X,-9.001,h,10.006,.386,3.59,'shade')
    for i in range(-6,7):
        d.box(X+.8*i,-9.216,h,.057,.152,3.134,'coated')
        if i%2:
            for sign in [-1,1]:d.round(X+.8*i+sign*.116,-9.381,h+.841,.018,.729,'satin')
    for z in [h+.296,h+2.658,h+3.041]:
        d.box(X,-9.243,z,9.77,.102,.071,'rail')
    q.box(X,-10.926,4.116,12.345,4.716,.663,'travertine')
    q.box(X,-10.956,4.735,12.292,4.69,.206,'shell')
    q.box(X,-13.228,4.917,12.369,.243,.196,'tile')
    q.box(X,-11.938,4.922,10.747,2.207,.097,'grass')
    for i in range(3):
        place(site,'Tevy · hazel-shrub','D10 · 尚贤楼挑檐绿植',X+(i-1)*3.106,-12.489,4.996,i*39,[.648,.595,.647])
    for s in [-1,1]:
        d.rail([(X+6.059*s,-9.071,4.942),(X+6.059*s,-13.225,4.942),(X,-13.225,4.942)],.678,1.584,.024,'rail',2)
    title=Parts()
    words(title,'尚贤楼',X,-13.326,4.521,.427,.612,'gold',font='STXINGKA.TTF')
    title.create(site,solid=False,replace='楼名 · 尚贤楼')
def back(q,d):
    # Back edge of the old footprint is slightly oblique.
    for a,b1,count in [((34.615,-8.91),(35.08,10.205),5),((35.08,10.205),(-36.75,7.49),20),((-36.75,7.49),(-36.57,-8.91),4)]:
        a=np.array(a);b1=np.array(b1)
        theta=degrees(atan2(*(b1-a)[::-1]))
        step=dist(a,b1)/count
        for i in range(count):
            u=a+(b1-a)*(i+.5)/count
            start=len(d.v)
            d.box(step*.5,-.304,.265,.313,.677,29.51,'quartz')
            for j in range(8):
                h=1.821+3.675*j
                d.box(0,-.067,h,2.41,.16,1.991,'pane'if j<5 else 'coolglass')
                d.box(0,-.187,h+1.11,step-.35,.373,.134,'tile')
                for x in [-.567,.567]:
                    d.box(x,-.198,h,.072,.111,2.002,'graphite')
            d.rotate(start,theta,*u)
def roof(q,d):
    # Slim rectangular shaft, two observation levels, guardrail and small radome.
    x=X;y=.21
    q.box(x,y,31.243,3.973,4.899,5.457,'satin')
    q.box(x,y,36.652,4.426,5.17,.298,'rail')
    q.box(x,y,36.91,2.681,2.945,8.719,'alu')
    q.box(x,y,45.458,4.463,4.746,1.259,'rail')
    q.box(x,y,46.7,4.427,4.649,1.431,'coolglass')
    q.box(x,y,48.131,4.914,5.069,.248,'graphite')
    q.box(x,y,48.346,4.671,4.779,.852,'satin')
    q.box(x,y,49.189,4.218,4.128,.991,'pane')
    q.box(x,y,50.18,4.327,4.269,.388,'satin')
    q.loft(rect(x,y,4.52,4.38),rect(x,y,6.45,6.234),50.558,.758,'satin')
    q.box(x,y,51.313,6.526,6.303,.235,'silver')
    q.round(x,y,51.51,1.285,.523,'rail',1.104,24)
    r=Parts()
    dome(r,51.964,1.524,1.038,n=36,rows=23)
    q.join(r,x,y)
    for i in range(4):
        part=Parts()
        for w in [-1.92,-.893,0,.893,1.92]:
            part.box(w,-2.328,46.688,.093,.171,1.46,'graphite')
            part.box(w,-2.069,49.179,.121,.124,1.02,'rail')
        part.rail([(-3.046,-3.05,51.523),(3.02,-3.05,51.523)],.964,1.38,.033,'rail',2)
        part.round(-3.079,-3.07,51.483,.053,5.079,'graphite',.028,7)
        d.join(part,x,y,0,90*i)
    q.beam((x-3.81,y-3.42,49.156),(x-2.364,y-2.086,49.761),.134,'coated')
    q.round(x-3.804,y-3.436,49.162,.042,4.817,'graphite',n=8)
    for i,j,w,h in [(-21.11,-2.51,3.744,1.124),(-12.535,3.985,6.98,1.404),(0,3,6.578,1.391),(29.22,1.61,1.19,1.178)]:
        q.box(i,j,31.221,w,3.95,h,'shell')
        q.box(i,j,31.211+h,w+.239,4.16,.138,'tile')
    for i in [0,1]:q.round(-34.001+i*1.026,2.673,31.21,.451,3.74-.5*i,'silver',n=12)
    k=len(d.v)
    d.round(0,0,0,.139,.512,'rail',1.683,n=16)
    d.round(0,0,.51,1.703,.137,'frame',n=16)
    for i in range(7):d.box(0,(i-3)*.392,.634,2*np.sqrt(2.8-((i-3)*.392)**2),.043,.066,'rail')
    a=Matrix.Rotation(radians(-52),3,'Z')@Matrix.Rotation(radians(47),3,'X')
    d.v[k:]=[tuple(a@Vector(p)+Vector((24,-6,32.011)))for p in d.v[k:]]
    q.round(24,-6,31.21,.081,.862,'coated',n=8)
def run():
    s=Site('W862952687','a96.4–106.0 / NUIST 121097 · 尚贤楼南广场')
    finish_material('sxglass','445860',.204,.388)
    finish_material('pine glass','334545',.252,.211)
    insert(s,'sx')
    q,d=Parts(),Parts()
    q.prism([(-36.57,F),(34.615,F),(35.08,10.205),(-36.75,7.49)],-.125,31.353,'quartz',top='aggregate')
    q.box(-.936,F-.328,29.876,71.997,1.983,1.632,'satin')
    q.box(-.936,F-.353,31.495,72.136,2.062,.182,'rail')
    windows(q,d)
    centre(q,d)
    entry(s,q,d)
    back(q,d)
    roof(q,d)
    q.create(s)
    d.create(s,'尚贤楼 · 双层外窗、遮阳板及设备',False)
    lawn(s)

