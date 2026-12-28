"""Reopen the actual saved blend. Verify visible meshes, packed inputs and local transforms."""
import bpy,json,sys,math
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
published=Path(bpy.data.filepath).resolve()==root/'NUIST.blend'
candidate=s.get('road_patch')=='env1' and not published
qa=json.loads((root/('data/verification.json' if published or candidate else '.work/result.json')).read_bytes())
if published or candidate:
    import hashlib
    sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
    if sha!=qa['sha256']:
        current=json.loads((root/('data/verification-environment.json' if candidate else 'data/verification-current.json')).read_bytes())
        source=Path(bpy.data.filepath).resolve()
        if source.parent in (root/'.work/dual',root/'.work/routes',root/'.work/evening') and s.get('dualFilm'):
            current=json.loads((source.with_suffix('')/'verification.json').read_bytes())
        assert sha==current['sha256'], 'Unknown saved scene, run audit_current.py after export'
        qa['after']=current['after']
os=[o for o in s.objects if o.type=='MESH' and not o.hide_render]
meshes=set(o.data for o in os)
assert len(os)==qa['after']['objects'] and len(meshes)==qa['after']['unique']
assert all(math.isfinite(c) for m in meshes for v in m.vertices for c in v.co)
assert s.render.engine=='BLENDER_EEVEE' and s.camera.data.clip_start>=9
assert s.objects['WY9-10-stairs'].data==s.objects['WY9-10 · 西门与三级台阶'].data
evening_ten='ten' in s.get('evening','').split(' ',1)[-1].split(',')
assert s.objects['WY9-10-stairs']['steps']==(6 if evening_ten else 3)
for name in ['WY9-10-stairs','WY9-10 · 西门与三级台阶']:
    o=s.objects[name]
    if evening_ten:
        ledges={(round(p.center.z,4))for p in o.data.polygons
                if p.normal.z>.998 and p.area>.9 and p.center.z<1.01
                and (p.center.z>.95 or o.data.materials[p.material_index].name=='NUIST_Granite_Pavement')}
        assert o.get('collision') and len(ledges)==6 and o['steps']==6
        assert all(abs(z-(.062+.156*(i+1)))<.001 for i,z in enumerate(sorted(ledges)))
    else:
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
extra=[o for o in os if o.get('P8')=='row C']
assert len(extra)==(57 if s.get('personal')=='P8-v1' else 0)
if extra:
    lake=s.objects['Lake']
    assert lake.data.materials[0].name=='Water'
    assert abs(min((lake.matrix_world@v.co).z for v in lake.data.vertices)+1.14)<.001
    assert all(s.objects['P8 '+n].get('collision') for n in ('road','banks','bridge','LIN stairs','CW stair'))
assert all(o.data==s.objects['T0056'].data and o.get('species_variant') is not None for o in extra)
replaced=[o for o in os if o.get('previous_species_variant')]
if s.get('westVideo'):
    assert {o.name for o in replaced}=={'T0829','T0961'}
    assert all(o.get('previous_species_variant')=='Kiln London plane · visual proxy'
               and o.get('species_variant') is None and o.data.name=='Tevy · hazel-shrub'
               and o.get('plant_proxy')==o.data.name for o in replaced)
else:assert not replaced
dormant=[o for o in s.objects if o.get('r11Dormant')]
if 'flagcourt' in s.get('routes','').replace(',',' ').split():
    assert {o.name for o in dormant if o.get('r11Dormant')=='R1826'}=={
        'T0430','T0507','T0538','T0606','T0663','T0672','T0769','T0814','T0826','T0838','T0871',
        'T0919','T0948','T1005','T1028','T1044','T1068','T1069','T1070','T1071','T1072'}
    assert all(o.hide_render and o.hide_viewport and o.get('species_variant') and
               o.get('routesEvidence') and not o.get('collision') for o in dormant)
    assert abs(s.objects['W862959375 · 滨江楼']['r11_lintel_m']-15.74)<.01
