"""Split pavement, camera-facing island and the curved median. Existing intersections kept."""
from siteplan import *
def main():
    plan=Plan([1016.048,293.127],84.25)
    src=json.loads((root/'base/surfaces.json').read_bytes())
    road1,road2='R590302085_0 service','R404874362_0 service'
    back=84.
    mask=box(-46,-30,26,back)
    def shape(k):
        return sh.transform(sh.union_all([Polygon(np.array(v)[:,:2]) for i,m,v,uv in src[k] if np.ptp(np.array(v)[:,2])<.0001 and v[0][2]>-10]),lambda v:(v-plan.origin)@plan.B)&mask
    road3='R682188372_0 service'
    old=clean(shape(road1)|(shape(road2)&box(-50,27,-10,50))|shape(road3))
    # Old road joins remain at the boundary on three sides. Use a smooth taper to the west.
    area=clean(Polygon([(-2.43,-29.6),(-12.87,-24.71),(-18.48,-19.42),(-21.3,-12.18),(-22.36,-6.02),(-22.46,1.06),(-22.284,6.17),(-22.912,12.84),(-24.446,19.79),(-26.103,27.071),(-28.231,36.978),(-30.69,43.941),(-37.284,68.511),(-38.947,77.138),(-38.94,83.99),(-33.891,83.99),(-29.701,77.81),(-27.035,68.733),(-21.118,46.561),(-19.172,42.443),(-15.666,38.34),(-10.798,34.543),(-3.1,29.322),(5.836,23.247),(13.773,16.951),(18.693,11.966),(21.662,6.316),(22.647,2.14),(22.5,-7.923),(19.581,-15.112),(14.012,-21.915),(8.575,-26.263),(2.868,-29.6)]))
    area=clean((area.buffer(1.25).buffer(-1.25)|old)&mask)
    # Two flower lobes and a low cap with a straight return under the end pillars.
    island=clean((disc(0,-1.21,9.034,6.06)&box(-12,-8,12,1.66))|box(-11.36,-2.994,11.36,1.66))
    bed=clean(island.buffer(-.36))
    median=clean(Polygon([(-10,1.49),(10,1.49),(9.26,6.84),(6.31,13.92),(1.67,20.61),(-6.494,26.033),(-12.82,29.705),(-15.51,30.74),(-15.66,29.43),(-13.648,24.43),(-11.248,16.45),(-9.03,9.6)]).buffer(-.91).buffer(.91)-island)
    # Splitter on the approach. The film establishes the top arc, not the full length.
    disk=clean(disc(-1.25,-17.24,8.84,7.07)&area.buffer(-1.81))
    plaza='东大门 · 进出车道'
    slab='东大门 · 分流岛'
    floral='东大门 · 花坛'
    plan.cut(src,area,['Campus589632384',road1,road2,road3,'交通 · 中心黄线','交通 · 边缘白线'])
    def z(x,y):
        road=-9.96948-.00168*np.clip((-x-21)/4,0.,1.)*np.clip((y-17)/6,0.,1.)
        return road+(-9.96304-road)*np.clip((y-27)/15,0.,1.)
    asphalt=clean(area-(disk|island|median))
    plan.surface(plaza,asphalt,'asphalt',z,-10.18)
    for s in [-1,0,1]:
        line=LineString([(x+s*r,y) for x,y,r in [(-21.81,31,3.98),(-24.865,41,4.85),(-32.206,68.45,4.85),(-34.52,77,3.988),(-36.466,84,2.12)]])
        stripe=clean((line.buffer(.056,cap_style='flat')&asphalt))
        plan.surface('东大门 · 车道线',stripe,'chalk' if s else 'gold',lambda x,y:z(x,y)+.012)
    for p in [island,median]:
        edge=clean((p.buffer(.409)-p.buffer(.292))&asphalt)
        plan.surface('东大门 · 导流白线',edge,'chalk',-9.958)
    plan.surface(floral,island-bed,'stone',-9.492,-9.97,'dressed')
    plan.surface(floral,bed,'soil',-9.576)
    lawn=clean(median.buffer(-.175))
    plan.surface(slab,median-lawn,'curb',-9.827,-9.97)
    plan.surface(slab,lawn,'grass',-9.862)
    color=['curb','buff','paving','warm','paving','stele']
    for i,offset in enumerate([0,.169,.95,2.55,3.35,5.2]):
        left=clean(disk.buffer(-offset))
        right=clean(disk.buffer(-[.169,.95,2.55,3.35,5.2,20.][i]))
        plan.surface(slab,left-right,color[i],-9.743 if i==0 else -9.863,-9.97 if i==0 else None)
    plan.save('gate')
    print('Footprints',area.area,asphalt.area,disk.bounds,median.area)
    print('Residual old area', (old-area).area)
if __name__=='__main__':main()
