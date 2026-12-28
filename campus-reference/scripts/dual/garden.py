"""Eastern court of the Wu Weishan studios, retaining all four previously confirmed building IDs."""
from kit import *
from applyplan import insert
from pool_detail import place
from mathutils import noise
def facade(site):
    o=OLD['JS-E']
    # Only the nine front slit inserts change. Retain review 7 roof shape and all side/back inserts.
    m=o.data;bm=bmesh.new();bm.from_mesh(m)
    obsolete=[]
    for f in bm.faces:
        mat=m.materials[f.material_index].name
        if mat not in ['P6 · deep','P6 · zinc','P6 · steel']:continue
        if min(v.co.x for v in f.verts)>14.485 and max(abs(v.co.y)for v in f.verts)<12.65 and max(v.co.z for v in f.verts)<10.33:obsolete.append(f)
    assert obsolete
    bmesh.ops.delete(bm,geom=obsolete,context='FACES')
    bm.to_mesh(m);bm.free();m.update()
    assert not m.validate()
    o['height_m']=14.58
    o['dimension_basis']='保留原山墙轮廓，按 a162–165 重数东面十三列'
    mark(o,site.key,site.ref)
    q=Parts();d=Parts()
    for x in np.linspace(-12,12,13):
        h=12.32-.531*abs(x)
        q.box(x,-.073,.99,.641,.139,h-.99,'graphite')
        d.box(x,-.149,1.053,.506,.025,h-1.12,'shade')
        d.box(x,-.18,.972,.745,.197,.081,'rail')
        for sign in [-1,1]:d.box(x+sign*.331,-.108,1.024,.04,.135,h-1.01,'ink')
        for z in np.arange(3.5,h-.1,2.47):d.box(x,-.169,z,.569,.03,.027,'graphite')
    for j in [-1,1]:
        d.beam((j*13.8,-.287,6.87),(0,-.287,14.473),.156,'graphite',.196)
        d.box(j*13.631,-.221,.026,.35,.232,6.83,'graphite')
        for y in np.arange(.24,29.26,.58):
            d.beam((j*13.78,y,6.968),(j*.133,y,14.472),.05,'graphite')
    q.create(site,'见山园中馆 · 东面十三列高窗')
    d.create(site,'见山园中馆 · 竖缝与压边',False)
def figures(site):
    finish_material('cast bronze','453a35',.53,.58)
    finish_material('dark patina','30302e',.57,.51)
    finish_material('oxides','5b5245',.64,.45)
    finish_material('plinth','61544b',.78,.28)
    data=np.load(R/'data/reconstruction/dual/figures.npz')
    q=Parts()
    specs=[(.398,1.15,1.31),(.426,2,1.4),(.256,1.63,1.57),(.417,1.52,1.38),(.375,1.07,.95),(.354,1.81,1.59),(.484,1.56,1.56),(.538,2.73,2.68),(.431,1.32,1.13)]
    for i,(h,w,l) in enumerate(specs):
        v,f=data['v'+str(i)],data['f'+str(i)]
        start=len(q.v)
        mat=['cast bronze','dark patina','cast bronze','cast bronze','dark patina','oxides','dark patina','cast bronze','dark patina'][i]
        q.v.extend(tuple(p)for p in v)
        for tri in f:q.face([start+int(j) for j in tri],mat)
        x,y=np.mean([np.max(v[:,:2],0),np.min(v[:,:2],0)],0)
        z=v[:,2].min()
        q.box(float(x),float(y),h,w,l,float(z-h),'plinth')
    o=q.create(site,'见山园 · 九组人物体量')
    o['basis']='多视角轮廓和姿态近似，遮挡面推算；未核人名及原作细节'
    for p in o.data.polygons:
        if o.data.materials[p.material_index]!=M['plinth']:p.use_smooth=True
    q=Parts()
    for i,x in enumerate([-18.13,-10.37]):
        y=-3.67
        q.box(x,y,.024,1.55,1.57,.28,'plinth')
        q.box(x,y,.304,1.299,1.33,.21,'ink')
        # Tapered, irregular upright bronze reliefs flanking the passage (a157).
        zvals=[.51,1.32,2.7,4.18,5.35,5.82,6.24,6.4]
        for j,z in enumerate(zvals):
            start=len(q.v)
            r=[.556,.5,.464,.48,.61,.556,.447,.26][j]
            for a in range(16):
                t=tau*a/16;radius=r*(1+.091*sin(t*3+i+z)+.051*sin(t*6-z))
                q.v.append((x+radius*cos(t),y+radius*sin(t),z+.092*sin(2*t+z)*j/7))
            if j:
                for a in range(16):
                    k=start+a;l=start+(a+1)%16
                    q.face((k-16,l-16,l,k),'dark patina')
            else:q.face(tuple(range(start+15,start-1,-1)),'dark patina')
        q.face(tuple(range(start,start+16)),'dark patina')
    q.create(site,'见山园 · 门前双柱')
    # Low seats and square plinths which are not identifiable as figures.
    q=Parts()
    for x,y in [(-7.84,-10.32),(-8.51,-12.23),(-6.95,-10.23),(-22.7,-25.41),(-21.16,-25.5),(24.6,-22.2),(24.6,-19.74)]:
        q.box(x,y,-.08,.928,.88,1.03,'wall')
    q.create(site,'见山园 · 方石')
