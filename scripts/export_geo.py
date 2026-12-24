"""Create the portable WGS84 layer and a metric, source-preserving QA report."""
from pathlib import Path
from shapely.geometry import Point,LineString,Polygon,mapping
from shapely import transform
from shapely.geometry.polygon import orient
import json,csv,math
from campus2025 import table
root=Path(__file__).resolve().parents[1]
out=root/'data/processed'
def read(key):return json.loads((out/(key+'.json')).read_bytes())
B,R,E,G,F,H=map(read,['buildings','roads','environment','registration','features','engineering'])
osm=json.loads((root/'data/raw/osm2025.json').read_bytes())
features=[]
def wgs(x,y):
    return tuple(round(z/k+o,8) for z,k,o in zip((x,y),G['m_per_degree'],G['origin']))
def emit(i,layer,p,**fields):
    if p.geom_type=='Polygon':p=orient(p)
    assert p.is_valid and not p.is_empty,i
    geom=transform(p,lambda xy: ((xy/G["m_per_degree"])+G["origin"]).round(8))
    assert geom.is_valid,i
    features.append(dict(type='Feature',id=i,properties=dict(uid=i,layer=layer,**fields),geometry=mapping(geom)))
byid={b['id']:b for b in B}
footprints={}
for b in B:
    i=b['id']
    p=footprints[i]=Polygon(b['footprint'],b['holes'])
    assert abs(p.area-b['footprint_m2'])<.01
    props={k:v for k,v in b.items() if k not in ('footprint','holes','centre','tower','id')}
    emit(i,'building',p,**props)
    if b['osm_way']:
        nodes=osm['ways'][b['osm_way']]['refs']
        assert nodes[0]==nodes[-1] and len(nodes)==len(b['footprint'])+1
        for coord,n in zip(b['footprint'],nodes):
            assert math.dist(wgs(*coord),osm['nodes'][n]['xy'])<2e-8
    if b.get('tower'):
        upper=Polygon(b['tower'])
        assert p.buffer(.001).covers(upper)
        emit(i+'-tower','building_part',upper,parent=i,source='L + IT',status='分界估算',height_m=b['height_m'])
for r in R:
    emit(r['id'],'road',LineString(r['line']),**{k:v for k,v in r.items() if k not in ('id','line')})
for name,ring in E['areas'].items():
    if name=='Ground':continue
    emit(name,'land',Polygon(ring),source=E['source'],status=F['sites'].get(name))
for s in E['sports']:emit('S'+s['id'],'sport',Polygon(s['ring']),name=s['name'],source=s['source'])
for name,p in E['gates'].items():emit(name,'gate',Point(p),name=name,source='A/B 示意')
for node in E['access']:emit('N'+node['node'],'access',Point(node['xy']),tags=node['tags'],source_date=node['timestamp'])
for j,p in enumerate(E['tunnel']['axis'][::len(E['tunnel']['axis'])-1]):
    emit('portal'+str(j),'approach',Point(p),source='OSM tunnel 轴线端点，非实测洞口')
assert len({f['id'] for f in features})==len(features)
(out/'campus2025.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features,
    attribution='© OpenStreetMap contributors, ODbL 1.0 · https://www.openstreetmap.org/copyright',
    snapshot=G['cutoff']),ensure_ascii=False),encoding='utf8')
# Keep intersections visible even where two OSM ways share an endpoint.
issues=[]
for i,p in footprints.items():
    for j,q in footprints.items():
        if i>=j or not p.intersects(q):continue
        overlap=p.intersection(q).area
        issues.append(dict(building=i,name=byid[i]['name'],other=j,reason='建筑相交或邻接',overlap_m2=round(overlap,2),axis_inside_m=None))
    for r in R:
        line=LineString(r['line'])
        if p.distance(line)>r['width_m']/2:continue
        inside=p.intersection(line).length
        issues.append(dict(building=i,name=byid[i]['name'],other=r['id'],reason='轴线相交，查穿楼或门廊' if inside else '估计路宽范围接触',
                           overlap_m2=round(p.intersection(line.buffer(r['width_m']/2)).area,2),axis_inside_m=round(inside,2)))
table(out/'conflicts.csv',issues)
with (out/'differences.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
assert len(rows)==len({r['old_id'] for r in rows})==126
it=H['信息科技大楼']
assert round(it['above_m2']+it['below_m2'],2)==it['total_m2']
assert byid['W1316148869']['height_m']==20.85
assert not any((b['completion'] or '')>'2025-12-31' for b in B)
from collections import Counter
report=dict(buildings=len(B),named_or_group=sum(bool(b['name']) for b in B),unique_names=len({b['name'] for b in B if b['name']}),
    osm=sum(bool(b['osm_way']) for b in B),heights=Counter(b['field_confidence']['height'] for b in B),
    floors=Counter(b['level_basis'] for b in B),legacy=Counter(r['status'] for r in rows),
    conflicts=Counter(r['reason'] for r in issues),footways=len(F['pedestrian']),bridges=len(F['bridges']),features=len(features),
    ground_m2=round(Polygon(E['areas']['Ground']).area),snapshot=G['cutoff'])
(out/'summary.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
print(report)
