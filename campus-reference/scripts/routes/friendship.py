"""West of Wende. Distance references are in the D10 building frame."""
from boulevard import *
from letter import words
REF='R2178–2275，文德楼西、南与东环路，2019-05-10 校方银杏友谊林揭幕报道；外廊和支路需实测'
site=Site('W478391045',REF,z=-10)
def grove(spec):
    mesh=bpy.data.meshes['Tevy · Ginkgo biloba v1']
    assert len(mesh.materials)==3
    mesh.materials.append(bpy.data.materials['R11 lime bark'])
    # Existing rings are at 9.7 and 12.7 percent. Use a ring, not a second
    # shell. No new leaves or duplicated trunk geometry.
    for polygon in mesh.polygons:
        if polygon.material_index==0 and polygon.center.z<.124:polygon.material_index=3
    mesh['r11Note']='R2186–2194 银杏主干涂白。共用原树皮的低位面'
    mesh.update()
    for i,pos in enumerate(spec['inside']):
        h=9.738+1.01*sin(i*3.732)+.777*cos(i)
        instance(site,mesh,pos,51.706*i,'文德楼 · 友谊林银杏内排',(.916*h,.926*h,h))
    # Fit the low shrub roots as well; they are below the tall-tree filter.
    p=S.objects['东苑 · 灌木.003'];p.location=site.point(24.53,37.7,.134);log(p,site,'草坡')
    d,q=Shape(),Shape()
    # Main inscription faces north and the approach. The rock has a
    # weathered flat front and a broken crown, no photographic projection.
    lines=[(-1.59,-.094),(-1.73,.351),(-1.7,1.384),(-1.504,2.266),
           (-1.28,2.428),(-.727,2.474),(-.271,2.431),(.18,2.508),
           (.875,2.64),(1.467,2.56),(1.631,2.22),(1.697,1.385),(1.733,.856),(1.591,-.143)]
    n=len(lines)
    for i,(depth,ratio) in enumerate([(-.53,.903),(-.421,.992),(.204,1),(.695,.837)]):
        for j,(u,v) in enumerate(lines):
            x=u*ratio;z=(v-1)*ratio+1
            if i in (0,3)and j in (0,n-1):z=-.072
            q.v.append((x,depth+(0 if not i else .084*sin(j*7.31+i*3.41)),z))
    q.face(tuple(range(n-1,-1,-1)),'桥拱灰石')
    q.face(tuple(range(3*n,4*n)),'岸石')
    for i in range(3):
        for j in range(n):
            a,b=i*n+j,i*n+(j+1)%n
            q.face((a,b,b+n,a+n),'岸石'if j%4 else '桥拱灰石')
    words(d,'银杏友谊林',0,-.541,1.354,.441,.519,'redcloth',font='simkai.ttf')
    origin=site.point(27.31,52.44,-.021)
    marker=Site('R11-YX',REF,origin[:2],site.angle+109,origin[2])
    q.part(marker,'银杏友谊林 · 题石')
    d.part(marker,'R11.M 银杏友谊林 · 石刻',False)
    q,d=Shape(),Shape()
    for u,v in [(12.61,36.6),(17.31,18.63),(28.07,34.67),(36.65,25.08)]:
        q.box(u,v,-.053,.381,.316,.881,'graphite')
        d.box(u,v,.729,.417,.351,.216,'ivory')
        d.box(u,v,.938,.44,.375,.068,'ink')
    for k in ['东苑 · 银杏.014','东苑 · 银杏.016','东苑 · 银杏.004','东苑 · 银杏.019']:
        u,v,z=site.local(S.objects[k].location)
        for j in range(3):
            a=j*2*pi/3+.38
            d.line((u+cos(a)*.941,v+sin(a)*.941,-.121),(u+.119*cos(a),v+.119*sin(a),1.79),.049,'bronze',6)
        d.round(u,v,1.514,.156,.274,'coated',n=10)
    # One low, pale landscape stone visible near the inside corner in R2193.
    x,y=13.12,50.272
    q.loft(move(clipped(2.74,2.6,.66),x,y),move(clipped(2.41,2.24,.71),x+.045,y+.04),-.081,.53,'tile')
    q.loft(move(clipped(2.41,2.24,.71),x+.045,y+.04),move(clipped(1.02,1.134,.31),x+.25,y+.26),.449,.487,'tile')
    q.part(site,'友谊林 · 庭灯与景石')
    d.part(site,'R11.F 友谊林 · 三脚支撑与灯头',False)