else:assert not dormant
assert len([o for o in os if o.get('species_variant') is not None])+len(replaced)+len(dormant)==qa['trees']+len(extra)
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
if 'relief' in qa:
    cfg=json.loads((root/'data/central/relief.json').read_bytes())
    title=s.objects['楼名 · 图书馆']
    expected=17.728 if title.get('dualFilm') else 19.5
    assert abs(title.location.z-expected)<1e-4
    if title.get('dualFilm'):
        assert title['dualFormerZ']==19.5
        for name in ['W862952701 东翼0','W862952701 中央阅览厅0','W862952701 西翼0 · 分层','W862952701 东翼0 · 分层','W862952701 中央阅览厅0 · 分层']:
            assert abs(s.objects[name].matrix_world.translation.z-1.44)<.0003,name
    for o in os:
        if o.users_collection[0].name=='Buildings_East':
            assert abs(o.matrix_world.translation.z-cfg['east'])<.001,(o.name,o.matrix_world.translation.z)
    deps=bpy.context.evaluated_depsgraph_get()
    def vertical(p,sign):
        hit=s.ray_cast(deps,p,Vector((0,0,sign)),distance=6)
        return (hit[1].z,hit[4].name) if hit[0] else (None,None)
    tests={}
    for name,data in cfg['crossings'].items():
        rows=data['profile']
        normals=[]
        for a,b in zip(rows,rows[1:]):
            n=Vector((a[1]-b[1],b[0]-a[0])).normalized()
            normals.append(n)
        edges=[normals[0]]
        for a,b in zip(normals,normals[1:]):
            n=(a+b)/2;edges.append(n/n.length_squared)
        edges.append(normals[-1])
        actual=s.objects.get(name+'地下通道 · 纵坡与挡墙')
        adjusted=actual and actual.get('profileR11')
        if adjusted:
            # Measure the rebuilt travel surface, not the former 25 m excavation.
            section=json.loads(adjusted)
            assert len(section)>90 and max(v[3]for v in section)>=4
            assert all(2.49<v[3]<6 and abs(math.hypot(*v[4:6])-1)<.001 for v in section)
            assert math.dist(rows[0][:2],section[0][:2])<.01 and min(math.dist(rows[-1][:2],r[:2])for r in section)<.01
            rows=[v[:4]for v in section]
            edges=[Vector(v[4:6])for v in section]
        spans=[];samples=0;levels=[]
        for i,(a,b) in enumerate(zip(rows,rows[1:])):
            count=4 if adjusted else 24
            for j in range(count):
                t=(j+.5)/count
                x,y,z,w=[u+(v-u)*t for u,v in zip(a,b)]
                n=edges[i].lerp(edges[i+1],t)
                for f in [-.96,-.75,-.38,0,.38,.75,.96]:
                    p=Vector((x+w*f*n.x,y+w*f*n.y,z+.8))
                    bottom,road=vertical(p,-1);top,cover=vertical(p,1)
                    assert road and road.startswith(name) and abs(bottom-z)<.23,(p,road,bottom,z)
                    if f==0:levels.append(bottom)
                    if cover and ('盘城新街' in cover or (adjusted and cover==actual.name) or cover in ('R11 · 文达 · 西侧校训匾与花格','R11.M 文畅 · 灰缝与栏杆','R11 · 文畅 · 题字与双排灯具')):
                        spans.append(top-bottom)
                        assert spans[-1]>=3.7,(name,spans[-1],p)
                    elif cover:
                        # A high tree canopy over an open approach is not the bridge soffit.
                        tree=s.objects[cover]
                        shrub=tree.get('routesPlant')==tree.data.name=='Tevy · hazel-shrub' and not tree.get('collision')
                        assert top-bottom>=3.7 and (cover.startswith('Tree ') or tree.get('plant_asset') or shrub),(cover,p,top-bottom)
                    samples+=1
        assert min(levels)<min(levels[0],levels[-1])-.8 and spans
        tests[name]=dict(samples=samples,under_deck=len(spans),min_clear_m=round(min(spans),3))
    qa['relief']['tested']=tests
    print('Crossings',tests)
