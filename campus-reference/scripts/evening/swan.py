"""Jianshanyuan lake gallery. Crossing routes remain fully modelled in Blender metres."""
from core import *
s=Site('E12-LAKE','资料3-17至22、BV16C4y1w7cM 155–195 秒。阶高与水面关系据图拟合。',origin,0)
Z=.017
def setup():
    # Weathered unfinished wood by Rob Tuytel (Poly Haven CC0). Each board has
    # a separate UV island within the grain, avoiding the source clapboard joints.
    m=finish_material('board','776658',.729)
    m.name='E12 bank timber'
    m['gltf_ready']=True
    nodes=m.node_tree.nodes;link=m.node_tree.links.new
    bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    for typ in ('diff','nor_gl'):
        tex=nodes.new('ShaderNodeTexImage')
        path=R/'assets/evening'/('brown_planks_07_'+typ+'_1k.jpg')
        tex.image=bpy.data.images.load(str(path))
        if typ=='diff':
            mix=nodes.new('ShaderNodeMixRGB')
            mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
            mix.inputs[2].default_value=(.558,.532,.548,1)
            link(tex.outputs[0],mix.inputs[1]);link(mix.outputs[0],bs.inputs['Base Color'])
        else:
            tex.image.colorspace_settings.name='Non-Color'
            nm=nodes.new('ShaderNodeNormalMap')
            nm.inputs[0].default_value=.641
            link(tex.outputs[0],nm.inputs['Color']);link(nm.outputs[0],bs.inputs['Normal'])
        tex.image.pack()
    glass=finish_material('laminated','b2c5c3',.174,.187)
    glass.name='E12 gallery glass'
    bs=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Alpha'].default_value=.197
    glass.diffuse_color=(*glass.diffuse_color[:3],.197)
    glass.surface_render_method='BLENDED'
    glass.use_backface_culling=False
    finish_material('SS brushed','c5c6c3',.273,.737).name='E12 brushed steel'
    finish_material('mortar','aea698',.852).name='E12 old foundation'
    finish_material('dark board','423932',.831).name='E12 shadow gap'
    finish_material('tree wrap','2c5e55',.874).name='E12 tree wrap'
class Deck:
    def __init__(self,data):
        self.xy=np.array(data['park'])
        self.width=np.array(data['profile'])
        e=np.diff(self.xy,axis=0)
        d=np.linalg.norm(e,axis=1)
        self.t=np.r_[0,np.cumsum(d)]
        n=e[:,::-1]*[-1,1]/d[:,None]
        n=np.vstack([n[0],(n[:-1]+n[1:])/2,n[-1]])
        self.n=n/np.sum(n*n,axis=1)[:,None]
        self.ends=self.t[-1]
    def w(self,t):return np.interp(t,*self.width.T)
    def coord(self,t,d,h=Z):
        a=np.array([np.interp(t,self.t,c)for c in self.xy.T])
        n=np.array([np.interp(t,self.t,c)for c in self.n.T])
        return Vector((*(a+n*d),h))
    def side(self,t,sign,inset=.094):
        return self.coord(t,sign*(self.w(t)-inset))
def vertical(point,h):return Vector((point[0],point[1],point[2]+h))
def rail(frame,glazing,pts,side=1):
    # Cylindrical cap rail, shallow base flange, clamp plates and single optical pane.
    for pt in pts:
        frame.round(pt.x,pt.y,pt.z-.049,.023,1.099,'SS brushed',n=8)
        frame.round(pt.x,pt.y,pt.z,.06,.023,'SS brushed',n=10)
        frame.round(pt.x,pt.y,pt.z+1.001,.032,.036,'satin',n=8)
    for a,b in seg(pts):
        d=(b-a).normalized()
        frame.line(vertical(a,1.052),vertical(b,1.052),.0346,'SS brushed',10)
        if (a-b).length<.18:continue
        p=a+d*.036;r=b-d*.036
        glazing.plate([vertical(p,.105),vertical(r,.105),vertical(r,.918),vertical(p,.918)],'laminated')
        frame.line(vertical(p,.918),vertical(r,.918),.0039,'satin',4)
        for h in (.232,.789):
            for u,v in [(a,p+d*.035),(b,r-d*.035)]:
                frame.beam(vertical(u,h),vertical(v,h),.031,'SS brushed',.046)