def stairwell():
    # R2202–06. Facing down the first flight. The far hood rises again.
    q,d=Shape(),Shape()
    # world domain local x -52.16 to -28.805, local y 44.71 to 50.319
    # The second access is not confirmed. Only the lower intermediate landing is represented.
    a=-28.805;w=5.609;v=47.5145
    steps=22
    run=.326;rise=.154
    profile=[]
    for i in range(steps):
        u=a-i*run
        z=.077-(i+1)*rise
        profile.extend([(u,z),(u-run,z)])
        d.box(u-.032,v,z,w*.009,w-.64,.013,'tile')
    q.panel([(x,44.71,z)for x,z in profile+[(-52.16,z),(-52.16,z-.398),(a,z-.398)]],(0,w,0),'paving')
    q.box(-52.041,v,z,.238,w,.37-z,'basalt')
    q.box(-52.041,v,.37,.238,w,.473,'stone')
    
    # Vertical return below the top landing faces the first tread.
    q.box(a+.111,v,z-.08,.222,w,.157-z,'stone')
    roof=[(-22.89,3.707),(-29.38,3.707),(-36.62,1.111),(-40.24,.956),(-43.64,1.489),(-46.117,2.24),(-51.934,.951)]
    for sign in [-1,1]:
        y=v+sign*(w*.5-.094)
        q.box(-40.484,y,z-.117,23.35,.199,.558-z,'stone')
        q.box(-40.484,y,.428,23.35,.273,.088,'rail')
        for u in [-23.14,-26.03,-29.38,-32.57,-36.62,-39.946,-43.64,-46.117,-49.02,-51.89]:
            h=float(np.interp(u,*np.array(roof[::-1]).T))
            q.box(u,y,-.112,.132,.154,h+.112,'graphite')
        for (x1,h1),(x2,h2) in seg(roof):
            d.beam((x1,y,h1-.036),(x2,y,h2-.036),.165,'graphite')
            if x1< -27:
                d.panel([(x1,y,.485),(x1,y,h1),(x2,y,h2),(x2,y,.485)],(0,.048,0),'gym screen')
        rail=[(a+.232,y-sign*.23,1.068),(a,y-sign*.23,1.068),(a-steps*run,y-sign*.23,z+.99),(-39.85,y-sign*.23,z+.99)]
        for m,n in seg(rail):q.line(m,n,.041,'rail',8)
        for u in [a,a-1.8,a-3.6,a-5.4,a-7.16]:
            top=1.068+(u-a)*rise/run
            q.line((u,y-sign*.23,top-1.11),(u,y-sign*.23,top),.033,'rail',7)
    for (x1,h1),(x2,h2) in seg(roof):
        q.panel([(x1,44.6,h1),(x1,50.416,h1),(x2,50.416,h2),(x2,44.6,h2)],(0,0,.07),'gym screen')
        for t in np.linspace(0,1,ceil((x1-x2)/1.45),endpoint=False):
            y=x1+(x2-x1)*t;h=h1+(h2-h1)*t
            d.box(y,v,h-.132,.148,w,.189,'graphite')
    # Simple stair pictogram, no assumed destination lettering.
    u=-23.143;v=50.54
    d.box(u,v,2.739,.094,.712,.704,'azur')
    for i in range(4):d.box(u+.055,v-.25+.136*i,2.839,.031,.142,.115+i*.109,'chalk')
    q.part(site,'文德楼西 · 下行梯段与玻璃顶')
    d.part(site,'R11.M 文德楼西 · 梯棚钢梁与栏板',False)



