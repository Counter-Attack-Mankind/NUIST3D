from kit import *
from applyplan import insert
from letter import words
from pool_detail import place
def shop(s):
    q=Parts();d=Parts()
    A=(-9.2448,7.171);B=(43.714,58.314);C=(60.598,51.039)
    # Original rear corners. A return along the stair leads into the service lane.
    tail=[(11.264,-.248),(13.18,2.775),C,B,A]
    q.prism([(0,0),(7.744,0),(7.744,8.37),(11.06,8.37),(11.06,-.248),*tail],3.44,3.118,'kiln')
    q.prism([(0,0),(7.744,0),(7.744,-.248),*tail],6.558,8.492,'kiln',top='aggregate')
    q.prism([A,(-.09,.069),(.86,.069),(.86,2.66),(5.38,2.66),(5.38,6.42),(7.86,6.42),(7.86,8.26),(11.04,8.26),(11.04,-.22),*tail[1:-1]],-.136,3.576,'kiln')
    q.prism([(-8.81,6.05),(-.38,-.12),(7.82,-.12),(11.27,-.32),(11.27,8.32),(-8.81,8.32)],.042,.172,'dressed')
    q.box(3.9,1.24,3.346,7.86,2.77,.102,'pearl')
    q.box(7.52,1.146,.18,.435,2.372,3.246,'pearl')
    q.box(6.34,6.392,.18,2.016,.118,3.263,'shade')
    q.box(6.386,3.2,3.41,1.98,6.29,.08,'shell')
    for x in (5.4,7.724):q.box(x,4.42,.18,.131,4.051,3.26,'plaster')
    # Two lower runs and a recessed intermediate landing.
    for j in range(22):
        q.box(9.436,.054+.309*j,.207,2.965,.309,.166*(j+1),'dressed')
        d.box(9.436,-.071+.309*j,.357+j*.166,2.94,.059,.02,'joint')
    q.box(9.436,7.558,3.748,2.97,1.614,.111,'dressed')
    q.box(9.42,8.268,3.417,3.24,.182,3.163,'shade')
    # The recess extends above the first-floor lintel, cut away the backing with a separate opening below.
    for x in [8.02,10.85]:d.rail([(x,-.05,.328),(x,5.72,3.422)],.937,1.234,.031,'rail',3)
    q.box(3.873,-.084,3.436,7.803,.226,1.398,'jd')
    for z in [3.49,3.62,4.761]:d.box(3.87,-.205,z,7.82,.032,.035,'chalk')
    words(d,'京东便利店',3.676,-.249,4.177,.66,.74,'chalk')
    d.box(1.567,-.216,3.858,.023,.025,.719,'chalk')
    words(d,'京东',1.112,-.237,3.867,.147,.189,'chalk')
    d.round(1.139,-.242,4.086,.132,.296,'chalk',.222,10)
    d.box(6.422,-.224,3.956,1.148,.061,.441,'chalk')
    d.box(6.422,-.259,4.163,1.089,.017,.204,'jd')
    words(d,'南京信息工程大学店',6.422,-.273,4.274,.092,.114,'chalk')
    words(d,'JS0110173',6.421,-.273,4.055,.119,.112,'graphite')
    d.box(9.555,-.332,3.421,3.594,.193,1.226,'jd dark')
    words(d,'锦和美食广场',9.532,-.442,3.968,.411,.54,'chalk',font='simkai.ttf')
    d.box(9.555,-.331,4.652,3.594,.174,1.39,'dish')
    words(d,'中信大',9.42,-.429,5.611,.256,.293,'chalk')
    words(d,'直上三楼',9.555,-.429,5.026,.211,.268,'chalk')
    # Backlit third storey. One pane per bay, no image-based signs.
    q.box(3.908,-.064,4.869,6.71,.162,8.29,'pane')
    for j in range(9):
        x=.54+j*.843
        d.box(x,-.204,4.807,.091,.181,8.318,'graphite')
        if j<8:
            for i,(bottom,h) in enumerate([(4.872,2.17),(7.081,.94),(8.108,1.928),(10.144,1.964),(12.216,.89)]):
                d.box(x+.422,-.149,bottom,.786,.032,h,('aqua','blue','frost','blue','pane')[(j*7+i+3*j*i)%5])
    for z in [4.89,7.044,8.052,10.071,12.157,13.109]:d.box(3.909,-.206,z,6.849,.169,.099,'graphite')
    q.box(3.853,-.147,13.169,7.748,.428,2.085,'pearl')
    words(d,'有町',3.95,-.404,14.263,.787,2.17,'graphite',font='simkai.ttf')
    # Glass doors with steel rails, transom, rubber mat and linear ceiling lights.
    q.box(3.107,2.61,.204,4.605,.176,3.246,'graphite')
    for j in range(8):
        x=1.107+j*.567
        d.box(x,2.507,.303,.538,.071,2.259,('pane','aqua','shade','blue')[j%4])
        d.box(x,2.504,2.618,.544,.065,.596,'pane')
        d.box(x,2.452,1.256,.538,.022,.037,'jd dark')
        d.box(x-.269,2.46,.23,.023,.045,3.09,'rail')
    for x in [2.46,2.61,3.605,3.748]:d.line((x,2.389,.718),(x,2.389,1.756),.024,'rail')
    for x in [1.57,3.921,5.92]:
        for y in [.53,1.498]:d.box(x,y,3.295,.758,.077,.059,'silver')
    d.box(3.149,2.093,.218,1.959,.788,.014,'jd dark')
    d.box(1.12,2.032,.238,1.256,.512,.808,'bronze')
    for z in [.305,.645,1.032]:d.box(1.12,1.995,z,1.337,.553,.047,'frame')
    for (u,v),(x,y) in [(A,(0,0)),(B,A),(C,B),((13.18,2.775),C)]:
        length=hypot(u-x,v-y)
        side=Parts()
        if (u,v)==A:
            side.box(7.07,-.261,5.329,8.527,.526,4.586,'dark')
            side.box(7.07,-.552,5.496,8.296,.074,4.297,'graphite')
            side.box(4.787,-.188,3.52,7.91,.38,1.427,'pearl')
            side.box(3.163,-.39,3.761,1.22,.087,.865,'gold')
            for z in [1.212,2.12]:side.box(9.932,-.045,z,1.686,.199,.786,'pane')
            for z in [.962,2.08,2.906]:side.box(9.93,-.16,z,1.843,.197,.094,'porcelain')
            for X in [9.05,10.8]:side.box(X,-.168,1.016,.102,.16,1.92,'pearl')
            for X,Z,W,H in [(1.54,5.31,1.308,7.839),(9.109,10.328,3.854,2.741)]:
                side.box(X,-.123,Z,W,.261,H,'silver')
                side.box(X,-.294,Z+.112,W-.17,.122,H-.235,'blue')
                for dx in [-.175,.175]:side.box(X+dx*W,-.37,Z,.064,.073,H,'frame')
                side.box(X,-.375,Z+H*.71,W,.076,.062,'frame')
        else:
            n=max(1,int(length/4.87))
            for j in range(n):
                X=(j+.5)*length/n
                for z in [1.05,5.634,10.297]:
                    side.box(X,-.054,z,2.943,.125,2.821,'shell')
                    side.box(X,-.151,z+.095,2.767,.087,2.598,'blue')
                    side.box(X,-.224,z,.096,.081,2.795,'frame')
                    side.box(X,-.207,z+1.941,2.864,.083,.096,'frame')
        d.join(side,u,v,0,degrees(atan2(y-v,x-u)))
    q.create(s)
    d.create(s,'有町 · 落地门、灯箱、铝窗和广场入口牌',False)


