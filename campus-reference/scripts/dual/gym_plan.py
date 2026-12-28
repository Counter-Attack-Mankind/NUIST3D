from siteplan import *
origin=[803.57182233,348.600913]
angle=9.121
src=json.loads((root/'base/surfaces.json').read_bytes())
g=Plan(origin,angle)
def flat(label,z):
    return sh.union_all([Polygon((np.array(ps)[:,:2]-origin)@g.B).buffer(0) for i,m,ps,uv in src[label] if max(abs(h-z)for x,y,h in ps)<.0002])
old=flat('Gym plaza',-10)
lawn=flat('Campus589632384',-10.08)
print(old.bounds)
# Preserve the existing joint at both road crossings, with tree wells on each flank.
new=old-box(-29,-25.99,30,4)
wells=[]
for x in [-23.18,22.31]:
    for y in [-28.32,-33.43,-38.54,-43.65]:
        wells.append(box(x-.646,y-.646,x+.646,y+.646))
wells=sh.union_all(wells)
def sidewalls(q,base,z):
    for p in pieces(q):
        for a,c in sides(p):
            if dist(a,c)>.001:g.wall('体育馆 · 砖坪', [a,c], 'rose',base,z)
# A7/A32 show tiles continuing across the OSM service spur. Keep the endpoints and remove just the surfaced part.
drive=clean(Polygon([(-25.45,-58.55),(22.32,-60.35),(20.705,-94.67),(-26.229,-91.346)]))
left='R682188151_0 service'
right='R682188169_0 service'
roads=flat(left,-9.9665)|flat(right,-9.9642)
g.cut(src,drive,[left,right,'交通 · 中心黄线','交通 · 边缘白线'])
new=clean((new | (roads & drive))-wells)
g.surface('体育馆 · 砖坪',new,'rose',-10)
sidewalls(new,-10.18,-10)
g.surface('体育馆 · 树池',wells & old,'soil',-10.062,-10.18)
g.surface('体育馆 · 阶侧绿带',clean((old-new)-wells),'grass',-10.08,-10.18)
walk=box(-42,-9.98,52,-4.06)
for c in [14.06,70.21]:
    walk|=box(39.45,c-3.58,51,c+3.58)
walk|=box(35.71,27.35,51,29.56)
walk=clean(walk)
p=clean(lawn & walk)
g.cut(src,walk,['Campus589632384'])
bands=(box(-42,-9.98,52,-9.85)|box(-42,-4.19,52,-4.06)|box(-42,-8.13,52,-8.03)|box(-42,-5.99,52,-5.89))
g.surface('体育馆 · 下穿地坪',p-bands,'asphalt',-9.966)
g.surface('体育馆 · 下穿地坪',p&bands,'chalk',-9.966)
for a,c in sides(p):g.wall('体育馆 · 下穿地坪',[a,c],'curb',-10.18,-9.966)
g.save('gym')
