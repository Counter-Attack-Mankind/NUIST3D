import bpy,bmesh,random
from mathutils import Vector,geometry
from audit import *
S=bpy.context.scene
C={}
M={}
A=E['areas']
def setup():
    S.unit_settings.system='METRIC'
    S.unit_settings.scale_length=1
    for n in 'Terrain Roads Buildings_East Buildings_Central Buildings_West Sports Water Greenery Facilities Lighting Cameras'.split():
        C[n]=bpy.data.collections.new(n)
        S.collection.children.link(C[n])
    for n,rgb in dict(White='f6f5ef',Trim='fffefa',Roof='d5d7d4',Road='808890',Walk='c4bfb3',Base='e3e1d9',Grass='b9c8a8',Lawn='99b88e',Water='77aec8',Track='c78c75',Pitch='72a784',Court='b88572',Tree='749477',Leaf='8eab79',Bark='817566').items():
        m=M[n]=bpy.data.materials.new(n)
        m.diffuse_color=[(i/255)**2.2 for i in bytes.fromhex(rgb)]+[1]
        m.use_nodes=True
        bs=m.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=m.diffuse_color
        bs.inputs['Roughness'].default_value=.9
class Mesh:
    def __init__(self):
        self.v=[];self.f=[];self.m=[]
    def face(self,idx,m):
        self.f.append(idx);self.m.append(m)
    def prism(self,ring,z,t,m,holes=(),top=None):
        loops=[]
        for i,p in enumerate([ring,*holes]):
            q=list(map(Vector,p))
            if (sum(a.cross(b) for a,b in seg(q,True))>0)==bool(i):q.reverse()
            loops.append(q)
        points=sum(loops,[])
        k=len(self.v);n=len(points)
        self.v.extend((p.x,p.y,z) for p in points)
        if t:
            self.v.extend((p.x,p.y,z+t) for p in points)
            j=k
            for loop in loops:
                for i in range(len(loop)):
                    a,b=j+i,j+(i+1)%len(loop)
                    self.face((a,b,b+n,a+n),m)
                j+=len(loop)
        for a,b,c in geometry.tessellate_polygon(loops):
            if cross(points[a],points[b],points[c])<0:b,c=c,b
            if t:self.face((k+c,k+b,k+a),m)
            off=k+(n if t else 0)
            self.face((off+a,off+b,off+c),top or m)
    def strip(self,path,w,z,m,closed=False):
        p=list(map(Vector,path))
        edges=seg(p,closed)
        normals=[Vector((a.y-b.y,b.x-a.x)).normalized() for a,b in edges]
        start=len(self.v)
        for i,u in enumerate(p):
            a=normals[i-1] if i or closed else normals[0]
            b=normals[min(i,len(normals)-1)]
            t=(a+b)*(.5*w/max(.45,1+a.dot(b)))
            self.v.extend([(*(u-t),z),(*(u+t),z)])
        for i in range(len(edges)):
            a=start+2*i;b=start+2*((i+1)%len(p))
            self.face((a,b,b+1,a+1),m)
    def finish(self,n,c,origin=(0,0)):
        mesh=bpy.data.meshes.new(n)
        x,y=origin
        mesh.from_pydata([(u-x,v-y,z) for u,v,z in self.v],[],self.f)
        mats=list(dict.fromkeys(self.m))
        for m in mats:mesh.materials.append(M[m])
        mesh.polygons.foreach_set('material_index',[mats.index(m) for m in self.m])
        mesh.update()
        obj=bpy.data.objects.new(n,mesh);C[c].objects.link(obj)
        obj.location=(x,y,0)
        return obj
def buildings():
    for b in B:
        q=Mesh()
        h=b['height_m'];p=b['footprint'];holes=b['holes']
        base=b.get('podium_height_m',h)
        if b['name']=='长望塔':base=32
        q.prism(p,-.08,base+.08,'White',holes,'Roof')
        if 'tower' in b:q.prism(b['tower'],base,h-base,'White',top='Roof')
        if b['name']=='长望塔':
            bm=bmesh.new()
            bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=12,radius=5)
            bm.verts.index_update()
            off=len(q.v)
            x,y=b['centre']
            q.v.extend((x+v.co.x,y+v.co.y,37+v.co.z) for v in bm.verts)
            for f in bm.faces:q.face([off+v.index for v in f.verts],'White')
            bm.free()
        c='Buildings_'+b['zone']
        o=q.finish(b['id']+' · '+(b['name'] or b['kind']),c,b['centre'])
        for k in ['source','status','levels_est','height_m','angle_deg','basis','confidence','id']:o[k]=b[k]
        for k in ['length_m','width_m','footprint_m2','level_basis','source_date']:o[k]=b[k]
        if b['official']:
            for k,v in b['official'].items():
                if v is not None:o['official_'+k]=v
        bevel=o.modifiers.new('Edge highlights','BEVEL')
        bevel.width=.13;bevel.segments=1
        rim=Mesh()
        for ring in [p,*holes]+([b['tower']] if 'tower' in b else []):
            tower=ring is b.get('tower')
            roof=h if tower else base
            start=base if tower else 0
            levels=(13 if tower else 6) if 'tower' in b else b['levels_est']
            rim.strip(ring,.48,roof+.008,'Trim',True)
            for level in range(1,levels):
                z=start+(roof-start)*level/levels
                for u,v in seg(list(map(Vector,ring)),True):
                    d=(v-u).normalized()
                    offset=Vector((-d.y,d.x))*.14
                    rim.prism([u-offset,v-offset,v+offset,u+offset],z,.2,'Roof')
        r=rim.finish('Storeys '+b['id'],c,b['centre'])
        r.parent=o;r.location=(0,0,0)
