"""Reference-based details for Central. No external textures or fonts embedded."""
from geometry import *
from lakeside import material,exchange
import bmesh
cfg=read(R/'data/central/campus_detail.json')
land=read(L/'land.json')
bs={b['id']:b for b in read(R/'data/campus/buildings.json')}
def make(q,name,group,origin=(0,0),angle=0,h=0):
    o=q.finish(name,group);o.location=(*origin,h);o.rotation_euler.z=radians(angle)
    o['reference']=cfg['basis'];o['estimated']=True
    return o
def label(text,p,ang,x,y,z,size,group,face=0):
    curve=bpy.data.curves.new(text,'FONT')
    curve.body=text;curve.align_x='CENTER';curve.align_y='CENTER'
    curve.font=font;curve.size=size;curve.extrude=.025;curve.resolution_u=3
    curve.materials.append(M['Letter'])
    o=bpy.data.objects.new('楼名 · '+text,curve);C[group].objects.link(o)
    o.location=(*frame(p,ang,x,y),z);o.rotation_euler=(pi/2,0,radians(ang+face))
    bpy.context.view_layer.update()
    mesh=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    n=o.name;mat=o.matrix_world.copy();bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.curves.remove(curve)
    o=bpy.data.objects.new(n,mesh);C[group].objects.link(o);o.matrix_world=mat
    o['reference']='楼名按校图，字体、尺寸、位置估算'
def columns(q,x,y,z,n,step,h):
    for i in range(n):
        u=x+(i-(n-1)/2)*step
        q.round(u,y,z,.68,.23,'Stone')
        q.round(u,y,z+.23,.5,h-.6,'White',.43)
        q.round(u,y,z+h-.37,.64,.37,'White')
def turn(q,start,a):
    for i in range(start,len(q.v)):
        x,y,z=q.v[i];q.v[i]=(*frame((0,0),a,x,y),z)
def library():
    k='W862952701';b=bs[k];p=b['centre'];a=b['angle_deg'];h=cfg['library_z']
    for o in S.objects:
        if (o.get('id')or o.get('source_id'))==k:
            o.location.z+=h
            if o.get('id'):o['base_elevation']=h
    q=Kit()
    for loop in land['plinth']:q.prism(loop,-.09,h+.09,'Granite')
    base=make(q,'图书馆 · 高台基座','lib',p,a);base['source_id']=k
    for angle,edge,width,n,side in [(90,44.28,19,6,'东'),(-90,44.87,19,6,'西'),(0,26,32,0,'南'),(180,29,14,0,'北')]:
        q=Kit();d=2.35 if side=='南' else 4.8
        q.box(0,-edge-d/2,-.095,width,d,h+.095,'Stone')
        for i in range(9):
            q.box(0,-edge-d-.34*(i+.5),-.095,width,.34,h*(9-i)/9+.095,'Granite')
        if n:
            columns(q,0,-edge-3.35,h,n,3.2,13.8)
            q.box(0,-edge-1.96,h+13.8,width+1,4.63,.7,'White')
            q.box(0,-edge-2.05,h+14.5,width+.65,4.5,.14,'Slate6')
            q.screen(0,-edge-.48,h,13.6,5.3,8)
        for s in [-1,1]:
            q.box(s*(width/2+.21),-edge-d/2,-.1,.4,d,2.24,'Stone')
            q.beam((s*(width/2+.21),-edge-d,2.03),(s*(width/2+.21),-edge-d-3.06,.6),.36,'Stone')
        make(q,'图书馆 · '+side+'入口平台与台阶','lib',p,a+angle)
    label('图书馆',p,a,0,-21.2,18.65,2.95,'lib')
def clock(q,x,y,z):
    start=len(q.v)
    q.round(0,0,0,2.12,.23,'Granite',n=36)
    q.round(0,0,.23,1.88,.07,'White',n=36)
    for i in range(12):
        t=i*pi/6
        q.beam((1.5*cos(t),1.5*sin(t),.335),(1.78*cos(t),1.78*sin(t),.335),.07,'Steel')
    q.beam((-.89,.53,.36),(0,0,.36),.115,'Steel')
    q.beam((0,0,.36),(1.23,.75,.36),.085,'Steel')
    for i in range(start,len(q.v)):
        u,v,h=q.v[i];q.v[i]=x+u,y-h,z+v
