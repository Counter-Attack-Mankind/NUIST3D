"""Count reference IDs, not individual real-world facilities or approved survey points."""
from pathlib import Path
import csv,json,re,collections,sys
root=Path(__file__).resolve().parents[2]
out=root/'data/realism'
out.mkdir(exist_ok=True)
reference=root if (root/'model/objects.csv').exists() else root/'campus-reference'
def read(f):
    return ((reference if f.startswith('model/') else root)/f).read_text(encoding='utf-8-sig')
table=lambda f:list(csv.DictReader(read(f).splitlines()))
doc=lambda f:json.loads(read(f))
materials={str(m['id']):m['name'] for m in doc('model/materials.json')}
nodes={r['node']:r for r in table('model/objects.csv')}
meshes={r['mesh']:r['name'] for r in table('model/meshes.csv')}
surfaces=read('web/src/surfaces/index.ts').split('const finishes={')[1].split('type Finish')[0]
finish=set(re.findall("'([^']+)'",surfaces))
lights=read('web/src/lighting/surfaces.ts').split('const paving')[0]
rooms=set(re.findall("'([^']+)'",lights))
lawn={'中苑 · 春草','E5 · 地被','Grass','052 Grass52','NUIST_Grass','Lawn'}
plant=doc('data/team_vegetation/inventory.json')
def xcoord(r):
    return (float(r['east_min'])+float(r['east_max']))*.5
def slots(r):
    return {materials[v] for v in r['materials'].split()}
rows=[]
def row(category,i,x,change,reason):
    zone='west' if x< -500 else 'east' if x>350 else 'central'
    rows.append([zone,category,i,change,reason])
endpoints={s['road_id']:s for s in table('data/team_roads/summary.csv')}
for road in doc('web/src/navigation.json')['roads']:
    k=road['id']
    check=endpoints[k]
    x=sum(p[0] for p in road['pts'])/len(road['pts'])
    status='review' if int(check['drops']) or int(check['historic_issues']) or int(check['paved'])==0 else 'retained'
    row('road-axis',k,x,status,'E12 network screening; geometry retained; no survey')
trims={k for group in doc('data/team_surfaces/returns.json') for k in group['names']}
for b in table('model/buildings.csv'):
    parts=[nodes[k] for k in b['nodes'].split()]
    extra=any(n['name'] in trims for n in parts)
    hit=any(slots(n)&(rooms|finish) for n in parts)
    row('building',b['name'],float(b['east_center']),'changed' if extra or hit else 'review',
        'close profile' if extra else 'mapped material' if hit else 'no mapped material')
for k,n in nodes.items():
    mats=slots(n)
    if mats&lawn:row('lawn-node',k,xcoord(n),'changed' if mats&(lawn-{'Lawn'}) else 'retained','material slot only')
    if '停靠轿车' in meshes.get(n['mesh'],'') and {'D10 rubber','D10 pane'}<=mats:
        row('parked-car',k,xcoord(n),'changed','isolated car glass')
    if re.search('停车带|停车铺地|停车分隔|停车框',n['name']+meshes.get(n['mesh'],'')):
        row('parking-surface',k,xcoord(n),'changed' if mats&finish else 'review','marked parking surface or boundary, not vehicle count')
for i,head in enumerate(doc('web/src/explore/lamps.json')):
    row('light',i,head[0],'changed','lighting response only, location retained')
match=read('web/src/vegetation/materials.ts')
patterns=[re.compile(re.search('const '+key+r'=/(.*)/',match)[1]) for key in ['bark','leaf']]
types={str(p['mesh']):p['label'] for p in plant['prototypes']}
for record in table('data/team_vegetation/instances.csv'):
    k=record['node']; n=nodes[k]; label=types[record['model_mesh']]
    hit=any(p.fullmatch(m) for m in slots(n) for p in patterns)
    kind='woody-node' if re.search('plane|beech|pine|blossom|Ginkgo|垂枝柳|Tree |crown|银杏',label,re.I) else 'other-plant'
    row(kind,k,float(record['origin_x_m']),'changed' if hit else 'review',label)
totals=collections.defaultdict(lambda:collections.defaultdict(collections.Counter))
for area,kind,k,status,_ in rows:
    for bucket in ['all',area]:totals[kind][bucket].update([status,'total'])
assert totals['parked-car']['all']['total']==111 and totals['road-axis']['all']['total']==184
with (out/'coverage.csv').open('w',encoding='utf8',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['area','category','key','status','evidence'])
    w.writerows(rows)
(out/'coverage.json').write_text(json.dumps(totals,indent=2)+'\n',encoding='utf8')
for key,value in totals.items():print(key,dict(value['all']))