def timber_uv(obj,coords):
    layer=obj.data.uv_layers.active
    for i,uv in coords.items():
        for ix,pt in zip(obj.data.polygons[i].loop_indices,uv):layer.data[ix].uv=pt
def timber_tex(k):
    row=[.833,.603,.395,.217,.053][k%5]
    return row+.018*sin(k*19.41)
def planks(deck):
    # 16–35 longitudinal planks follow the bends. New boards begin at the landings.
    q=E();base=E();uv={}
    stations=np.unique(np.r_[deck.t,deck.width[:-1,0]])
    groups=[0.,45.07,55,58.9,69.61,74.26,deck.ends]
    for low,high in seg(groups):
        count=round((deck.w(low)+deck.w(high))/.155)
        ss=[low]+[t for t in stations if low+.002<t<high-.002]+[high]
        for j in range(count):
            lowV=timber_tex(j)
            def pos(t,f):
                return deck.coord(t,deck.w(t)*(2*(j+f)/count-1))
            offset=.463*sin(j*18.739)
            for a,b in seg(ss):
                edge=2.94+.07*(j%4)
                cuts=[a]+[u for u in np.arange(low+(j*1.209)%edge,high,edge) if a+.027<u<b-.027]+[b]
                for ia,ib in seg(cuts):
                    l=ia+.0028 if ia>a else ia
                    r=ib-.0028 if ib<b else ib
                    pts=[pos(l,.018),pos(r,.018),pos(r,.982),pos(l,.982)]
                    uv[len(q.f)]=[(t/1.95+offset,lowV+d)for t,d in [(l,-.053),(r,-.053),(r,.053),(l,.053)]]
                    q.plate(pts,'board')
            # The visible recess is sealed below by the structural deck.
        for a,b in seg(ss):
            p1,p2=deck.side(a,-1,0),deck.side(b,-1,0)
            p3,p4=deck.side(b,1,0),deck.side(a,1,0)
            ring=[p1,p2,p3,p4]
            base.plate([vertical(p,-.009)for p in ring],'dark board')
            base.plate([vertical(p,-.172)for p in ring[::-1]],'bronze')
            for l,r in [(p1,p2),(p3,p4)]:
                base.plate([l,vertical(l,-.172),vertical(r,-.172),r],'coated')
                base.line(vertical(l,-.038),vertical(r,-.038),.018,'dark board',5)
                base.line(vertical(l,-.125),vertical(r,-.125),.015,'dark board',5)
    # Square concrete piles and seated cross-beams visible in photos 20 and 22.
    for t in np.linspace(.269,deck.ends-.26,27):
        a,b=[deck.side(t,i,.149) for i in [-1,1]]
        base.beam(vertical(a,-.256),vertical(b,-.256),.265,'mortar',.194)
        for d in [-1,1]:
            p=deck.side(t,d,.363)
            base.box(p.x,p.y,-1.685,.289,.348,1.362,'mortar')
            base.box(p.x,p.y,-1.201,.295,.351,.144,'coated')
    base.add(s,'天鹅湖 · 木栈道边梁与方桩',True,2.114)
    obj=q.add(s,'天鹅湖 · 纵向实铺木板',True)
    timber_uv(obj,uv)
