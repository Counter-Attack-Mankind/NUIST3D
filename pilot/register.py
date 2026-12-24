"""Diagnostic only. A label anchor can lie above the roof or away from the footprint."""
import csv,json,math
from pathlib import Path
folder=Path(__file__).resolve().parent
def read(file):return json.loads(file.read_bytes())
cfg=read(folder/'map-config.json')
g=cfg['geo']
labels=read(folder/'labels.json')
data=folder.parent/'data/processed'
G=read(data/'registration.json')
rows=[]
for b in read(data/'buildings.json'):
    name=b.get('alias') or b['name']
    if not name or name+'1' not in labels:continue
    t=labels[name+'1']
    x,y=int(t['x0']),int(t['y0'])
    # Use desktop x0,y0 directly. Flipping before inversion puts labels outside the configured bounds.
    u=x-g['c1'];v=y-g['c2']
    det=g['a1']*g['b2']-g['b1']*g['a2']
    lon=(g['a1']*v-g['a2']*u)/det
    lat=(g['b2']*u-g['b1']*v)/det
    assert g['minLat'] < lat < g['maxLat'] and g['minLng'] < lon < g['maxLng']
    point=[(c-o)*s for c,o,s in zip((lon,lat),G['origin'],G['m_per_degree'])]
    rows.append(dict(name=name,building=b['id'],label=t['id'],poi={'气象楼':10004,'文德楼':10006,'图书馆':10023}.get(name),
                     pano=labels[name+'6']['url'],x=x,y_down=y,lng=round(lon,7),lat=round(lat,7),
                     east_delta=round(point[0]-b['centre'][0],2),north_delta=round(point[1]-b['centre'][1],2),
                     label_distance_if_WGS84_m=round(math.dist(point,b['centre']),2)))
with (folder/'anchors.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)

