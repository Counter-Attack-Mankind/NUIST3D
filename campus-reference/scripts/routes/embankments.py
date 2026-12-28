"""Closed shore profiles shared by the river, ponds and stream. All heights local m."""
from corridors import *
def rounded(g,r=.56,steps=5):
    # Preserve narrow canals. Only fillet projecting ends, then ease the inlets.
    if r<=0:return compact(g)
    u=clean(g).buffer(-r,quad_segs=steps).buffer(r,quad_segs=steps)
    excess=clean(g-u.buffer(.51*r))
    if not excess.is_empty:
        u=u|(g&excess.buffer(r*1.1))
    return compact(u.buffer(.66*r,quad_segs=steps).buffer(-.66*r,quad_segs=steps).simplify(.009))
def polygonize(g,tolerance=.008):
    u=sh.set_precision(g,.0005)
    return compact(u.simplify(tolerance))
def level(g,d,edge):
    q=sh.points(*np.asarray(g).T)
    return np.asarray(sh.distance(q,edge))/d
def shell(plan,name,g,rows,water,watername,rate=None):
    """Terraces as exact differences. Carry levels on the same XY triangulation as the rim.
    Row tuple = offset into basin, elevation, material connecting from previous row.
    For tight inlets the profile is compressed at transitions; no gaps or raised masks.
    """
    last=g;d0,z0,_=rows[0]
    for i,(d,h,m) in enumerate(rows[1:]):
        new=polygonize(g.buffer(-d,quad_segs=4),.009) if d>0 else g
        if new.is_empty:raise ValueError((name,d,new.wkt))
        new=compact(new&last)
        band=compact(last-new,1e-6)
        # Cache coordinates shared across faces. Exact boundary-to-boundary interpolation
        # prevents triangulation of the new water from opening hairline cracks in the bank.
        tri=np.asarray(list(triangles(band)))
        if tri.size:
            points,idx=np.unique(tri.reshape(-1,2),axis=0,return_inverse=True)
            q=sh.points(points)
            a=sh.distance(q,last.boundary);b=sh.distance(q,new.boundary)
            alpha=np.where(a<.00033,0,np.where(b<.00033,1,a/np.maximum(a+b,.00003)))
            z=z0+(h-z0)*alpha
            for face in np.c_[points,z][idx].reshape(-1,3,3).tolist():plan.faces[name].append([m,face])
        last=new;d0=d;z0=h
    assert abs(water-z0)<.00001
    plan.surface(watername,last,'Water',water)
    return last
def north_landing(sc,p,rim):
    # Campus map east10p0 shows paths on solid embankments approaching the wall.
    # Use a narrower watercourse under the straight retaining walls.
    wet=clean(Polygon([(576,428),(635,428),(620.5,464.28),(611.323,463.381),
                       (610.304,463.514),(609.528,464.133),(609.117,465.326),
                       (603.816,490.12),(595.85,487.68),(601.534,467.51),
                       (601.71,465.84),(600.953,460.684),(600.445,459.803),
                       (593.5,455.597)]))
    last=compact(rim&wet&box(570,455,641,499))
    apron=compact((rim&box(570,455,641,499))-last)
    paths=[]
    for i in [142,143]:
        key='北段沿岸红道 '+str(i)
        p.target[key]=sc.key(i)
        g=clean(sc.outline(sc.key(i)))
        p.plan.surface(key,g,'E5 · 红色慢行道',-9.957)
        paths.append(g)
    existing=merge([sc.outline(k) for k in ['R1057168416_0 footway',sc.key(116)]])
    apron=compact(apron-existing-merge(paths))
    # Blend the walks into a broad hard landing and protect the water edge.
    crown=compact(apron&last.buffer(.314,quad_segs=3))
    p.plan.surface('北段沿河铺地',compact(apron-crown),'E5 · 前庭拼砖',-9.965)
    p.plan.surface('北段沿河铺地',crown,'E5 · 芝麻灰',-9.965)
    skirts(p.plan,'北段沿河铺地',apron,-9.965,-10.194,'桥拱灰石')
    q=compact((rim-apron-merge(paths)-existing)&box(570,455,641,499))
    print('north wall',q.area,last.area,(last-q).area)
    return compact(rim-apron-merge(paths)-existing).simplify(.003)

def north(sc,p,lower=None):
    # Recover the OLD upper outline, before E5 shifted only certain boundary vertices.
    # Include the former cutouts under the jetties and under the east-west masonry span.
    k='Canal'
    v,t,m=sc.tri(k)
    w=v[(v[:,1]>237)&(v[:,2]>-10.2)&(v[:,2]<-10.14)]
    def pick(x,y):
        m=np.linalg.norm(w[:,:2]-[x,y],axis=1);assert m.min()<.06
        return w[m.argmin(),:2]
    vertices=[(658.63,237.23),(679.66,239.95),(675.47,253.68),(661.71,302.08),(655.03,326.75),
              (644.57,366.66),(635.65,400.98),(634.87,404.49),(634.71,405.42),(634.08,407.67),
              (633.43,410.03),(611.09,490.6),(591.22,485.01),(612.4,406.95),(613.03,404.63),(657.22,241.79)]
    rim=clean(Polygon([pick(*pt)for pt in vertices]))
    p.add('R971606039_0 footway',Plan((623.41,407.45),9).apply(box(-10.045,-2,10.045,2)))
    rim=north_landing(sc,p,rim)
    if lower is not None:rim=compact(rim|lower)
    key='群英河 · 水工砌面'
    p.target[key]='E5 · 群英河 · 贴岸毛石及水线'
    rows=[(0,-10.074,''),(.157,-10.254,'岸石'),(.69,-10.76,'岸石'),
          (1.264,-11.244,'岸石'),(1.407,-11.335,'潮痕'),(1.626,-11.43,'潮痕')]
    lake=shell(p.plan,key,rim,rows,-11.43,'群英水面')
    print('channel',round(rim.area),round(lake.area),len(list(triangles(lake))))
    return rim