def secondary(south=True):
    if south:
        center=(-94.526,-4.67)
        count=22;step=.155;run=.304;width=10.641;landing=1.762
    else:
        center=(9.2,18.193)
        count=20;step=.169;run=.288;width=5.245;landing=1.935
    # local +Y enters the structure. Landings connect to a door recess
    # without replacing the earlier east court work.
    base=site.point(*center)
    sun=Site('R11-WD',REF,base[:2],site.angle+(-90 if south else 90),-10.)
    q,d=Shape(),Shape()
    y0=-count*run-landing
    h=.077+count*step
    w=width/2
    ring=[(y0,-.122)]
    for i in range(count):
        y=y0+run*i
        z=.077+i*step
        if i>0:ring.append((y,z))
        ring.append((y,z+step))
        d.box(0,y+.031,z+step-.009,width,.067,.014,'seam')
    ring.extend([(.04,h),(.04,-.122)])
    q.panel([(-w,y,z)for y,z in ring],(width,0,0),'dressed')
    if south:
        for sign in [-1,1]:
            q.panel([(sign*w,y,z) for y,z in [(y0,-.156),(y0,.898),(-landing,h+.719),(.06,h+.719),(.06,-.156)]],(.59*sign,0,0),'stone')
            q.box(sign*(w-.39),-.946,h,.59,.814,4.442,'ivory')
            d.beam((sign*(w+.303),y0,.906),(sign*(w+.303),-landing,h+.725),.645,'tile',.097)
        q.box(0,-.781,h+4.417,width+2.06,2.226,.597,'wall')
    else:
        # Open staircase with steel rail. A short deck continues into the return.
        for sign in [-1,1]:
            q.rail([(sign*(w-.114),y0,.201),(sign*(w-.114),-landing,h),(sign*(w-.114),-.392,h)],space=.9,m='rail')
        q.box(0,-.99,h+3.973,width+1.18,2.345,.241,'stone')
    q.box(0,-.313,h,width-.22,.227,3.776,'shade')
    q.box(0,-.434,h+.076,width-.5,.038,3.485,'coolglass')
    for x in np.linspace(-w+.2,w-.2,11 if south else 6):
        d.box(x,-.488,h,.098,.097,3.7,'silver')
        if abs(x)>1.2:d.box(x-.201,-.545,h+1.036,.09,.072,.658,'satin')
    d.box(0,-.482,h+2.56,width-.21,.091,.128,'rail')
    q.box(0,-.635,h+3.37,width-.204,.668,.446,'pearl')
    label='文德楼 · '+('南阶' if south else '中翼庭阶')
    q.part(sun,label)
    d.part(sun,'R11.M '+label+' · 踏步压条和窗扇',False)
def utility():
    name='W1424977472'
    s=Site(name,REF,z=-10.)
    pts=[s.local(p)for p in BUILD[name]['footprint']]
    q,d=Shape(),Shape()
    for z,h,m in [(-.174,.645,'basalt'),(.471,5.15,'wall'),(5.621,.198,'stone'),(5.819,.406,'ivory')]:
        q.prism(pts,z,h,m)
    for i,(p,b) in enumerate(seg(pts,True)):
        n=dist(p,b);angle=degrees(atan2(b[1]-p[1],b[0]-p[0]))
        x,y=np.mean([p,b],axis=0)
        # North long face; +Y exterior, counterclockwise negative ring.
        u=Shape();r=Shape()
        u.box(0,.017,6.219,n+.171,.232,.207,'ivory')
        r.box(0,.07,5.919,n,.229,.117,'stone')
        if i in [0,2,4,7]:
            for c in np.linspace(-n/2,n/2,round(n/6)+1)[:-1]:
                h=c+n/round(n/6)*.5
                u.box(h,.084,.51,3.141,.224,3.426,'graphite')
                u.box(h,.201,.603,2.96,.035,3.167,'pane')
                for z in np.arange(.72,3.831,.155):r.box(h,.247,z,2.939,.085,.066,'basalt')
                r.box(h,.24,.602,.079,.118,3.17,'rail')
                r.box(h,.211,3.94,3.369,.377,.142,'tile')
        if i in [1,3,5,7]:
            r.box(0,.058,4.161,n,.143,.181,'seam')
        q.join(u,x,y,0,angle);d.join(r,x,y,0,angle)
    for x in (-9.727,-2.506,4.731):
        q.box(x,-.31,6.22,4.829,3.123,1.614,'tile')
        d.box(x,1.291,6.47,4.492,.108,1.071,'basalt')
        for u in np.linspace(x-2.12,x+2.12,14):d.box(u,1.379,6.47,.092,.11,1.06,'silver')
        for dx in (-1.19,1.19):
            q.round(x+dx,-.31,7.84,1.064,.283,'rail',n=16)
            d.round(x+dx,-.31,8.117,.99,.037,'shade',n=16)
        d.line((x+1.76,-1.73,6.262),(x+1.76,-1.73,8.184),.128,'rail')
        d.line((x+1.76,-1.73,8.184),(x+.851,-1.73,8.184),.128,'rail')
    o=q.part(s,'文德南附房',target='W1424977472 · 待定 W1424977472')
    o['levels_est']=1;o['height_m']=6.42
    o['basis']='R2210–18 檐高估算，屋面设备约至 8.3m，功能待核'
    d.part(s,'R11.M 文德南 · 附房百叶、设备与压顶',False)



