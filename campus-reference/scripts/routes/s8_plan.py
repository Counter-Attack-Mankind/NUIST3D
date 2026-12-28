"""Restore grade at the southeast S8 station crossing using the local 2025 snapshot."""
from corridors import *
origin=(962.792,-33.844)
angle=-12.74349
def build():
    sc=Scene('cross2');p=Grid(sc)
    f=Plan(origin,angle)
    def local(k):return clean(sh.transform(sc.outline(k),lambda v:(v-f.origin)@f.B))
    def new(key,g,m,h,edge='curb'):add_layer(p.plan,'东南角 · '+key,clean(f.apply(g)),m,h,-10.18,edge)
    # The old pedestrian way replaced a 2.4 m strip of lane, grass, and
    # cycleway at grade. Continue the sides of the adjoining polygons.
    opening=local(sc.key(150))
    def span(l,r,gradient,end=None):
        return Polygon([(l-2*gradient,-2),(r-2*(end or gradient),-2),(r+2*(end or gradient),2),(l+2*gradient,2)])
    cycle=clean(opening&span(21.081,24.076,.0303))
    road=clean((opening&merge([span(19.233,46.354,.037,.0287),span(57.329,93,.021)]))-cycle)
    stripe=clean(road&span(72.354,72.594,.0229))
    lawn=compact(opening-road-cycle)
    key='桥下车道与绿带'
    print('roadway, cycle, median',road.area,cycle.area,lawn.area)
    new(key,road-stripe,'asphalt',-9.95366)
    new(key,stripe,'中苑 · chalk',-9.95366)
    new(key,cycle,'aggregate',-9.9754)
    # Low landing and verge beneath the western double stairs.
    street=local('R585661119_0 footway')
    approach=local(sc.key(154))|local(sc.key(160))
    base=local('Campus589632384')
    ground=compact((Polygon([(.476,-1.9),(1.001,-30.22),(5.88,-30.22),(5.63,-1.9)])&base)-street-approach)
    p.add('Campus589632384',clean(f.apply(ground)))
    new('地铁出口西侧铺地',merge([ground,approach]),'paving',-9.956)
    # Continue from the foot of the western stairs to the east gate road.
    # The outside walking route is indicated by the school's directions.
    # Width, the bend to the bus marker and detailed alignment are estimated.
    spine=curve(LineString([(2.2,-25),(6.8,-25),(9.12,-24),(9.96,-22),(9.96,22),(11.2,33),
          (15,53),(16,66),(19,148),(22,253),(19,284)]),smooth_length=1.7)
    side=LineString([(10,24.52),(5,24.5),(-.04,24.88),(-.37,27),(-.27,31.8)])
    flank=clean(merge([spine.buffer(1.824,quad_segs=5),side.buffer(1.572,quad_segs=5),box(15,54,21.303,68)])
        .buffer(1.25,quad_segs=4).buffer(-1.25,quad_segs=4))
    bank=local('R11 · 沿路土坡和中央绿带')
    # First three source meshes contain only the low layer at this approach.
    part=compact(flank&base-ground)
    bankpart=compact(flank&bank)
    p.add('Campus589632384',clean(f.apply(part)))
    p.add('R11 · 沿路土坡和中央绿带',clean(f.apply(bankpart)))
    crossing=compact(flank&lawn)
    # Clip out the same portion of the newly restored underpass strip, rather
    # than add another face over the longitudinal grass infill.
    access=safe(merge([part,bankpart,crossing]))
    print('Station approach',spine.length,access.area)
    p.specs['pass']=list(spine.coords)
    p.specs['side']=list(side.coords)
    new(key,lawn-crossing,'Grass',-10.045)
    new('站前人行道和公交站台',access,'walk',-9.938)
    # East end of 1421104670 v3 was clipped at 72.88 m. The level 0;1
    # elevator sits at node 5596389761 and the incline ends at 13059317516.
    # Limit the added border to the eastern entrance and its access paths.
    land=local('R11 · 沿路土坡和中央绿带')
    area=compact(Polygon([(83,-26),(109,-25),(121,-20),(126,15),(120,28),(86,36),(83,36)])-land)
    through=LineString([(101.84,-21.3),(95.94,-13.58),(96.41,-.04),(97.12,20.76),(97.565,33.19)])
    links=[[(96.35,0),(108.55,0)],[(97.12,20.76),(109.07,20.61)],[(92.14,-19.73),(85.65,-15.64),(87,34.78)]]
    building=Polygon([(102.179,-6.73),(114.01,-7.03),(114.83,23.45),(102.956,23.803)])
    walk=merge([through.buffer(1.294),building,*[LineString(v).buffer(1.22) for v in links]])
    apron=compact(walk&area)
    new('地铁东侧铺地',apron,'paving',-9.954)
    new('地铁东侧缘地',area-apron,'Grass',-10.045)
    p.complete('s8_plan')
if __name__=='__main__':build()