def colleges():
    for k,title,x,y,auto in cfg['school']:
        b=bs[k];p=b['centre'];a=b['angle_deg'];data=land['academic'][k]
        old=next(o for o in S.objects if o.get('id')==k)
        h=b['height_m'];q=Kit();gap,clear=cfg['auto_clear']
        # Separate lower and upper solids so even the main mesh has a real opening.
        for ring in data['lower']:q.prism(ring,-.1,(clear if auto else h)+.1,'Ivory6')
        if auto:q.prism(data['upper'][0],clear,h-clear,'Ivory6')
        exchange(old,q);old.location=(*p,0);old.rotation_euler.z=radians(a)
        old['reference']=cfg['basis']
        if auto:old['passage_width']=gap;old['passage_height']=clear
        q=Kit()
        ring=data['upper'][0]
        # Facade modules are oriented by actual footprint edges, including the U courtyard.
        winding=1 if sum(u[0]*v[1]-u[1]*v[0]for u,v in seg(ring,True))>0 else -1
        for u,v in seg(ring,True):
            if winding<0:u,v=v,u
            dv=Vector(v)-Vector(u);length=dv.length
            if length<3:continue
            angle=degrees(atan2(dv.y,dv.x));start=len(q.v)
            count=max(1,round(length/4.7));step=length/count
            for j in range(count):
                cx=step*(j+.5)
                px,py=frame(u,angle,cx,0)
                skip=auto and px>12 and abs(py)<gap/2+step/2
                for fl in range(5):
                    if skip and fl<2:continue
                    q.box(cx,-.07,fl*3.82+.83,step*.69,.19,2.74,'Window6')
                    q.box(cx,-.196,fl*3.82+2.52,step*.71,.09,.085,'White')
                    q.box(cx,-.19,fl*3.82+.83,.085,.09,2.74,'White')
                if j%2==0:
                    q.box(cx,-.22,20.35,1.82,1.1,1.45,'White')
                    q.box(cx,-.795,20.65,1.22,.07,.95,'Window6')
                    q.loft(rect(cx,-.22,2.18,1.34),rect(cx,-.22,.12,1.22),21.8,.74,'White')
            for j in range(count+1):
                px,py=frame(u,angle,j*step,0)
                foot=clear if auto and px>12 and abs(py)<gap/2+.42 else 0
                q.box(j*step,-.22,foot,.52,.55,h-foot,'White')
            for height in [4.35,16,19.72]:
                if auto and height<clear:continue
                q.box(length/2,-.22,height,length,.89,.33,'White')
            q.loft(rect(length/2,.9,length,2.5),rect(length/2,2.12,length, .15),20,3.32,'Slate6')
            q.box(length/2,2.16,23.26,length,.42,.22,'White')
            turn(q,start,angle)
            for i in range(start,len(q.v)):
                r,s,z=q.v[i];q.v[i]=r+u[0],s+u[1],z
        q.prism(ring,20.01,3.13,'Slate6',top='Roof')
        q.box(x,y,19.9,10.55,10.55,6.72,'Ivory6')
        q.box(x,y,26.62,11.35,11.35,.44,'White')
        if k!='W862959368':
            q.loft(rect(x,y,11,11),rect(x,y,5.6,5.6),27.06,4.95,'Slate6')
            q.box(x,y,32.01,5.88,5.88,.28,'White')
        if k=='W862959368':
            q.box(x,y,27.06,10.35,10.35,6.24,'Ivory6')
            q.loft(rect(x,y,10.85,10.85),rect(x,y,.28,.28),33.3,10.6,'Slate6')
            for side in range(4):
                j=len(q.v);clock(q,0,-5.21,30.23);turn(q,j,90*side)
                for i in range(j,len(q.v)):
                    u,v,l=q.v[i];q.v[i]=x+u,y+v,l
        if auto:
            q.box(x,20,19.91,10.55,10.55,6.71,'Ivory6')
            q.loft(rect(x,20,11,11),rect(x,20,5.6,5.6),26.62,5.33,'Slate6')
            for side in [-1,1]:
                for px in (15.3,26.5):q.round(px,side*3.45,0,.42,clear,'White')
        # A portico on the south-facing wing, aligned with its local facade.
        front={'W1114843831':(-11,-31.38),'W1114843832':(-10,-29.74),'W862959367':(-10,-29.87),'W862959368':(-36,-37.16)}
        fx,fy=front[k]
        q.box(fx,fy-1.42,-.09,14.4,4.1,.69,'Stone')
        for j in range(4):q.box(fx,fy-3.65-j*.36,-.09,14.4,.36,.69-.15*j,'Stone')
        columns(q,fx,fy-2.5,.6,4,3.72,7.5)
        q.box(fx,fy-1.48,8.1,15.25,4.4,.62,'White')
        q.screen(fx,fy-.82,.6,9,4.2,6)
        q.box(fx,fy-.79,16.58,12,.39,2.87,'Ivory6')
        if auto:q.box(28.73,.5,7.2,.36,12,3.05,'Ivory6')
        detail=make(q,title+' · 柱廊坡顶及立面','college',p,a)
        detail['academic_id']=k
        label(title,p,a,fx,fy-1,18.05,2.22,'college')
        if auto:label('自动化学院',p,a,28.96,.5,8.74,2.03,'college',90)

