"""Qiming south, Changwang north and west, Beichen porch and 1960 east entry."""
from kit import *
from letter import words
def dish(q,d,x,y,z,size,angle,tilt):
    # Thin parabolic receiving surface. All angles in degrees.
    c=Parts()
    c.round(0,0,-.324,.156,.296,'rail',.371,12)
    n=24
    for i in range(4):
        r1=.04+i*.24
        r2=r1+.24
        for sign in [-1,1]:
            start=len(c.v)
            for r in (r1,r2):
                c.v.extend((u,v,.22*r*r+.013*sign)for u,v in arc(0,0,r,0,360,n)[:-1])
            for j in range(n):
                a=start+j;b=start+(j+1)%n
                c.face((a,a+n,b+n,b)if sign>0 else (b,b+n,a+n,a),'radome')
            if i==3 and sign==1:
                for j in range(n):
                    a=start+n+j;b=start+n+(j+1)%n
                    c.face((a,a-2*n,b-2*n,b),'radome')
    for a,b in arc(0,0,.95,0,360,3)[:-1]:
        c.line((a,b,.201),(0,0,.749),.012,'rail',5)
    c.round(0,0,.679,.052,.172,'joint',n=8)
    rot=Matrix.Rotation(radians(angle),3,'Z')@Matrix.Rotation(radians(tilt),3,'X')
    c.v=[tuple(size*(rot@Vector(p)))for p in c.v]
    d.join(c,x,y,z+size)
    q.round(x,y,z-.102,.106,size+.241,'coated',n=9)
    for u in [-.42,.42]:d.beam((x+u,y,z),(x,y,z+.71*size),.061,'rail')
def qiming(site):
    s=Site('W1114839563','a121–135 / w301–307 / 启明楼',site.p[:2],site.angle)
    q,d=Parts(),Parts()
    # The historical mapped projection is on the north. Keep it and add the glazed stair visible on the south.
    q.prism([(-36.06,31.249),(21.56,31.249),(21.54,45.79),(5.31,45.79),(5.3,48.61),(-5.97,48.61),(-5.97,45.89),(-36.09,45.89)],-.129,16.012,'pearl',top='aggregate')
    q.box(-7.25,31.091,15.654,57.869,.622,.442,'rail')
    q.box(-7.25,31.056,15.984,57.923,.757,.238,'coated')
    q.box(-7.25,45.716,15.64,57.65,.362,.496,'rail')
    for x in [-35.956,21.45]:
        q.box(x,38.476,15.611,.313,14.762,.526,'rail')
    for a,b,n in [(-36.04,-3.414,9),(9.254,21.541,4)]:
        h=(b-a)/n
        for i in range(n):
            x=a+h*(i+.5)
            for j in range(4):
                z=1.451+j*3.574
                d.box(x,31.203,z,2.075,.175,1.841,'pane' if (i+j)%4 else 'shade')
                for dx in [-.935,-.321,.323,.935]:
                    d.box(x+dx,31.076,z,.065,.089,1.839,'graphite')
                d.box(x,31.079,z-.058,2.223,.395,.107,'chalk')
                d.box(x,31.066,z+1.49,1.939,.093,.078,'graphite')
        for j in range(4):
            q.box((a+b)/2,31.061,.026+j*3.574,b-a,.401,1.367,'pearl')
            q.box((a+b)/2,31.116,3.302+j*3.574,b-a,.326,.336,'warm')
    for x in np.arange(-34.119,21,3.512):
        for j in range(4):
            y=48.61 if -6<x<5.3 else 45.85
            d.box(x,y,1.331+j*3.574,2.174,.115,2.226,'blue')
            d.box(x,y+.077,1.302+j*3.574,.095,.162,2.237,'rail')
    for x in [-36.087,21.544]:
        for j in range(4):
            for t in range(3):
                d.box(x,34.21+t*3.941,1.333+j*3.574,.11,1.718,2.207,'pane')
    mid=2.891
    q.box(mid,33.179,0,12.357,6.99,19.708,'chalk panels')
    q.box(mid,33.194,19.692,12.935,7.626,.243,'tile')
    q.box(mid,33.159,19.898,12.731,7.404,.121,'coated')
    q.box(mid,33.099,20.004,11.954,6.86,.077,'aggregate')
    for i in range(5):
        z=.406+i*3.567
        d.box(mid-3.967,29.582,z+1.984,1.251,.241,.922,'shade')
        d.box(mid-3.967,29.429,z+1.912,1.469,.383,.079,'silver')
        q.box(mid+1.428,29.57,z,7.119,.346,3.591,'shade')
        for j in range(6):
            x=mid+1.428+(j-2.5)*1.124
            d.box(x,29.381,z+.23,1.109,.095,1.157,'aqua' if i>1 else 'blue')
            d.box(x+.551,29.297,z+.041,.053,.116,3.547,'graphite')
            if j in (1,4)and i:
                start=len(d.v)
                d.box(0,0,-1.425,1.079,.081,1.449,'blue')
                for k in [-.509,.509]:d.box(k,-.038,-1.439,.047,.065,1.446,'rail')
                mat=Matrix.Rotation(radians(-17),3,'X')
                d.v[start:]=[tuple(mat@Vector(p)+Vector((x,29.327,z+3.369)))for p in d.v[start:]]
        for k in [0,1.388,3.532]:d.box(mid+1.428,29.279,z+k,7.038,.142,.069,'graphite')
    for x in [-2.732,1.031,8.17]:
        q.box(x,28.746,.021,.485,2.246,3.534,'warm')
    for i in range(3):
        q.box(2.786,28.442+i*.294,.037,10.771,.296,.143*(i+1),'paving')
    q.box(2.786,29.304,.043,10.68,.899,.409,'dressed')
    q.box(2.86,28.877,3.355,12.744,2.376,.656,'coated')
    q.box(2.842,28.939,3.994,12.786,2.383,.16,'tile')
    for i in range(7):
        d.box(1.42+i*.949,29.278,.439,.077,.166,2.747,'rail')
    # Metal stairs to the small roof and a second, lower dish.
    for y in [30.494,31.495]:
        q.beam((-7.131,y,15.798),(-3.095,y,20.021),.118,'rail')
        d.beam((-7.131,y,16.722),(-3.095,y,20.938),.063,'rail')
    for i in range(18):d.box(-7.05+i*.219,30.982,15.983+i*.23,.259,1.085,.074,'rail')
    dish(q,d,3.112,32.872,20.041,1.729,-48,68)
    dish(q,d,-17.148,34.792,15.842,1.554,-13,49)
    q.round(-4.101,31.87,15.862,.079,7.779,'graphite',n=7)
    for x in [-4.318,-4.101,-3.884]:d.round(x,31.87,21.577,.037,.926,'satin',n=6)
    q.create(s);d.create(s,'启明楼 · 窗扇和屋面接收设备',False)
