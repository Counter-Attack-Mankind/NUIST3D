"""Northeast circuit. Footprints anchored to W862952681 and W478388467.
The north gate soffit and office window rhythm use R851–R879, not the
representative generic east campus elevations. Units are metres.
"""
from boulevard import *
from letter import words
from met_entry import ball
ref='漫游 R819–912 · 体育馆周边、北侧门楼、科创3号楼。相对位置与尺寸推断'
def tiles():
    # 2.16 m piece of square pink ceramic facing, produced locally and packed.
    size=512
    y,x=np.mgrid[0:size,0:size]
    rng=np.random.default_rng(681)
    delta=rng.normal(0,1.43,(16,16))[y//32,x//32]+rng.normal(0,1.52,(size,size))
    delta+=np.where((x%32==0)|(y%32==31),-27,np.where((x%32==1)|(y%32==30),6,0))
    pixels=np.ones((size,size,4),'f')
    pixels[:,:,:3]=np.clip((np.array([197,169,166])+delta[:,:,None])/255,0,1)
    image=bpy.data.images.new('R11_kc3_tile.png',width=size,height=size,alpha=False)
    image.pixels.foreach_set(pixels.ravel());image.update();image.pack()
    mat=bpy.data.materials.new('R11 · 科创楼方砖')
    mat.use_nodes=True
    mat['dualSpan']=2.16
    mat.diffuse_color=(*color('c5a9a6'),1)
    bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value=.73
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=image;tex.location=(-390,0)
    mat.node_tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
    M['pink']=mat

def cornice(q,x,y,w,b,z,over=.48):
    for step,h,mat in [(0,.16,'ivory'),(.19,.088,'warm'),(.32,.114,'chalk'),(.57,.064,'seam'),(.72,.15,'ivory'),(1,.091,'chalk')]:
        s=.121+over*step
        q.box(x,y,z,w+s,b+s,h,mat)
        z+=h
    return z
def roof(q,d,x,y,w,b,z,h):
    z=cornice(q,x,y,w,b,z,.96)
    w+=1.03;b+=1.03
    ww=max(.17,w-min(w,b)+.1)
    bb=max(.14,b-min(w,b)+.1)
    q.loft(rect(x,y,w,b),rect(x,y,ww,bb),z,h,'tile')
    for a,c in zip(rect(x,y,w,b),rect(x,y,ww,bb)):d.line((*a,z+.04),(*c,z+h+.048),.087,'seam')
    for i in range(1,13):
        t=i/13;pts=rect(x,y,w*(1-t)+ww*t,b*(1-t)+bb*t)
        for u,v in seg(pts,True):d.line((*u,z+h*t),(*v,z+h*t),.022,'seam',5)
    d.box(x,y,z+h-.001,ww+.11,bb+.11,.1,'tile')
def frame_window(q,d,x,y,z,w=1.09,h=2.13,bars=False,key=0):
    # Individual jambs and lintel cast shadows. Bars only on the ground floor.
    q.box(x,y-.032,z-.08,w+.173,.084,h+.16,'chalk')
    q.box(x,y-.081,z,w,.048,h,'graphite')
    for side in (-1,1):
        q.pane(x+side*w*.238,y-.112,z+.047,w*.433,h-.099,('pane','frost','pane','shade','blue')[key%5])
    d.box(x,y-.137,z+.67*h,w,.044,.073,'graphite')
    if bars:
        for u in np.linspace(-w*.427,w*.427,6):d.box(x+u,y-.198,z,.022,.025,h,'rail')
        for v in [.092,.43,.93]:d.box(x,y-.186,z+v*h,w,.062,.027,'rail')
    d.box(x,y-.091,z-.114,w+.216,.253,.09,'ivory')

def office():
    site=Site('W862952681',ref,z=-10.)
    q,d=Shape(),Shape()
    # The stone plinth follows the exact survey polygon, including the
    # returns on the back. The front wings project beyond the base course.
    q.prism([site.local(xy)for xy in BUILD[site.key]['footprint']],-.19,.437,'stone')
    # Western one-storey annex and three-storey offices, with two projecting entrances.
    for l,r,front,rear,h in [(-39.34,-26.66,-3.55,3.42,4.27),(-26.66,4.61,-5.39,4.79,10.74),(4.61,32.29,-5.39,6.54,10.74)]:
        cx=(l+r)/2;cy=(front+rear)/2
        q.box(cx,cy,-.16,r-l,rear-front,h+.16,'pink')
        cornice(q,cx,cy,r-l,rear-front,h,.75)
        q.box(cx,cy,h+.666,r-l-.23,rear-front-.18,.063,'tile')
        for sign in (-1,1):q.box(cx,cy+sign*(rear-front)*.5,h+.667,r-l,.19,.21,'ivory')
        # The unphotographed rear uses only the common bay pitch and frames.
        for i,x in enumerate(np.arange(l+1.71,r-1,3.09)):
            for j in range(1 if l<-30 else 3):
                q.box(x,rear+.045,1.03+3.61*j,1.74,.119,1.98,'pane')
                d.box(x,rear+.117,1.02+j*3.61,.076,.064,2.02,'rail')
                d.box(x,rear+.078,.89+j*3.61,1.91,.19,.147,'chalk')
    # Use the projecting bay and the second entrance visible in R866/R875.
    for cx in (-21.926,17.51):
        y=-8.03
        q.box(cx,(y-5.39)/2,-.14,9.52,-5.39-y,11.44,'pink')
        cornice(q,cx,-3.21,9.52,9.64,11.3,.896)
        for dx in (-4.62,-2.28,0,2.28,4.62):
            q.box(cx+dx,y-.096,.035,.244,.232,11.26,'chalk')
        for j in range(3):
            for i,dx in enumerate((-3.46,-1.15,1.15,3.46)):
                if j==0 and i in (1,2):continue
                frame_window(q,d,cx+dx,y,1.+j*3.59,1.24,2.39,j==0,i+j)
        q.box(cx,y-.135,.159,3.48,.18,3.04,'shade')
        for u in [-1.56,-.784,0,.784,1.56]:d.box(cx+u,y-.251,.159,.078,.084,2.97,'frame')
        d.box(cx,y-.248,2.54,3.22,.098,.126,'frame')
        for u in (-.14,.14):d.box(cx+u,y-.305,1.01,.031,.054,.72,'gold')
        q.box(cx,y-.18,3.19,2.08,.16,.43,'bronze')
        q.box(cx,y-1.18,3.741,5.27,2.36,.069,'gym screen')
        for dx in np.linspace(-2.63,2.63,7):
            d.beam((cx+dx,y-.14,3.6),(cx+dx,y-2.35,3.61),.073,'graphite',.17)
            if abs(dx)>1.69:d.line((cx+dx,y,4.33),(cx+dx,y-2.36,3.786),.027,'graphite')
        d.box(cx,y-2.32,3.683,5.34,.085,.114,'rail')
        q.box(cx-2.28,y-.248,7.57,.47,.132,1.26,'azur')
        for j,ch in enumerate('科创3'):words(d,ch,cx-2.28,y-.323,8.606-.393*j,.32,.32,'chalk')
        q.box(cx,y-.86,-.141,7.83,1.72,.365,'paving')
        q.box(cx,y-1.95,-.11,4.36,.46,.231,'stone')
        for side in (-1,1):
            d.rail([(cx+side*x,y-1.665,.211) for x in (2.21,3.79)],h=.94,space=.37,r=.017,rows=2)
            q.loft(rect(cx+side*4.71,y-.91,1.6,1.5),rect(cx+side*3.96,y-.91,.105,1.5),.02,.196,'stone')
    for l,r,y in [(-39.29,-26.73,-3.55),(-17.06,12.68,-5.39),(22.36,32.22,-5.39)]:
        n=round((r-l)/3.51)
        for j in range(1 if l<-30 else 3):
            z=.86+j*3.61
            for h in (z-.12,z+2.13):q.box((l+r)/2,y-.051,h,r-l,.13,.15,'chalk')
            for i in range(n):
                for dx in (-.633,.633):frame_window(q,d,l+(r-l)*(i+.5)/n+dx,y,z,bars=not j,key=i*3+j)
        d.line((r-.176,y-.128,.17),(r-.176,y-.128,4.25 if l<-30 else 10.75),.064,'joint')
    for i,y in enumerate([-3.3,.14,3.56]):
        for j in range(3):
            q.box(32.32,y,1+j*3.61,.081,1.77,2.21,'pane')
            d.box(32.411,y,1+j*3.61,.112,.083,2.28,'rail')
    obj=q.part(site,'科创楼',target='W862952681 · 科创3号楼')
    obj['height_m']=12.0;obj['levels_est']=3;obj['level_basis']='R866–875 前楼三层，西附跨一层'
    obj['basis']='R866 配合 W862952681 局部比例估算'
    d.part(site,'R11.M 科创楼 · 窗棂、雨篷与入口',False)



def north_gate():
    s=Site('R11-NG',ref,(739.612,497.808),7.441,-10)
    q,d=Shape(),Shape()
    for sign in [-1,1]:
        x=sign*3.56
        q.box(x,0,-.12,.563,5.06,5.287,'wall')
        q.box(x,0,-.07,.648,5.142,.31,'stone')
        for z in [.31,1.19,2.07,2.95,3.83]:
            for y in [-2.531,2.531]:d.box(x,y,z,.563,.014,.017,'warm')
        for y in [-2.55,2.55]:
            d.box(x*.916,y,5.16,.118,.396,.424,'wall')
            d.box(x*.916,y,5.47,.21,.42,.109,'chalk')
    q.panel([(x,-2.53,z)for x,z in [(-3.84,4.27),(0,4.528),(3.84,4.27),(3.84,5.61),(-3.84,5.61)]],(0,5.06,0),'wall')
    roof(q,d,0,0,7.77,5.24,5.61,1.23)
    # Lower links to either side with paired barred windows. Modest returns at the west.
    for l,r,front,back,h,n,m in [(-14.31,-3.821,-1.102,4.85,3.7,3,'wall'),(3.821,9.92,-1.102,4.85,3.63,2,'pink'),
                   (9.92,15.12,-1.76,5.31,4.155,2,'pink'),(-22.04,-14.31,-2.07,5.83,4.29,2,'ivory')]:
        x=(l+r)/2;y=(front+back)/2
        q.box(x,y,-.17,r-l,back-front,h+.17,m)
        if l<-20:roof(q,d,x,y,r-l,back-front,h,1.04)
        else:cornice(q,x,y,r-l,back-front,h,.238)
        for height in [.28,2.93]:q.box(x,front-.072,height,r-l,.176,.14,'ivory')
        for i in range(n):
            for dx in [-.587,.587]:
                u=l+(i+.5)*(r-l)/n+dx
                frame_window(q,d,u,front,.41,1,2.49,True,i+1)
                q.box(u,back+.015,.49,.94,.059,2.18,'pane')
    # Separate compact sentry box and two parked halves of the retractable grille.
    x=4.33
    q.box(x,-2.216,.019,1.49,1.967,1.32,'rail')
    q.box(x,-2.214,1.335,1.41,1.904,1.43,'frost')
    for u in [-.691,0,.691]:
        d.box(x+u,-3.178,1.324,.052,.062,1.42,'graphite')
        for y in [-3.153,-1.286]:
            if u:d.box(x+u,y,.063,.088,.1,2.69,'graphite')
    for h in np.arange(.12,1.256,.084):d.box(x,-3.201,h,1.44,.019,.02,'graphite')
    for h,m in [(2.72,'graphite'),(2.82,'silver'),(2.923,'graphite'),(3.021,'frame')]:
        q.box(x,-2.26,h,1.71,2.26,.101,m)
    for sign in [-1,1]:
        x=sign*2.996
        q.box(x,-.617,.041,.545,.352,1.35,'bronze')
        for j in range(5):
            d.box(sign*(2.733+.122*j),-.824,.136,.061,.13,1.12,'rail')
            d.box(sign*(2.733+.122*j),-.824,1.25,.079,.132,.14,'redcloth')
    for x,y in [(-7,-5.32),(-5.31,-5.7),(-3.664,-5.83),(-2.54,-5.6),(2.7,-5.35),(3.77,-5.21)]:
        d.box(x,y,.035,.429,.429,.051,'graphite')
        for i in range(5):
            d.round(x,y,.085+.119*i,.166-.027*i,.119,'redcloth'if i%2==0 else 'chalk',.139-.027*i,8)
    q.part(s,'体育馆北 · 门楼与附跨')
    d.part(s,'R11.M 体育馆北 · 窗栅、值班亭与瓦脊',False)

def north_hall():
    # Reverse the gym frame for the opposite (north) entrance.
    obj=S.objects['W478388467 · 东苑体育馆']
    origin=obj.matrix_world@Vector((0,116.74,0))
    s=Site('R11-GYM',ref,origin[:2],degrees(obj.rotation_euler.z)+180,origin.z)
    q,d=Shape(),Shape()
    for u in (-28.44,28.44):
        d.box(u,-.112,.31,3.52,.286,15.94,'stone')
        for z in np.arange(1,16.11,1.97):
            for j in range(6):d.box(u,-.31,z+j*.207,3.33,.18,.092,'frame')
    for i,x in enumerate(np.arange(-22.5,23.,7.5)):
        q.box(x,-.103,.053,7.486,.35,10.52,'graphite')
        q.box(x,-.303,4.36,6.79,.15,5.78,'frost')
        for u in np.linspace(x-3.25,x+3.25,9):
            d.box(u,-.411,4.37,.08,.11,5.73,'rail')
        for z in [5.04,7.91,8.84]:d.box(x,-.411,z,6.79,.11,.096,'rail')
        q.box(x,-.581,4.47,6.91,.414,2.32,'stone')
        for side in (-1,1):
            q.box(x+side*1.662,-.433,.094,3.271,.419,4.31,'pane')
            for u in [0,.82,1.65,2.46,3.28]:
                d.box(x+side*u,-.675,.07,.089,.098,4.388,'frame')
        q.box(x,-.68,3.35,6.64,.162,.12,'frame')
        for side in [-1,1]:q.box(x+side*3.504,-.447,.064,.478,1.013,10.632,'basalt')
    for sign in [-1,1]:
        for i in range(7):
            d.box(sign*24.44,-.54,11+i*.54,3.77,.76,.124,'rail')
    q.part(s,'体育馆 · 北门窗墙')
    d.part(s,'R11.M 体育馆 · 北门侧百叶与窗框',False)



def grounds(s,spec):
    a,b,c=map(Route,spec['axis'])
    for k,scale in spec['relief'].items():
        o=S.objects[k]
        o['r11OriginalScale']=list(o.scale)
        o.scale=(scale*1.21,scale*1.18,scale)
        if o.data.name=='Tevy · plane-tree':
            o.data=bpy.data.meshes['Tevy · plane-tree · R11']
    for route,slots in [(a,[55,60.8,66.2,73.8,83.3,88.45,110,116,122,127.8,133.5,144.8,150.3,156.1,162.4,175.3,181.3]),
                        (b,[111.4,117.63,128.4,136.3,142.74,152.4,166.54,197.7,203.91,211.16,217.9,232.02,237.74,243.56,249.19,254.66,265.5])]:
        for j,u in enumerate(slots):
            x,y,r=route.at(u,-4.47+.084*cos(2*u))
            name=['pewter0','lacquer1','inkblue0','shell white0','shell white1','lacquer0','shell white0'][(j*5+j//4)%7]
            for solid in [True,False]:
                mesh=bpy.data.meshes['D10 · 停靠轿车'+('' if solid else '细部')+' '+name]
                o=instance(s,mesh,(x,y,-9.963),r+.74*sin(u)+(180 if j%7==3 else 0),'体育馆 · 路侧车位',solid=solid)
                if not solid:o.name='R11.F 体育馆 · 轮毂'
    q,d=Shape(),Shape()
    for u in np.arange(48.4,99,2.21):
        x,y,r=c.at(u,-4.843)
        marker=Shape();ball(marker,0,0)
        q.join(marker,x,y,-9.949,r)
    for u in [94.5,95.4,96.2,97,99,99.9,100.7,101.6,102.38,103.16]:
        x,y,r=c.at(u,-8.17+.158*sin(u))
        for k in 'BMF':
            o=instance(s,bpy.data.meshes['V9 V9.'+k+' cycle-'+str(int(u)%3)],(x,y,-9.925),r+97+6*cos(2.3*u),'北场电车',solid=k=='B')
            o.name='R11.'+k+' 体育馆 · 踏板车'
    for route,stations,off in [(a,[55.2,83.6,116.3,146.5,176.4,206.4],4.81),(b,[105.5,134.8,166.42,197.1,227.61,257.4],4.96),(c,[50,78,103],-5.41)]:
        for u in stations:
            x,y,r=route.at(u,off)
            q.round(x,y,-10.085,.087,.51,'graphite',.068,8)
            q.round(x,y,-9.579,.057,4.57,'graphite',.039,8)
            d.round(x,y,-5.04,.046,.321,'ivory',.169,9)
            for dx in [-.13,.13]:d.line((x,y,-5.096),(x+dx,y,-4.74),.018,'rail',5)
            d.round(x,y,-4.74,.231,.092,'graphite',.134,10)
    # White camera post at the inward turn, parked outside the moving lanes.
    x,y,r=a.at(49.75,4.73)
    q.round(x,y,-10.077,.092,5.937,'chalk',.059,9)
    d.beam((x,y,-4.43),(x-1.01,y,-4.19),.084,'chalk')
    for u in [x-.91,x-.31]:
        d.box(u,y,-4.255,.178,.392,.163,'chalk')
        d.box(u,y-.204,-4.241,.148,.036,.119,'shade')
    q.part(s,'体育馆 · 石球与两侧灯柱')
    d.part(s,'R11.M 体育馆 · 灯头',False)
    # Return the grass-side clipped hedge and interruptions at the service courts.
    for route,side,sets in [(b,-6.947,[(133,174),(211,264)]),(a,6.24,[(193,208)])]:
        for l,r in sets:
            for i,u in enumerate(np.arange(l,r,1.19)):
                x,y,_=route.at(u,side)
                instance(s,bpy.data.meshes['Tevy · hazel-shrub'],(x,y,-10.032),i*77,'体育馆 · 绿带',(1.73,1.67,.97+.064*cos(i)))
    for j,u in enumerate([55.4,68.2,81.3,93.4]):
        x,y,_=c.at(u,5.58)
        instance(s,bpy.data.meshes['Tevy · european-beech'],(x,y,-10.055),j*127,'科创楼 · 低树形',(2.687,2.38,3.465-.27*sin(j)))
def run():
    site=Site('R11-G',ref,(0,0),0)
    spec=applygrid(site,'gym_plan')
    tiles()
    office()
    north_gate()
    north_hall()
    grounds(site,spec)

