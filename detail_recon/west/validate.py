"""Geometric checks from reopened Blender meshes, in the V0.4 metric frame."""
from prepare import *
from shapely import make_valid
local=HERE.parent/'local/west'
floor=read(local/'floor.json')
features={f['id']:f for f in read(OUT/'features.json')['features']}
levels=read(OUT/'levels.json')
mesh=read(OUT/'mesh.json')
roads={r['id']:LineString(r['line']) for r in R if r['id'] in {i['id'] for i in read(local/'audit.json')['roads']}}
lanes={r['id']:roads[r['id']].buffer(r['width_m']/2,cap_style='flat',join_style='mitre')for r in R if r['id'] in roads}
surface=union_all(list(lanes.values()))
blocks=union_all([outline(b) for b in B if b['active']])
def footprint(k):
 return union_all([make_valid(Polygon(p)) for z,p in floor[k] if z>0])
ground={k:footprint(k)for k in floor if features[k]['type']in ('patch','platform','stairs','ramp')}

actual=read(local/'lanes.json')
lanes={k:union_all([make_valid(Polygon([p[:2] for p in face]))for face in faces])for k,faces in actual.items()}
surface=union_all(list(lanes.values()))
def components(items,eps=.01):
 remaining=set(items)
 result=[]
 while remaining:
    group=[min(remaining)]
    remaining.remove(group[0])
    for key in group:
        touching=sorted(i for i in remaining if items[i].distance(items[key])<eps)
        remaining.difference_update(touching)
        group.extend(touching)
    result.append(group)
 return result


def verify():
 assert not mesh['invalid']
 samples=read(local/'probes.json')
 assert not samples['failures'] and samples['total']>1000
 network=components(lanes)
 assert len(network)==1 and len(lanes)==34
 assert all(len(get_parts(g))==1 for g in lanes.values())
 # Follow the published sequence via the closest route corridors.
 sequence=evidence['route_checks'][0]['sequence']
 via=['R971606043_0','R971602093_0','R682188164_0','R971602089_0']
 def route(a,b):
    chain=[[a]]
    seen={a}
    for path in chain:
        if path[-1]==b:return path
        for i,g in lanes.items():
            if i not in seen and g.distance(lanes[path[-1]])<.01:
                chain.append(path+[i]);seen.add(i)
    raise ValueError((a,b))
 def level(k):return max(p[2]for face in actual[k]for p in face)
 legs=[route(a,b)for a,b in zip(via,via[1:])]
 jumps=[abs(level(k)-level(i))for k,g in lanes.items()for i,h in lanes.items()if i!=k and g.distance(h)<.01]
 assert max(jumps)<.05
 # Each platform deliberately keys into its own wall. No other building may be hit.
 contacts={}
 for k,g in {**ground,**lanes}.items():
    b_id=features[k[:-2]]['building_id'] if k.endswith('-P') else None
    area=g.intersection(blocks).area
    if b_id:area=g.intersection(union_all([outline(b)for b in B if b['active'] and b['id']!=b_id])).area
    assert area<.015,(k,area)
    contacts[k]=round(area,5)
 court={k:g.distance(surface)for k,g in ground.items()if k.startswith('COURT')}
 assert len(court)==21 and max(court.values())<.01
 assert all(len(get_parts(ground[k]))==1 for k in court)
 assert Point(features['SOUTH']['origin_xy']).within(ground['GATE-S'])
 assert Point(features['NORTH']['origin_xy']).within(lanes['R1114843843_0'])
 assert ground['GATE-S'].distance(lanes['R682188156_0'])<.01
 assert ground['OLD-EXT'].distance(ground['OLD-S'])<.01 and ground['OLD-S'].distance(surface)<.01
 stats={}
 for e in levels['entries']:
    k=e['id'];lane=e['road'];path=[lanes[lane]]
    if 'DROP-'+k in ground:
        f=features['DROP-'+k];path.append(ground['DROP-'+k])
        assert abs(f['z0']-level(lane))<.005 and (f['z1']-f['z0'])/f['length_m']<.05
    path.append(ground[k+'-A'])
    assert len(get_parts(path[-1]))==1
    if e['rise']:
        top=sorted(set(z for z,p in floor[k+'-S']))
        assert top==e['levels'] and max(b-a for a,b in zip(top,top[1:]))<.17
        path.append(ground[k+'-S'])
    path.append(ground[k+'-P'])
    gap=max(u.distance(v)for u,v in zip(path,path[1:]))
    assert gap<.01 and abs(max(z for z,p in floor[k+'-P'])-e['top'])<.001
    assert abs(.07-level(lane))<.05
    stats[k]=dict(max_gap_m=gap,entry_z=e['top'],road_z=level(lane))
 for item in levels['roads']:
    assert abs(item['surface_z']-level(item['id']))<.001
    assert ground['PATH-'+item['id']].distance(lanes[item['id']])<.01
 garden=Polygon(next(s['ring']for s in E['sports']if s['id']=='1316148870'))
 assert not any(g.intersects(garden)for g in ground.values())
 assert not any(f.get('site',{}).get('id')=='1316148870'for f in features.values())
 result=dict(mesh_valid=True,road_components=network,max_road_joint_z_m=max(jumps),corridor_buildings=sequence,
             route_legs=legs,entry_checks=stats,probes=samples,court_to_lane_m=court,
             foreign_building_overlap_m2=contacts,hidden_placeholders=read(OUT/'planting.json'))
 save_json(OUT/'validation.json',result)
 print('West checks passed',samples['total'],'samples',len(court),'dorm walks',len(lanes),'roads',legs)
if __name__=='__main__':verify()