def avenue(s):
    trees=read(ROOT/'avenue-tree.json')
    pool=['Tree 0.0'+str(i)for i in range(60,65)]+['Tree 0.880','Tree 1.059','图书馆东园 · 948','樱花大道北 · 86','樱花大道北 · 87','中苑 · 行道.033','Tree 1.063']
    pool+=['Tree 1.060','Tree 1.061','Tree 1.062','中苑 · 行道.018','中苑 · 行道.205']
    for j,(x,y,kind) in enumerate(trees):
        mesh='Tevy · plane-tree' if kind!=1 else 'Tevy · european-beech'
        h=[15.299,7.083,13.485][kind]+.612*cos(j*17)
        width=h*[1.2,.89,1.129][kind]
        if j<len(pool):
            o=S.objects[pool[j]]
            assert not o.parent
            o.data=bpy.data.meshes[mesh]
            o.location=s.point(x,y,.137)
            o.scale=(width,width,h)
            mark(o,s.key,s.ref,True)
        else:place(s,mesh,'D10 · 沁园行道',x,y,.137,j*63,[width,width,h],True)
    for name,x,y in [('中苑 · 花坛.008',-8.13,33.65),('Tree 0.840',28.56,84.118),('Tree 1.064',1.54,101.38),('Tree 1.065',2.1,114.76),('Tree 0.065',16.21,114.35),('沁园东组团 · 1117',20.674,14.9),('樱花大道南 · 65',19.83,-1.44)]:
        o=S.objects[name]
        o.location=s.point(x,y,.122 if name.startswith('Tree')else -.09)
        mark(o,s.key,s.ref)
    q,d=Parts(),Parts()
    for j,(x,y) in enumerate([(22.81,85.51),(34.7,81.97),(42.7,80.46),(51.55,79.71),(59.65,79.13),(67.15,78.25),(75.4,77.51),(82.47,77.01)]):
        h=15.65-.46*(j%5)
        place(s,'Tevy · plane-tree','D10 · 锦和街角行道',x,y,.133 if j==0 else -.084,j*37,[h*.995,h*1.147,h],True)
    for start,end in [(2.38,24.66),(27.34,60.7),(62.84,73.71)]:
        for y in np.arange(start,end,1.014):
            place(s,'Tevy · hazel-shrub','D10 · 沁园绿篱',-3.561-y*.022,y,-.103,y*51,[1.671,1.78,1.338])
        for y in np.arange(start,end,.242):
            x=-2.705-y*.022
            d.box(x,y,.151,.045,.104,.298,'chalk')
            d.box(x,y,.449,.048,.112,.026,'chalk')
        for z in [.2,.357]:d.beam((-2.723-.022*start,start,z),(-2.723-.022*end,end,z),.043,'chalk')
    for i,(x,y,h) in enumerate([(-14.04,56.19,4.58),(-18.06,52.62,4.42),(-10.87,66.08,5.46),(-18.69,63.18,4.34),(-21.4,57.5,4.33),(-24.52,60.83,4.2),(-21.64,66.15,4.41)]):
        place(s,'Tevy · european-beech','D10 · 沁园路北小乔',x,y,-.09,i*83,[h*1.26,h*1.28,h],True)
    for i in range(8):
        for k in (-1,1):
            place(s,'Tevy · hazel-shrub','D10 · 沁园汀步侧篱',-5.01-i*1.386,61.83+sin(i*.6)*.681+1.48*k,-.084,i*53,[1.997,1.267,1.03])
    for y in [13.37,34.11,54.76,85.69]:
        x=2.28-.022*y if y<80 else 2.337
        q.round(x,y,.14,.091,6.876,'chalk',.052,8)
        d.line((x,y,6.67),(x+1.752,y,6.941),.045,'frame')
        d.box(x+1.928,y,6.912,.636,.3,.093,'rail')
        for a in [-.434,.434]:d.box(x+a,y,2.152,.716,.044,2.081,'sign')
    for i,(x,y,r) in enumerate([(15.625,87.46,7),(15.607,95.89,84),(15.809,97.25,77),(21.79,85.195,92),(24.464,84.687,89)]):
        z=.031 if i<3 else .162
        for tier in 'BMF':place(s,'V9 V9.'+tier+' cycle-'+str(i%3),'D10.'+tier+' 有町外单车',x,y,z,r,1,tier=='B')
    q.round(.602,72.076,.134,.055,3.631,'azur',n=10)
    for j,(label,x,angle) in enumerate([('行政楼 气象楼',.544,8),('培训楼 文德楼',-.521,8),('明德楼 尚贤楼',.506,85)]):
        tag=Parts()
        tag.box(x,0,3.11+j*.221,1.028,.057,.201,'azur')
        words(tag,label,x,-.044,3.21+j*.221,.094,.125,'chalk')
        d.join(tag,.602,72.076,0,angle)
    q.create(s,'沁园路口 · 侧灯和指路杆')
    d.create(s,'沁园路口 · 白栅、指路牌和灯头',False)
def run():
    for n,c in [('jd','b0253b'),('jd dark','76252a'),('dish','225545')]:finish_material(n,c,.55)
    s=Site('W1316305741','w0–85 / 沁园人行道、锦和美食广场和有町',(-144.60204506,-49.74810944),-82.198)
    insert(s,'store')
    shop(Site(s.key,s.ref,s.point(19.53,95.2)[:2],s.angle-52.2))
    avenue(s)

