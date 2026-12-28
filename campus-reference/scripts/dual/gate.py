"""东苑东大门. Local y points into the campus. Nine supports on a staggered plan."""
from kit import *
from applyplan import insert
from letter import words
def celestial(q,x,y,z,center):
    start=len(q.v)
    q.round(0,0,0,.346,.079,'cloud',.322,24)
    q.round(0,0,.079,.259,.16,'cloud',.161,24)
    r=.528 if center else .529
    for j in range(-8,8):
        a,b=[.188*t for t in (j,j+1)]
        q.round(0,0,.724+r*sin(a),r*cos(a),r*(sin(b)-sin(a)),'stone',r*cos(b),24)
    for j in range(4 if center else 3):
        t=j*pi/(4 if center else 3)
        slope=.367 if center else .011
        path=[]
        for i in range(33):
            a=i*tau/32
            X=.543*cos(a)
            Y=.543*sin(a)*sin(slope)
            path.append((X*cos(t)-Y*sin(t),X*sin(t)+Y*cos(t),.724+.543*sin(a)*cos(slope)))
        for u,v in seg(path):q.line(u,v,.018,'coated',5)
    if not center:
        q.round(0,0,.688,.598,.058,'cloud',n=32)
        q.round(0,0,1.227,.114,.073,'stone',.081)
        q.round(0,0,1.30,.036,.052,'coated')
    q.rotate(start,0,x,y,z)
def pillars(s):
    q=Parts();d=Parts()
    for x,y,h in [(-22.23,.29,6.73),(-17.51,-.41,6.954),(-9.46,0,8.609),(-5.66,2.62,8.62),(0,3.08,8.635),
        (5.66,2.62,8.612),(9.46,0,8.614),(17.51,-.41,6.953),(22.23,-.48,6.73)]:
        r=.648 if abs(x)<10 else .539
        lamp=abs(x)>10
        for z,a,b,w,t,m in [(.028,.001,.133,r+.11,r+.098,'stone'),(.162,0,h-1.029,r+.039,r,'cloud'),
              (h-.867,0,.097,r+.076,r+.076,'cloud'),(h-.77,0,.627 if lamp else .273,r+.025,r+.025,'ivory' if lamp else 'cloud'),
              (h-.143 if lamp else h-.497,0,.039 if lamp else .393,r+.071,r+.094,'cloud'),(h-.104,0,.104,r+.139,r+.139,'cloud')]:
            q.round(x,y,z+a,w,b,m,t,32)
        if lamp:continue
        for dz,dr,height in [(-1.709,.017,.044),(-1.665,.059,.057),(-1.608,.081,.093),(-1.515,.059,.044),(-1.471,.024,.068)]:
            d.round(x,y,h+dz,r+dr,height,'cloud',n=32)
        if abs(x)<7:celestial(d,x,y,h,x==0)
        else:
            q.box(x,y,h,.89,1.219,.127,'stone')
            animal=Parts()
            with np.load(ROOT/'pixiu.npz')as n:
                animal.v=n['v'].tolist()
                for f in n['f']:animal.face(f.tolist(),'cloud')
            d.join(animal,x,y,h+.126,-copysign(27,x))
    # Angle unwrap around each stone shaft, including wall lights.
    o=q.create(s,replace='东苑东门')
    mesh=o.data;layer=mesh.uv_layers.active
    for p in mesh.polygons:
        if abs(p.normal.z)>.24 or mesh.materials[p.material_index]!=M['cloud']:continue
        a=atan2(p.normal.y,p.normal.x)
        for i in p.loop_indices:
            x,y,z=mesh.vertices[mesh.loops[i].vertex_index].co
            X,Y=min([(-22.23,.29),(-17.51,-.41),(-9.46,0),(-5.66,2.62),(0,3.08),(5.66,2.62),(9.46,0),(17.51,-.41),(22.23,-.48)],key=lambda t:dist(t,(x,y)))
            t=atan2(y-Y,x-X)
            layer.data[i].uv=((a+atan2(sin(t-a),cos(t-a)))/tau,z/3.9)
    o['source']='D10 · a1–6及校方全景九柱入口'
    o=d.create(s,'东大门 · 貔貅与天球',False)
    for p in o.data.polygons:
        if p.center.z>8.76 and len(p.vertices)==3:p.use_smooth=True
def boulder(s):
    q=Parts();d=Parts()
    # Rings from the recessed inscription towards the raw fractured top and edges.
    profile=[(-5.43,2.34),(-4.74,2.316),(-3.7,2.28),(-2.59,2.241),(-1.42,2.302),(-.77,2.345),(-.19,2.281),(.81,2.376),
        (1.68,2.562),(2.16,2.578),(2.61,2.513),(3.32,2.283),(4.422,2.348),(5.36,2.308),
        (5.691,1.927),(5.817,1.596),(5.722,.907),(5.514,.701),(4.43,.716),(2.56,.718),(1.12,.711),(-1.667,.726),
        (-3.617,.705),(-5.456,.72),(-5.79,.869),(-5.82,1.501),(-5.683,1.968)]
    rnd=np.random.default_rng(43)
    detailed=[]
    for a,b in seg(profile,True):
        steps=max(1,round(dist(a,b)/.235))
        for i in range(steps):
            u,v=np.add(a,np.subtract(b,a)*i/steps)
            detailed.append((u,v))
    profile=detailed
    n=len(profile)
    for j,(y,k,h)in enumerate([(-2.257,.97,.697),(-2.193,.995,.77),(-2.028,1.016,.883),(-1.851,1.025,.937),(-1.54,1.012,1.04),
                                  (-1.227,1.025,1),(-.779,1.013,.939),(-.382,.999,.85),(-.237,.939,.695)]):
        for x,z in profile:
            f=rnd.uniform(-1,1)
            height=(z-.73)*h*1.059+.854
            q.v.append((x*k+(.0 if j<=1 else f*.098),y+(.0 if j==0 else f*.063),height+(.138*rnd.uniform(-1,1) if j>1 and z>1.95 else 0)))
        if j==0:continue
        for i in range(n):
            a=(j-1)*n+i;b=(j-1)*n+(i+1)%n
            q.face([a,b,b+n],'stele')
            q.face([b+n,a+n,a],'stele')
    # Triangle fans avoid coplanar vertices in large inscription n-gons.
    for start,y in [(0,-2.257),(n*8,-.237)]:
        mid=len(q.v)
        q.v.append((0,y,1.531))
        for i in range(n):
            u,v=start+i,start+(i+1)%n
            q.face((mid,u,v) if start else (mid,v,u),'stele')
    q.box(0,-1.31,.408,10.83,1.624,.446,'stone')
    q.create(s,'东大门 · 校名石')
    finish_material('gold leaf','e1b458',.338,.44)
    for i,c in enumerate('南京信息工程大学'):
        x=(i-3.5)*1.32
        for y,z,m in [(-2.26,1.458,'bronze'),(-2.269,1.485,'gold leaf')]:
            words(d,c,x,y,z,.862 if i not in (3,4) else .787,1.324,m,font='STXINGKA.TTF')
    d.create(s,'东大门 · 石刻金字',False)
def run():
    site=Site('GATE-E','A1–6.2 · 东苑东大门',(1016.048,293.127),84.25,-10)
    insert(site,'gate')
    pillars(site)
    boulder(site)
    import gatehouse,gate_bed
    gatehouse.run(site)
    gate_bed.run(site)