def fence(q,path,height,color='Fence6',mesh=True):
    for a,b in seg(path):
        u,v=Vector(a),Vector(b);length=(v-u).length
        count=max(1,ceil(length/3.2))
        for i in range(count+1):
            q.box(*u.lerp(v,i/count),-.06,.114,.114,height+.06,color)
        for h in [.1,height/2,height]:q.beam((*u,h),(*v,h),.075,color)
        if mesh:
            # One shared two-sided sheet per span with a cut-out wire material.
            j=len(q.v);q.v.extend([(*u,.1),(*v,.1),(*v,height),(*u,height)])
            q.face((j,j+1,j+2,j+3),'Wire6')
def wire():
    m=M['Wire6'];m.use_nodes=True
    tree=m.node_tree;nodes=tree.nodes
    xyz=nodes.new('ShaderNodeSeparateXYZ')
    coord=nodes.new('ShaderNodeTexCoord')
    tree.links.new(coord.outputs['Object'],xyz.inputs[0])
    def op(name,x,y):
        n=nodes.new('ShaderNodeMath');n.operation=name
        tree.links.new(x,n.inputs[0])
        if isinstance(y,(float,int)):n.inputs[1].default_value=y
        else:tree.links.new(y,n.inputs[1])
        return n.outputs[0]
    def line(x):
        return op('LESS_THAN',op('FRACT',op('MULTIPLY',x,4),0),.08)
    grid=op('MAXIMUM',line(xyz.outputs[2]),line(op('ADD',xyz.outputs[0],xyz.outputs[1])))
    shader=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs['Base Color'].default_value=(.016,.16,.057,1)
    tree.links.new(grid,shader.inputs['Alpha'])
    m.diffuse_color=(.025,.25,.09,.22)
