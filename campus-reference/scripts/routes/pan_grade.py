"""R2182–2218. Resolve a steeply folded turf strip between two fixed road levels."""
from corridors import *
from levels import edge
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
def build():
    sc=Scene('wd2')
    p=Grid(sc)
    k='R11 · 场地外缘'
    poly=max(pieces(sc.outline(k)&box(336,5.9,421,191.2)),key=lambda g:g.area)
    inp=sc.sources(k)
    faces=[i for i,slot,verts,uv in inp if poly.contains(Point(np.mean(np.asarray(verts)[:,:2],0)))]
    A=sum(Polygon(np.asarray(inp[i][2])[:,:2]).area for i in faces)
    assert abs(A-poly.area)<.005
    p.plan.edits[k]=[faces,[]]
    # Hold the original vertices at the road rim, the campus foot and both portals.
    ext=np.array(poly.exterior.coords[:-1])
    west=ext[abs(ext[:,0]-edge(ext[:,1]))<.01]
    east=ext[np.array([abs(x-406.608)<.01 or abs(x-379.675)<.01 or abs(x-353.342)<.01 for x,y in ext])]
    assert len(west)==9 and len(east)==3,(west,east)
    west=west[west[:,1].argsort()];east=east[east[:,1].argsort()]
    def frac(a):return (a[:,1]-a[0,1])/(a[-1,1]-a[0,1])
    f=np.unique(np.r_[frac(west),frac(east),np.linspace(0,1,134)])
    interp=lambda p:np.array([np.interp(f,frac(p),x)for x in p.T]).T
    left,right=interp(west),interp(east)
    # A short battered masonry head retains the road. The rest follows
    # a curved grass shoulder with a gentler run-out to Wende.
    w=np.linalg.norm(right-left,axis=1)
    out=[]
    for i,t in enumerate(f):
        s=smooth(min(t,1-t)*168/24)
        b=1.152*(1-s)+.742*s
        z=-.18-10*(1-s)-s*(2.45+1.17*smooth((13.1-w[i])/3.37))
        end=-10.18+.1*s
        ring=[(0,-.18),(.324,-.18-.324/b*(-.18-z)),(b,z)]
        for r in np.linspace(1/19,1,19):
            # Ease off at the toe, not along the whole bank.
            u=r+.188*r*r-.188*r**5
            ring.append((b+(w[i]-b)*r,z+(end-z)*u))
        out.append([[*(left[i]+(right[i]-left[i])*d/w[i]),h]for d,h in ring])
    # Shared topological edge at the wing-wall returns.
    out=np.asarray(out);out[0,2,:]=[395.3935,16.852,-10.176]
    out[0,1,:]=(out[0,2,:]-out[0,0,:])*.29+out[0,0,:]
    out[-1,1,:]=[339.675,185.172,-3.54];out[-1,2,:]=[340.2765,185.3175,-10.177]
    for end in [0,-1]:
        out[end,2:,:2]=np.linspace(out[end,2,:2],out[end,-1,:2],20)
    # Honour the two short segments already cut by the Wenchang portal.
    out[0,2:18,:2]=np.linspace(out[0,2,:2],[404.031,13.788],16)
    out[0,18:,:2]=np.linspace([404.036,13.786],[406.608,12.8705],4)
    pts=[];area=0.
    label='文德楼西 · 盘城新街护坡'
    for j in range(len(f)-1):
        for i in range(len(out[0])-1):
            a,b=out[j,i:i+2];d,c=out[j+1,i:i+2]
            for row in [[a,b,c],[c,d,a]]:
                n=np.cross(row[1]-row[0],row[2]-row[0])
                assert n[2]>1e-7,(i,j,n)
                pts.append(row)
                area+=n[2]*.5
                p.plan.faces[label].append(['桥拱灰石'if i<2 else '中苑 · 春草',np.array(row).tolist()])
        a,b=out[j:j+2,-1]
        p.plan.faces[label].append(['soil',[[*a[:2],-10.36],[*b[:2],-10.36],b.tolist(),a.tolist()]])
    print('area',A,area,len(pts))
    # The old island contained a 0.5 mm wide open seam. Rebuild across it.
    assert abs(Polygon(poly.exterior).area-area)<.002 and 0<area-A<.019
    tri=np.asarray(pts,dtype='f')
    scene=EmbreeScene();obj=TriangleMesh(scene,tri.reshape(-1,3),np.arange(tri.size//3,dtype='i').reshape(-1,3))
    def top(xy):
        a=scene.run(np.array([[*xy,0]],'f'),np.array([[0,0,-1]],'f'),output=1)
        return -float(a['tfar'][0])if a['primID'][0]>=0 else None
    for name,o in sc.objects(poly.bounds):
        if o['users']<2 or not o['mesh'].startswith(('Tevy','Kiln')):continue
        xy=o['pos'][:2]
        h=top(xy)
        if h is not None:
            p.relocate(name,xy,h-.087,'文德楼西护坡')
    # Existing verge provides sparse cover; R2194–2206 shows a taller line
    # above the parked vehicles and lower foliage towards the bend.
    slots=[]
    for y in [22.2,32.4,44.6,56.7,69.1,81.2,94.0,106.5,119.2,132.4,145.3,158.4]:
        x=edge(y)+6.46+.58*cos(y)
        h=top((x,y));assert h is not None
        slots.append([x,y,h-.152])
    p.specs['line']=slots
    print('adjustments',len(p.moves))
    p.complete('pan_grade')
if __name__=='__main__':build()

