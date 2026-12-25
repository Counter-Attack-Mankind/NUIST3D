"""Cut openings in all terrain layers before triangulation. Elevations are relative metres."""
from central_ground import *
from shapely.geometry import box
from shapely.affinity import translate
from shapely import prepare as index
cfg9=read(D/'relief.json')
roads=read(R/'data/campus/roads.json')
street=sorted([r for r in roads if r['name']=='盘城新街'],key=lambda r:r['line'][0][1])
axis=[street[0]['line'][0]]+[p for r in street for p in r['line'][1:]]
line=LineString(axis)
edge=list(line.offset_curve(-cfg9['street_width']/2,join_style='mitre').coords)
edge.sort(key=lambda p:p[1])
edge=[(edge[0][0],-1800),*edge,(edge[-1][0],1800)]
# Roll down gently where the two peripheral streets cross the grade break.
def width(y):return float(np.interp(y,[-100,-40,215,255],[32,1,1,22]))
edge=sorted(edge+[(float(np.interp(y,[p[1] for p in edge],[p[0] for p in edge])),y) for y in (-100,-40,215,255)],key=lambda p:p[1])
limit=[(x+width(y),y) for x,y in edge]
def eastpoly(pts):return snap(Polygon(pts+[(2000,1800),(2000,-1800)]))
lower=eastpoly(limit);right=eastpoly(edge)
def sections(profile):
    points=np.array(profile)
    tangent=np.diff(points[:,:2],axis=0)
    tangent=tangent/np.linalg.norm(tangent,axis=1)[:,None]
    norms=np.c_[-tangent[:,1],tangent[:,0]]
    sides=np.vstack([norms[0],(norms[:-1]+norms[1:])/2,norms[-1]])
    sides/=np.sum(sides*sides,axis=1)[:,None]
    return [[*p,*n] for p,n in zip(points,sides)]
def side(row,s):
    x,y,z,w,u,v=row
    return (x+s*w*u,y+s*w*v)
def garden():
    pool=Polygon(env['areas']['Pool'])
    path=pool.buffer(3.45).difference(pool)
    north=LineString([(105,283),(123,285),(139,288),(157,291),(168,292)])
    paths=[path,north.buffer(1.35)]
    for x,y in [(117,277),(149,281)]:
        ring=Point(x,y+9).buffer(6.1).boundary.buffer(.88)
        paths.extend([ring,LineString([(x,y),(x,y+14)]).buffer(.94)])
    paths.extend([LineString(p).buffer(1.26) for p in [
        [(103,233),(118,229),(156,235),(173,238)],[(147,233),(145,239)],[(107,265),(98,263)],[(150,276),(167,282)]]])
    return union_all(paths).difference(pool)
def prepare_site(groups):
    for key in list(groups):
        if '盘城新街' in key[0]:
            r=next(r for r in street if key[0].startswith(r['id']))
            del groups[key]
            groups[key[0],'Road',.08]=LineString(r['line']).buffer(6.5,cap_style='flat',join_style='mitre')
    # Fill mitre seams between separately identified pieces of the upper street.
    groups['Central · 盘城新街接缝','Road',.079]=line.buffer(6.5,cap_style='flat',join_style='mitre')
    holes=[];stairs=[];spec={}
    for name,b in cfg9['crossings'].items():
        rows=sections(b['profile']);spec[name]=rows
        holes.append(Polygon([side(r,1) for r in rows]+[side(r,-1) for r in rows[::-1]]))
        if b.get('steps'):
            for s in (-1,1):
                for i in range(1,5):
                    a,c=rows[i:i+2]
                    stairs.append(Polygon([side(r,s*t) for r,t in [(a,1),(c,1),(c,1.83),(a,1.83)]]))
    openings=snap(union_all(holes+stairs))
    mask=union_all([footprint(b) for b in buildings.values()]+[g for (_,m,_),g in groups.items() if m in ('Road','Water','Walk')])
    centre=Point(cfg9['garden'])
    island=rotate(scale(centre.buffer(9),1,1.55,origin=centre),-33,origin=centre)
    strip=rotate(scale(Point(291,247).buffer(6),1,2.25),-28)
    walk=Polygon([(245,184),(315,191),(311,220),(300,225),(301,260),(282,263),(263,224),(246,220)])
    plaza=union_all([walk.difference(island.union(strip)),garden()])
    groups['Central · 南气园与藕舫园步道','Walk',.014]=snap(plaza.difference(mask.buffer(.012)))
    for key in groups:
        if '盘城新街' not in key[0] and groups[key].intersects(openings):
            groups[key]=snap(groups[key].difference(openings))
    write(L/'relief.json',dict(rows=spec,edge=edge,limit=limit,street=axis))
    return openings.union(plaza).union(line.buffer(8))
def grade(g,z,mesh):
    if g.bounds[2]<165 or not right.intersects(g):return mesh(g,z)
    verts=[];faces=[]
    def part(s,fn):
        if s.is_empty or s.area<1e-7:return
        vs,fs=mesh(s,z);i=len(verts)
        verts.extend((x,y,h+fn(x,y)) for x,y,h in vs)
        faces.extend([j+i for j in f] for f in fs)
    part(g.difference(right),lambda x,y:0)
    part(g.intersection(lower),lambda x,y:cfg9['east'])
    for a,b,c,d in zip(edge,edge[1:],limit,limit[1:]):
        if b[1]<g.bounds[1] or a[1]>g.bounds[3]:continue
        strip=Polygon([a,b,d,c])
        def offset(x,y):
            t=(y-a[1])/(b[1]-a[1])
            x0=a[0]+t*(b[0]-a[0])
            return cfg9['east']*max(0,min(1,(x-x0)/width(y)))
        part(g.intersection(strip),offset)
    return verts,faces

