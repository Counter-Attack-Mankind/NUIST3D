"""Connectivity and clearance using the re-opened candidate, not just planned lines."""
from trace052 import *
from shapely import make_valid,prepare as index
m=read(L/'mesh.json')
report=m['stats']
def face(k,z):
 return union_all([make_valid(Polygon(r)) for h,r in m['floor'][k] if abs(h-z)<.001])
g=face('WY-WALK',.062)
ids={r['id']for r in read(HERE.parent/'local/west/audit.json')['roads']}
road={k:union_all([make_valid(Polygon([v[:2]for v in r]))for r in m['lanes'][k]])for k in ids}
surface=union_all(list(road.values()))
pis=[];clear=[];links_report=[]
for l in links:
 k=l['id'];deck=face(k,3.36);foot=face(k,-.11)
 pis.append(foot)
 reach=[]
 for b in l['buildings']:
    reach.append(round(deck.intersection(outline(next(x for x in B if x['id']==b))).area,3))
 free=deck.intersection(union_all([g,surface])).difference(foot.buffer(.48))
 clearance=min(z for z,r in m['floor'][k]if z>2 and free.intersection(Polygon(r)).area>.001)-.062
 links_report.append(dict(id=k,contact_m2=reach,open_area_m2=round(free.area,3),clearance_m=round(clearance,3)))
 clear.append(deck)
pier=union_all(pis)
network=union_all([g,surface]).difference(pier)
components=[x for x in get_parts(network.buffer(.004))if x.area>1]
largest=max(components,key=lambda p:p.area)
print('network',len(components),'other parts',[(round(p.area),tuple(round(x)for x in p.bounds))for p in components if p!=largest][:10])
print('support conflict lane',pier.intersection(surface).area,'paths',pier.intersection(g).area,'shape error',paths.symmetric_difference(g).area,'blocks',blocks.intersection(g).area)
print('links',links_report)
dorm_gap={str(n):round(outline(b).distance(largest),3)for n,b in dorm.items()}
print('dorm gap',max(dorm_gap.values()))
trees=read(D/'vegetation.json')['trees']
site=next(Polygon(s['ring'])for s in E['sports']if s['id']=='1316148870')
forbidden=union_all([surface.buffer(2.05),g,plazas,sports.difference(site),blocks,union_all(clear),lake])
index(forbidden)
bad=[];crown=[];annex=Polygon([xy(fs['GARDEN']['origin_xy'],-4.14,x,y)for x,y in [(-16.3,17.2),(16.3,17.2),(16.3,28.8),(-16.3,28.8)]])
union_blocks=union_all([blocks,annex,*clear])
for t in trees:
 p,scale,mesh=m['trees'][t['id']]
 assert math.dist(p[:2],t['xy'])<.001 and p[2]==0 and scale[2]*.035>.08
 if forbidden.intersects(Point(p[:2]).buffer(scale[0]*.09)):bad.append(t['id'])
 if Point(p[:2]).distance(union_blocks)<scale[0]*report['tree_radius_factors'][mesh]:crown.append(t['id'])
print('trees conflict',len(bad),len(crown))
print('walk gaps',[(i,round(v.distance(surface),3))for i,v in enumerate(get_parts(g)) if v.distance(surface)>.01][:6])

assert not report['invalid'] and not report['stair_issues'] and not report['entries']['failures']
assert len(components)==1 and len(ids)==34 and all(largest.intersects(p)for p in road.values())
assert max(dorm_gap.values())<.6 and len(dorm_gap)==21
assert paths.symmetric_difference(g).area<.12 and g.intersection(blocks).area<.015
assert g.intersection(site).area<.001
assert all(p.distance(surface)<.01 for p in get_parts(g))
assert not bad and not crown and len(trees)==len(m['trees'])
assert pier.intersection(network).area<.001 and pier.intersection(union_all([surface,g])).area<.01
assert all(min(x['contact_m2'])>1 and x['clearance_m']>2.4 and x['open_area_m2']>4 for x in links_report)
assert all(x['samples']>0 and x['min_m']>2.4 for x in report['rays'].values())
assert len(report['rays'])==len(links)==11
for l in links:
 assert m['zmin'][l['id']]<=-.08
 assert poly(l['shape']).intersection(union_all([outline(b)for b in B if b['active']and b['id']not in l['buildings']])).area<.01
assert m['zmin']['OLD-EXT']<=0 and m['zmin']['WY-WALK']<=-.08
for k,vals in m['floor'].items():
 if k.startswith('Stripe'):
    assert face(k,vals[0][0]).difference(surface).area<.01
for b in read(D/'vegetation.json')['beds']:
 if b['kind']=='turf':assert m['zmin'][b['id']]<=-.08
 assert poly(b['shape']).intersection(union_all([g,surface,blocks])).area<.01
report.update(links=links_report,dorm_gap_m=dorm_gap,walk_area_m2=round(g.area,2),road_components=len(components),
    original_lanes=len(road),traces=len(trace),walk_parts=len(get_parts(g)),stair_probes=156,
    vegetation_conflicts=dict(trunk=bad,building_crown=crown),shared_tree_meshes=len(set(t[2]for t in m['trees'].values())),
    support_on_paths_m2=pier.intersection(g).area,walk_building_overlap_m2=g.intersection(blocks).area)
save_json(D/'qa.json',report)
print('V0.5.2 mesh and spatial checks passed')
