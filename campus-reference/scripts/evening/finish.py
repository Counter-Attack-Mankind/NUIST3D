"""Field review of the final approaches. Recompute in the existing object frames."""
from core import *
s=Site('E12-JOINT','资料3-8、9、10，复核实模风云剧场西南角、标高和铺砖分界。',origin,0)
t=Site('E12-HERB','资料3-18、20、22，详拍大学校园第116集 155–185s。踏步北侧乔灌草位置按栏杆柱距估算。',origin,0)

def road():
    # The existing plinth extends beyond the actual projection of the building
    # at the tangent point of the kerb. Clip the corner back to the wall edge.
    o=S.objects['W862952697 · 风云剧场']
    n=0
    for v in o.data.vertices:
        p=o.matrix_world@v.co
        if p.z<=.061 and abs(p.x-82.893)<.0002 and abs(p.y+26.370)<.0002:
            v.co=o.matrix_world.inverted()@Vector((82.6909,-25.4976,p.z))
            n+=1
    assert n>=2
    o.data.update();record(o,s,'plinth return')
    for name,x0,x1,y0,y1 in [('R971602094_0 service',77,83,-26.94,-26.5),
                         ('R971602079_0 1960街区',34.5,39.6,-40.41,-39.8)]:
        o=S.objects[name]
        assert o.matrix_world==Matrix.Identity(4)
        count=0
        for v in o.data.vertices:
            x,y,z=v.co
            if x0<x<x1 and y0<y<y1 and z>.033:
                # Older vertical skirts can have a separate edge just below
                # their surface. Keep that differential without folding faces.
                v.co.z=.033 if z>.0373 else z-.0044
                count+=1
        assert count>3
        o.data.update();record(o,s,'match avenue at 33 mm')
    # Preserve the R11 red-block region alongside the graded avenue and
    # extend it to the end of the flare. Use a shared world UV grid.
    for k in ['R11 · 中苑干道 · 路缘与人行道','E12 · 风云剧场东 · 降坡树池与铺装收口']:
        o=S.objects[k]
        assert o.matrix_world==Matrix.Identity(4)
        mesh=o.data
        def idx(m):
            if mesh.materials.find(M[m].name)<0:mesh.materials.append(M[m])
            return mesh.materials.find(M[m].name)
        walk,block=idx('walk'),idx('block')
        n=0
        layer=mesh.uv_layers.active
        for p in mesh.polygons:
            if p.material_index==walk:
                x,y,z=p.center
                if k.startswith('E12') or (150.1<x<161.61 and 1.2<y<19.2):
                    p.material_index=block
                    n+=1
            if p.material_index==block and p.normal.z>.6:
                for i in p.loop_indices:
                    layer.data[i].uv=mesh.vertices[mesh.loops[i].vertex_index].co.xy/3.6
        assert n>4
        mesh.update()
        record(o,s,'join paver courses')
def reeds():
    # Narrow arched leaves in a basal rosette. A clustered clump seen on the
    # small strip of soil between the upper path and the timber landing.
    for k,c in [('reed high','84944c'),('reed deep','516c39'),('reed stem','b3a578')]:
        finish_material(k,c,.849).use_backface_culling=False
    q=E()
    for i in range(96):
        a=i*2.39996
        out=Vector((cos(a),sin(a),0))
        side=Vector((-sin(a),cos(a),0))
        h=.238+.207*(1+cos(i*9.624))*.5+.11*(1-i/96)
        w=.0053+.0058*(1+sin(i*13))*.5
        root=.026+.149*i/96
        span=.105+.201*i/96
        def place(f):
            p=out*(root+span*f**1.94)+Vector((0,0,h*(f*1.67-.77*f*f)-.069))
            cross=(side*cos(f*.81)+out*sin(f*.81))*w*(1-f**3*.967)
            return p-cross,p+cross
        for j in range(5):
            u,v=place(j/5)
            a0,b0=place((j+1)/5)
            q.plate([u,v,b0,a0],('reed stem' if j>2 else 'reed deep') if i%11==1 else ('reed high' if j>2 else 'reed deep'))
    o=q.add(t,'栈道岸坡 · 细叶草丛',False)
    return o
def garden():
    patch(t.key,t.ref,'garden12')
    bpy.context.view_layer.update()
    beds=['E12 · 见山园 · 阶北缓坡','E12 · 天鹅湖东岸 · 上层红道与栈道间缓坡',
      'R11 · 见山园 · 游泳馆北坡与沿水绿地','R11 · 天鹅湖与支流 · 分段草坡']
    def z(x,y):
        heights=[]
        for name in beds:
            o=S.objects[name]
            assert o.matrix_world==Matrix.Identity(4)
            ok,p,n,_=o.ray_cast((x,y,4),(0,0,-1))
            if ok:heights.append(p.z)
        if not heights:raise ValueError((x,y))
        return max(heights)
    willow=S.objects['E12 · 天鹅湖 · 临水柳']
    x,y,_=willow.location
    top=z(x,y)
    willow.location.z=top-.061
    for o in S.objects:
        if o.name.startswith('E12 · 天鹅湖 · 临水柳'):
            o['collision']=True
            record(o,t,'trunk contact')
    q=E()
    # Wrapped trunk and diagonal braces at the north stringer, visible behind
    # the handrail in photo 18. The trunk centre tracks the original spline.
    q.round(x,y,top-.022,.211,2.225,'tree wrap',n=13)
    for a in [1.16,3.358,5.134]:
        u,v=x+.968*cos(a),y+.92*sin(a)
        q.line((u,v,z(u,v)-.087),(x+.154*cos(a),y+.154*sin(a),top+1.894),.036,'coated',7)
    for h in [1.72,1.904,2.121]:q.round(x,y,top+h,.216,.038,'bronze',n=14)
    q.add(t,'阶北柳 · 护干和三角支撑',False)
    # Small groups only where views 18, 20 and 22 show the layered bank.
    shrub=bpy.data.meshes['Tevy · hazel-shrub']
    for i,(x,y,w,h) in enumerate([
        (-538.76,-305.72,1.153,.94),(-539.28,-304.31,1.247,1.09),(-539.15,-302.39,1.27,.974),
        (-540.67,-301.974,1.042,.654),(-540.12,-300.84,.923,.67),
        (-538.14,-306.921,.719,.531),(-537.164,-307.082,.765,.47),
        (-541.09,-305.02,.708,.44),(-540.837,-306.761,.61,.46),
        (-539.31,-307.23,.68,.42)]):
        clone(t,shrub,(x,y,z(x,y)-.072),i*103.7,'阶北 · 坡上低灌',(w,w*.85,h))
    obj=reeds()
    for i,(x,y,h)in enumerate([
       (-540.97,-307.61,.91),(-541.45,-307.08,.802),(-540.49,-307.36,.76),(-540.11,-307.551,1.17),
       (-539.84,-307.374,.94),(-539.394,-307.79,.651),(-541.431,-306.24,.831),(-541.327,-305.759,.717),
       (-540.17,-313.91,.852),(-540.19,-314.44,1.027),(-540.48,-314.74,.912),(-539.721,-315.61,.746),
       (-539.423,-316.324,.957),(-539.45,-316.871,.764)]):
        pt=(x,y,z(x,y)-.017)
        if i:clone(t,obj.data,pt,i*43.1,'草坡 · 细叶丛',(.89*h,h,h))
        else:obj.location=pt
def run():
    road()
    garden()
