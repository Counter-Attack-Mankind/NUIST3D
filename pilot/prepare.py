"""Generate trial solids in building-local axes, without modifying the campus database."""
from pathlib import Path
import json, math
from shapely.geometry import Polygon,box,mapping
from shapely.affinity import rotate,translate
from shapely.ops import unary_union
here=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())
base={v['id']:v for v in read(here.parent/'data/processed/buildings.json')}
params=read(here/'parameters.json')
models={}
features=[]

def rect(x,y,w,d):
    return box(x-w/2,y-d/2,x+w/2,y+d/2)

def outline(p):
    assert p.is_valid and not p.is_empty
    return [list(r.coords)[:-1] for r in (p.exterior,*p.interiors)]

def part(name,p,z,h,levels=0):
    for idx,item in enumerate(getattr(p,'geoms',[p])):
        parts.append(dict(name=name+str(idx),rings=outline(item),z=z,h=h,levels=levels))

def weather(cfg):
    # The south tongue of the mapped envelope includes the forecourt and stairs.
    podium=original.intersection(box(-55,-14.25,55,19))
    part('双翼基座',podium,0,cfg['wing_h'],2)
    upper=rect(-1,-4,cfg['tower_width'],cfg['tower_depth'])
    part('主楼',upper,cfg['wing_h'],cfg['roof']-cfg['wing_h'],10)

def wende(cfg):
    # Both OSM end blocks are solid. Cut two open courts within these rings.
    for sign in (-1,1):
        end=original.intersection(box(-55,30.6 if sign==1 else -100,55,100 if sign==1 else -31.4))
        span=cfg['court_wall']
        void=box(-28.0+span,sign*65-11,27.0-span,sign*65+11)
        court=end.difference(void)
        assert len(court.interiors)==1
        part('北院' if sign==1 else '南院',court,0,cfg['wing_h'],6)
    connector=original.intersection(box(-55,-31.4,55,30.6))
    core=connector.intersection(box(-55,-11.5,55,10.5))
    part('中部教学翼',core,0,cfg['roof'],7)
    part('连廊',connector.difference(core),0,cfg['link_h'],5)

def library(cfg):
    for sign in (-1,1):
        p=original.intersection(box(-50 if sign<0 else 26,-38,-26 if sign<0 else 50,40))
        part('西翼' if sign<0 else '东翼',p,0,cfg['wing_h'],7)
    middle=original.intersection(box(-26,-34+cfg['recess'],26,29))
    part('中央阅览厅',middle,0,cfg['roof'],7)

G=read(here.parent/'data/processed/registration.json')
for key,fn in [('met',weather),('wen',wende),('lib',library)]:
    cfg=params[key];b=base[cfg['id']]
    angle=(b['angle_deg']+45)%90-45
    x,y=b['centre']
    original=rotate(translate(Polygon(b['footprint'],b['holes']),-x,-y),-angle,origin=(0,0))
    parts=[]
    fn(cfg)
    ground=unary_union([Polygon(t['rings'][0],t['rings'][1:]) for t in parts if not t['z']])
    union=ground.union(original)
    metrics=dict(osm_m2=round(original.area,2),trial_m2=round(ground.area,2),
                 added_m2=round(ground.difference(original).area,2),removed_m2=round(original.difference(ground).area,2),
                 iou=round(ground.intersection(original).area/union.area,4),centre_delta_m=round(ground.centroid.distance(original.centroid),2))
    for label,p in [('OSM',original),('Trial',ground)]:
        world=translate(rotate(p,angle,origin=(0,0)),x,y)
        sx,sy=G['m_per_degree'];lon,lat=G['origin']
        from shapely.affinity import scale
        geom=translate(scale(world,1/sx,1/sy,origin=(0,0)),lon,lat)
        features.append(dict(type='Feature',properties=dict(id=b['id'],name=b['name'],source=label),geometry=mapping(geom)))
    models[key]=dict(**cfg,parts=parts,centre=[x,y],angle=angle,original=outline(original),metrics=metrics)
    print(key,metrics)
(here/'solids.json').write_text(json.dumps(models,ensure_ascii=False,indent=2),encoding='utf8')
(here/'overlay.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features,
    attribution='© OpenStreetMap contributors, ODbL 1.0; Trial: independent approximate geometry'),ensure_ascii=False),encoding='utf8')