def stairs(spec,deck):
    q=E();g=E();post=E();trim=E();uv={}
    x,y,w,z=spec['steps']
    for rim in spec['start']:
        q.plate([(*p,Z)for p in rim],'board')
        for a,b in seg(rim,True):
            if abs(a[1]-b[1])<.004:q.plate([(*a,Z),(*a,-.27),(*b,-.27),(*b,Z)],'coated')
    rise=(z-Z)/7
    for i in range(7):
        low=x+i*.412
        high=low+.412
        h=Z+rise*(i+1)
        def pt(u,v,t):return u,y+v,t
        # Paired boards, bullnose and grooved risers in the close graduation photo.
        q.plate([pt(low,w,h-rise),pt(low,-w,h-rise),pt(low,-w,h),pt(low,w,h)],'board')
        for j in range(2):
            u=low+.206*j
            v=u+.206
            row=timber_tex(i*2+j)
            uv[len(q.f)]=[(a,b+row)for a,b in [(0,.057),(0,-.057),(1.91,-.057),(1.91,.057)]]
            q.plate([pt(u,-w,h),pt(v,-w,h),pt(v,w,h),pt(u,w,h)],'board')
            trim.box(u,y,h-.002,.004,w*2,.003,'dark board')
            for r in range(1,9):
                trim.box(u+.0222*r,y,h,.0038,w*2,.0014,'dark board')
        for j in range(1,9):trim.box(low,y,h-j*.017,.006,w*2,.006,'dark board')
        trim.box(low,y,h-.017,.031,w*2+.008,.031,'coated')
        for sign in [-1,1]:
            p=w*sign
            q.plate([pt(low,p,h),pt(high,p,h),pt(high,p,-.65),pt(low,p,-.65)],'dark board')
    for sign in [-1,1]:
        k=y+(w-.078)*sign
        path=[Vector(t)for t in [(x-.32,k,Z),(x-.17,k,Z),(x+1.365,k,(z+Z)/2),(x+2.879,k,z),(x+3.21,k,z)]]
        # Central run has round uprights and a diagonal secondary brace, open between.
        for l,r in seg(path):
            post.line(vertical(l,.982),vertical(r,.982),.036,'SS brushed',10)
        for v in path[1:4]:post.line(vertical(v,-.076),vertical(v,.962),.027,'SS brushed',8)
        post.line(vertical(path[1],.143),vertical(path[2],.873),.017,'satin',6)
        post.line(vertical(path[2],.873),vertical(path[3],.151),.017,'satin',6)
    # Use the measured old approach centre and leave all three connections open.
    for sign,intervals in [(-1,[(.074,deck.ends-.079)]),(1,[(3.42,63.121),(66.943,96.837)])]:
        for a,b in intervals:
            times=np.linspace(a,b,1+int(round((b-a)/1.454)))
            pts=[deck.side(t,sign)for t in times]
            rail(post,g,pts)
    # Curved extension of the lower rail closes the exposed edge beside each stringer.
    for ty,k in [(63.121,1),(66.943,-1)]:
        a=deck.side(ty,1);b=Vector((x-.17,y+(w-.078)*k,Z))
        post.line(vertical(a,1.052),vertical(b,.982),.033,'SS brushed',9)
    q.add(s,'天鹅湖 · 七级木阶与踏步',True,1.11)
    timber_uv(S.objects['E12 · 天鹅湖 · 七级木阶与踏步'],uv)
    trim.add(s,'天鹅湖 · 踏步止滑槽与前缘',False)
    post.add(s,'天鹅湖 · 圆钢手栏与夹座',True)
    g.add(s,'天鹅湖 · 夹胶玻璃护板',True)
def garden(spec):
    willow=bpy.data.meshes['R11 · 湖畔 · 柳梢']
    q=E()
    for i,(x,y,z,h)in enumerate(spec['willow']):
        clone(s,willow,(x,y,z),i*107+31,'天鹅湖 · 临水柳',(.927+.092*i,.98,h/9.453))
        if i==0:continue
        q.round(x,y,z,.154,2.16,'tree wrap',n=10)
        for sign in range(3):
            a=radians(sign*120+19)
            q.line((x+.832*cos(a),y+.843*sin(a),z-.473),(x+.085*cos(a),y+.081*sin(a),z+2.14),.034,'coated',7)
        q.round(x,y,z+1.94,.172,.098,'bronze',n=9)
    q.add(s,'天鹅湖 · 柳树支撑和护干',False)
def run():
    setup()
    spec=patch(s.key,s.ref,'swan12')
    for name in ['湖边栈道','沿湖木栈道圆钢手栏、桩与承梁']:
        hidden(s,'R11 · 见山园 · '+name,'replaced from photos 17–22')
    deck=Deck(spec)
    planks(deck)
    stairs(spec,deck)
    garden(spec)
