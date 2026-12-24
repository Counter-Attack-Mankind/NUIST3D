"""Historical geometry in local east/north metres. Source rings remain unchanged."""
import csv,json,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union

def ring(poly):
    return [list(p) for p in list(poly.exterior.coords)[:-1]]

def dimensions(p):
    pts=list(p.minimum_rotated_rectangle.exterior.coords)
    a,b=sorted([math.dist(pts[0],pts[i]) for i in [1,3]],reverse=True)
    return [round(x,2) for x in (a,b,p.area)]

def table(path,rows):
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def rebuild(raw,out,legacy,G,xy,a,offset,sx,sy,save):
    osm=json.loads((raw/'osm2025.json').read_bytes())
    W,N=osm['ways'],osm['nodes']
    assert osm['date']=='2025-12-31T15:59:59Z'
    assert all(v['timestamp']<=osm['date'] for group in (W,N,osm['relations']) for v in group.values())
    def project(p):
        return [round((p[0]-G['origin'][0])*sx,3),round((p[1]-G['origin'][1])*sy,3)]
    def uv(p):
        z=(complex(p.x,p.y)-offset)/a
        return z.real,-z.imag
    def pts(w):return [project(N[i]['xy']) for i in W[w]['refs']]
    def poly(w):return Polygon(pts(w))
    def drawing(coords):return Polygon([xy(*p) for p in coords])
    def source(w):return 'OSM way/'+w+' v'+str(W[w]['version'])
    boundaries=[str(m['ref']) for m in osm['relations']['13070911']['members'] if m['role']=='outer']
    campus=unary_union([poly(i) for i in boundaries])
    G.update(m_per_degree=[sx,sy],axes='WGS84 local east/north metres, no GCJ-02 input',cutoff= osm['date'])
    for c in G['controls']:
        p=poly(c['osm_way']).centroid
        c['osm_centroid_xy']=list(p.coords[0])
        c['centroid_error_m']=round(p.distance(Point(xy(float(c['u']),float(c['v'])))),2)
        c['inverse_pixel']=[round(x,2) for x in uv(p)]
    # Independent reading of the southern court group on the 1600 px guide.
    G['volleyball_review']=dict(guide_px_1600=[149,527],error_m=round(poly('1245982406').centroid.distance(Point(xy(149/1.6,527/1.6))),2),method='南段球场图心估读，仅复核；场地使用原始 OSM 面')
    save('registration',G)
    with (raw/'engineering.csv').open(encoding='utf-8-sig') as f:
        projects={r['name']:{k:(float(v) if k.endswith(('_m','_m2','levels')) else v) if v else None for k,v in r.items()} for r in csv.DictReader(f)}
    save('engineering',projects)
    old={v['id']:Polygon(v['footprint'],v['holes']) for v in legacy}
    olddata={v['id']:v for v in legacy}
    shapes={}
    B=[]
    # Guide names and upper storey counts, independent of OSM height tags.
    names={'1114843831':'学科1号楼','1114843832':'学科2号楼','862959367':'学科3号楼',
           '862959362':'见山园','862959382':'文园13栋','1424986310':'教师公寓','1424986309':'人才公寓',
           '1316307762':'教师公寓6幢','1316307763':'沁园30栋'}
    guide={'教师公寓':18,'人才公寓':11,'东苑体育馆':3,'科创1号楼':3,'滨江楼':6,'阅江楼':6,'揽江楼':6,'东苑食堂':3,'教职工食堂':3,
           '教师公寓6幢':5,'沁园30栋':6,'启明楼':5,'水云方':1,'硕园5栋':6,'硕园6栋':6,'晖园14栋':6,
           '行政楼':6,'图书馆':7,'长望楼':4,'藕舫楼':8,'明德楼':7,'尚贤楼':8,'大学生活动中心':3,
           '学科1号楼':5,'学科2号楼':5,'学科3号楼':5,'逸夫楼':5,'北辰楼':5,'基嘉楼':3,
           '雷丁学院':5,'国际教育学院':5,'中苑新食堂':3,'西苑新食堂':3,'理政楼':2}
    def add(key,p,name,kind,levels=None,w=None,holes=(),note=''):
        assert p.is_valid and p.area>1,key
        t=W[w]['tags'] if w else {}
        official=projects.get(name,{})
        floor=official.get('levels') or t.get('building:levels') or levels or guide.get(name)
        dorm=kind in ['dormitory','apartments','住宅']
        count=int(floor or (6 if dorm else 2 if p.area<500 else 4))
        h=official.get('height_m') or (float(t['height']) if t.get('height') else None)
        basis='工程实值' if h else '类型估高'
        if not h:
            h={'东苑体育馆':16,'长望塔':42,'信息科技大楼':77,'水云方':12}.get(name,round(count*(3.2 if dorm else 3.8)+1,2))
        if name=='长望塔':basis='游览资料约值，含雷达罩待核'
        if name=='信息科技大楼':basis='主楼约4m/层加屋面，裙楼估24m'
        length,width,area=dimensions(Polygon(ring(p),holes))
        rect=list(p.minimum_rotated_rectangle.exterior.coords)
        x1,y1=rect[0]
        x2,y2=max((rect[1],rect[3]),key=lambda pt:math.dist(pt,rect[0]))
        orientation=math.degrees(math.atan2(y2-y1,x2-x1))%180
        u,v=uv(p.centroid)
        src=source(w) if w else 'A 图面估读'
        date=W[w]['timestamp'] if w else '2024-09-06'
        if w and (w in names or name in guide or holes or name in ('硕园1栋','硕园2栋')):src+=' + A'
        if official:src+=' + '+official['source']
        if name=='信息科技大楼':src+=' + L'
        if name=='长望塔':src+=' + T'
        if key.startswith('P'):src+=' + F'
        confidence=dict(name=('中' if name else '未知'),footprint='中' if w else '低',holes='低' if holes else None,
            dimensions='中' if w and not holes else '低',levels='高' if official.get('levels') else '中' if floor else '低',
            height='高' if official.get('height_m') else '低',official_area='高' if official else '未知',
            event='高' if official else '未知',identity_link='中' if name else '未知')
        pending=[note] if note else []
        if name in ('硕园1栋','硕园2栋'):pending.append('OSM 7层与校图6层冲突')
        if name in ('行政楼','东苑食堂','东苑体育馆','双创街区4号楼'):pending.append('工程档案与此单体是否一致')
        if not name:pending.append('名称')
        if not floor:pending.append('层数')
        if key.startswith('P') or key in ['A03','A04','A08','A11']:
            confidence['levels']='低'
            pending.append('层数判读')
        if not official.get('height_m'):pending.append('高度')
        if not official:pending.append('工程面积和竣工日期')
        pending.append('外轮廓测量及庭院' if w else '定位及轮廓')
        shapes[key]=Polygon(ring(p),holes)
        item=dict(id=key,zone='West' if u<210 else 'Central' if u<630 else 'East',name=name,kind=kind,
            source=src,source_date=date,osm_way=w,status='OSM历史制图' if w else '图面估算',confidence=confidence['footprint'],
            centre=list(p.centroid.coords[0]),angle_deg=round(orientation,3),footprint=ring(p),holes=holes,
            length_m=length,width_m=width,footprint_m2=area,levels_est=count,height_m=h,basis=basis,
            level_basis='工程' if official.get('levels') else 'OSM' if t.get('building:levels') else '校图或判读' if floor else '类型估算',
            official=official or None,completion=official['event_date'] if official.get('event') in ['竣工验收','竣工交付','竣工','落成','建成投用'] else None,
            field_confidence=confidence,pending=pending)
        if w:
            item['osm_version']=W[w]['version']
            item['last_geometry_input']=max([date]+[N[n]['timestamp'] for n in W[w]['refs']])
            item['osm_tags']=t
        B.append(item)
        return item
    for w,obj in W.items():
        t=obj['tags']
        if 'building' not in t or t['building'] in ('construction','proposed') or w=='1114843846':continue
        p=poly(w)
        if not campus.buffer(30).covers(p.centroid):continue
        name=names.get(w,t.get('name'))
        holes=[]
        if name in ('阅江楼','揽江楼','行政楼'):
            # Interior courtyard proportions estimated from guide and aerial views.
            from shapely.affinity import scale
            for f in ([.28,.72] if name=='揽江楼' else [.5]):
                q=scale(p,.48,.21 if name=='揽江楼' else .43)
                if name=='揽江楼':
                    from shapely.affinity import translate
                    dx,dy=[(b-a)*(f-.5) for a,b in zip(pts(w)[0],pts(w)[1])]
                    q=translate(q,dx,dy)
                assert p.contains(q)
                holes.append(ring(q))
        note={'1114843838':'OSM北端含校图海洋科学实验室范围，按组合面保留','862959368':'校图学科4号楼与逸夫楼范围关系','1316302535':'邻近校图4号楼，身份需复测','862952692':'原模型误标于藕舫楼','862959362':'艺术教育中心边界','1245445293':'临江楼，北端塔楼分界与高度待核'}.get(w,'')
        item=add('W'+w,p,name,t['building'],w=w,holes=holes,note=note)
        if name=='信息科技大楼':
            item['field_confidence'].update(tower='低',podium_height='低',podium_levels='高')
            item['alias']='临江楼'
            item['podium_height_m']=24
            item['tower']=ring(Polygon([pts(w)[i] for i in (0,1,14,15)]).intersection(p))
    # Additional structures read independently on the guide, coordinates in 1000 px frame.
    for i,(name,levels,coords) in enumerate([
        ('幼儿园',3,[(253,103),(291,103),(291,111),(273,111),(273,110),(253,110)]),
        ('文园学生生活服务楼',2,[(89,155),(94,156),(93,161),(107,164),(106,170),(87,166)]),
        (None,3,[(37,203),(65,208),(64,218),(36,212)]),
        (None,4,[(152,137),(182,143),(181,151),(150,145)]),
        ('双创街区3号楼',None,[(467,323),(482,323),(481,330)]),
        ('微波实验中心',2,[(269.5,392.5),(281.5,392.5),(281.5,399),(269.5,399)]),
        ('电磁学实验中心',2,[(266,404),(277,404),(277,401),(281,401),(281,410),(266,410)]),
        ('中苑看台',1,[(270,322),(275,322),(275,385),(270,385)]),
        ('双创街区4号楼',2,[(384.8,383.2),(394.6,379.5),(397.4,386.1),(387.4,389.8)]),
        ('沁园41幢北侧附楼',2,[(398.5,366),(406,364),(408,368),(400,371)])],1):
        add('A%02d'%i,drawing(coords),name,'校图候选',levels,note='校图对应待核')
    # Radar tower west of Changwang building, next to the former water tower park.
    add('A11',Point(xy(508,144)).buffer(5,quad_segs=4),'长望塔','雷达塔',1,note='层数不适用，图示塔身与雷达罩均估算')
    for j,(u,v,l,f) in enumerate([(353,101,30,18),(390,103,30,18),(429,108,31,18),(468,115,30,18),
            (354,132,35,8),(335,152,21,9),(308,168,21,8),(335,168,21,7),(308,185,21,7),(335,185,21,7),
            (393,141,24,19),(426,141,24,19),(388,166,22,10),(423,166,34,10),(462,156,31,18),(393,189,29,10),(428,189,29,10),(465,188,31,18)]):
        coords=[(u+x*l,v+y) for x,y in [(-.5,-4),(.5,-4),(.5,3),(.35,3),(.35,5),(.21,5),(.21,3),(-.3,3),(-.3,5),(-.43,5),(-.43,3),(-.5,3)]]
        add('P%02d'%j,drawing(coords),'教师公寓' if j<12 else '人才公寓','住宅',f,note='组团、期次及楼号待核')
    # Aerial map also shows three parallel low buildings east of the library.
    for j,v in enumerate([216,228,240]):
        add('F'+str(j),drawing([(399,v),(418,v),(418,v+7),(400,v+7)]),None,'配套候选',note='官网航片 F 可辨三排屋顶，年代及用途待核').update(source='F + S2 组团判读',source_date=None)
    assert len(B)==len(shapes)
    assert all(p.is_valid for p in shapes.values())
    export(out,save,B,old,olddata,shapes)
    landscape(W,N,pts,poly,project,source,campus,boundaries,xy,save,projects)