def trim(s,inside):
    o=OLD[s.key]
    bm=bmesh.new();bm.from_mesh(o.data)
    tr=s.matrix().inverted()@o.matrix_world
    parts=[p for p in bm.faces if inside(*(tr@p.calc_center_median()))]
    print('Replaced facade',s.key,len(parts))
    bmesh.ops.delete(bm,geom=parts,context='FACES')
    bm.to_mesh(o.data);bm.free()
    mark(o,s.key,s.ref)
def ac(d,x,y,z):
    d.box(x,y,z,.946,.406,.649,'frame')
    d.line((x-.11,y-.206,z+.311),(x-.11,y-.238,z+.311),.259,'joint',10)
    for j in range(4):
        d.box(x-.11,y-.243,z+.132+j*.109,.368,.025,.022,'rail')
    for u in [-.319,.321]:d.box(x+u,y,z-.083,.082,.544,.091,'graphite')
def beichen(site):
    s=Site('W862959350','w279–285 / 北辰楼南门',site.p[:2],site.angle)
    trim(s,lambda x,y,z:84<x<105 and y<12.46 and z<6.38)
    q,d=Parts(),Parts()
    x=94.12
    q.box(x,12.391,.058,11.062,.732,4.014,'shade')
    for a in np.arange(-4.74,5,.947):
        d.box(x+a,11.961,.819,.084,.157,3.244,'rail')
    for j in [0,1,2,3,4]:
        y=6.033+j*.391
        q.box(x,y,.017,18.817,.392,.153*(j+1),'dressed')
    q.box(x,10.065,.017,18.731,4.555,.765,'pearl')
    for sign in [-1,1]:
        for u in [4.832,9.047]:q.box(x+u*sign,9.27,.711,.728,1.338,6.034,'clay')
        q.box(x+sign*6.867,9.234,5.024,4.241,.971,1.642,'clay')
        for j in range(9):
            d.box(x+sign*(5.384+j*.362),9.188,4.537,.121,.31,.539,'bronze')
        for h in [4.491,4.808]:d.box(x+sign*6.86,9.187,h,3.712,.313,.093,'bronze')
        q.box(x+sign*9.21,7.997,.019,.378,4.226,.274,'tile')
    for i in range(24):
        a=i*pi/24;b=(i+1)*pi/24
        edge=lambda u,r:(x+r*cos(u),9.591-r*.298*sin(u))
        q.prism([edge(a,4.61),edge(b,4.61),(x+4.61*cos(b),11.859),(x+4.61*cos(a),11.859)],4.692,1.282,'clay')
        q.prism([edge(a,4.697),edge(b,4.697),edge(b,4.257),edge(a,4.257)],5.968,.099,'tile')
        d.box(x+4.637*cos(a),9.519-1.13*sin(a),4.192,.079,.151,.546,'bronze')
    for i,c in enumerate('北辰楼'):
        a=(i-1)*.339
        words(d,c,x+4.61*sin(a),9.54-1.402*cos(a),5.368,.756,.727,'gold',theta=degrees(a)*.29,font='STXINGKA.TTF')
    for i in range(5):
        for j in range(3):
            ac(d,85.497+i*4.288,12.197,8.274+j*3.78)
    q.create(s,'北辰楼 · 弧形门楣、双柱和南阶')
    d.create(s,'北辰楼 · 题字与空调',False)
