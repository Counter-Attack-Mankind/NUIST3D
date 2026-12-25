"""Reopen the actual saved blend. Verify visible meshes, packed inputs and local transforms."""
import bpy,json,sys,math
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
published=Path(bpy.data.filepath).resolve()==root/'NUIST.blend'
qa=json.loads((root/('data/verification.json' if published else '.work/result.json')).read_bytes())
if published:
    import hashlib
    assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==qa['sha256']
os=[o for o in s.objects if o.type=='MESH' and not o.hide_render]
meshes=set(o.data for o in os)
assert len(os)==qa['after']['objects'] and len(meshes)==qa['after']['unique']
assert all(math.isfinite(c) for m in meshes for v in m.vertices for c in v.co)
assert s.render.engine=='BLENDER_EEVEE' and s.camera.data.clip_start>=9
assert s.objects['WY9-10-stairs'].data==s.objects['WY9-10 · 西门与三级台阶'].data
assert s.objects['WY9-10-stairs']['steps']==3
for name in ['WY9-10-stairs','WY9-10 · 西门与三级台阶']:
    o=s.objects[name]
    assert abs((o.matrix_world@Vector((0,-2.445,.207))).z-.207)<.0001
    assert o['connected_ids']==s.objects['WY9-10-stairs']['connected_ids']
assert any(o.name.startswith('1316148870') and '待核' in o.name for o in os)
assert s.objects['CC · 大黄蜂街头雕塑'].dimensions.z>6
assert s.objects['香樟路 · 下层灌木']['clusters']>0
ids=[o.get('id') for o in os if any(c.name.startswith('Buildings_') for c in o.users_collection)]
ids=[k for k in ids if k]
expected={x['id'] for x in json.loads((root/'data/campus/buildings.json').read_bytes()) if x['active']}
if s.get('central_stage'):
    if s.get('studio_split'):
        expected.remove('W862959362')
        expected.update(h['id'] for h in json.loads((root/'data/central/lakeside.json').read_bytes())['halls'])
        assert len([o for o in os if o.get('site_id')=='W862959362'])==4
        assert {o.get('apt_gate')for o in os if o.get('apt_gate')}=={'APT-298','APT-299'}
    expected.update(x['id']for x in json.loads((root/'data/central/south.json').read_bytes())['buildings'])
assert len(ids)==len(set(ids)) and set(ids)==expected, (set(ids)-expected,expected-set(ids))
print('Building IDs',len(ids),'Shrub groups',s.objects['香樟路 · 下层灌木']['clusters'])
assert len([o for o in os if o.get('species_variant') is not None])==qa['trees']
assert len([o for o in os if o.get('id') and any(c.name=='Buildings_West' for c in o.users_collection)])==28
packed=[i.name for i in bpy.data.images if i.packed_file]
assert {'forest.exr','PlaneBarkMottle','PlaneLeafClusters','asphalt_01_diff_1k.jpg',
        'asphalt_01_rough_1k.jpg','pavement_01_diff_1k.jpg','pavement_01_rough_1k.jpg'}<=set(packed)
assert len({o.data for o in os if o.get('species_variant')})==2
marks={o['elevation_side']:o for o in os if 'elevation_side' in o}
if s['branding']!='omitted':
    assert set(marks)=={'north','south'}
    for side,sign in marks.items():
        normal=sign.matrix_world.to_3x3() @ sign.data.polygons[0].normal
        assert normal.y*(1 if side=='north' else -1)>.8 and len(sign.data.polygons)>300
else:assert not marks
for n,materials in [('篮球',{'Basket','Paint'}),('网球',{'Tennis','TennisSide'}),('排球',{'Volley'})]:
    court=next(o for o in os if o.name.startswith('西苑'+n+'场 '))
    assert materials|{'Chalk'}<={m.name for m in court.data.materials}
if s['branding']!='omitted':assert 'logo.png' in packed
else:assert 'logo.png' not in packed
invalid=[];zero={}
for m in meshes:
    if m.validate(verbose=False):invalid.append(m.name)
    n=sum(p.area<=1e-10 for p in m.polygons)
    if n:zero[m.name]=n
print('checked',len(os),packed,'invalid',invalid[:10],'zero',sum(zero.values()),list(zero.items())[:10])
qa['reopen']=dict(packed=packed,invalid=invalid,degenerate=zero,blender=bpy.app.version_string)
if not published:(root/'.work/reopened.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding='utf8')
assert not invalid and not zero
if 'landmarks' in qa:
    report=qa['landmarks']
    sites={o['id']:o for o in os if o.get('landmark')}
    assert set(sites)==set(report['sites'])
    for k,o in sites.items():
        assert abs(max(v.co.z for v in o.data.vertices)-report['sites'][k]['highest'])<.01
    gate=next(o for o in os if o.get('poi')==44 and o.get('axis')=='R594682485_0')
    deps=bpy.context.evaluated_depsgraph_get()
    for x in [-4.6,-2.5,0,2.5,4.6]:
        for z in [.4,1.8,4.6]:
            u,v=[gate.matrix_world@Vector((x,y,z)) for y in [-6,6]]
            hit=s.ray_cast(deps,u,(v-u).normalized(),distance=(v-u).length)
            assert not hit[0],(x,z,hit[4].name)
    print('Central landmark heights and 15 gate rays verified.')
if qa.get('spring'):
    from collections import Counter
    trees=[o for o in os if o.get('plant_asset')]
    report=qa['spring']['planting']
    assert Counter(o['plant_asset'] for o in trees)==report['assets']
    assert len({o.data for o in trees})==6
    assert Counter(o['placement'] for o in trees if o['plant_asset']=='cherry-blossom-tree')==report['avenue']
    assert len({o['residence_id'] for o in os if o.get('residence_id')})==37
    for name in ['cherry_blossom_color_1024','leafy_grass.jpg','plane_leaves_color_512','beech_leaves_color_512']:
        assert name in packed and bpy.data.images[name].size[0]>0,name
if s.get('detail_basis'):
    # Rays through the actual saved mesh and facade, at body and overhead heights.
    from math import sin,cos,radians
    o=next(x for x in os if x.get('id')=='W862959367')
    deps=bpy.context.evaluated_depsgraph_get()
    for z in [1,2,4.8]:
        for y in [-1.94,0,1.94]:
            start=o.matrix_world@Vector((10,y,z))
            end=o.matrix_world@Vector((32,y,z))
            ray=s.ray_cast(deps,start,(end-start).normalized(),distance=(end-start).length)
            assert not ray[0],ray[4].name
    field=s.objects['风云赛场 · 1057168413']
    assert abs(max(v.co.z for v in field.data.vertices)-qa['central']['detail']['field_z'])<.001
    print('Academic 3: nine clear rays. Fengyun elevation verified.')