def export(out,save,B,old,olddata,shapes):
    diff=[];missing=[]
    byid={b['id']:b for b in B}
    for i,p in old.items():
        scores=[]
        for j,q in shapes.items():
            if p.intersects(q):
                score=p.intersection(q).area/p.union(q).area
                if score>.01:scores.append((score,j))
        scores.sort(reverse=True)
        score,j=scores[0] if scores else (0,None)
        if j:byid[j].setdefault('legacy',[]).append(i)
        m=dimensions(p);n=dimensions(shapes[j]) if j else [None]*3
        row=dict(old_id=i,old_name=olddata[i]['name'],candidate=j,name=byid[j]['name'] if j else None,
                 iou=round(score,3),centre_delta_m=round(p.centroid.distance(shapes[j].centroid),2) if j else None,
                 alternatives=' '.join(k for s,k in scores[1:]),status='无相交候选' if not j else '低重合待核' if score<.25 else '空间候选')
        for field,x,y in zip(['length_m','width_m','area_m2','height_m'],m+[olddata[i]['height_m']],n+[byid[j]['height_m'] if j else None]):
            row['old_'+field]=x;row['new_'+field]=y;row['delta_'+field]=round(y-x,2) if j else None
        diff.append(row)
    for row in diff:
        j=row['candidate']
        if j and len(byid[j]['legacy'])>1:row['status']='多对一待核'
        if row['status']!='空间候选':
            missing.append(dict(id=row['old_id'],name=row['old_name'],reason=row['status'],reference=j))
    for item in B:
        if not item.get('legacy') or not item['name'] or not item['osm_way']:
            missing.append(dict(id=item['id'],name=item['name'],reason='、'.join(s for s,x in [('旧版无首选匹配',not item.get('legacy')),('未命名',not item['name']),('OSM缺失或未对应',not item['osm_way'])] if x),reference=item['source']))
    for name,reason in [('沁园42、43幢','交付报道于2026，2025年末进度待核'),('气象科技大楼、科技产业大厦、双创楼','缺少截至基准日的建成证据'),('学科实验楼一二、分析测试及工程实训中心','图中黄色区与影像现状不符，未按远期图建模'),('人才公寓三期','交付已知，单体归属待核'),('西苑观测场','OSM面疑含整个场地，未整体拉伸')]:
        missing.append(dict(id='',name=name,reason=reason,reference='references/2025.md'))
    table(out/'differences.csv',diff)
    table(out/'omissions.csv',missing)
    for item in B:
        item['field_confidence']['completion']='高' if item['completion'] else '未知'
        if item['official'] and '待核' in item['official']['scope']:
            item['field_confidence']['identity_link']='低'
        if item['id'].startswith('F'):item['level_basis']='类型估算'
    save('buildings',B)
    print('Buildings',len(B),'named',sum(bool(i['name']) for i in B),'OSM',sum(bool(i['osm_way']) for i in B))
    for i,p in shapes.items():
        for j,q in shapes.items():
            if i<j and p.intersects(q) and p.intersection(q).area>1:print(i,j,round(p.intersection(q).area))

