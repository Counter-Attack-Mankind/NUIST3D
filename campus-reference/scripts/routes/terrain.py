"""Apply existing road profiles to the two ramps and retain the East pavement plate."""
from model import *
from levels import edge,old,plate,north,south,surface,base_height,verge
ref='历史 OSM 及 Ground 裁剪 / B4–44、M144–158、R844–868；相对高差为估算'
site=Site('R11-roads',ref,(0,0),0)
ways=read(R/'data/campus/roads.json')

def coords(o):
    assert o.matrix_world==Matrix.Identity(4) and o.data.users==1,o.name
    v=np.empty((len(o.data.vertices),3),'f')
    o.data.vertices.foreach_get('co',v.ravel())
    return v.astype('d')
def write(o,p):
    assert np.isfinite(p).all()
    o.data.vertices.foreach_set('co',p.astype('f').ravel())
    o.data.update()
    log(o,site,'relative grade')
def cut_grade(o,planes):
    bm=bmesh.new();bm.from_mesh(o.data)
    for point,norm in planes:
        geom=[*bm.verts,*bm.edges,*bm.faces]
        if o.name=='Campus589632384':
            fs=[f for f in bm.faces if any(v.co.x<560 and v.co.y<-18 for v in f.verts)]
            geom=[*{v for f in fs for v in f.verts},*{e for f in fs for e in f.edges},*fs]
        bmesh.ops.bisect_plane(bm,geom=geom,plane_co=point,plane_no=norm,dist=.00018)
    bm.normal_update()
    bm.to_mesh(o.data);bm.free();o.data.update()
def name(i):
    return next(k for k in S.objects.keys() if k.split()[0]==ways[i]['id'])

def walks():
    for idx in [0,1,7,10,25,26,28,29,30,32,110,126,134,155,156,4,11,152,153,176,119]:
        k=name(idx);o=S.objects[k]
        p=coords(o)
        x,y,z=p.T
        # Flatten the local paving cross section before adding any new vertices.
        z-=old(x,y)
        if idx in (4,11,152,153,176,119):
            write(o,p)
            if idx in (4,11,152,153):
                cuts=[((u,-92,0),(.929,.37,0)) for u in range(418,538,7)]
            else:cuts=[((u,412,0),(.97,.243,0))for u in range(245,365,7)]
            cut_grade(o,cuts)
            p=coords(o);x,y,z=p.T
            z+=south(x,y) if idx in (4,11,152,153) else north(x,y)
        else:
            h=surface(x,y)
            z[:]=np.where(z>-.09,h,h-.22634)
            o.data.materials[0]=M['中苑 · chalk']
        write(o,p)
    for k in ['R1316175155_0 service','R1316175156_0 service','Campus589632384','R1316175157_0 footway',
              '交通 · 中心黄线','交通 · 边缘白线','East · 校门、楼前与庭院']:
        o=S.objects[k]
        p=coords(o)
        x,y,z=p.T
        if k=='Campus589632384':
            # Add constraints following the slope at the boundary. Keep the opposite
            # side of the street, tunnel roof and all wings in their original frame.
            z-=old(x,y)
            write(o,p)
            cut_grade(o,[((421,-76+dy,0),(-.402,1,0)) for dy in (-.33,.63,1.6,2.48,3.28,4.09,4.94,5.8,6.45)])
            p=coords(o);x,y,z=p.T
            z+=plate(x,y)
        else:z+=plate(x,y)-old(x,y)
        write(o,p)
    for o in S.objects:
        if o.hide_render or o.type!='MESH':continue
        if not o.data.name.startswith(('Tevy','Kiln')):continue
        x,y,z=o.matrix_world.translation
        if y>212 and y<412 and 10<x-edge(y)<25:
            h=float(verge(x,y))
            if abs(h)>.001:
                o.location.z+=h
                log(o,site,'grade tree')

def fence(k):
    # Restore the existing fence's design heights, stationing every panel on the new grade.
    # Original builders interpolated the offsets at post centres; remapping each vertex
    # from its own XY would shear rail caps when the original slope approached vertical.
    o=S.objects[k];p=coords(o);path=read_route(o)
    stations=[]
    for start,end in zip(path,path[1:]):
        stations.extend(np.linspace(start,end,ceil(dist(start,end)/3.7),endpoint=False))
    stations.append(path[-1])
    path=np.array(stations)
    x,y=path.T
    prior=old(x,y)
    now=base_height(x,y)
    change=now-prior
    use=(abs(change[:-1])>.0001)|(abs(change[1:])>.0001)
    best=np.full(len(p),np.inf)
    offset=np.zeros(len(p))
    for i in np.where(use)[0]:
        a,b=path[i:i+2]
        ids=np.where((abs(p[:,0]-a[0])<5)&(abs(p[:,1]-a[1])<5))[0]
        r=p[ids,:2]-a
        t=np.clip((r@(b-a))/np.dot(b-a,b-a),0,1)
        d=np.linalg.norm(r-t[:,None]*(b-a),axis=1)
        good=(d<.43)&(d<best[ids])
        best[ids[good]]=d[good]
        offset[ids[good]]=change[i]+t[good]*(change[i+1]-change[i])
    p[:,2]+=offset
    write(o,p)
def read_route(o):return json.loads(o['route'])
def run():
    walks()
    for k in ['东苑围墙 · 01','东苑围墙 · 08']:fence(k)
    ground=S.objects['Ground']
    # Retain the E5 stone apron. Split and lift only the old asphalt patch.
    # Its elevation was still set to the substrate 226 mm below the lane.
    # The Ground face partition is clipped before triangulation. No web-side replacement.
    M['Base']=M['NUIST_Grass']
    layout(site,'outside',scales={'场地外缘':8.7,'沿路土坡和中央绿带':5.21,'城侧道路与平交通行面':6.63})
    p=coords(ground)
    x,y,z=p.T
    z[:]=north(x,y)+.028
    write(ground,p)
    from viaduct import bridge
    for i in [27,31]:
        bridge(ways[i],name(i))

