"""Prepare local surface replacements from the audited meshes. Shapely >= 2.1."""
from pathlib import Path
import json
import numpy as np
import shapely as sh
from shapely.affinity import affine_transform

folder=Path(__file__).resolve().parents[1]/'.work/ground'
meta=json.loads((folder/'manifest.json').read_bytes())
hashes=json.loads((folder/'hashes.json').read_bytes())
source=np.load(folder/'blend.npz')
ops=[]


def part(prefix,material):
    hits=[(i,n) for i,(n,g,m) in enumerate(meta) if (n==prefix if prefix=="Garden" else n.startswith(prefix)) and m==material]
    assert len(hits)==1,hits
    i,name=hits[0]
    return name,source[str(i)].astype(float)


# Restrict recutting large continuous surfaces to triangles near the affected entrances.
limits={'Garden':[555,132,635,185],'Campus589632384':[465,72,630,190],'East · 校门':[555,132,635,185]}
def tops(prefix,material,z):
    _,t=part(prefix,material)
    mask=(np.abs(t[:,:,2]-z).max(axis=1)<.0001)&(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,2]>0)
    if prefix in limits:
        a,b,c,d=limits[prefix]
        mask&=(t[:,:,0].max(1)>=a)&(t[:,:,0].min(1)<=c)&(t[:,:,1].max(1)>=b)&(t[:,:,1].min(1)<=d)
    assert mask.any(),prefix
    return sh.union_all(sh.polygons(t[mask,:,:2]))


def frame(x,y,angle):
    c,s=np.cos(angle),np.sin(angle)
    return (lambda g:affine_transform(g,[c,-s,s,c,x,y]),
            lambda u,v:((u-x)*c+(v-y)*s,(v-y)*c-(u-x)*s))


def replace(prefix,material,g,height,level=None):
    name,_=part(prefix,material)
    # Snap at sub-millimetre resolution before constrained triangulation.
    g=sh.set_precision(sh.make_valid(g),.0001)
    triangles=[]
    for poly in sh.get_parts(g):
        if poly.area<1e-7:continue
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(poly)):
            if tri.area<1e-8:continue
            pts=list(tri.exterior.coords)[:3]
            if not tri.exterior.is_ccw:pts.reverse()
            triangles.append([(x,y,float(height(x,y))) for x,y in pts])
    assert triangles
    ops.append(dict(name=name,material=material,level=level,limits=limits.get(prefix),hash=hashes[name],triangles=triangles))


def inlay():
    # Reuse the actual white stripe footprints, removing their tilted beam sides.
    obj,t=part('盘城新街 · 路缘','中苑 · chalk')
    mask=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,2]>1e-6
    stripes=sh.set_precision(sh.union_all(sh.polygons(t[mask,:,:2])),.0001)
    paint=[]
    for prefix in ('R590010702_0','R971606029_0','R971606030_0'):
        road=sh.set_precision(tops(prefix,'West asphalt',.08),.0001)
        inset=road.intersection(stripes)
        assert inset.area>1
        paint.append(inset)
        replace(prefix,'West asphalt',road.difference(inset),lambda x,y:.08,.08)
    shape=sh.union_all(paint)
    print('White paint area',shape.area,'of',stripes.area)
    assert shape.area>stripes.area*.99
    replace(obj,'中苑 · chalk',shape,lambda x,y:.08)


def entrances():
    met,mxy=frame(593.952758789,188.639709473,.14543828368)
    wen,wxy=frame(458.456787109,86.760604858,.16489870846)
    # Join the existing centreline approach to the actual roundabout edge.
    plaza=tops('East plaza','Walk',-10)
    drive=met(sh.box(-7.585,-60,5.585,-37.8)).intersection(plaza)
    apron=met(sh.box(-17,-37.8,15,-22.1))
    stairs=met(sh.union_all([sh.box(-12,-22.1,10,-14),sh.box(-14,-22.06,-12.2,-13.94),
                             sh.box(10.2,-22.06,12,-13.94)]))
    replace('East plaza','Walk',plaza.difference(sh.union_all([drive,apron,stairs,
        met(sh.box(-7.815,-56,-7.585,-37.8)),met(sh.box(5.585,-56,5.815,-37.8))])),lambda x,y:-10,-10)
    replace('East · 校门','Walk',tops('East · 校门','Walk',-9.975).difference(apron),lambda x,y:-9.975,-9.975)
    replace('Garden','Lawn',tops('Garden','Lawn',-10.035).difference(apron),lambda x,y:-10.035,-10.035)
    def slope(x,y):
        u,v=mxy(x,y)
        # Only the two ends of this strip have vertices. Match the road at every southern vertex.
        return -9.927 if v>-38 else -9.96934032
    replace('MET-02','Road',drive,slope)
    replace('MET-02','Walk',apron,lambda x,y:-10-.073*(mxy(x,y)[1]+22.1)/15.7)
    
    # Remove the footway through the asphalt and retire the path buried by the stair.
    landing=wen(sh.box(25.6,-11,34.5,11))
    access=wen(sh.box(34.5,-5.7,53,5.7))
    replace('WEN-02','Road',access,lambda x,y:-9.93-.0251*(wxy(x,y)[0]-34.5)/18.5)
    path=tops('R1424946421_0','Walk',-9.9551)
    # Reuse the old path's slot in the main road without covering the adjoining carriageway.
    main=tops('R682188177_0','Road',-9.96332)
    junction=wen(sh.box(53,-5.7,59,5.7)).difference(main)
    junction=junction.union(path.intersection(wen(sh.box(53,-6,62,6))))
    replace('R1424946421_0','Walk',junction,lambda x,y:-9.9551 if wxy(x,y)[0]<54 else -9.96332)
    name,t=part('R1424946420_0','Walk')
    assert sh.area(tops(name,'Walk',-9.956).difference(landing.union(wen(sh.box(15.48,-12,25.6,12)))))<.001
    ops.append(dict(name=name,hash=hashes[name],covered=True))
    replace('Campus589632384','Grass',tops('Campus589632384','Grass',-10.08).difference(
        sh.union_all([landing,access,junction,stairs,apron,wen(sh.box(15.6,-12,25.6,12))])),lambda x,y:-10.08,-10.08)
    # A single junction surface at the former junction of two overlapping ribbons.
    walk=tops('WY-01 ·','Walk',.024)
    replace('WY-01 ·','Walk',walk,lambda x,y:.024)
    replace('1316148870 · 文园北','Lawn',tops('1316148870 · 文园北','Lawn',.008).difference(walk),
            lambda x,y:.008,.008)

import sys
action='inlay' if '--inlay' in sys.argv else 'plan'
if action=='inlay':inlay()
else:entrances()
(folder/(action+'.json')).write_text(json.dumps(ops,ensure_ascii=False),encoding='utf8')
print([(op['name'][:14],len(op.get('triangles',[]))) for op in ops])
