"""Paving between teaching buildings 1, 2 and 3. Preserve both transverse streets."""
from siteplan import *
def make():
    plan=Plan([-444.216,-9.359],98.785)
    src=json.loads((root/'base/surfaces.json').read_bytes())
    grass=[]
    for i,m,v,uv in src['Central · 草坪']:
        q=np.array(v)
        if abs(q[:,2].min()+.08)>.001:continue
        poly=Polygon((q[:,:2]-plan.origin)@plan.B)
        if poly.intersects(box(-77,-102,68,-23)):grass.append(poly)
    # The foreground square intersects the existing short path along No. 1.
    avail=clean(sh.union_all(grass))
    aisle=Polygon([(-4.11,-19),(-4.417,-31),(-5.661,-85),(-5.782,-103),(5.423,-103),(5.184,-84),(4.163,-31),(4.164,-19)])
    square=box(-73.31,-96.792,67.5,-91.69)|box(-26.91,-96.792,20.033,-85.882)
    side=box(11.659,-89.911,23,-81.073)|box(-25.075,-92.133,-14.664,-83.511)
    paths=box(-16.51,-88.11,-15.23,-28.112)|box(11.923,-86.131,13.42,-27.204)
    site=clean((square|paths|aisle|side)&avail)
    (root/'ac-mask.wkb').write_bytes(sh.to_wkb(plan.apply(site)))
    row=clean(aisle&site)
    walk=clean(site-row)
    rim=clean(site&(aisle.boundary.buffer(.134,join_style=2)-square))
    bands=clean(sh.union_all([box(-6,y,6,y+.361)for y in [-85,-65,-45]]))
    plan.surface('学科楼 · 中线通路',row-rim-bands,'aggregate',.028)
    plan.surface('学科楼 · 中线通路',row&bands,'stone',.028)
    plan.surface('学科楼 · 中线通路',rim,'curb',.028)
    plan.surface('学科楼 · 两侧窄道与门前',walk-rim,'walk',.028)
    for a,b in sides(site):
        plan.wall('学科楼 · 中线通路',[a,b],'curb',-.08,.028)
    plan.save('ac')
if __name__=='__main__':make()