def sports():
    a,b,c,d=[Vector(land['ring'][i])for i in [0,1,3,5]]
    def uv(x,y):return a.lerp(b,x).lerp(d.lerp(c,x),y)
    z=cfg['field_z']
    q=Kit()
    for i,path in enumerate(cfg['fences']):
        fence(q,[uv(*p)for p in path],4.3 if i<2 else 3.1)
    make(q,'风云 · 绿网及出入口','sport',h=z)
    def onfield(q,name,x,y,group='sport'):
        v=uv(1,y)-uv(0,y)
        return make(q,name,group,uv(x,y),degrees(atan2(v.y,v.x)),z)
    q=Kit()
    q.box(0,0,0,8,31,1.16,'Ivory6')
    for side in [-1,1]:
        for j in range(7):q.box(0,side*(15.66+.32*j),0,4,.32,1.16*(7-j)/7,'Stone')
    for j in range(9):
        q.box(-2.6,j*3.62-14.48,1.16,.36,.36,3.35,'White')
    q.box(-2.78,0,1.16,.28,30,3.35,'Ivory6')
    q.box(0,0,4.51,8.6,32.2,.35,'White')
    for y in [-11,-4,4,11]:q.box(3.94,y,0,.16,6,.94,'Granite')
    onfield(q,'风云 · 司令台',-.047,.151)
    q=Kit()
    for sign in [-1,1]:
        for i in range(11):
            t=i/11;u=(i+1)/11
            h=.15+1.85*t*t;g=.15+1.85*u*u
            j=len(q.v)
            q.box(0,sign*(11+5*(u+t)/2),0,8,5/11,1,'Stone')
            for k in range(j,len(q.v)):
                x,y,v=q.v[k];q.v[k]=x,y,v*(h if abs(y)<11+5*u-.01 else g)
        q.box(0,sign*17,0,8,2,2,'Granite')
    q.box(-4,1,0,2.8,9,.45,'Granite')
    for y in [-2,2]:q.box(1.6,y,0,.078,.078,.69,'Steel')
    q.box(1.6,0,.69,.085,5,.085,'Steel')
    onfield(q,'风云 · 滑板弧坡与滑杆',.851,.19)
    q=Kit()
    for i in range(9):
        y=i*6-24
        for x in [-2,1.5]:
            for j in [-1,1]:q.round(x,y+j,0,.068,2.23 if x<0 else 1.11,'Apparatus')
            q.beam((x,y-1,2.23 if x<0 else 1.11),(x,y+1,2.23 if x<0 else 1.11),.09,'Apparatus')
        if i%2==0:
            q.box(2.35,y,0,.13,.13,1.11,'Apparatus')
            q.box(2.35,y,1.11,.09,2.14,.09,'Apparatus')
    onfield(q,'风云 · 运动器材区',.769,.557)
    for y,s in [(.072,1),(.545,-1)]:
        q=Kit()
        for x in [-3.66,3.66]:
            q.round(x,0,0,.065,2.44,'White')
            q.beam((x,0,2.44),(x,1.8*s,.04),.055,'White')
        q.box(0,0,2.44,7.45,.13,.13,'White')
        onfield(q,'风云 · 球门',.4345,y)
