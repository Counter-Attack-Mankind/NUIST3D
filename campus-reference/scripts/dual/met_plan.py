from siteplan import *
import json
O=[593.95275465,188.63970206]
A=8.333
g=Plan(O,A)
src=json.loads((root/'base/surfaces.json').read_bytes())
# Use the existing rounded verge at the traffic circle, and the measured endpoints of its asphalt.
# A60 shows a flare at the ball line. Centre zone is continuous with the campus roadway.
road=Polygon([(-7.58492,-57.532),(2.50,-58.137),(5.58492,-59.732),(5.58492,-55.51),*sweep(8.58,-55.51,2.995,180,90)[1:],
         (8.58,-49.09),(7.29,-44.78),(7.29,-41),(-9.29,-41),(-9.29,-44.78),(-10.58,-49.09),*sweep(-10.58,-55.51,2.995,90,0)])
road=clean(road)
entry=box(-31.65,-41,29.65,-13.86)
south=box(-16.53,-56.06,10.54,-41)
adj=Polygon([(-7.585,-56.04),(5.585,-56.04),(5.585,-59.732),(2.50,-58.137),(-7.585,-57.532)])
area=entry|south|adj
island=box(-8.73,-90.84,4.13,-76.47)
g.cut(src,clean(area|island),['East plaza','East · 校门、楼前与庭院','Garden','Campus589632384'])
# Sparse dark tile inserts cut from the upper face. No coplanar lettering strips.
# Upper landing is raised. Leave paving below its two side platforms.
floor=clean(entry-(box(-10.255,-31.72,8.255,-19.748)|box(-7.836,-19.75,5.836,-13.86)))
spots=sh.union_all([box(x-.176,y-.176,x+.176,y+.176) for x in np.arange(-17.5,16.5,2.75)for y in np.arange(-39.42,-18.2,2.65)])
g.surface('气象楼 · 铺地',floor-spots,'paving',-9.975)
g.surface('气象楼 · 铺地',floor&spots,'joint',-9.975)
for a,c in sides(floor):g.wall('气象楼 · 铺地',[a,c],'curb',-10.18,-9.975)
g.surface('气象楼 · 车行',road,'asphalt',-9.9693,-10.18)
border=(road.buffer(.176)-road)&south
grass=south-border-road
g.surface('气象楼 · 车行',border,'curb',-9.827,-10.18)
pads=sh.union_all([box(x-.272,-43.92+.12*(x+1),x+.272,-43.52+.12*(x+1)) for x in np.arange(-16.14,10.51,.867)])
g.surface('气象楼 · 车行',grass-pads,'grass',-10.035,-10.18)
g.surface('气象楼 · 车行',grass & pads,'paving',-9.955,-10.18)
# The monument deck connects to the existing circular forecourt on three other sides as well.
g.save('meteorology')
for plan in ['reading','gym','court','garden']:
    old=json.loads((root/(plan+'.json')).read_bytes())
    for k,(ids,add) in g.edits.items():
        if k in old['patches']:print(plan,k,'shared',set(ids)&set(old['patches'][k][0]))

