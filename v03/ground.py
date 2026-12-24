"""Read actual Blender support polygons, independent of the database envelopes."""
from inspect_plan import *
from shapely import Polygon,LineString,union_all,make_valid,get_parts
import csv
out=root/'data'
def load(n):return json.loads((out/(n+'.json')).read_bytes())
def poly(r):return Polygon(r['outer'],r['holes'])
records={b['id']:b for b in load('buildings') if b['active']}
mesh=load('mesh')['meshes']
base=json.loads((root/'local/ground.json').read_bytes())
assert set(base)==set(records)
roads=load('roads')
lines={r['id']:LineString(r['line']) for r in roads if not r['tags'].get('tunnel')}
faces=json.loads((root/'local/road_faces.json').read_bytes())
strips={k:union_all([make_valid(Polygon(v)) for v in polys]) for k,polys in faces.items()}
assert set(strips)==set(lines)
ground={k:union_all([make_valid(Polygon(t)) for t in v]) for k,v in base.items()}
pairs=[];conflicts=[];diff=[]
for k,g in ground.items():
 b=records[k];ref=Polygon(b['footprint'],b['holes'])
 for key,a in ground.items():
    if key<k and g.intersection(a).area>.01:pairs.append((k,key,g.intersection(a).area))
 for key,a in strips.items():
    if not g.intersects(a):continue
    area=g.intersection(a).area
    if area>.01:conflicts.append((k,key,round(area,3),round(g.intersection(lines[key]).length,3)))
 diff.append([k,b['name'],round(ref.area,2),round(g.area,2),round(g.symmetric_difference(ref).area,2),round(g.intersection(ref).area/g.union(ref).area,3),round(g.centroid.distance(ref.centroid),2),b['height_m'],mesh[k]['top_z'],mesh[k]['faces']])
with (out/'built.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow('ID 名称 参考占地 实际接地 对称差 IoU 质心距离 主体高 最高点 网格面'.split());w.writerows(diff)
print(pairs,conflicts)
print('changes',[r[:6] for r in diff if r[5]<.95])
def sport_areas():
 for s in load('environment')['sports']:
    for p in s.get('grass_patches',[dict(outer=s['ring'])]):yield s['name'],p['outer']
surface=[(k,n,round(g.intersection(Polygon(p)).area,1)) for k,g in ground.items() for n,p in [(n,v) for n,v in load('environment')['areas'].items() if n in ['Lake','Pond','Pool','Stream','Canal']]+list(sport_areas()) if g.intersection(Polygon(p)).area>1]
print('water and courts',surface)
(out/'contacts.json').write_text(json.dumps(dict(overlaps=pairs,road_contacts=conflicts,water_courts=surface),indent=1))
assert not surface and not pairs and all(x[:2]==('W478391045','R1424946420_0') and x[3]<=10.4 for x in conflicts)
