"""West additions. All dimensions inferred, units metres."""
from geometry import *
cfg=read(R/'data/west/corrections.json')
cc=cfg['CC']
def place(q,key,xy=None,angle=None,src='CC'):
    if 'West' not in C:
        C['West']=bpy.data.collections.new('西苑 · 实景校正')
        S.collection.children.link(C['West'])
    o=q.finish(key,'West')
    o.location=(*(xy or cc['origin']),0)
    o.rotation_euler.z=radians(cc['angle'] if angle is None else angle)
    o['evidence']=json.dumps(cfg[src],ensure_ascii=False)
    o['accuracy']='estimated';o['detail_id']=key
    return o

def entrance():
    old=S.objects['WY9-10-stairs']
    u,v=next(x['axis']for x in read(R/'data/west/links.json')['links']if x['id']=='WY9-10')
    opposite=old.copy();C['West'].objects.link(opposite)
    opposite.name='WY9-10 · 西门与三级台阶'
    opposite.location=(*(u[i]+v[i]-old.location[i] for i in [0,1]),0)
    opposite.rotation_euler.z+=pi
    opposite['west053']='WY9-10-west'
    for side,door in [('east',old),('west',opposite)]:
        door['evidence']=cfg['WY9-10']['source']
        q=Kit()
        for x in [-1.87,-.93,.93,1.87]:
            q.box(x,-.31,.5,.072,.085,2.68,'Ink')
        for x in [-.13,.13]:
            q.box(x,-.34,1.4,.052,.09,.58,'Brass')
        for x in [-2.31,2.31]:
            for y,z in [(-.31,.497),(-1.53,.497),(-2.26,.207)]:q.round(x,y,z,.035,.88,'Rail',n=8)
            q.beam((x,-.31,1.38),(x,-1.53,1.38),.066)
            q.beam((x,-1.53,1.38),(x,-2.29,1.085),.066)
        place(q,'WY9-10-'+side+'-hardware',door.location.xy,degrees(door.rotation_euler.z),'WY9-10')
    return [o.name for o in S.objects if o.name.startswith('WY') and o.get('steps') and '9-10' not in o.name]

def lin():
    # The sports panorama looks toward the long northwest elevation.
    lin=cfg['LIN'];a,b=lin['edge']
    p=tuple((u+v)/2 for u,v in zip(a,b))
    theta=degrees(atan2(a[1]-b[1],a[0]-b[0]))
    z=lin['center_z']
    image=bpy.data.images.load(str(L/'logo.png'));image.pack()
    mat=bpy.data.materials.new('校标 · 本地研究');mat.use_nodes=True
    t=mat.node_tree;n=t.nodes;l=t.links.new
    tex=n.new('ShaderNodeTexImage');tex.image=image;tex.extension='CLIP'
    bs=next(i for i in n if i.type=='BSDF_PRINCIPLED');l(tex.outputs['Color'],bs.inputs['Base Color']);l(tex.outputs['Alpha'],bs.inputs['Alpha'])
    bs.inputs['Emission Strength'].default_value=.22;l(tex.outputs['Color'],bs.inputs['Emission Color'])
    M['VI']=mat
    mat.diffuse_color=(.97,.965,.94,1)
    source=read(L/'mark.json')
    for side,start,end,factor in [('north',b,a,1),('south',(-657.996,-301.145),(-617.408,-278.047),.86)]:
        p=tuple((u+v)/2 for u,v in zip(start,end))
        theta=degrees(atan2(end[1]-start[1],end[0]-start[0]))
        q=Kit()
        for i in range(64):
            def pt(j):return ((-19+1.76*cos(j*pi/32))*factor,-.62,z+1.76*sin(j*pi/32)*factor)
            q.face((len(q.v),len(q.v)+1,len(q.v)+2),'Badge')
            q.v.extend([(-19*factor,-.62,z),pt(i),pt(i+1)])
        q.box(-19*factor,-.3,z-.42,.81,.64,.84,'Ink')
        plate=place(q,'LIN · '+side+' · 校徽底盘',p,theta,'LIN')
        plate['building_id']='W1245445293'
        q=Kit();idx={};uv=[]
        for tri in source:
            face=[]
            for x,y in tri:
                xx,zz=((-19+(x-33)*3.42/66,(y-33)*3.42/66) if x<75 else
                       (2.5+(x-208.5)*38.3/243,(y-44)*5.62/44))
                if (x,y) not in idx:
                    idx[x,y]=len(q.v)
                    q.v.append((xx*factor,-.695,z+zz*factor));uv.append((x/330,y/66))
                face.append(idx[x,y])
            if cross(*tri)<0:face.reverse()
            q.face(face,'VI')
        o=place(q,'LIN · '+side+' · 南京信息工程大学',p,theta,'LIN')
        layer=o.data.uv_layers.new()
        for i,loop in enumerate(o.data.loops):layer.data[i].uv=uv[loop.vertex_index]
        o['building_id']='W1245445293';o['notice']='仅本地复原，公开分发前须核实授权'
        o['elevation_side']=side
        o.visible_shadow=False
        # Backing plate follows the letter outlines. It remains behind the white face.
        outline=Kit();points={}
        for tri in read(L/'rim.json'):
            face=[]
            for xy in tri:
                x,y=xy
                if (x,y) not in points:
                    points[x,y]=len(outline.v)
                    outline.v.append(((2.5+(x-208.5)*38.3/243)*factor,-.616,z+(y-44)*5.62/44*factor))
                face.append(points[x,y])
            if cross(*tri)<0:face.reverse()
            outline.face(face,'Ink')
        border=place(outline,'LIN · '+side+' · 校名字背',p,theta,'LIN')
        border['building_id']='W1245445293'