def north(site):
    s=Site('W1114839561','w290–303 / 长望楼北翼',site.p[:2],site.angle)
    q,d=Parts(),Parts()
    # Reuse the existing east entrance, name, body, rear wing and roof.
    q.box(41.185,-15.019,-.086,30.401,.979,19.514,'porcelain')
    q.box(56.432,-25.707,.013,.58,21.551,19.449,'porcelain')
    for j in range(5):
        for i,x in enumerate([28.096,31.787,35.187,38.53,41.973,44.987,47.687,50.61,53.662]):
            if i in (1,2) and j==0:continue
            z=1.081+j*3.736
            w=1.257 if i in (0,8) else 2.029
            d.box(x,-14.531,z,w,.122,1.951,'pane'if i%3 else 'frost')
            for u in [-.497,.001,.497]:d.box(x+w*u,-14.462,z,.071,.064,1.963,'rail')
            d.box(x,-14.447,z+1.516,w,.083,.059,'rail')
            if j==1:
                for off in np.linspace(-w/2,w/2,11):d.box(x+off,-14.396,z,.025,.029,1.921,'satin')
            if j>=2 and (i+j)%4 in (1,2):
                k=len(d.v)
                ac(d,0,0,0)
                d.rotate(k,180,x+1.135,-14.123,z-.673)
        q.box(41.24,-14.501,j*3.736+.152,30.453,.173,.544,'alu')
        q.box(56.681,-25.039,j*3.736+.152,.286,21.218,.537,'alu')
        for i in range(5):
            d.box(56.738,-17.036-i*3.755,1.081+j*3.736,.171,2.024,2.045,'pane')
            d.box(56.816,-17.036-i*3.755,1.081+j*3.736,.098,.068,2.036,'frame')
    for x in [28.421,37.466,44.749,53.366]:
        d.round(x,-14.327,.226,.084,19.15,'frame',n=7)
        for j in range(5):d.round(x,-14.327,1.842+j*3.736,.103,.142,'rail',n=7)
    q.box(41.187,-15.011,19.366,33.527,3.082,1.053,'pearl')
    q.line((24.82,-13.461,19.919),(57.883,-13.461,19.919),.515,'pearl',18)
    q.line((57.912,-13.427,19.928),(57.912,-35.672,19.928),.518,'pearl',18)
    q.box(57.051,-24.624,19.308,1.901,22.184,1.103,'pearl')
    q.box(32.641,-14.175,.098,4.754,.784,3.594,'pane')
    for x in [30.64,31.624,32.635,33.651,34.698]:
        d.box(x,-13.711,.106,.113,.127,3.459,'rail')
    for x in [29.471,35.645]:
        q.box(x,-12.057,.051,.178,.174,3.765,'graphite')
        d.beam((x,-12.144,3.047),(x,-11.229,3.7),.084,'graphite')
    q.box(32.58,-12.93,3.601,7.011,3.882,.318,'alu')
    # West-facing windows along the straight stretch opposite 1960.
    q.box(14.205,-73.186,.013,.566,50.983,19.491,'porcelain')
    for i in range(12):
        y=-50.126-i*4.184
        d.box(13.913,y,.199,.191,1.22,3.517,'pane')
        d.box(13.763,y,1.61,.153,1.229,.082,'tile')
        for j in range(4):
            z=4.377+j*3.649
            d.box(13.879,y,z,.136,3.976,2.628,'green pane')
            for k in range(4):d.box(13.795,y+(k-1.5)*1.012,z,.092,.06,2.633,'chalk')
            d.box(13.772,y,z+1.859,.123,3.966,.068,'silver')
            if (i+j)%3:continue
            st=len(d.v)
            ac(d,0,0,0)
            d.rotate(st,-90,13.584,y,z-.78)
    q.create(s,'长望楼 · 北檐、侧门和西墙')
    d.create(s,'长望楼 · 窗格和管线',False)