def landscape(site):
    # Retain the original instances and provenance. Move only those obstructing the measured platforms or paths.
    coords={'R7 · 见山园东缘.002':(-29,-1.38,-.012,4.58,4.26),'R7 · 见山园东缘.003':(-27.23,-28.23,-.08,8.1,9),
        'R7 · 见山园东缘.004':(-6.61,-1.34,-.01,4.48,3.56),'R7 · 见山园东缘.005':(-17.04,-28.9,-.08,8.74,10.66),
        'R7 · 见山园东缘.006':(.87,-1.51,-.012,4.01,3.86),'R7 · 见山园东缘.007':(-5.63,-28.3,-.08,7.8,8.79),
        'R7 · 见山园东缘.008':(7.62,-1.41,-.013,4.97,4.01),'R7 · 见山园东缘.009':(12.41,-27.07,-.08,7.38,9.2),
        'R7 · 见山园东缘.010':(26.12,-1.35,-.013,4.1,3.88),'R7 · 见山园东缘.011':(32.55,-27.39,-.08,8.29,9),
        'Tree 0.432':(-8.93,-28.79,-.08,9.44,11.87)}
    for name,(x,y,z,h,w) in coords.items():
        o=S.objects[name];o['dualFormerXYZ']=list(o.location)
        o.location=site.point(x,y,z);o.scale=(w,w,h)
        mark(o,site.key,site.ref,False)
    for name,x,y in [('中苑 · 花坛.017',-29.86,-28.69),('中苑 · 灌木.027',9.8,-28.72)]:
        o=S.objects[name];o['dualFormerXYZ']=list(o.location)
        o.location=site.point(x,y,-.079)
        mark(o,site.key,site.ref)
    # Continuous low mixed beds in the three clearly visible facade strips.
    for a,b in [(-32.01,-20.41),(-12.84,13.02),(20.54,34.68)]:
        for i,x in enumerate(np.linspace(a,b,round((b-a)/1.08))):
            place(site,'Tevy · hazel-shrub','D10 · 见山园沿墙绿篱',x,-1.53+.154*sin(i*1.2),-.02,73*i,(1.09,.95,.61+.088*sin(i)))
def run():
    site=Site('JS-E','a154–166 / 2024-04-15 mediaandart / 四馆平面',[-479.46603634,-265.90765135],98.154)
    insert(site,'garden',{'见山园 · 雕塑草坪':7.14,'见山园 · 交叉步道':5.37})
    facade(site)
    figures(site)
    landscape(site)