def shops():
    # Container corner above the return shop, terrace on the south block.
    q=Kit()
    for x in [-13.8,-8.6]:
        for y in [-11.6,-4.1]:q.box(x,y,4.69,.18,.18,3.17,'Ink')
    q.box(-11.2,-7.85,7.82,5.68,8.1,.23,'Ink')
    q.screen(-11.2,-11.73,4.71,5.12,3.04,4)
    q.box(-8.56,-7.85,4.71,.11,7.48,3.07,'Glass')
    for i in range(7):q.box(-8.45,-11.58+i*1.24,4.7,.13,.1,3.17,'Ink')
    for i in range(39):q.box(-10.9+i*.57,12.68,.1,.11,.11,4.29,'Amber')
    q.box(-1,-15.6,4.65,14,5.47,.11,'Timber')
    q.box(-4.9,-16.71,4.76,6.05,3.12,2.98,'Ink')
    q.box(-4.9,-15.09,4.78,5.9,.1,2.8,'Glass')
    for i in range(6):q.box(-7.8+1.16*i,-14.97,4.76,.08,.09,2.89,'Frame')
    # Split the blank end wall into framed panes looking out onto the verge.
    for i in range(4):
        y=-17.58+1.24*i
        q.box(6.055,y,.34,.097,1.17,2.84,'Glass')
        q.box(6.1,y-.59,.16,.12,.083,3.35,'Ink')
    q.box(6.125,-15.68,3.27,.25,5.27,.65,'Ivory')
    for i in range(15):q.box(6.13,-18.27+i*.36,3.95,.135,.06,.49,'Bronze')
    for i in range(2):
        x=-4.5+i*1.78
        q.box(x,5.67,.18,1.36,.83,.62,'Stone')
        for j in range(5):q.round(x-.5+j*.245,5.66,.8,.22,.33+.16*cos(j*4),'Hedge',.11,7)
    for x in [7.5,10]:
        q.box(x,9,4.68,.105,.105,1.06,'Rail')
    q.guard((6.2,6.92,4.68),(10.84,6.92,4.68),1,1.3,3)
    q.guard((-8,-12.88,4.76),(6,-12.88,4.76),1.12,1.6,4)
    q.guard((6,-16.34,4.76),(6,-18.24,4.76))
    q.guard((-1.9,-18.24,4.76),(6,-18.24,4.76))
    for x,y,z,r in [(1,-15.85,4.76,2.04),(4,-8,.068,1.65)]:
        q.round(x,y,z,.052,2.55,'Rail')
        q.round(x,y,z+2.46,r,.57,'Ceramic' if z>1 else 'Ivory',.085,8)
        q.round(x,y,z,.09,.8,'Rail');q.round(x,y,z+.8,.79,.082,'Timber')
        for j in range(4):
            xx=x+1.11*cos(j*pi/2);yy=y+1.11*sin(j*pi/2)
            q.box(xx,yy,z+.41,.46,.46,.09,'Ink')
            for dx in [-.18,.18]:q.box(xx+dx,yy,z,.055,.37,.41,'Rail')
    for i in range(24):
        q.box(7.5,-7.6-i*.29,.068+i*.1955,2.21,.298,.1955,'Stone')
        if i%4==0:
            for xx in [6.45,8.55]:q.box(xx,-7.6-i*.29,.068,.065,.065,1.1+i*.1955,'Rail')
    # Flight rises towards the deck at the south end.
    for x in [6.64,8.36]:
        q.beam((x,-7.49,.05),(x,-14.5,4.51),.19,'Rail')
        q.box(x,-16,.068,.14,.14,4.49,'Rail')
    q.box(7.31,-15.39,4.56,2.63,1.94,.2,'Stone')
    for x in [6.45,8.55]:
        q.beam((x,-7.6,1.17),(x,-14.42,5.77),.085)
        q.box(x,-14.42,.068,.09,.09,5.7,'Rail')
    q.guard((8.55,-14.42,4.76),(8.55,-16.32,4.76))
    q.guard((8.55,-16.32,4.76),(6,-16.32,4.76))
    import random
    rng=random.Random(503)
    for x in [-4,4]:
        for i in range(34):
            q.round(x+rng.uniform(-.9,.9),-1+rng.uniform(-.6,.6),.61,.18,rng.uniform(.34,.7),'Bud'+rng.choice(['01','10','21']),.065,6)
    place(q,'CC · 二层转角房与露台')


