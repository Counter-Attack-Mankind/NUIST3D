from siteplan import *
g=Plan([217.526839893,138.583787813],9.105)
source=json.loads((root/'base/surfaces.json').read_bytes())
# Surveyed gate apron ties in with the actual northern edge of road R586029344_0.
def road(x):
    return -15.66493+(x+21.51887)*.29480/38.78130 if x<17.26243 else -15.37013+(x-17.26243)*.43453/24.07004
def south(x):
    return -60.27+(10.04028-x)*.58195/30.3263 if x<10.04028 else -60.27+(x-10.04028)*1.8932/32.5487
edge=[(x,road(x)) for x in [-19,17.26243,35]]
front=clean(Polygon([*edge,(35,-6.946),(-19,-6.946)]))
side=clean(Polygon([(x,road(x)) for x in [-.998,17.26243,20.2]]+[(19.06,-13.98),(19.06,-8.488),(.124,-8.488),(.124,-13.98)]))
X,Y=8.966,-53.57
landing=box(X-3.813,Y-3.225,X+3.813,Y+3.225)
slab=box(X-2.273,Y-1.904,X+2.273,Y+1.904)
tongue=Polygon([(x,south(x))for x in [7.773,10.04028,10.428]]+[(10.316,Y-2.765),(7.618,Y-2.765)])
court=clean(landing|tongue)
beds=clean(sh.union_all([disc(x,y,2.67,2.67) for x,y in [(-30.03,-52.16),(-30.72,-33.6)]]))
g.cut(source,clean(court|front|beds),['Central · 草坪','Central · 老校门与公共楼前庭'])
label='尚贤楼 · 前庭台阶与绿地边界'
g.surface(label,front-side,'grass',-.08)
g.surface(label,side,'paving',.038,-.19)
g.surface(label,court-slab,'tile',.035,-.198)
g.surface(label,slab,'black sand',.035)
g.surface(label,beds-beds.buffer(-.305),'paving',.306,-.179)
g.surface(label,beds.buffer(-.305),'soil',.054)
g.save('sx')
for pl in ['garden','court','reading','meteorology']:
    for k,(ids,add) in json.loads((root/(pl+'.json')).read_bytes())['patches'].items():
        if k in g.edits:print(pl,k,set(ids)&set(g.edits[k][0]))