def faculty(site):
    s=Site('W862952698','w324–337 / 教工餐厅朝东立面',site.p[:2],site.angle)
    q,d=Parts(),Parts()
    # Viewing from east: the study block stands beyond the diagonal zebra crossing.
    q.box(-3.091,-80.025,.017,.813,43.588,9.121,'canteen')
    q.box(-2.641,-78.653,4.292,.773,39.837,4.776,'canteen')
    for i in range(11):
        y=-60.72-i*3.449
        d.box(-2.222,y,5.152,.159,2.611,3.413,'pane' if i%3 else 'green pane')
        d.box(-2.121,y,5.197,.212,.132,3.454,'bronze')
        d.box(-2.136,y,7.991,.121,2.577,.114,'coated')
        d.box(-2.128,y,5.117,.135,2.583,.127,'clay')
        if i%3==0:q.box(-2.211,y-1.692,.051,1.128,.634,9.104,'canteen')
    q.box(-2.117,-78.794,8.924,1.286,39.71,.32,'coated')
    q.box(-2.141,-78.706,4.356,1.317,39.794,.228,'bronze')
    d.box(-2.681,-62.449,2.308,.162,6.179,.911,'ink')
    for i in range(7):d.box(-2.564,-59.582-i*.917,2.313,.146,.066,.903,'tile')
    for a,b in [(-84.279,-81.19),(-79.231,-74.827),(-71.92,-68.571)]:
        d.box(-2.698,(a+b)/2,.118,.124,b-a,3.832,'pane')
        for y in np.linspace(a,b,5):d.box(-2.581,y,.118,.139,.081,3.832,'bronze')
    # Four steps, one narrower sloping strip, central handrail, return inscription.
    y=-94.053
    q.box(-2.646,y,.562,.363,5.976,3.831,'shade')
    for i in range(4):
        q.box(-.149-i*.336,y,.017,.336,5.384,.156*(i+1),'dressed')
    q.box(-1.953,y,.017,1.619,5.38,.624,'dressed')
    for j in [-1,1]:
        q.box(-1.359,y+2.922*j,.05,2.933,.46,4.781,'canteen')
        d.rail([(-.059,y+2.553*j,.191),(-1.248,y+2.553*j,.64),(-2.357,y+2.553*j,.64)],.888,1.48,.03,'satin',2)
        d.box(-2.374,y+1.1*j,.633,.095,.062,3.582,'rail')
    d.rail([(-.08,y,.185),(-1.179,y,.637),(-2.232,y,.637)],.892,1.462,.033,'satin',2)
    q.box(-1.249,y,4.384,3.061,6.66,.464,'canteen')
    d.box(-1.369,y-2.658,2.58,2.37,.071,.291,'clay')
    words(d,'1960餐厅',-1.398,y-2.615,2.736,.198,.213,'ivory',180)
    words(d,'办好食堂',-1.967,y-2.615,1.93,.142,.184,'bronze',180)
    d.round(-1.117,y-1.724,3.945,.116,.483,'gold',n=8)
    d.round(-1.117,y-1.724,3.741,.182,.178,'redcloth',.306,12)
    d.round(-1.117,y-1.724,3.919,.306,.181,'redcloth',.176,12)
    for j in range(6):
        d.box(-2.663,-98.822+.226*j,1.79,.124,.057,1.678,'coated')
        d.box(-2.652,-98.266,1.832+j*.316,.154,1.416,.038,'coated')
    q.create(s,'1960餐厅 · 东门台阶与临街砖墙')
    d.create(s,'1960餐厅 · 格窗与门牌',False)

