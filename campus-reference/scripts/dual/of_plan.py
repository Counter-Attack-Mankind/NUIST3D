from siteplan import *
g=Plan([209.038030424,274.783617954],9.754)
src=json.loads((root/'base/surfaces.json').read_bytes())
front='Central · 老校门与公共楼前庭'
# Use the true perimeter of the older pavers, so the intersection remains seamless.
def full(k):
    q=[]
    for i,m,v,uv in src[k]:
        p=np.array(v)
        if np.ptp(p[:,2])>.001:continue
        loc=(p[:,:2]-g.origin)@g.B
        if loc[:,0].min()>40 or loc[:,1].min()>25 or loc[:,1].max()<-39 or loc[:,0].max()<-64:continue
        q.append(Polygon(loc))
    return clean(sh.union_all(q))
petals=full('Central · 南气园与藕舫园步道')
lawn=full('Central · 草坪')
lane=clean(box(-34.21,-35.65,33,-29.68)&lawn)
entry=clean((box(-38.39,-8.31,-31.754,-2.199)|box(-38.39,-9.407,-31.754,-1.065))&lawn)
bed=box(-32.7,-29.66,24.862,-22.77)
ext=clean(box(-34.21,-29.91,24.883,-22.334)|box(-23.245,-22.335,-16.015,-17.85))
area=clean(sh.union_all([ext,lane]))
g.cut(src,area,[front])
(root/'oufang-cut.wkb').write_bytes(sh.to_wkb(g.apply(area)))
obj='藕舫楼 · 西入口与南侧车行道'
# W191–252 west entrance is paved by cw_plan in the same cut as the new road.
# The white margin and yellow no-parking corners are part of the drive.
stripe=clean(box(-33.88,-30.177,29.781,-30.081)&lane)
yellow=clean(sh.union_all([box(x,-35.29,x+.077,-31.057) for x in np.arange(-21.6,14,2.55)]+[box(-21.6,-31.094,14.183,-31.016)]))&lane
g.surface(obj,clean(lane-yellow-stripe),'asphalt',.03622,-.192)
g.surface(obj,yellow,'lane ochre',.03622)
g.surface(obj,stripe,'chalk',.03622)
g.surface(obj,clean(ext-lane),'paving',.017,-.195)
# Upper courtyard as one cut deck with the glazed rooflights, divided paving, gravel and beds.
deck=box(-32.096,-23.083,-23.17,2.766)|box(-23.17,-14.082,3.837,2.766)
g.surface('藕舫楼 · 庭院板',deck,'aggregate',7.93)
paths=[]
def plate(parts,z,key,outer):
    cover=clean(outer)
    for k,mask in parts:
        piece=clean(cover&mask)
        if piece.area>.003:g.surface(key,piece,k,z)
        cover=clean(cover-mask)
    g.surface(key,cover,'paving',z)
    for a,b in sides(outer):g.wall(key,[a,b],'warm',z-.421,z)
key='藕舫楼 · 内院步道与天窗'
west=box(-31.06,-22.15,-28.775,2.423)
pebble=box(-31.2,-22.283,-28.256,2.498)|box(-28.57,-21.9,-23.17,-19.84)
slope=Polygon([(-28.45,2.78),(-28.45,-4.641),(-23.901,.036),(-16.608,.833),(-13.2,-.16),(-8.774,-.758),(-5.082,1.28),(.667,1.03),(3.912,-2.353),(3.91,2.76)])
low=box(-23.99,-9.6,-13.67,-.444)
well=box(-22.03,-9.181,-18.28,-.737)
wood=Polygon([(-11.87,-5.907),(-8.199,-2.639),(-4.483,-5.578),(-6.324,-9.36),(-10.62,-9.92)])
inner=Polygon([(-5.969,-.724),(-2.84,-.12),(-1.349,-1.623),(-.315,-3.838),(-3.464,-6.264),(-6.393,-4.446)])
terrace=Polygon([(-4.69,.977),(-1.861,.554),(.697,-.183),(.58,-3.117),(-4.457,-7.016),(-6.136,-1.745)])
planks=Polygon([(-26.479,-13.909),(-23.2,-15.188),(-23.15,-10.118)])
plate([('grass',west),('roofglass',well),('soil',low|inner),('basalt',pebble|slope),('wood deck',wood|terrace|planks)],8.186,key,deck)
for j in range(4):
    x=-23.17+9*j
    key='藕舫楼 · '+str(4+j)+'层退台'
    face=box(0,0,9,9)
    path=Polygon([(0,2.403),(3.468,.357),(7.419,1.062),(9,2.18),(9,6.885),(5.63,8.29),(2.861,7.717),(0,6.676)])
    fill=Polygon([(0,3.094),(6.965,3.633),(6.975,5.275),(0,6.392)])
    plot=Polygon([(.59,.38),(2.71,.396),(5.256,.872),(4.046,1.075),(.535,2.588)])
    rear=Polygon([(.62,6.79),(2.047,7.524),(4.162,8.115),(6.051,8.534),(.62,8.533)])
    strips=sh.union_all([box(6.27+i*.382,2.511+i*.281,6.542+i*.382,6.982-i*.29)for i in range(3)])
    street=box(.431,.367,8.988,8.638)
    parts=[('grass',strips),('wood deck',fill&path),('soil',plot|rear),('basalt',street-path)]
    trans=lambda p:translate(p,x,-23.083)
    plate([(k,trans(p))for k,p in parts],12.213+j*4.02,key,trans(face))
g.save('oufang')
for pl in ['garden','court','sx']:
    for k,(ids,add) in json.loads((root/(pl+'.json')).read_bytes())['patches'].items():
        if k in g.edits:print(pl,k,set(ids)&set(g.edits[k][0]))