def landscape(W,N,pts,poly,project,source,campus,boundaries,xy,save,projects):
    extent=campus.convex_hull.buffer(70,quad_segs=3)
    areas={'Ground':ring(extent)}
    for w in boundaries:areas['Campus'+w]=ring(poly(w))
    areas['Stream']=ring(LineString(pts('682188179')).buffer(3))
    for n,w in [('Lake','1114848802'),('Pond','682188172'),('Pool','682188142'),('Garden East','1057168420'),('Garden','1057168421'),('Garden West','1057178085')]:
        areas[n]=ring(poly(w))
    areas['Pond']=[xy(*p) for p in [(360,154),(367,149),(372,156),(373,184),(369,189),(359,186),(357,175)]]
    areas['Library plaza']=[xy(*p) for p in [(336,230),(393,230),(394,278),(335,282)]]
    areas['East plaza']=[xy(*p) for p in [(710,248),(740,248),(740,225),(752,225),(752,248),(781,248),(781,262),(752,262),(752,306),(740,306),(740,262),(710,262)]]
    areas['Site42']=[xy(*p) for p in [(298,397),(325,387),(328,394),(301,404)]]
    areas['Site43']=[xy(*p) for p in [(270,407),(297,397),(300,405),(273,415)]]
    areas['Canal']=[xy(*p) for p in [(765,92),(774,90),(787,191),(793,253),(799,276),(825,284),(881,307),(879,315),(820,294),(791,282),(784,260)]]
    sports=[]
    roads=[]
    for w,obj in W.items():
        t=obj['tags']
        if t.get('leisure') in ('track','pitch') and campus.covers(poly(w).centroid):
            sports.append(dict(id=w,ring=ring(poly(w)),name=t.get('name','球场'),source=source(w),track=w in ('682188471','1057165401','1057168417')))
        hw=t.get('highway')
        if not hw or hw in ('construction','proposed') or len(pts(w))<2:continue
        line=LineString(pts(w)).intersection(extent.buffer(-12))
        if line.is_empty:continue
        parts=getattr(line,'geoms',[line])
        width={'secondary':13,'tertiary':10,'primary':14,'trunk':12,'footway':2.4,'cycleway':3,'steps':2,'path':2,'residential':6}.get(hw,5)
        if t.get('tunnel')=='yes':width=25
        for i,part in enumerate(parts):
            if part.length<.1:continue
            roads.append(dict(id='R'+w+'_'+str(i),name=t.get('name',hw),width_m=width,line=list(part.coords),
                    tags=t,source=source(w),source_date=obj['timestamp'],status='OSM轴线，宽度估算' if width!=25 else 'H 通道宽度'))
    tunnel=pts('1057158536')[::-1]+pts('1057158537')[::-1][1:]+pts('1057158535')[::-1][1:]
    assert all(math.dist(p,q)>0 for p,q in zip(tunnel,tunnel[1:]))
    # Keep the OSM alignment, cut open the two approaches in all ground layers.
    centreline=LineString(tunnel)
    cut=centreline.buffer(12.5,cap_style='flat',join_style='mitre')
    terrain={}
    for name,coords in areas.items():
        surface=Polygon(coords)
        assert surface.is_valid,name
        shape=surface.difference(cut)
        terrain[name]=[dict(outer=ring(g),holes=[list(h.coords)[:-1] for h in g.interiors]) for g in getattr(shape,'geoms',[shape])]
    access=[dict(node=i,xy=project(n['xy']),tags=n['tags'],timestamp=n['timestamp']) for i,n in N.items()
            if ('entrance' in n['tags'] or 'gate' in n['tags'].get('barrier','') or '校门' in n['tags'].get('name','')) and extent.covers(Point(project(n['xy'])))]
    gates={n:xy(u,v) for n,u,v in [('东苑东门',937,203),('东苑北门',674,101),('东苑南门',809,318),('中苑南门',397,390),('中苑北门',410,100),('西苑南门',172,469),('西苑北门',159,80),('西苑西门',24,151)]}
    save('roads',roads)
    save('features',dict(boundaries=boundaries,water=['1114848802','682188142','682188172','682188179','682188162'],
        parks=['1057168420','1057168421','1057178085'],sites={'Site42':'2025施工，交付时间待核','Site43':'2025施工，交付时间待核'},
        bridges=[r['id'] for r in roads if 'bridge' in r['tags']],pedestrian=[r['id'] for r in roads if r['tags']['highway'] in ('steps','footway','path')]))
    save('environment',dict(source='OSM 13070911 outer + A 估读门位、广场、42/43工地、中苑北塘及东苑河岸',areas=areas,terrain=terrain,sports=sports,gates=gates,access=access,
        tunnel=dict(axis=tunnel,project=projects['东中苑地下通道'],note='三段 OSM 原线；纵坡、结构厚度及洞口断面位置估算')))
    print('Roads',len(roads),'sports',len(sports),'access',len(access))

