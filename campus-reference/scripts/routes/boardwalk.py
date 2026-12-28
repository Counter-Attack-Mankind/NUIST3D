"""Lakeside drive, planting, pier, deck supports and details seen from the bicycle."""
from lagoon import *
def slender(s):
    # Retain E5's forked primary limbs and the precise endpoints of their 220
    # finer branches. Rebuild the dangling crown with tapering fronds, without
    # thousands of capped prismatic stems hidden inside the leaves.
    origin=bpy.data.meshes['E5 · 西岸 · 垂枝柳']
    boughs=origin.copy()
    bm=bmesh.new();bm.from_mesh(boughs)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index!=0],context='FACES')
    bm.to_mesh(boughs);bm.free();boughs.update()
    q=Shape()
    q.v.extend(tuple(v.co)for v in boughs.vertices)
    for p in boughs.polygons:q.face(tuple(p.vertices),'E5 · 柳枝')
    bpy.data.meshes.remove(boughs)
    # Replicate the old bough ends instead of replacing trunk silhouettes.
    for j in range(11):
        a=j*2.4
        d=Vector((cos(a),sin(a),0));n=Vector((-d.y,d.x,0));z=Vector((0,0,1))
        high=4.96+j*.395
        elbow=Vector((.12,0,2.21))+d*(.7+.34*sin(j))+z*((high-2.21)*.58)
        for side in [-1,1]:
            tip=d*(2.89+.44*sin(j*4)-.131*j)+n*(.79*side)+z*(high+.2*side)
            for k in range(10):
                start=tip.lerp(elbow,.074*k)
                end=start+n*(.8*sin(2*k+j))+d*(.3+.2*cos(k))+z*(.48+.29*cos(j+k))
                for l in [-1,1]:
                    r=a*3.281+k*3.1414+side*1.321+l*1.718
                    length=min(end.z-2.32,2.81+1.297*cos(r*1.443))
                    def point(u):
                        return end+d*(.51*sin(u*2.67)+.08*u*cos(6*u+r))+n*(l*u*(.366+.108*sin(u*6.82+r)))-z*(u*length)
                    old=end
                    vec=d*cos(r)+n*sin(r)
                    for step in range(5):
                        u=(step+1)*.2
                        p=point(u)
                        root=old
                        width=(.026-.018*u)*vec
                        q.plate([old-width,old+width,p+width*.68,p-width*.68],'E5 · 柳梢')
                        for sign in [-1,1]:
                            theta=r+step*1.073+sign*1.665
                            normal=d*cos(theta)+n*sin(theta)
                            mid=root.lerp(p,.47)+normal*(.119-.045*u)
                            q.plate([root,mid+z*.104,p,mid-z*.142-normal*.077],
                                    'E5 · 柳叶' if (step+j+l)%4 else 'E5 · 柳梢')
                        old=p
    obj=q.part(s,'湖畔 · 柳梢',False)
    mesh=obj.data
    bpy.data.objects.remove(obj,do_unlink=True)
    return mesh
def rails(q,path,steel=False):
    for a,b in seg(path):
        length=dist(a,b)
        num=ceil(length/1.637)
        for j in range(num+int(b==path[-1])):
            x,y=np.array(a)+(np.array(b)-a)*j/num
            if steel:q.round(x,y,-.119,.034,1.132,'satin',n=7)
            else:
                q.box(x,y,-.159,.131,.131,1.093,'bronze')
                q.box(x,y,.91,.153,.153,.048,'coated')
                q.round(x,y,.92,.035,.106,'satin',n=7)
        q.line((*a,1.022),(*b,1.022),.043,'satin',8)
        for i in range(1,(4 if steel else 7)):
            q.beam((*a,i/(4 if steel else 7)),(*b,i/(4 if steel else 7)),.028 if steel else .015,'rail')
def landings(s,spec):
    q=Shape()
    for x,y,ang,w,d,t in spec['decks']:
        start=len(q.v)
        n=round(w/.189)
        for j in range(n):
            q.box(-w*.5+(j+.5)*w/n,0,-.066,w/n-.004,d,.066,'wood deck' if j%4 else 'E5 · 防腐木')
        q.box(0,0,-.154,w-.036,d-.036,.087,'bronze')
        for u in np.linspace(.27-w*.5,w*.5-.27,4):
            q.box(u,0,-.316,.191,d-.011,.162,'coated')
            for v in [.352-d*.5,d*.5-.352]:
                q.box(u,v,-1.82,.258,.258,1.51,'stone')
        a=w*.5-.1;b=d*.5-.091
        rails(q,[(-a,-b),(-a,b),(a,b),(a,-b)])
        q.rotate(start,ang,x,y,.064)
    q.part(s,'临江楼 · 木平台、承台与临水栏杆')