if not published and not candidate:(root/'.work/reopened.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding='utf8')
assert not invalid and not zero
if 'landmarks' in qa:
    report=qa['landmarks']
    sites={o['id']:o for o in os if o.get('landmark')}
    assert set(sites)==set(report['sites'])
    for k,o in sites.items():
        measured=max(v.co.z for v in o.data.vertices)
        revisions={'W862952687':54.605,'W1114839562':35.771}
        expected_top=revisions[k] if k in revisions and o.get('dualFilm') else report['sites'][k]['highest']
        assert abs(measured-expected_top)<.015,(k,measured,expected_top)
    gate=next(o for o in os if o.get('poi')==44 and o.get('axis')=='R594682485_0')
    deps=bpy.context.evaluated_depsgraph_get()
    for x in [-4.6,-2.5,0,2.5,4.6]:
        for z in [.4,1.8,4.6]:
            u,v=[gate.matrix_world@Vector((x,y,z)) for y in [-6,6]]
            hit=s.ray_cast(deps,u,(v-u).normalized(),distance=(v-u).length)
            assert not hit[0],(x,z,hit[4].name)
    print('Central landmark heights and 15 gate rays verified.')
if qa.get('east'):
    updates={o['id']:o for o in os if o.get('east_detail')}
    assert len(updates)==19 and updates.keys()==qa['east']['sites'].keys()
    for b in json.loads((root/'data/campus/buildings.json').read_bytes()):
        if b['id'] not in updates:continue
        o=updates[b['id']]
        if o.get('dualFilm') and b['id'] in ('W478391050','W1316175146'):
            # Replaced footprint. Check the four lower corners, courtyard width and roof grille.
            from math import radians,cos,sin
            a=radians(-82.8)
            u,U,V=(-41.38,-15.55,30.10) if b['id']=='W478391050' else (15.55,44.48,43.66)
            pts=[o.matrix_world@v.co for v in o.data.vertices[:4]]
            for x in [u,U]:
                for y in [-29.87,V]:
                    p=Vector((824.33341753+x*cos(a)-y*sin(a),201.01938912+x*sin(a)+y*cos(a),-10.128))
                    assert min((p-v).length for v in pts)<.005,(o.name,p)
            assert abs(max(v.co.z for v in o.data.vertices)-17.842)<.002
            continue
        pts=[(o.matrix_world@v.co).xy for v in o.data.vertices[:2*len(b['footprint'])]]
        assert all(min((Vector(p)-v).length for v in pts)<.005 for p in b['footprint']),b['id']
    assert len([o for o in os if o.get('court') and '篮架-' in o.name])==48
    assert sum(o.name.endswith('篮球场 · 绿网与出入口') for o in os)==2
    assert sum(bool(o.get('east_tree')) for o in os)==sum(qa['east']['trees'].values())
    for o in os:
        if '篮架-' in o.name:
            foot=o.matrix_world@Vector((0,-1.78,0))
            hit=s.ray_cast(deps,foot+Vector((.43,0,.82)),(0,0,-1),distance=1.2)
            assert hit[0] and o['court'] in hit[4].name and abs(hit[1].z-foot.z)<.01,o.name
    fences=[o for o in os if '绿网' in o.name and '出入口' in o.name]
    assert len(fences)==3 and all({'Wire6','Fence6'}<={m.name for m in o.data.materials} for o in fences)
    letters=sorted((o for o in os if o.name.startswith('楼名 · ') and 570<o.location.x<(611 if o.get('dualFilm') else 605) and o.location.z>35),key=lambda o:o.location.x)
    assert ''.join(o.name.split(' · ')[1][0] for o in letters)=='南京信息工程大学'
    for o in letters:
        normal=o.matrix_world.to_3x3()@Vector((0,0,1))
        assert not s.ray_cast(deps,o.location+normal*.04,normal,distance=10)[0]
    print('East footprint anchors, eight radar letters, three fences and new hoop ground levels verified.')
retired=[o for o in s.objects if o.get('dualOldRow')]
assert all(o.hide_render and o.hide_viewport and not o['collision'] and o.get('dualFilm') for o in retired)
if qa.get('spring'):
    from collections import Counter
    trees=[o for o in os+retired if o.get('plant_asset')]
    report=qa['spring']['planting']
    assert Counter(o['plant_asset'] for o in trees)==report['assets']
    variants={o.data for o in trees if o.data.get('r11TreeOrigin')}
    if variants:
        assert s.get('routes') and len(variants)==1
        v=next(iter(variants))
        original=bpy.data.meshes[v['r11TreeOrigin']]
        assert original.name=='Tevy · plane-tree' and v.name==original.name+' · R11'
        assert list(v.materials)==[*original.materials,bpy.data.materials['R11 lime bark']]
        assert v.uv_layers.active and len(v.polygons)>=len(original.polygons)
        assert all(o.get('routesEvidence') and o['plant_asset']=='plane-tree' for o in trees if o.data==v)
    assert len({o.data for o in trees if o.data not in variants})==6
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

if qa.get('perimeter'):
    from collections import Counter
    report=qa['perimeter']
    plan=json.loads((root/'data/perimeter/plan.json').read_bytes())
    for region,record in report['routes'].items():
        if region=='west_existing':
            for i,run in enumerate(plan['west_existing']):
                wall=s.objects[f'西苑围墙 {i:02d}']
                vs=[wall.matrix_world@v.co for v in wall.data.vertices if (wall.matrix_world@v.co).z<-.25]
                actual=[(vs[0]+vs[3]).xy/2]+[(vs[j+1]+vs[j+2]).xy/2 for j in range(0,len(vs),4)]
                assert len(actual)==len(run) and all((a-Vector(b)).length<.002 for a,b in zip(actual,run))
            continue
        runs=[json.loads(o['route']) for o in os if o.get('wall_zone')==region]
        lengths=sum(math.dist(a,b) for run in runs for a,b in zip(run,run[1:]))
        assert abs(lengths-record['wall_m'])<.01
        assert abs(lengths+sum(g[3] for g in plan['gates'][region])-record['path_m'])<.01
        if region=='joint':
            for p,key in zip((plan[region][0],plan[region][-1]),('00','02')):
                wall=s.objects['西苑围墙 '+key]
                assert min(((wall.matrix_world@v.co).xy-Vector(p)).length for v in wall.data.vertices)<.5
    row=sorted((o for o in os if o.get('plant11')=='银杏'),key=lambda o:o.location.y)
    assert len(row)>=27 and row[0].location.y<12 and row[-1].location.y>178
    assert all((a.location-b.location).length<8.5 for a,b in zip(row,row[1:]))
    parked=[o for o in s.objects if o.get('parked_env3')]
    if s.get('flora_patch')=='env3':
        assert len(parked)==25 and all(o.hide_render and o.hide_viewport and
            o.name.startswith('东苑 · 花坛') and o.get('plant11')=='花坛' for o in parked)
        assert len(row)==30 and {o.data.name for o in row}=={'Tevy · Ginkgo biloba v1'}
        assert len(row[0].data.loop_triangles)==22586
        assert all(n.image.packed_file for m in row[0].data.materials for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
        assert len([o for o in os if o.name.startswith('MET · 花池绿植')])==28
        assert s.objects['MET · 南阶双侧花池']['collision']
    else:
        assert not parked
    west6=[o for o in s.objects if o.get('parked_west6')]
    if s.get('west6'):
        assert len(west6)==10 and all(o.hide_render and o.hide_viewport and o.get('plant11') for o in west6)
        assert all(s.objects['W6 '+k].get('collision') for k in ('R422681312_0','R588006881_0'))
        assert all(o.data.uv_layers for o in os if o.get('west6') and not o.name.startswith('SIG-'))
        assert all(m.get('gltf_ready') for m in bpy.data.materials if m.name.startswith('NUIST_'))
    assert sum(report['planting'].values())==sum(bool(o.get('plant11'))for o in os+retired)+len(parked)+len(west6)
    for k in ['匹克球场','蓝色轮滑场']:
        net=s.objects[k+' · 绿色围网及入口']
        assert {'Fence6','Wire6'}<={m.name for m in net.data.materials}
        assert abs(sum(p.area for p in s.objects[k].data.polygons if p.normal.z>.99)-(660 if k=='匹克球场' else 572))<.1
    assert len([o for o in os if o.name.startswith('匹克球 · ')])==3
    assert all(s.objects['交通 · '+k].data.polygons for k in report['mark_m2'])
    print('Perimeter lengths, West joins, sports surfaces, markings and ginkgo row verified.')
