"""North of Changwang, from Lotus garden through the tower to the faculty dining hall."""
from siteplan import *
g=Plan([28.001,284.082],9.482)
src=json.loads((root/'base/surfaces.json').read_bytes())
lawn='Central · 草坪'
road='R971602099_0 service'
west='R682188154_0 service'
park='Central · 南气园与藕舫园步道'
other='R682188157_0 service'
main='R971602094_0 service'
fore='Central · 老校门与公共楼前庭'
def collect(k):
    q=[]
    for i,m,v,uv in src[k]:
        p=np.array(v)
        if np.ptp(p[:,2])>.001:continue
        local=(p[:,:2]-g.origin)@g.B
        if np.any(local.min(0)>[152,41]) or np.any(local.max(0)<[-28,-128]):continue
        q.append(Polygon(local))
    return clean(sh.union_all(q))
# Keep all building openings, and stay north of the pond.
bounds=clean(box(-11.451,-19.749,146.287,32.55)|box(-4.729,-56.9,24.47,-17)|box(-4.748,-125.641,17.566,-39)|box(65.477,-23.14,72.646,-17))
bounds=clean(bounds|box(130.468,-78.81,141.948,-11)|box(137.27,-49.016,145.442,-39.893)|box(139.42,-74.86,143.139,-68.229))
labels=[lawn,road,west,park,other,main,fore]
dct={k:collect(k)for k in labels}
ofmask=sh.transform(sh.from_wkb((root/'oufang-cut.wkb').read_bytes()),lambda q:(q-g.origin)@g.B)
print('overlap with entrance',ofmask.intersection(bounds).area)
bounds=clean(bounds-ofmask)
foot=clean(sh.union_all(list(dct.values()))&bounds)
g.cut(src,clean(bounds|ofmask),[lawn])
g.cut(src,bounds,[*labels[1:],'交通 · 中心黄线','交通 · 边缘白线'])
for pl in ['garden','court','sx','oufang']:
    for k,(ids,add) in json.loads((root/(pl+'.json')).read_bytes())['patches'].items():
        if k in g.edits:print(pl,k,'overlap',set(ids)&set(g.edits[k][0]))
