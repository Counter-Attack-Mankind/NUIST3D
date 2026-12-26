"""Compact north-up map from the project's local metre coordinates."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
def read(name):
    return json.loads((root/'data'/name).read_bytes())

def ring(points):
    return [[round(x,1),round(-y,1)] for x,y in points]

env=read('campus/environment.json')
buildings=[]
for b in read('campus/buildings.json')+read('central/south.json')['buildings']:
    if not b.get('active',True):continue
    pts=ring(b['footprint'])
    name=b['name'].split('（')[0].replace('东苑食堂','厚善园')
    if name.startswith('待定'):name=''
    if '候选' in b['name']:name=name.replace('候选','')+'?'
    buildings.append(dict(name=name,pts=pts))
# Actual CW-N, CW-W oriented bounds and NORTH gate in the current Blender scene.
buildings.extend([
    dict(name='',pts=ring([[-957.25,300.17],[-956.3,312.76],[-854.21,304.99],[-855.17,292.41]])),
    dict(name='',pts=ring([[-957.52,269.86],[-964.32,270.38],[-962.03,300.47],[-955.23,299.95]]))
])
env['gates']['西苑北门']=[-768,313]
roads=[dict(id=r['id'],width=r['width_m'],pts=ring(r['line'])) for r in read('campus/roads.json')]
areas=env['areas']
out=dict(buildings=buildings,roads=roads,ground=ring(areas['Ground']),
         water=[ring(areas[k]) for k in ['Stream','Canal','Pond','Pool','Lake']],
         pitches=[ring(x['ring']) for x in env['sports']],
         labels=[dict(name=k,pts=ring([v])) for k,v in {**env['gates'],'聚贤桥':[623,407],'群英河':[638,348],'中苑长望街区':[-40,-220],'西苑长望街区':[-903,310]}.items()])
(root/'web/src/navigation.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf8')