def parking(spec):
    # Positions, not moving traffic. Reuse the earlier instanced bodies.
    seq=0
    for key,side,windows in [('a',1,spec['west']),('b',1,spec['east'])]:
        line=Route(spec[key])
        for l,r in windows:
            for i,t in enumerate(np.arange(l+3.52,r-2.402,5.864)):
                if seq in (5,14,17,23,28):
                    seq+=1
                    continue
                x,y,a=line.at(t,side*(4.396+.11*cos(t)))
                name=['shell white1','lacquer0','pewter0','inkblue0','shell white0','lacquer1','shell white0'][(seq*3+int(t))%7]
                for solid in [True,False]:
                    mesh=bpy.data.meshes['D10 · 停靠轿车'+('' if solid else '细部')+' '+name]
                    item=instance(site,mesh,(x,y,-9.958),a+(180 if seq%6 else 0)+.818*cos(i),'文德楼 · 侧边停车',solid=solid)
                    if not solid:item.name='R11.F 文德楼 · 停车细节'
                seq+=1
    for i in range(21):
        x=-101.39 if i<15 else -101.68
        y=-14.053-.949*i if i<15 else 1.64+(i-15)*1.054
        for part in 'BMF':
            mesh=bpy.data.meshes['V9 V9.'+part+' cycle-'+str([0,1,2,1][i%4])]
            o=instance(site,mesh,site.point(x,y,.083),site.angle+12*cos(i*1.21),'南侧电动车',solid=part=='B')
            o.name='R11.'+part+' 文德南阶非机动车'
    a=Route(spec['a'])
    for u in np.arange(17,64.2,1.248):
        x,y,th=a.at(u,4.89)
        instance(site,bpy.data.meshes['Tevy · hazel-shrub'],(x,y,-10.11),39*u,'文德南沿 · 绿篱',(1.924,1.778,1.226+.12*cos(u)))
    # Low row facing the elevated road. Preserve an opening at the covered stairs.
    for u in np.arange(152,295,1.715):
        x,y,r=a.at(u,8.97)
        instance(site,bpy.data.meshes['Tevy · hazel-shrub'],(x,y,-10.086),-.54*u,'友谊林对侧 · 矮篱',(2.237,2.241,1.652+.154*cos(u)))
    for k in ['东苑 · 行道.115','东苑 · 行道.061','东苑 · 行道.068','东苑 · 行道.069','东苑 · 行道.070',
              '东苑 · 行道.071','东苑 · 行道.072','东苑 · 行道.073','东苑 · 行道.074']:
        o=S.objects[k]
        if o.data.name=='Tevy · plane-tree':
            o.data=bpy.data.meshes['Tevy · plane-tree · R11']
            o['r11OriginalScale']=list(o.scale)
            o.scale=(10.986,10.986,12.952)
            log(o,site,'梧桐列')
def run():
    spec=applygrid(Site('R11-WD',REF,(0,0),0),'friend_plan')
    grove(spec)
    stairwell()
    secondary()
    secondary(False)
    utility()
    parking(spec)