def research():
    origin=cfg['farm_origin'];angle=cfg['farm_rotation']
    def place(q,name):make(q,name,'farm',origin,angle)
    # Erase legacy plot markings only, keep unrelated parking lines.
    o=S.objects['停车分隔与观测样地']
    bm=bmesh.new();bm.from_mesh(o.data)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if -660<(o.matrix_world@f.calc_center_median()).x<-500],context='FACES')
    bm.to_mesh(o.data);bm.free()
    q=Kit()
    for xa,xb in [(6,32),(35,61),(64,123)]:
        fence(q,rect((xa+xb)/2,33,xb-xa,40)+[(xa,13)],1.22,'Rail',False)
        for i in range(4):
            for j in range(2 if xa<60 else 4):
                x=xa+4+j*6+(i%2)*2;y=18+i*8
                q.round(x,y,-.08,.085,1.6,'Steel',n=8)
                if (j+i)%3==0:
                    for k in range(4):q.box(x,y,1.29+.14*k,.77,.66,.085,'White')
                    q.loft(rect(x,y,.88,.76),rect(x,y,.54,.48),1.84,.18,'White')
                else:q.round(x,y,1.5,.23,.44,'White',n=10)
    for x,y,h in [(7,49,10),(33,47,8),(63,51,11),(94,54,13),(120,44,9),(122,16,12)]:
        q.round(x,y,-.1,.115,h,'White',.048)
        q.box(x,y,h-.5,1.48,.06,.06,'Rail')
        for s in [-1,1]:q.round(x+s*.69,y,h-.5,.1,.36,'White')
    q.round(5,43,-.1,.27,2.94,'Steel')
    j=len(q.v)
    q.round(0,0,0,.31,1.1,'White',2.12,24)
    for k in range(j,len(q.v)):
        x,y,z=q.v[k];q.v[k]=5+x,43+.64*y-.77*z,2.75+.77*y+.64*z
    place(q,'气象综合观测基地 · 围栏百叶箱与仪器')
    q=Kit()
    for x in [90,97,108,115]:
        for y in ([84,96,108,120,131] if x<100 else [84,96,108,120]):
            q.round(x,y,-.07,2.44,3.5,'Chamber6',2.44,10)
            q.round(x,y,3.43,2.45,1.09,'Chamber6',1.53,10)
            for i in range(8):
                t=i*pi/4;q.round(x+2.4*cos(t),y+2.4*sin(t),0,.047,3.46,'Steel',n=6)
    for x,y in [(74,149),(83,149),(74,160),(83,160),(74,171),(83,171)]:
        q.round(x,y,0,2.55,3.7,'Chamber6',2.47,10)
        q.round(x,y,3.7,2.48,1,'Chamber6',1.4,10)
    for x in [135,148]:
        for y in ([19,32,47,63,77] if x==135 else [37,52,67]):
            q.box(x,y,-.09,3.45,7.4,1.88,'White')
            for k in range(11):q.box(x,y-3.32+k*.66,1.79,3.37,.064,1.55,'Steel')
            for s in [-1,1]:q.box(x+1.64*s,y,3.25,.08,7.4,.075,'Steel')
    place(q,'农业气象试验站 · 试验舱及仪器架')
    q=Kit()
    for x,w in [(21,34),(77,68)]:
        q.box(x,68,-.11,w,7,4.12,'Ivory6');q.box(x,68,4.01,w+.52,7.48,.31,'Stone')
        q.screen(x,64.39,.68,w-.8,2.45,int(w/2))
    q.box(40.5,68,-.1,5,7.6,5.8,'Chamber6')
    for i in range(18):q.box(111.16+i*.31,68,-.09,.31,3.4,4.41-.24*i,'Stone')
    for x,y,w,d,h in [(94,136,16,4,3.2),(112,139,15,5,3.1),(141,117,14,6,4),(148,91,16,20,6)]:
        q.box(x,y,-.1,w,d,h,'Ivory6');q.box(x,y,h-.1,w+.44,d+.44,.38,'Roof')
        q.screen(x,y-d/2-.08,.5,w-1,2.4,5)
    place(q,'观测基地 · 长廊与实验用房')
    q=Kit()
    q.box(121,82,-.09,.29,.29,3.6,'Steel')
    q.box(121,82,2.7,6.5,.34,3.36,'Granite')
    q.box(121,81.8,2.92,6.06,.09,2.92,'Display6')
    place(q,'气象观测基地 · 显示屏')
    q=Kit()
    q.box(113,5,-.1,6.2,2.15,.32,'Granite')
    q.box(112,5,.22,1.35,1.14,1.78,'Stone')
    q.loft(rect(112,5,1.1,.69),rect(112,5,1.62,.74),2,.77,'Bronze')
    q.loft(rect(112,5,1.62,.74),rect(112,5,.5,.48),2.77,.22,'Bronze')
    q.round(112,5,2.99,.2,.19,'Bronze')
    q.round(112,5,3.18,.22,.45,'Bronze',.36,10)
    q.round(112,5,3.63,.36,.29,'Bronze',.13,10)
    q.box(114.6,5,.22,.37,.81,2.75,'Granite')
    place(q,'王鹏飞雕塑 · 示意胸像与碑座')

def apply():
    global font
    font=bpy.data.fonts.load('C:/Windows/Fonts/simhei.ttf')
    for key,title in [('farm','气象观测及农田'),('sport','风云赛场'),('college','学科楼'),('lib','图书馆台基与入口')]:
        C[key]=bpy.data.collections.new('中苑 · '+title);S.collection.children.link(C[key])
    for name,col in [('Fence6',(.02,.21,.07)),('Wire6',(.02,.21,.07)),('Window6',(.09,.21,.39)),
                     ('Letter',(.98,.52,.045)),('Apparatus',(.03,.29,.62)),('Ivory6',(.69,.656,.594)),
                     ('Slate6',(.067,.131,.256)),('Chamber6',(.136,.38,.49)),('Display6',(.018,.026,.046))]:
        material(name,col)
    wire();library();colleges();sports();research()
    # Existing generic tree instances obstructing the surveyed uses, reversible in the outliner.
    retired=[]
    for o in S.objects:
        if not o.name.startswith('Tree ') or o.hide_render:continue
        x,y=o.location.xy
        if (-633<x<-485 and 88<y<198) or (-63<x<25 and 125<y<136) or o.name in ('Tree 1.892','Tree 1.067','Tree 0.634'):
            retired.append(o.name);o.hide_render=True;o.hide_viewport=True
            o['reason']='中苑 · 观测场地、架空通路或场地台阶冲突'
    S['central_detail_trees']=','.join(retired)
    bpy.data.fonts.remove(font)
    S['detail_basis']=cfg['basis']


