from ground053 import *
from shapely import prepare as index
prev,p0,w0=load('before')
report=read(D/'mesh.json')
after,p,w=load('after')
covered=union_all(list(p.values()))
r=union_all([shape(h)for h in after['roads'].values()])
sides=union_all([shape(h)for h in after['curbs'].values()])
network=union_all([r,w]).buffer(.005)
components=[v for v in get_parts(network) if v.area>.01]
contacts={}
for l in links:
 k=l['id']
 body=union_all([v for n,v in p.items()if n.startswith(k+'-body')])
 steps=p[k+'-stairs']
 contacts[k]=dict(stair_gap_m=round(steps.distance(w),4),floor_contact_m2=[round(body.intersection(p[n]).area,3)for n in l['buildings']],step_to_body_m=round(body.distance(steps),3))
conflicts=[n for n,t in after['trees'].items()if Point(t).distance(covered)<.32 or Point(t).distance(w)<.3]
wall=union_all([h for n,h in p.items()if n.startswith('WALL')])
report.update(walk_before_m2=w0.intersection(union_all(list(p0.values()))).area,walk_after_m2=w.intersection(covered).area,road_after_m2=r.intersection(covered).area,
 sidewalk_after_m2=sides.intersection(covered).area,width_before_m=dining(p0),width_after_m=dining(p),
 links=contacts,tree_conflicts=conflicts,components=len(components),lanes=len(after['roads']),
 wall_m=sum(LineString(line).length for line in read(D/'ground.json')['wall']),lane20_before_m2=shape(prev['roads']['R1114843841_1']).intersection(p0['W1245446262']).area)
save_json(D/'qa.json',report)
print('verification',len(components),report['walk_after_m2'],report['sidewalk_after_m2'],report['road_after_m2'],conflicts,flush=True)
assert len(components)==1 and len(after['roads'])==34
assert not report['invalid'] and not report['entrances']['failures'] and not conflicts
assert report['walk_after_m2']<.001 and report['road_after_m2']<.001 and report['sidewalk_after_m2']<.001
assert report['width_after_m']>9 and len(report['glyphs'])==len(read(D/'signs.json'))
assert all(not v['errors']for v in report['stairs'].values())
for k,v in contacts.items():
 assert min(v['floor_contact_m2'])>.01 and v['stair_gap_m']<.06 and v['step_to_body_m']<.01,(k,v)
for k,v in p.items():
 if k.startswith(('CC','CW','LIN')):assert v.intersection(sports).area<.01 and v.distance(w)<.25,k
assert all(wall.distance(Point(g['point']))>2.6 for g in read(D/'ground.json')['gates'])
site=Polygon(next(s['ring']for s in E['sports']if s['id']=='1316148870'))
assert w.intersection(site).area<.001
print('Checked geometry, gates, labels, steps and projected surfaces.')
