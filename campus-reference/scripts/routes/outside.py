"""Partition the old Ground substrate. Preserve footways, bridge decks and marking cutouts."""
from atlas import *
from levels import *
from shapely.ops import split
from shapely import intersection, difference, union_all
import time
# all road identifiers are resolved from their original metadata (not from nearby street names)
outer=[0,1,7,9,10,25,26,28,29,30,32,110,126,134,155,156]
raised=[27,31]
def line(i):return LineString(list(roads.values())[i]['line'])
def oldname(i):return next(k for k in inv if k.split()[0]==list(roads)[i])
def width(i):return list(roads.values())[i]['width_m']
def ribbon(i):return line(i).buffer(width(i)/2,cap_style='flat',join_style='mitre')
def conform(p,ring):
    # Adjacent slope grids can end on an otherwise unsplit triangulation edge.
    # Use the same boundary stations, including the intermediate heights.
    from scipy.spatial import cKDTree
    v,ids=np.unique(p.reshape(-1,2),axis=0,return_inverse=True)
    ii=ids.reshape(-1,3)
    e=np.vstack([ii[:,[j,(j+1)%3]]for j in range(3)])
    _,index,count=np.unique(np.sort(e,axis=1),axis=0,return_index=True,return_counts=True)
    solo=index[count==1]
    ext=v[e[solo]]
    solo=solo[sh.distance(sh.points(ext.mean(1)),ring.boundary)>.001]
    tree=cKDTree(v)
    breaks=defaultdict(dict)
    for k in solo:
        a,b=v[e[k]]
        if dist(a,b)<.004:continue
        for j in tree.query_ball_point((a+b)/2,.5*dist(a,b)):
            if j in e[k]:continue
            c=v[j]
            t=((c-a)@(b-a))/((b-a)@(b-a))
            if 0<t<1 and dist(c,a+(b-a)*t)<.00036:
                breaks[k%len(p)].setdefault(k//len(p),[]).append((t,j))
    if not breaks:return p
    out=[]
    for i,map in breaks.items():
        u=p[i]
        for j in range(3):
            a=[u[j],*[v[idx]for t,idx in sorted(map.get(j,[]))],u[(j+1)%3]]
            for x,y in zip(a,a[1:]):out.append([x,y,u.mean(0)])
    print('Reconciled seam triangles',len(breaks))
    return np.concatenate([np.delete(p,list(breaks),axis=0),out])
def tess(group,g,mat,height,skirt=False,adjacent=None):
    # Split the surface at both ends of the approach grade and at the perimeter slope.
    if g.is_empty:return
    ring=clean(sh.union_all(list(pieces(g))))
    old=len(plan.faces[group])
    def add(p):
        if not p.is_empty:
            for t in triangles(p):plan.faces[group].append([mat,t])
    add(ring-zones)
    for region,tiles in tile_sets:
        if not ring.intersects(region):continue
        active=ring&region
        for part in sh.intersection(tiles,active):add(part)
    table=plan.faces[group]
    if old==len(table):return
    p=np.array([pts for m,pts in table[old:]])
    p=conform(p,ring)
    u=p.reshape(-1,2)
    z=height(u[:,0],u[:,1])
    pts=np.c_[u,z].reshape(len(p),3,3)
    cross=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
    areas=cross[:,2]/2
    # Remove interpolation spikes caused by a nearly collinear cut through a grade curve.
    if mat=='asphalt':
        for n in np.where(np.linalg.norm(cross[:,:2],axis=1)>.15*cross[:,2])[0]:
            t=pts[n]
            a,b,c=np.roll(t,-np.argmax(np.linalg.norm(np.roll(t,-1,axis=0)[:,:2]-t[:,:2],axis=1)),axis=0)
            f=np.dot(c[:2]-a[:2],b[:2]-a[:2])/np.dot(b[:2]-a[:2],b[:2]-a[:2])
            z=a[2]+f*(b[2]-a[2])
            assert abs(z-c[2])<.023
            pts[(p==c[:2]).all(2),2]=z
    print('Top',group,mat,len(p),round(areas.sum(),2),'delta',round(areas.sum()-ring.area,4))
    assert abs(areas.sum()-ring.area)<.24
    table[old:]=[[mat,q]for q in pts[areas>1e-7].tolist()]
    if skirt:
        # Vertical seams are split on the same boundary vertices as the surface.
        # Exclude shared internal diagonals and never extrude a face between materials.
        e=np.concatenate([p[:,[j,(j+1)%3]] for j in range(3)])
        swap=(e[:,0,0]>e[:,1,0])|((e[:,0,0]==e[:,1,0])&(e[:,0,1]>e[:,1,1]))
        v=e.copy();v[swap]=v[swap,::-1]
        _,id,count=np.unique(v.reshape(-1,4),axis=0,return_counts=True,return_index=True)
        ext=e[id[count==1]]
        d=sh.distance(sh.points(ext.mean(1)),ring.boundary)
        print('seams',len(ext),np.count_nonzero(d<.001),ring.geom_type)
        ext=ext[(d<.001)&(np.linalg.norm(ext[:,0]-ext[:,1],axis=1)>.0006)]
        if mat=='Grass' and adjacent is not None:
            ext=ext[sh.distance(sh.points(ext.mean(1)),adjacent)>.00076]
        q=ext.reshape(-1,2)
        za=height(q[:,0],q[:,1]);zb=np.minimum(za-.015,base_height(q[:,0],q[:,1])-.18)
        if mat=='asphalt':
            lookup={tuple(v[:2]):v[2]for v in pts.reshape(-1,3)}
            za=np.array([lookup[tuple(pt)]for pt in q])
        top=np.c_[q,za].reshape(-1,2,3);bot=np.c_[q,zb].reshape(-1,2,3)
        for a,b in zip(bot,top):table.append(['curb',[*a.tolist(),*b[::-1].tolist()]])
def grid(bounds,w,h):
    x,y,u,v=bounds
    xs=np.linspace(x,u,math.ceil((u-x)/w)+1)
    ys=np.linspace(y,v,math.ceil((v-y)/h)+1)
    a,b=np.meshgrid(xs[:-1],ys[:-1]);c,d=np.meshgrid(xs[1:],ys[1:])
    return box(*bounds),sh.set_precision(sh.box(a.ravel(),b.ravel(),c.ravel(),d.ravel()),.0005)
def strips():
    y0,y1=215,382
    stations=sorted(set([*street[:,1][(street[:,1]>y0)&(street[:,1]<y1)],*np.arange(y0,y1,7),y1]))
    rows=[[(edge(y)+d,y)for d in (-2,.16,1.04,1.8,2.65,3.82,5.,6.05,7.12,8.24,9.45,10.21,13,17,24,38)] for y in stations]
    tiles=[]
    for a,b in zip(rows,rows[1:]):
        for j in range(1,len(a)):
            tiles.append(Polygon([a[j-1],a[j],b[j],b[j-1]]))
    tiles=sh.set_precision(tiles,.0005)
    return sh.union_all(tiles),tiles
def ground_z(x,y):return base_height(x,y)-.18
def planted(x,y):
    # The steep part lies in the PanCheng retaining cut. Grade runs out on both margins.
    return base_height(x,y)-.045
def paved_z(x,y):
    return surface(x,y)
def run():
    global plan,tile_sets,zones
    plan=Plan([0,0],0)
    # Use common nodes where the skewed embankment grid ends at y=382.
    north_rect=box(207,382,400,533)
    north_tiles=sh.set_precision(np.concatenate([grid(area,dx,dy)[1] for area,dx,dy in [
        ((207,382,236,425),4,2),((236,382,270,425),.92,1.46),((270,382,354,425),3,1.46),
        ((354,382,400,425),4,3),((207,425,400,533),4.8,2.88)]]),.0005)
    slope,tiles=strips()
    gridlines=sh.union_all(sh.boundary(np.concatenate([tiles,north_tiles])))
    parts=sh.get_parts(sh.polygonize(sh.get_parts(gridlines)))
    tile_sets=[(sh.union_all([slope,north_rect]),parts),grid((386,-157,545,-22),4.5,2.85)]
    zones=sh.union_all([g for g,t in tile_sets])
    old=source('Ground')
    indices=[i for i,m,v,uv in old if m in (0,2)]
    prim,mat=tops('Ground')
    mask=clean(union_all(sh.polygons(prim[mat!=1,:,:2])))
    print('Substrate',round(mask.area,3),len(indices))
    # The two ramp approaches no longer have Trim at grade. Close those cutouts.
    lifted=clean(union_all([outline(oldname(i)) for i in raised]))
    mask=clean(mask|lifted)
    plan.edits['Ground']=[indices,[]]
    bands=clean(union_all([ribbon(i)for i in outer]+[union_all(sh.polygons(prim[mat==2,:,:2]))]))
    # Fillet the outer lane corners, limiting the change to the old ground faces.
    bands=clean(bands.buffer(1.65,quad_segs=5).buffer(-1.65,quad_segs=5))
    asphalt=clean(bands&mask)
    rest=clean(mask-asphalt)
    park=clean((sh.union_all([bands.buffer(8,quad_segs=4),slope,box(224,382,382,430),
                       box(402,-95,532,-34),ribbon(27),ribbon(31),ribbon(8).buffer(7),ribbon(16).buffer(7)])&rest))
    neutral=clean(rest-park)
    print('Delta',mask.area-asphalt.area-park.area-neutral.area)
    assert abs(mask.area-asphalt.area-park.area-neutral.area)<.35
    tess('城侧道路与平交通行面',asphalt,'asphalt',paved_z,True)
    tess('沿路土坡和中央绿带',park,'Grass',planted,True,asphalt)
    # Keep the unobserved peripheral land a muted, unlabelled base.
    tess('场地外缘',neutral,'Base',ground_z)
    save(plan,'outside')
if __name__=='__main__':run()