def statue():
    """Measured visually as ratios to the adjacent deck. Local -Y faces the viewer."""
    q=Kit()
    dark,gold,metal='Motor','Taxi','Steel'
    def body(x,y,z,w,d,h,m,tw=.79,td=.8,dx=0):
        q.loft(rect(x,y,w,d),rect(x+dx,y,w*tw,d*td),z,h,m)
    def hub(x,y,z,r,axis,color):
        n=14
        def point(i,l):
            a=i*tau/n
            return (x+l,y+r*cos(a),z+r*sin(a)) if axis else (x+r*cos(a),y+l,z+r*sin(a))
        start=len(q.v)
        for l in [-.28*r,.28*r]:
            q.v.extend(point(i,l) for i in range(n))
        idx=list(range(start,start+n))
        if not axis:idx.reverse()
        q.face(idx[::-1],color);q.face([i+n for i in idx],color)
        for a,b in seg(idx,True):q.face((a,b,b+n,a+n),color)
    body(0,0,3.42,.94,.76,.72,dark,1.62)
    body(0,0,4.05,1.21,.8,1.45,dark,1.55,1.18)
    for s in [-1,1]:
        x=1.34*s
        q.box(x,0,.075,1.07,1.35,.079,metal)
        body(x,-.1,.154,1.04,1.21,.68,dark,.68,.72)
        body(x,-.58,.16,.78,.48,.41,gold,.15,.44,.13*s)
        for i in [-1,1]:
            hub(x+i*.48,0,.62,.46,1,dark)
            hub(x+i*.6,0,.62,.289,1,metal)
            hub(x+i*.69,0,.62,.16,1,dark)
        knee=(.89*s,-.15,2.23);hip=(.52*s,0,3.73)
        q.beam((x,.1,.62),knee,.58,dark,.68)
        for t in [-1,1]:
            q.beam((x+t*.24,-.3,.84),(.89*s+t*.24,-.48,2.19),.102,metal)
        q.beam((x+.25*s,0,.89),(1.22*s,-.2,2.22),.215,gold,.73)
        q.beam(knee,hip,.57,dark,.69)
        q.beam((s,-.44,2.41),(.61*s,-.34,3.71),.45,gold,.21)
        body(.94*s,-.45,1.98,.53,.45,.55,gold,1.38)
        q.beam((.64*s,-.36,3.99),(1.04*s,-.41,5.4),.14,gold)
        for j in range(3):
            q.beam((.09*s,-.475,4.11+j*.23),(.49*s,-.475,4.27+j*.23),.095,gold)
        body(.735*s,-.44,4.94,.68,.47,.64,gold,1.48,1)
        q.beam((.03*s,-.71,5.35),(1.14*s,-.71,5.51),.112,dark)
        hub(.77*s,-.69,5.115,.116,0,'Ivory')
        q.beam((.55*s,-.25,5.51),(.93*s,0,6.25),.092,gold)
        shoulder=(1.32*s,0,5.37);elbow=(1.85*s,-.06,4.48)
        q.beam((.7*s,0,5.21),shoulder,.57,metal)
        q.beam(shoulder,elbow,.49,dark)
        q.beam((1.26*s,0,5.99),(1.77*s,0,5.03),.158,gold,.84)
        wrist=(1.23*s,-.85,4.03) if s<0 else (1.72*s,-.73,4.32)
        q.beam(elbow,wrist,.43,gold)
        for pos in [shoulder,elbow,wrist]:
            a,b,c=pos
            hub(a,b-.31,c,.226,0,metal);hub(a,b-.389,c,.11,0,dark)
        for i in range(4):q.box(wrist[0]+(i-1.5)*.111,wrist[1]-.13,wrist[2]-.33,.099,.32,.255,metal)
    hub(0,-.48,4.98,.217,0,metal);hub(0,-.56,4.98,.14,0,dark)
    body(0,0,5.56,.39,.53,.34,metal)
    body(0,-.07,5.77,.4,.61,.53,dark,1.61,1.13)
    body(0,-.08,6.22,.8,.75,.31,gold,.61,.7)
    q.box(0,0,6.54,.096,.38,.074,dark)
    for s in [-1,1]:
        q.beam((.25*s,-.34,5.86),(.39*s,-.25,6.29),.126,gold)
        q.beam((.09*s,-.421,6.09),(.226*s,-.421,6.14),.065,'Badge')
        q.beam((.16*s,-.422,5.87),(.08*s,-.422,6.02),.099,metal)
    place(q,'CC · 大黄蜂街头雕塑',frame(cc['origin'],cc['angle'],*cc['figure']),cc['angle']+79)


