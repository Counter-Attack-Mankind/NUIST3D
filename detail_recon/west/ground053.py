from trace052 import *
from shapely import make_valid,prepare as index
D=OUT/'053';L=HERE.parent/'local/053'
def shape(seq):
 return union_all([p for r in seq if (p:=Polygon(r)).is_valid and p.area>.00001])
def load(name):
 m=read(L/(name+'.json'))
 parts={k:shape(v)for k,v in m['parts'].items()if v}
 return m,parts,shape(m['walk'])
m,parts,old=load('structure')
obs=union_all(list(parts.values()))
roads=union_all([shape(r)for r in m['roads'].values()])
def dining(ps):return ps['W862959377'].distance(ps['A02'])
def diagnostics():
 prev,ps,walk=load('before')
 print('width',dining(ps),dining(parts),'v052 walk',walk.area,walk.intersection(union_all(list(ps.values()))).area)
 print('prior clashes',[(k,round(h.intersection(walk).area,2)) for k,h in ps.items()if h.intersection(walk).area>.02])
 print('new road overlaps',[(k,round(h.intersection(roads).area,2))for k,h in parts.items() if h.intersection(roads).area>.01])
 print('shops',[(k,tuple(round(v,1)for v in h.bounds),round(h.intersection(sports).area,1),round(h.difference(campus).area,1))for k,h in parts.items()if k.startswith(('CC','CW','LIN'))])
 print('intersections',[(k,j,round(h.intersection(g).area,2))for k,h in parts.items()if k.startswith(('CC','CW','WY')) for j,g in parts.items()if k<j and not j.startswith(('WY','W8','W1','Ridge')) and h.intersection(g).area>.1][:15])
if __name__=='__main__':diagnostics()
def plan():
 wall=LineString(read(L/'wall.json'))
 opening=[]
 gates=[]
 for k,w in [('NORTH',7.9),('SOUTH',14.35)]:
    f=fs[k];p=f['origin_xy'];a=f['heading_deg']
    pt=wall.interpolate(wall.project(Point(p)))
    opening.append(pt.buffer(w));gates.append(dict(id=k,point=list(pt.coords[0]),width=2*w))
    if k=='SOUTH':
        apron=Polygon([xy(p,a,x,y)for x,y in [(-11,-19),(11,-19),(11,-9),(-11,-9)]])
 wallparts=wall.difference(union_all(opening))
 # Face offsets already include dormitory windowsills and doorway steps.
 steps=union_all([v for k,v in parts.items() if k.endswith('-stairs')])
 hard=union_all([obs.difference(steps).buffer(.16,quad_segs=2),steps.buffer(.035,quad_segs=2)])
 lanes20=shape(m['roads']['R1114843841_1']).difference(hard)
 def line(w,*ps):return LineString(ps).buffer(w/2,quad_segs=3)
 additions=[
    line(4.3,(-907,-35),(-899,-34),(-879,-31),(-854,-29)),
    line(4.1,(-830,-27),(-846,-27),(-853,-24)),
    line(4.2,(-835,19),(-846,19),(-859,22)),
    line(4.6,(-889,-80),(-889,-73),(-852,-69),(-843,-63)),
    line(4.6,(-704,32),(-682,34)),
    line(5,(-566,-397),(-561,-398)),
    line(6,(-923,84),(-921,108),(-917,146),(-914,167)),
    line(4,(-918,114),(-924,114),(-932,113)),
    line(5,(-953,266),(-955,290),(-859,284)),
    line(4.8,(-956,298),(-908,295),(-852,291),(-846,285)),
    line(6,(-835,-179),(-828,-155),(-826,-133)),
    line(7,(-841,-192),(-805,-200)),
    line(6,(-833,-207),(-804,-218)),
    line(5,(-847,159),(-843,153),(-855,151)),
    line(5.6,(-588,-438),(-565,-427),(-561,-397),(-584,-337),(-606,-298)),
    line(5,(-603,-447),(-595,-435),(-582,-433)),
    line(5,(-578,-397),(-567,-397))]
 for p,a,span in [((-957,301),-4.35,(-2,104,-9,1)),((-837,-190),29.3,(-14,21,-20,11)),((-837,-190),29.3,(7,18,5,43))]:
    x,X,y,Y=span
    additions.append(Polygon([xy(p,a,i,j)for i,j in [(x,y),(X,y),(X,Y),(x,Y)]]))
 for l in links:
    key=l['id']+'-stairs';g=parts[key]
    additions.append(g.buffer(1.7,quad_segs=3))
 # Rail and step footprints stay out of the flat surface.
 mask=union_all([hard,roads.buffer(-.095),sports.buffer(.05),lake.buffer(.22),plazas.buffer(-.035),wallparts.buffer(.44)])
 walk=clean(union_all([old,*additions]).difference(mask))
 # Clip fragments with no actual path through to an inherited street.
 accessible=union_all([walk,roads])
 trunk=max(get_parts(accessible),key=lambda p:p.area)
 kept=[p for p in get_parts(walk)if p.area>1 and p.intersects(trunk)and p.distance(roads)<.01]
 walk=union_all(kept)
 print('walk',round(walk.area),'unlinked',[(round(p.area),p.bounds)for p in get_parts(accessible)if p.area>12 and p!=trunk][:6])
 print('gaps',[(l['id'],round(parts[l['id']+'-stairs'].distance(walk),2))for l in links])
 print('wall',wallparts.intersection(roads).length,wallparts.distance(obs),'gates',gates)
 print('gap to walk',[(k,round(walk.distance(parts[k]),2))for k in parts if k.startswith(('CC','CW','LIN'))])
 print('new path foot',walk.intersection(obs).area)
 rails=union_all([LineString([(-775.51,307.09),(-770.55,312.85)]),LineString([(-759.71,306.92),(-760.7,312.85)])])
 zone=union_all([wallparts.buffer(.6),rails.buffer(.31),obs,walk,apron])
 trees=read(OUT/'052/vegetation.json')['trees']
 hide=[t['id']for t in trees if Point(t['xy']).distance(zone)<.48 or Point(t['xy']).distance(obs)<t['r']*1.23]
 # Remove only hedge clusters in direct conflict, re-cut path edges at junctions.
 trim={}
 for key,seq in m['curbs'].items():
    g=shape(seq)
    if g.intersects(zone):
        q=clean(g.difference(zone.buffer(.085)))
        trim[key]=pavement(q)
 beds=[]
 for key,seq in m['beds'].items():
    if key=='Shrub-tips':continue
    if shape(seq).intersects(zone):beds.append(key)
 print('tree conflicts',len(hide),'beds',beds)
 plan=dict(gates=gates,wall=[list(p.coords) for p in get_parts(wallparts)],walk=pavement(walk),apron=pavement(clean(apron.difference(poly(fs['GATE-S']['parts'])))),lane=pavement(clean(lanes20)),trim=trim,hide=hide,beds=beds)
 save_json(D/'ground.json',plan)
if __name__=='__main__':plan()