def surfaces():
    for n,p in A.items():
        m,z,c='Lawn',-.035,'Greenery'
        if n=='Ground':m,z,c='Base',-.18,'Terrain'
        elif n.startswith('Campus'):m,z,c='Grass',-.08,'Terrain'
        elif n.startswith('Site'):m,z,c='Base',-.05,'Terrain'
        elif n in ['Lake','Pond','Canal','Pool','Stream']:m,z,c='Water',-.02,'Water'
        elif 'plaza' in n:m,z,c='Walk',0,'Roads'
        q=Mesh()
        for patch in E['terrain'][n]:q.prism(patch['outer'],z,0,m,patch['holes'])
        q.finish(n,c)
    passage()
    for i,r in enumerate(R):
        w=r['width_m'];p=r['line']
        q=Mesh()
        if r['tags'].get('tunnel')=='yes':continue
        z=.018+w*.002+i*.00014
        if 'bridge' in r['tags']:
            q.strip(p,w+.65,z+.015,'Trim')
            z+=.03
        if 'surface' in r:
            for g in r['surface']:q.prism(g['outer'],z,0,'Road' if w>4 else 'Walk',g['holes'])
        else:q.strip(p,w,z,'Road' if w>4 else 'Walk')
        if w>=9:
            for a,b in seg(list(map(Vector,p))):
                d=(b-a).normalized()
                for j in range(7,int((b-a).length)-6,9):
                    q.strip([a+j*d,a+(j+3)*d],.24,z+.01,'Trim')
        o=q.finish(r['id']+' '+r['name'],'Roads',p[0]);o['width_m']=w;o['source']=r['source'];o['status']=r['status']
    if E.get('custom_gates'):return
    for n,p in E['gates'].items():
        q=Mesh()
        for i in (range(-4,5) if n=='东苑东门' else (-1,1)):
            shift=5*i if n=='东苑东门' else 10*i
            q.prism(rect(local(p,0,shift) if '东门' in n or '西门' in n else local(p,shift,0),2,2),-.18,6 if abs(i)>2 else 4.18,'White')
        q.finish(n,'Facilities',p)
def field(q,p,w,h,t,r):
    def loop(path):q.strip(path,.24,.065,'Trim',True)
    loop(rect(p,w,h,t));loop(oval(p,r,0,16))
    q.strip([local(p,-w/2,0,t),local(p,w/2,0,t)],.24,.07,'Trim')
    for sign in [-1,1]:loop(rect(local(p,0,sign*h*.42,t),w*.55,h*.16,t))
def passage():
    path=E['tunnel']['axis']
    q=Mesh()
    q.strip(path,25,0,'Road')
    # Mitered sections share their edges across all three OSM ways.
    for i in range(len(path)):
        z=[.04,-4.1,-4.1,-4.1,-4.1,-3,-1,.04][i]
        for j in (2*i,2*i+1):q.v[j]=(*q.v[j][:2],z)
    for i in range(len(path)-1):
        for side in (0,1):
            a=2*i+side
            k=len(q.v)
            q.v.extend([(*q.v[t][:2],-.08) for t in (a,a+2)])
            q.face((a,a+2,k+1,k),'White')
        if i in (1,2,3):
            q.prism([q.v[j][:2] for j in (2*i,2*i+1,2*i+3,2*i+2)],-0.4,.31,'Roof')
    o=q.finish('东中苑地下通道 · 25 × 3.7 m','Roads')
    o['clearance_m']=3.7
    o['status']=E['tunnel']['note']