def gardens(s,spec):
    q=Shape()
    willow=slender(s)
    for o in S.objects:
        if o.name.startswith('R11 · 群英河南 · 柳树'):o.data=willow
    for i,pt in enumerate(spec['linWillows']):
        instance(s,willow,pt,i*148+39,'临江楼 · 岸柳',(.93+.13*cos(i),.89+.059*sin(i),.98+.157*sin(i*2.881)))
    for i,(x,y,z) in enumerate(spec['linTrees']):
        # Young trees, wrapped trunks with three angled braces.
        w=7.36+.45*cos(i*1.745)
        instance(s,bpy.data.meshes['Tevy · european-beech'],(x,y,z),i*79+17,'临江楼 · 支护新树',(.786*w,.79*w,w))
        for j in range(3):
            a=j*2*pi/3+.28
            q.line((x+.929*cos(a),y+.929*sin(a),z-.224),(x+.107*cos(a),y+.107*sin(a),z+1.802),.034,'coated',5)
        q.round(x,y,z+.055,.134,1.111,'aqua',.112,8)
        q.round(x,y,z+1.634,.149,.137,'joint',n=8)
    for x,y,z in spec['linPoles']:
        q.round(x,y,z-.156,.068,1.645,'graphite',n=8)
        q.round(x,y,z+1.481,.077,1.53,'ivory',n=8)
        for a in np.arange(4)*pi/2:q.box(x+.073*cos(a),y+.073*sin(a),z+1.48,.024,.024,1.53,'graphite')
        q.round(x,y,z+3.003,.086,.152,'graphite',n=8)
    q.part(s,'临江楼 · 竖条园灯、三脚树撑')
    for i,pt in enumerate(spec['linHedge']):
        instance(s,bpy.data.meshes['Tevy · hazel-shrub'],pt,109*i,'临江楼 · 低篱',(1.12,1.11,.678+.119*cos(i*1.736)))
    a=Route(spec['lin'])
    for j,(side,b,tend) in enumerate([(1,22,30.12),(-1,23,30.12),(1,35.29,46.7),(-1,35.05,46.12),(-1,53,57.2)]):
        for i,t in enumerate(np.arange(b,tend,1.117)):
            x,y,yaw=a.at(t,side*((2.476 if t>51 else 3.043)+.092*sin(i*2.965)))
            for part in 'BMF':
                mesh=bpy.data.meshes['V9 V9.'+part+' cycle-'+str((j+i)%3)]
                instance(s,mesh,(x,y,.050),yaw+side*(76+11*sin(i*1.981+j)),'临江楼 · 非机动车',solid=part=='B').name='R11.'+part+' 临江楼电车'
def run():
    s=Site('R11-LIN','R1750–1793 与校方临江楼 2023 年航拍、隔湖照片',(0,0),0)
    spec=applygrid(s,'lin_plan')
    smooth_grades(S.objects['R11 · 临江楼 · 湖岸起伏花境'])
    landings(s,spec)
    gardens(s,spec)
    turn(s,spec)



def turn(s,spec):
    a=Route(spec['lin'])
    q=Shape()
    # R1787 left retaining kerb and slatted railing, stopping short of red bridge.
    def rail(t0,t1,d,z):
        for i,t in enumerate(np.linspace(t0,t1,ceil((t1-t0)/1.63)+1)):
            x,y,r=a.at(t,d)
            q.round(x,y,z-.125,.054,1.248,'satin',n=8)
            if i:
                q.segment((x,y),prev,.247,-.17,z+.17,'ivory')
                for h in np.linspace(.076,1.07,9):
                    q.beam((*prev,z+h),(x,y,z+h),.052 if h>1 else .028,'satin')
            prev=x,y
    rail(157.2,189.8,2.567,.364)
    def bollard(t,d,h):
        x,y,r=a.at(t,d)
        q.round(x,y,h-.062,.233,.145,'stone',.201,n=12)
        q.round(x,y,h+.083,.198,.048,'curb',.151,n=12)
        start=len(q.v)
        for b in np.linspace(-1.13,1.46,9):
            q.v.extend((x+.233*cos(b)*cos(r),y+.233*cos(b)*sin(r),h+.328+.233*sin(b))for r in np.arange(12)*pi/6)
        for j in range(8):
            for i in range(12):
                u=start+j*12+i;v=start+j*12+(i+1)%12
                q.face((u,v,v+12,u+12),'paving')
        q.face(tuple(range(start+96,start+108)),'paving')
    bollard(224.287,-.045,.033)
    bollard(17.23,3.45,.052)
    q.part(s,'临江楼 · 南侧白墙钢栏与球形石墩')
    willow=S.objects['R11 · 临江楼 · 岸柳'].data
    for t,d in [(161,6.75),(169,7.87),(176,7.535),(184,7.12),(188,5.83),(201,6.13),(209,6.45)]:
        x,y,_=a.at(t,d)
        if dist((x,y),(-569.17,-434.02))>2.7:
            instance(s,willow,(x,y,-.146),t*17,'临江楼南 · 柳树',(1.06,1,1.023))
    hedge=bpy.data.meshes['Tevy · hazel-shrub']
    pine=bpy.data.meshes['Tevy · juniper-shrub']
    for start,end,d in [(64,72,-4.36),(90,98,-4.31),(111,119,-4.84),(128,135,-4.954),(143,154,-4.145),(172,187,-3.57),(195,223,-3.98),(200,221,3.967)]:
        for i,t in enumerate(np.arange(start,end,1.48)):
            x,y,r=a.at(t,d+.136*cos(i*2))
            z= -.137 if t>165 else -.067
            kind=hedge if i%4!=2 else pine
            instance(s,kind,(x,y,z),r+55*i,'临江楼 · 常绿灌丛',(1.39,1.304,1.86-.51*cos(t*1.81)))

