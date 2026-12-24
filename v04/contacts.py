"""Measure the new ground surfaces against historic centre lines and unchanged buildings."""
from pathlib import Path
import json
from shapely import Polygon,LineString,make_valid,union_all
D=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_bytes())
V=D.parent/'v03/data'
db=read(D/'details.json')
roads=read(V/'roads.json')
features={k:union_all([make_valid(Polygon(t))for t in v])for k,v in read(D/'local/support.json').items()}
body={b['id']:union_all([Polygon(p['outer'],p['holes'])for p in b['model_ground']])for b in read(V/'buildings.json')if b['active']}
contacts=[]
for k,g in features.items():
 for key,p in body.items():
    area=p.intersection(g).area
    if area>.01:contacts.append([k,key,'m2',round(area,3)])
 for r in roads:
    length=LineString(r['line']).intersection(g).length
    if length>.01:contacts.append([k,r['id'],'m',round(length,3)])
print(contacts)
(D/'contacts.json').write_text(json.dumps(contacts,indent=1))
assert features['1316148870'].covers(features['WY-02'])
assert features['WY-02'].intersection(features['WY-01']).area<.01
allowed={('WEN-01','R1424946420_0'),('WEN-01','R1424946421_0'),('WEN-02','R1424946421_0'),('E-501','R1057158539_0'),('WY-05','R682188149_0'),('WY-03','A02')}
assert all(tuple(r[:2]) in allowed for r in contacts)