def shrubs(obj):
    # Low masses follow the inside of the traced planting beds, avoiding curb gaps.
    import random
    rng=random.Random(149)
    q=Kit();outside=[];accepted=[]
    for p in obj.data.polygons:
        if p.normal.z>.9:continue
        v=[obj.data.vertices[i].co.xy for i in p.vertices if obj.data.vertices[i].co.z>0]
        if len(v)==2:outside.append(v)
    from mathutils.geometry import intersect_point_line
    for p in obj.data.polygons:
        if p.normal.z<.9 or p.area<.032:continue
        a,b,c=[obj.data.vertices[i].co.xy for i in p.vertices]
        for i in range(2+int(p.area*6)):
            w=rng.random();v=rng.random()*(1-w)
            xy=a*w+b*v+c*(1-v-w)
            if any((xy-x).length<.48 for x in accepted):continue
            def gap(a,b):
                point,t=intersect_point_line(xy,a,b)
                return (xy-(a if t<0 else b if t>1 else point.xy)).length
            if min((gap(*edge)for edge in outside),default=0)<.25:continue
            accepted.append(xy)
            for j in range(5):
                q.round(xy.x+.124*cos(1.25*j),xy.y+.124*sin(1.25*j),.032,.145,rng.uniform(.25,.6),'Bud'+rng.choice(['01','10','20']),.07,6)
    if accepted:
        o=place(q,'香樟路 · 下层灌木',(0,0),0,'street')
        o['clusters']=len(accepted)