def venues():
    for s in E['sports']:
        q=Mesh()
        p=s['ring']
        centre=[sum(v)/len(p) for v in zip(*p)]
        if s['track']:
            if 'grass_patches' in s:
                for g in s['grass_patches']:q.prism(g['outer'],.005,0,'Lawn',g['holes'])
            else:q.prism(p,.005,0,'Lawn')
            if s['id']=='1057165401':centre=local(G['offset'],300*G['scale'],-354*G['scale'])
            q.prism(oval(centre,43),.01,0,'Track')
            q.prism(oval(centre,35),.02,0,'Pitch')
            for r in range(35,44,2):q.strip(oval(centre,r),.19,.04,'Trim',True)
            field(q,centre,63,100,0,9.15)
        elif s['id']=='1057168413':
            q.prism(p,.006,0,'Court')
            c=local(G['offset'],478*G['scale'],-235*G['scale'])
            q.prism(rect(c,68,95),.012,0,'Pitch')
            field(q,c,60,88,0,8)
            for j in range(5):
                q.strip(rect(local(c,18*(j-2),-69),15,28),.2,.05,'Trim',True)
        elif s['id']=='1321673119':
            q.prism(p,.03,0,'Pitch')
        else:
            q.prism(p,.01,0,'Court')
            q.strip(p,.25,.05,'Trim',True)
            if len(p)==4:
                def interp(u,v):
                    return [sum(t*w for t,w in zip(axis,[(1-u)*(1-v),u*(1-v),u*v,(1-u)*v])) for axis in zip(*p)]
                nx,ny=[max(1,int(dist(p[0],p[i])/22)) for i in (1,3)]
                nx,ny=s.get('grid',(nx,ny))
                for x in range(nx):
                    for y in range(ny):
                        corners=[interp((x+u)/nx,(y+v)/ny) for u,v in ((.1,.08),(.9,.08),(.9,.92),(.1,.92))]
                        q.strip(corners,.2,.06,'Trim',True)
                        if 'grid' in s and dist(p[0],p[1])/nx<dist(p[0],p[3])/ny:
                            q.strip([interp((x+v)/nx,(y+.5)/ny) for v in (.08,.92)],.2,.06,'Trim')
                        else:q.strip([interp((x+.5)/nx,(y+v)/ny) for v in (.08,.92)],.2,.06,'Trim')
                        if s.get('grid')==[3,3]:
                            for t in (.24,.76):q.strip([interp((x+t)/nx,(y+v)/ny) for v in (.19,.81)],.16,.06,'Trim')
        q.finish(s['name']+' '+s['id'],'Sports',centre)
def trees():
    rng=random.Random(37)
    obstacles=[b['footprint'] for b in B]+[A[k] for k in ['Lake','Pond','Canal','Pool','Stream','Library plaza','East plaza','Site42','Site43']]+sports
    obstacles.extend(A[n] for n in E.get('clear',[]))
    zones=[(*box(p),p) for p in obstacles]
    edges=[(a,b,r['width_m']/2+2.5) for r in R for a,b in seg(r['line'])]
    pts=[]
    def place(p):
        x,y=p
        if dist(p,local(G["offset"],351*G["scale"],-292*G["scale"]))<32:return
        if not any(inside(p,v) for n,v in A.items() if n.startswith('Campus')):return
        if any(l-4<x<r+4 and b-4<y<t+4 and (inside(p,ring) or any(distline(p,*e)<3 for e in seg(ring,True))) for l,b,r,t,ring in zones):return
        if any(distline(p,a,b)<w for a,b,w in edges):return
        if any((p-v).length_squared<54 for v in pts):return
        pts.append(p)
    for r in R:
        if r['width_m']<5:continue
        for a,b in seg(list(map(Vector,r['line']))):
            d=(b-a).normalized();t=Vector((-d.y,d.x))
            for k in range(7,int((b-a).length),14):
                for side in [-1,1]:place(a+d*k+t*side*(r['width_m']/2+4))
    for i in range(1350):place(Vector((rng.uniform(-1150,1090),rng.uniform(-585,620))))
    for i in range(2):
        q=Mesh();q.prism(oval((0,0),.24,0,4),-.15,4,'Bark')
        bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=2.85)
        bm.verts.index_update()
        off=len(q.v)
        q.v.extend((v.co.x,v.co.y,5.7+v.co.z*1.34) for v in bm.verts)
        for f in bm.faces:q.face([off+v.index for v in f.verts],['Tree','Leaf'][i])
        bm.free()
        base=q.finish('Tree %d'%i,'Greenery')
        for j,p in enumerate(pts[i::2]):
            o=base if j==0 else base.copy()
            if j:C['Greenery'].objects.link(o)
            o.location=(*p,0);o.rotation_euler.z=rng.random()*6.28;o.scale=(rng.uniform(.75,1.2),)*3