def west(y):
    return 613.0305+(404.628-y)*(657.221-613.0305)/(404.628-241.791)
def east(y):
    return np.interp(y,[239.951,253.677,302.077,326.751,366.656,400.976,404.493],
                     [679.665,675.466,661.715,655.026,644.569,635.653,634.87])
def stripsection(y,bank):
    # Distances in the model X direction. Match both the old road ends and R7 stair nosings.
    w=bank<0
    strength=float(min(smooth((401-y)/15),smooth((y-244)/13))) if w or y>=257 else (y-244)/12
    if w:
        junction=abs(y-333)
        near=1-float(smooth((junction-2.35)/5))
        heel=2.112-.885*near
        crown=4.465-1.112*near-.913*(1-smooth((y-244)/11))-2.112*(1-smooth((401-y)/16))
        outer=9.21
        width=3.052+.997*(1-smooth((401-y)/16))
    else:
        near=1-float(smooth((abs(y-288.73)-2.4)/5))
        heel=2.426-1.196*near
        crown=4.958-1.52*near+.16*sin((y-292)*.041)-.22*(1-smooth((y-246)/12))-1.098*(1-smooth((401-y)/17))
        outer=9.092
        width=3.057
    z=-9.964+1.043*strength
    return [heel,crown,crown+width,outer,z]

def section(heel,crown,back,end,z,bank):
    soil='E5 · 地被';stone='E5 · 芝麻灰';kerb='curb'
    row=[(0,-9.96,stone),(.53,-9.96,stone),(heel-.117,-9.96,'E5 · 前庭拼砖'),(heel,-9.96,stone),
        (heel+.005,-9.981,kerb)]
    for a,t in [(.14,.083),(.34,.308),(.76,.813),(.9,.966),(1,1)]:
        row.append((heel+(crown-heel-.102)*a,-9.981+(z-.069+9.981)*t,soil))
    row.extend([(crown-.094,z+.006,kerb),(crown,z+.006,kerb),(crown+.003,z,kerb),
                (back-.111,z,'E5 · 红色慢行道'),(back-.108,z+.006,kerb),(back,z+.006,kerb),
                (back+.01,z-.068,kerb)])
    for a,t in [(.18,.095),(.61,.665),(.84,.939),(1,1)]:
        row.append((back+(end-back)*a,z-.068+(-10.08-z+.068)*t,soil))
    return row
def avenue(sc,p,bank):
    w=bank<0
    x0=west if w else east
    start=244 if w else 246.145
    ys=sorted(set([start,253.677,302.077,326.751,366.656,400.976]+list(np.arange(int(start)+1,401,1.5))+[245. if w else 247.]))
    ys=[y for i,y in enumerate(ys)if (i==0 or y-ys[i-1]>.02)]
    mask=clean(Polygon([(x0(y)+bank*d,y)for d,t in [(-.008,ys),((9.21 if w else 9.092),ys[::-1])]for y in t]))
    p.cut(mask,['Campus589632384',139,116,'East · 群英河慢行道','East · 校门、楼前与庭院','Garden East'])
    name='群英河 · '+('西' if w else '东')+'岸二级步道及草坡'
    faces=p.plan.faces[name]
    last=None
    axis=[]
    for y in ys:
        info=stripsection(y,bank)
        profile=section(*info,bank)
        axis.append([x0(y)+bank*(info[1]+info[2])*.5,y])
        row=[(x0(y)+bank*d,y,z,m)for d,z,m in profile]
        if last:
            for a,b,c,d in zip(last,last[1:],row,row[1:]):
                for t in [(a,b,c),(c,b,d)]:
                    faces.append((b[3],[r[:3]for r in (t if bank>0 else t[::-1])]))
            a,b=last[0],row[0]
            faces.append(('桥拱灰石',[a[:3],b[:3],(*b[:2],-10.08),(*a[:2],-10.08)][::bank]))
        else:
            for a,b in zip(row,row[1:]):
                faces.append(('curb',[b[:3],a[:3],(*a[:2],-10.181),(*b[:2],-10.181)][::bank]))
        last=row
    for a,b in zip(row,row[1:]):
        faces.append(('curb',[a[:3],b[:3],(*b[:2],-10.181),(*a[:2],-10.181)][::bank]))
    p.specs['west'if w else'east']=list(LineString(axis).simplify(.014).coords)
    if w:
        for k,o in sc.objects(mask.bounds):
            x,y,z=o['pos']
            if not mask.covers(Point(x,y)) or o['users']==1:continue
            willow=k.startswith('E5 · 西岸 · 垂枝柳')
            d=2.662 if willow else (2.876 if '林下' in k else west(y)-x)
            i=stripsection(y,bank)
            profile=section(*i,bank)
            z=np.interp(d,*np.array([r[:2]for r in profile]).T)
            p.relocate(k,(west(y)-d,y),z-.045,'根颈移出步道并沿草坡落地')
    print('matched lower/upper walks',name,round(mask.area),len(faces))
def tip(sc,p):
    k='Campus589632384'
    m=clean(LineString([(625.957,450.34),(627.64,449.542),(628.637,447.44)]).buffer(1.32,quad_segs=6))
    g=compact(m&sc.outline(k))
    p.add(k,g)
    add_layer(p.plan,'科创楼 · 慢行道转角',g,'E5 · 桥面细石',-9.963,-10.18)
def run():
    from estuary_plan import assemble
    assemble()
if __name__=='__main__':run()