def merge(*q):return clean(sh.union_all(q))
def spline(p,n):
    # Cubic tangent to both joining streets.
    return [tuple(np.array([(1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3])@p)for t in np.linspace(0,1,n+1)]
spine=[(135,-3.431),(122,-.12),(86,.39),(58,-.126),*spline([(36,-.506),(15.899,-.702),(9.061,-10.06),(8.116,-28.651)],33),*spline([(8.116,-28.651),(7.62,-38.312),(5.331,-41.842),(5.308,-56.34)],22),(5.296,-89.153),(5.106,-102.763),(3.897,-111.62),(2.068,-118.308),(-.745,-123.59)]
line=LineString(spine)
outer=clean(line.buffer(4.354,quad_segs=16))
def tie(label,axis,station,port,region):
    # Tie into an exact section of the old road.
    edge=LineString([(station,-130),(station,42)]if axis==0 else[(-28,station),(152,station)])
    span=dct[label]&region&edge
    pt=list(span.coords)
    return merge(dct[label]&region,Polygon([*pt,*port]).convex_hull)
westlane=tie(west,0,-6,[(8,5.72),(12.65,13.213)],box(-20,2,-5.999,30))
eastlane=tie(road,0,143,[(130.036,-6.565),(134.162,.956)],box(142.99,-20,150,8))
eastlink=tie(main,0,14,[(.416,-112.902),(5.698,-120.886)],box(13.99,-121,19,-110))
westcourt=Polygon([(5.456,-4.61),(18.94,-6.02),(36.01,-2),(39.643,8.501),(35.477,15.931),(26.77,18.46),(12.61,13.214),(8.003,5.77),(5.456,3.297)])
loop=merge(westlane,westcourt,box(5.086,-2.294,13.86,2.734),box(16.213,5.24,26.715,12.833))
side=merge(dct[other],box(66.922,-18.951,71.908,1.152))
cross=box(9.192,8.21,32.415,17.306).buffer(.76)
elev=merge(box(9.177,18.171,19.062,33.88),box(-10,25,24.358,32.812))
bc=Polygon([(86,2.3),(87.358,2.718),(88.606,4.408),(88.928,11.091),(106.58,11.091),(106.938,6.937),(108.314,4.453),(111.917,2.963),(111.82,.091),(86,.087)])
# Start taper before the old intersection. Pavement and short connecting spurs are not a second road layer.
south=clean(outer&box(-24,-121.53,139,44))
tiein=tie(main,1,-124.833,[(-2.63,-119.496),(6.448,-119.602)],box(-6,-128,12,-124.831))
street=merge(south,side,eastlane,loop,eastlink,bc,cross,elev,tiein)
# w191–252. Join east through the Y-shaped fork and the Beichen side ramp.
drive=box(132.878,-78.81,137.508,-2.579)
ramp=box(131.431,-2.63,136.561,12.561)
bcroad=merge(drive,ramp,box(137.018,-74.326,143.66,-68.779),box(129.564,-6.93,139.73,-2.354))
street=merge(street,bcroad)
street=clean((street.buffer(.68).buffer(-.68).simplify(.01))&foot)
island=clean(Polygon([(20.46,13.77),(22.91,6.48),(24.69,5.57),(34.18,5.58),(35.591,7.75),(33.24,12.131),(27.498,15.849),(22.93,15.899)]).buffer(.422))
street=clean(street-island)
passage=LineString([(34.58,-8.371),*spline([(27.96,-8.625),(19.662,-8.828),(15.667,-17.772),(14.365,-30.859)],21),(11.612,-44.609),(10.772,-51.131)])
garden=merge(dct[park],box(98.12,-15.339,101.637,-3.01),box(87.69,-6.87,113.367,-3.431))
pave=merge(dct[fore],garden,box(23.521,-15.832,61.11,-3.618),box(10.18,-100.196,14.82,-48.68),box(-3.881,-102.202,2.6,-55.959),box(-1.446,22.004,22.112,34.01),street.buffer(.793))
oufang=box(136.86,-48.978,145.442,-39.893)
lotus=merge(box(130.468,-78.81,132.902,-9.108),box(137.4,-78.81,139.839,-9.108),oufang,box(122.57,1.024,134.62,5.87))
pave=merge(pave,lotus)
crossrow=merge(*[box(71.07,-3.98+j*.923,74.537,-3.493+j*.923) for j in range(9)],*[box(1.142+i*.909,-109.271,1.648+i*.909,-105.429)for i in range(8)])
gold=merge(*[line.intersection(box(x,-5,x+2.166,5)).buffer(.059,cap_style=2)for x in np.arange(34.061,128,5.93)],*[line.intersection(box(1,y,13,y+2.973)).buffer(.062,cap_style=2)for y in np.arange(-104,-17,6.48)])
gold=clean(gold-crossrow.buffer(.81))
mark=merge(crossrow,*[box(x,-8.821,x+.1,-3.791) for x in np.arange(24,52,2.6)],*[box(7.969,5.31+j*2.726,13.489,5.394+j*2.726)for j in range(4)],line.buffer(4.077).boundary.intersection(box(4,-100,25,-58)).buffer(.083),*[box(x,3.678,x+2.667,3.792) for x in np.arange(41,125,6.22)])
edgepaint=merge(*[box(x,-78.81,x+.102,-12.021)for x in [132.99,137.282]],*[box(x,3.221,x+.105,10.364)for x in [131.621,136.261]])
arrow=translate(Polygon([(-.106,-1.41),(.106,-1.41),(.106,.267),(.41,.092),(0,1.437),(-.41,.092),(-.106,.267)]),135.069,-68.369)
grid=box(132.88,-48.141,137.509,-40.706)
crosshatch=merge(grid-grid.buffer(-.104),*[LineString([(x,-49),(x+d,-40)]).buffer(.058)for x in np.arange(124,147,2.052)for d in [9,-9]])
gold=merge(gold,grid&crosshatch,box(132.9,-71.069,137.47,-70.941))
mark=clean(merge(mark,edgepaint,arrow)-gold)
# 贯通长望楼和食堂间的车道，弯道内侧留青色跑道。
track=clean(passage.buffer(1.078).intersection(foot)-street)
edge=clean(track-track.buffer(-.088))
for x,y in [(26.836,-6.606),(29.147,-6.349),(22.237,-8.261),(10.977,-57.413),(10.981,-64.274),(10.974,-71.282),(10.931,-79.45),(10.932,-86.931),(10.917,-95.121)]:
    pave=clean(pave-box(x-.881,y-.83,x+.881,y+.83))
pave=clean(pave&foot-track-street-island.buffer(-.13))
soil=clean(foot-street-track-pave)
def patch(key,shape,m,z):
    g.surface('长望塔周边 · '+key,clean(shape),m,z)
patch('环路',street-gold-mark,'asphalt',.0399)
patch('环路',street&gold,'lane ochre',.0399)
patch('环路',street&mark,'chalk',.0399)
patch('跑道',track-edge,'track teal',.058)
patch('跑道',edge,'chalk',.058)
pits=merge(*[box(x-.731,y-.721,x+.731,y+.721) for x,ys in [(131.819,[-70.58,-64.39,-58.02,-51.811,-45.614,-39.302,-32.784,-25.87,-19.66,-13.91]),(138.691,[-71.26,-64.81,-58.478,-52.09,-38.164,-31.756,-25.154,-18.877,-12.857])]for y in ys])
patch('步道',pave-pits-oufang,'aggregate',.055)
patch('步道',pave&pits,'grate',.055)
patch('步道',(pave&oufang)-pits,'paving',.055)
patch('草地',soil,'grass',-.08)
for p,h in [(street,.0399),(track,.058),(pave,.055)]:
    for a,b in sides(p):
        if dist(a,b)<=.0005:continue
        mid=Point((np.array(a)+np.array(b))/2)
        lo=-.162
        if mid.distance(foot.boundary)<.0003:lo=-.08
        for other,level in [(street,.0399),(track,.058),(pave,.055)]:
            if p is not other and mid.distance(other.boundary)<.0002:lo=level
        if h>lo:g.wall('长望塔周边 · 路缘',[a,b],'curb',lo,h)
print('surfaces',*(round(i.area,3) for i in [foot,street,track,pave,soil]),'gap',foot.area-street.area-track.area-pave.area-soil.area)
g.save('cw')

