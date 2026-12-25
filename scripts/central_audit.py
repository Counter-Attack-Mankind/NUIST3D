"""Audit exported, saved Blender meshes against independent registered references."""
from central_ground import *
from shapely.geometry import mapping
import csv,html,shutil
def dimensions(g):
    q=list(g.minimum_rotated_rectangle.exterior.coords)
    lengths=[math.dist(a,b)for a,b in zip(q,q[1:])]
    i=int(np.argmax(lengths));x,y=q[i];u,v=q[i+1]
    return max(lengths),min(lengths),math.degrees(math.atan2(v-y,u-x))%180
def table(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
def shape(row):
    return union_all([Polygon(p).buffer(0) for p in row['ground']],grid_size=.001)
def rnd(v):return round(float(v),2)
def paths(g):
    for poly in get_parts(g):
        if poly.geom_type=='Polygon':
            for ring in [poly.exterior,*poly.interiors]:
                yield 'M'+' '.join('%.1f,%.1f'%tuple(np.array([x,y,1])@affine) for x,y in ring.coords)+'Z'
def overlay(out,actual,traces):
    layers={'edge':[(boundary(),'中苑工作边界')],'reference':[(g,buildings[k]['name'])for k,g in traces.items()],
            'model':[(g,buildings[k]['name'])for k,g in actual.items()]}
    body=''
    for key,items in layers.items():
        body+=f'<g id="{key}">'
        for poly,title in items:
            body+=f'<path d="{" ".join(paths(poly))}"><title>{html.escape(title)}</title></path>'
        body+='</g>'
    style="""#edge{fill:none;stroke:#737d90;stroke-width:2;stroke-dasharray:7 5}
#reference{stroke:#ed7334;stroke-width:3;fill:#f090201d} #model{stroke:#007d91;stroke-width:1.6;fill:#008cb415}
path{fill-rule:evenodd}path:hover{stroke:red;stroke-width:4}"""
    head='<svg xmlns="http://www.w3.org/2000/svg" viewBox="108 50 1650 1480"><style>'+style+'</style>'
    (out/'overlay.svg').write_text(head+'<rect width="2400" height="1600" fill="#faf9f4"/>'+body+
        '<g font-family="Microsoft YaHei,sans-serif" font-size="23"><text x="170" y="92" fill="#007d91">中苑  ·  蓝绿为存盘模型基底</text><text x="602" y="92" fill="#c65818">橙色为校图屋顶估读</text><text x="1115" y="92">虚线为工作边界　北 ↑</text><text x="1120" y="1450">悬停轮廓可查楼名</text></g></svg>',encoding='utf8')
    # Licensed screenshots remain outside the delivered files.
    (L/'central-overlay.html').write_text("""<!doctype html><meta charset="utf-8"><title>中苑叠图</title>
<style>body{font:16px system-ui;margin:12px}svg{max-height:91vh;display:block;width:100%}label{margin:1em}</style>
中苑 · 蓝绿为模型，橙色为校图读数。"""+''.join(
        f'<label><input type="checkbox" checked onchange="document.getElementById(\'{k}\').style.display=this.checked?\'\':\'none\'">{t}</label>' for k,t in [('model','模型'),('reference','校图估读'),('basemap','本地底图')])+head+
        '<image id="basemap" href="central0.png" width="2360" height="1380" opacity=".7"/>'+body+'</svg>',encoding='utf8')
def run(out):
    out.mkdir(exist_ok=True,parents=True)
    before=read(L/'central-before.json');after=read(L/'central-after.json')
    a,b=before['protected'],after['protected']
    for k in ['BIN-A · 滨江楼入口铺地','BIN · 滨江楼入口构件','West-lawn',*read(L/'surface.json')[2]['central']['lakeside']['clear']]:
        a.pop(k,None);b.pop(k,None)
    changes=read(L/'result.json').get('east',{}).get('sites',{})
    if changes:
        allowed={r['id'] for r in read(R/'data/campus/buildings.json') if r['active'] and r['zone']=='East'}
        assert len(changes)==19 and changes.keys()<=allowed
        for name in list(a):
            if name.split(' · ')[0] in changes or name.startswith('E-495 · '):
                a.pop(name);b.pop(name)
    # Explicit logo-free builds omit the six previous Linjiang logo parts.
    missing={k for k in a if k not in b}
    assert not missing or (len(missing)==6 and all(k.startswith('LIN · ')for k in missing))
    assert {k:v for k,v in a.items() if k not in missing}==b,'Unexpected protected geometry change'
    old={k:shape(v) for k,v in before['buildings'].items()}
    actual={k:shape(v) for k,v in after['buildings'].items()}
    added={x['id']for x in south['buildings']}
    assert set(actual)==set(buildings)==(set(old)-{site['id']})|added|hall_ids
    refs={k:Polygon(local(p)).buffer(0) for k,p in cfg['outlines'].items() if k!=site['id']}
    roads=[(r['id'],LineString(r['line'])) for r in read(R/'data/campus/roads.json')]
    rows=[['ID','当前名称','地图POI','校图名称','资料日期','来源','东m','北m','长轴角度°自东逆时针','基底长m','基底宽m','投影面积m²','标称高m','含附件最高m','层数','高度依据','工程总面积m²','竣工或投用日期','屋顶记录','坡面检测','近邻小于3m非连接证据','入口构件初筛','校图估读长m','校图估读宽m','长差m','宽差m','中心差m','长轴差°','原宽m','改动','待核']]
    geo=[];deltas=[];overlaps=[];contacts=[];uncertain=[]
    public=read(D/'landmarks.json')
    for k,b in buildings.items():
        row=after['buildings'][k];g=actual[k];title=row['name']
        assert not g.is_empty and boundary().covers(g.centroid),k
        a,w,angle=dimensions(g);prior=dimensions(old[k])[1] if k in old else None
        if k in public['sites']:
            # Former Mingde and Oufang proxy entrance slabs extended outside the mapped base.
            assert g.symmetric_difference(footprint(b)).area<.02,k
        elif k in added|hall_ids:assert abs(g.area-footprint(b).area)<.2
        elif k=='A08':assert g.symmetric_difference(footprint(b)).area<.4,k
        elif k in ['W862952701','W862959367','W862959368','W1114843831','W1114843832']:
            assert g.symmetric_difference(old[k]).area < (90 if k=='W862959367' else 1),k
        elif k not in cfg['depth']:assert g.equals(old[k]),k
        else:assert abs(w-cfg['depth'][k])<.1,(k,w)
        nearby=[]
        for j,h in actual.items():
            if j==k:continue
            if g.distance(h)<3:nearby.append(j)
            if k<j and g.intersection(h).area>.05:overlaps.append([k,j,rnd(g.intersection(h).area)])
        for code,line in roads:
            if line.intersects(g) and g.intersection(line).length>.05:contacts.append([k,code,rnd(g.intersection(line).length)])
        ref=['']*6
        if k in refs:
            l,d,r=dimensions(refs[k])
            ref=list(map(rnd,[l,d,a-l,w-d,g.centroid.distance(refs[k].centroid),abs((angle-r+90)%180-90)]))
            if k in cfg['depth']:deltas.append([abs(prior-d),abs(w-d)])
        m=b.get('map',{});official=b.get('official') or {}
        todo=['位置与尺寸未实测','连接及入口待查']
        if not official.get('height_m'):todo.append('高度待核')
        if not official.get('levels'):todo.append('层数待核')
        if not ref[0]:todo.append('缺独立校图长宽')
        if k in ('W1316305739','W1316305741','N03','W1114843837','A05','A10','W1424986306'):todo.append('身份或分栋待核')
        if '人才公寓' in title:todo.append('三期楼号和年末状态待核')
        if b['design']=='坡屋面' and row['sloped']<5:todo.append('模型未检出明显坡面')
        action='补建低层候选' if k in added else '收窄估算楼深' if k in cfg['depth'] else '校名对应' if k in cfg['aliases'] else '保留'
        if k=='A08':action='分段看台、通道、中央雨棚（估）'
        if k=='W862952701':action='抬高基座，东西柱廊与四面台阶'
        if k in ['W862959367','W862959368','W1114843831','W1114843832']:action='翼楼、坡顶、立面与入口，尺寸估算'
        if k in hall_ids:action='由 W862959362 拆分，方位名暂称，尺寸估算'
        if k in public['sites']:
            action='按OSM基底替换旧门廊，校图分体建模' if k in ('W862952692','W1114839562') else '保留基底，校图分体建模'
            b=dict(b,design=row['finish'],basis='校图立面估算，层数按主跨或最高翼计',source=b['source']+' + 校方三维地图（日期未标）')
        elif row.get('finish'):
            action+='；分区配色' if row['finish']=='校图分区配色' else '；住宅立面与屋顶'
        if k=='P04':
            b=dict(b,basis='校图窗列与同类楼估高',source='官方三维校图，原估8层26.6米，现暂估18层58.6米',source_date='校图年代未标')
        props=[k,title,m.get('poi'),m.get('label'),b['source_date'],b['source'],rnd(g.centroid.x),rnd(g.centroid.y),
          rnd(angle),rnd(a),rnd(w),rnd(g.area),rnd(row['h']),rnd(row['z']),row['levels'],b['basis'],official.get('total_m2'),official.get('event_date'),
          b['design'],'有坡面' if row['sloped']>5 else '未检出明显坡面',' '.join(nearby),'疑似平台或入口' if row['entrance'] else '未确认',*ref,rnd(prior) if prior else '',action,'、'.join(todo)]
        rows.append(props)
        geo.append(dict(id=k,geometry=mapping(g),name=title))
    table(out/'buildings.csv',rows)
    write(out/'footprints.json',dict(crs='local EN metre / origin 118.711E 32.205N',boundary=mapping(boundary()),buildings=geo))
    overlay(out,actual,refs)
    pavement=[]
    for label,material,z,vertices,faces in read(L/'surface.json')[1]:
        if material not in ('Road','Walk','052 Walk52'):continue
        top=[Polygon([vertices[i][:2] for i in f]) for f in faces
             if len(f)==3 and all(abs(vertices[i][2]-z)<.0001 for i in f)]
        if not top:continue
        surface=union_all(top,grid_size=.001)
        for code,base in actual.items():
            if surface.intersects(base):
                area=surface.intersection(base).area
                if area>.05:pavement.append([code,label,rnd(area)])
    diff=np.array(deltas)
    result=dict(before=before['stats'],after=after['stats'],retired_tree_instances=after['tree_conflicts'],gate_before=before['gate'],gate_after=after['gate'],registered=len(rows)-1,protected=len(after['protected']),
        traced=len(refs),depth_corrected=len(deltas),depth_MAE_m=[rnd(v)for v in diff.mean(axis=0)],
        pavement_contacts_m2=pavement,overlaps_m2=overlaps,axis_contacts_m=contacts,plan=mapqa,reference_sat=fit('sat')[1],earth2024=fit('earth24')[1])
    write(out/'audit.json',result)
    print('Central',len(actual),'control',mapqa['test'],'depth',result['depth_MAE_m'],'overlap',overlaps,'roads',contacts)
    assert diff[:,1].mean()<diff[:,0].mean()
if __name__=='__main__':run(L/'audit')
