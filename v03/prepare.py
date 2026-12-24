"""V0.3 local metre database. Never mutate V0.2 inputs."""
from inspect_plan import *
from shapely import Polygon,LineString,Point,union_all,get_parts,affinity
from shapely.ops import nearest_points
from copy import deepcopy
import csv
out=root/'data';out.mkdir(exist_ok=True)
def write(file,v):
 (out/(file+'.json')).write_text(json.dumps(v,ensure_ascii=False,indent=1),encoding='utf8')
def table(file,header,rows):
 with (out/(file+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
def xy(u,v):return np.linalg.solve(M[:2].T,np.array([u,v])-M[2]).round(3).tolist()
def trace(*ps):return [xy(*p) for p in ps]
def ring(g):return [list(p) for p in list(g.coords)[:-1]]
def holes(g):return [ring(r) for r in g.interiors]
def patches(g):
 return [dict(outer=ring(p.exterior),holes=holes(p)) for p in get_parts(g) if p.geom_type=='Polygon' and p.area>.01]
def face(b):return Polygon(b['footprint'],b['holes'])
def block(x,y,w,d,a=8):
 return affinity.rotate(Polygon(trace((x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2))),a)
def setshape(b,g):
 assert g.is_valid and g.geom_type=='Polygon'
 pts=ring(g.minimum_rotated_rectangle.exterior)
 a,v=max(zip(pts,pts[1:]+pts[:1]),key=lambda t:math.dist(*t))
 b.update(footprint=ring(g.exterior),holes=holes(g),centre=list(g.centroid.coords[0]),footprint_m2=round(g.area,2),length_m=round(math.dist(a,v),2),width_m=round(g.minimum_rotated_rectangle.area/math.dist(a,v),2),angle_deg=round(math.degrees(math.atan2(v[1]-a[1],v[0]-a[0]))%180,3))
 b['field_confidence'].update(footprint='低',dimensions='低')
 b['source']+=' + M03 图面估读'
old=deepcopy(B)
links=list(csv.DictReader((root/'links.csv').open(encoding='utf-8-sig')))
assert [b['id'] for b in B]==[r['id'] for r in links[:-3]]
review={112:'官网空地，旧占位待核',113:'文园旁绿地，待核',118:'与门诊部重叠，档案保留，待核同址关系',136:'官网为绿化和车道，未核实建成',137:'官网未见独立屋面，待核'}
# Separate the two identifiable masses of the old swimming hall complex at its neck.
p=B[80]['footprint']
for j,k,name,g,levels in [(1,80,'海洋科学实验楼',Polygon(p[:5]+[p[10]]+p[11:]),3),(2,141,'第八栋宿舍',block(678,387,39,11),4),(3,96,'1960街区 B栋候选',block(738,503,16,17,0).intersection(face(old[96])),2)]:
 b=deepcopy(B[k]);B.append(b)
 b.update(id=f'N0{j}',name=name,source='M03 + '+B[k]['source'],official=None,completion=None,levels_est=levels,height_m=levels*3.6+.6,level_basis='斜视估算',basis='类型估算',confidence='低',status='组团分栋' if j in [1,3] else '补建估算',pending=['独立边界、层高、竣工日期','2025在用名称'])
 setshape(b,g)
setshape(B[80],Polygon(p[4:11]))
setshape(B[114],Polygon(trace((749,522),(770,518),(770,532))))
setshape(B[96],Polygon(trace((711,463),(722,459),(722,515),(710,520))))
B[96].update(name='1960街区 A栋候选',levels_est=2,height_m=8.6,basis='街区估算',level_basis='官网判读')
B[94].update(name='1960街区 C/D 组团',levels_est=2,height_m=8.6,basis='街区估算',level_basis='官网判读')
setshape(B[98],Polygon(trace((712,549),(739,549),(739,555),(748,555),(748,553),(772,553),(772,566),(740,566),(740,561),(712,561))))

# Garden studios occupy only the western and central roofs of the OSM envelope.
studios=union_all([block(375,618,15,47),block(394,598,22,14),block(397,618,22,14),block(400,635,22,11),block(384,618,10,39)])
setshape(B[45],studios)
B[45]['design_parts']=[ring(g.exterior) for g in [block(375,618,15,47),block(394,598,22,14),block(397,618,22,14),block(400,635,22,11)]]
B[45].update(levels_est=2,height_m=8.6,basis='展馆斜视估读',level_basis='斜视估读')

# Roof centres read in cropped plan pixels, not label coordinates.
for i,args in enumerate([(516,195,48,15),(576,190,48,15),(637,186,37,15,3),(696,191,43,15,0),(520,239,52,11),(499,279,30,12),(456,307,30,12),(502,302,31,13),(461,335,30,12),(506,327,31,13),(586,245,39,12),(639,238,39,12),(586,288,37,13),(639,280,52,13),(701,255,44,15),None,None,(712,305,47,15)],121):
 if args:setshape(B[i],block(*args))

setshape(B[116],block(456,698,19,10))
B[93].update(name='综合门诊部',levels_est=2,height_m=8.6,basis='附楼估算',level_basis='门诊通告含205室，层数待核')
B[93]['source']+=' + HQ2023'
B[82]['name']='临江楼（信息科技大楼）'
B[80]['name']='水云方（游泳馆）'
for i in [28,99,100,101,102,103,106,107,108,109,*range(121,136),138,139,140,141]:
 B[i]['name']=links[i]['label']
 if i in [106,107,108,109] or i>=121:B[i]['field_confidence']['name']='低'
B[95]['name']='气象谷5号楼（美食城）'
B[28].update(levels_est=6,height_m=20.2,basis='同排宿舍估高',level_basis='邻栋类比')
for i in (106,107):
 B[i].update(levels_est=6,height_m=20.2,basis='公寓类比',level_basis='官网斜视估算')
pilot=json.loads((root.parent/'pilot/solids.json').read_bytes())
for b,r in zip(B,links):
 assert b['id']==r['id']
 b['map']=r
for i,b in enumerate(B):
 b['index']=i;b['active']=i not in review
 b['review']=review.get(i,'')
 b['class']='A' if i in (0,1,2,3,5,25,32,71,75,82,120) else ('C' if (b['levels_est']<3 and b['footprint_m2']<900) or b['footprint_m2']<180 or i==117 else 'B')
 b['design']={0:'双段拱顶体育馆',1:'双翼雷达楼',2:'双院教学翼',3:'柱列大阶梯',5:'双院女儿墙',25:'凹口门廊',32:'四角坡顶',71:'低跨门厅',75:'院落条窗',82:'塔裙退台',120:'收分塔身雷达罩',80:'泳馆采光带',117:'分级看台',45:'艺术组团'}.get(i,'坡屋面' if (b['kind']=='dormitory' or i in [28,139,140,141,143]) and i!=90 else '上人屋面' if b['class']=='B' else '低层附房')
 b['pending']+=['M03 版本日期与2025名称','屋面、入口及构件尺寸估算']
 if b['map']['poi']:
    b['map']['offset_m']=round(math.dist(b['centre'],xy(float(links[i]['label_px_x']),float(links[i]['label_px_y']))),2)
 if i>=142:b['source_date']=None
 b['wgs84']=[round(c+d/m,8) for c,d,m in zip([118.711,32.205],b['centre'],[94282.29429379622,110890.40322632542])]
 if i in (28,93,94,96,106,107,142,143,144,45):
    b['field_confidence'].update(levels='低',height='低')
 if i>=142:
    b['source_date']=None;b['field_confidence'].update(name='低',identity_link='低')
    b.pop('legacy',None)
 b['model_source']='M03 | 2026-12-24 读取，用于形态 | '+b['source']
 b['field_confidence']['detail']='低'
active=[b for b in B if b['active']]
def checks(data,roads):
 overlap=[];hits=[]
 for j,b in enumerate(data):
    g=face(b)
    for a in data[:j]:
        area=g.intersection(face(a)).area
        if area>.01:overlap.append([a['id'],b['id'],round(area,2)])
    for r in roads:
        l=LineString(r['line'])
        if l.distance(g)>r['width_m']/2:continue
        area=l.buffer(r['width_m']/2,cap_style='flat',join_style='mitre').intersection(g).area
        if area>.01:hits.append([b['id'],r['id'],round(l.intersection(g).length,2),round(area,2)])
 return overlap,hits
before=checks(old,R)
def network():
 groups=[{i} for i in range(len(R))]
 lines=[LineString(r['line']) for r in R]
 for i,l in enumerate(lines):
    for j in range(i):
        if l.distance(lines[j])<.005 and groups[i]!=groups[j]:
            u=groups[i]|groups[j]
            for k in u:groups[k]=u
 return sorted({tuple(sorted(g)) for g in groups},key=len,reverse=True)
print('network',list(map(len,network())))
for k,(a,b) in enumerate([('682188153','682188372'),('1057168423','971606044')]):
 ra,rb=[next(r for r in R if r['id']=='R'+i+'_0') for i in (a,b)]
 path=nearest_points(LineString(ra['line']),LineString(rb['line']))
 R.append(dict(id=f'J{k}',name='场边连接' if not k else '桥头连接',width_m=min(ra['width_m'],rb['width_m']),line=[list(p.coords[0]) for p in path],tags={'highway':'link'},source='A/M03 断口推断 '+a+' '+b,source_date=None,status='估算连接，待核'))
print('V0.2 overlaps',before[0],'road contacts',len(before[1]))
print('network',list(map(len,network())))
print('road conflicts',[(h[0],h[1],h[2]) for h in before[1] if h[2]])

access=next(r for r in R if r['id']=='R1316305737_0')
access['historical_line']=access['line']
access['line']=[access['line'][0],*trace((721,519),(749,515),(770,514)),access['line'][-1]]
access.update(status='M03 三角楼北侧巷道判读，待核',source=access['source']+' + M03')
lane=next(r for r in R if r['id']=='R971602102_0')
lane['historical_line']=lane['line']
lane['line']=lane['line'][:13]+trace((669,254),(673,258),(676,285),(673,292),(660,295))+lane['line'][19:]
lane['status']='M03 东侧通道估读，2022轴线与18栋冲突，通行待核'
lane['source']+=' + M03'
after=checks(active,R)
land=union_all([face(b) for b in active])
for r in R:
 if r['tags'].get('tunnel'):continue
 corridor=LineString(r['line']).buffer(r['width_m']/2,cap_style='flat',join_style='mitre')
 if corridor.distance(land)<.45:
    g=corridor.difference(land.buffer(.36,join_style='mitre'))
    r['surface']=patches(g)
    r['removed_m2']=round(corridor.area-g.area,2)
    assert not g.intersects(land) and len(r['surface'])==1,r['id']
print('residual',after[0],[h for h in after[1] if h[2]],list(map(len,network())))
A=E['areas']
# Check the named facilities against M03; original site polygons and tunnel cut retained.
def area(name,p):
 A[name]=p
 E['terrain'][name]=patches(Polygon(p))
area('Pond',trace((530,286),(535,273),(541,269),(548,270),(554,277),(558,298),(561,324),(556,329),(539,327),(535,319)))
area('Canal',trace((1165,78),(1179,74),(1226,247),(1251,339),(1258,353),(1270,362),(1432,411),(1428,425),(1263,375),(1249,368),(1241,350),(1211,251)))
area('Gym plaza',trace((1299,189),(1333,184),(1339,239),(1306,242)))
area('West plaza',trace((229,714),(275,699),(281,714),(239,732)))
area('East parking plaza',trace((1388,276),(1425,270),(1433,314),(1395,321)))
area('Observatory',trace((289,230),(350,220),(364,303),(300,313)))
# Surface-only pedestrian links, not a routing graph.
stage=Point(xy(343,481)).buffer(17,quad_segs=12)
walks=[stage,Point(xy(1173,347)).buffer(19,quad_segs=12),
       Point(xy(567,410)).buffer(64,quad_segs=24).boundary.buffer(1.8)]
for pts in [[(290,461),(302,450),(313,449),(326,461),(343,481),(365,475),(376,471)],
            [(343,481),(339,451),(335,428),(327,415),(314,412),(301,423)],
            [(338,446),(349,415),(372,388),(388,375)],
            [(517,417),(616,405),(631,425),(658,436),(667,431),(689,433)],
            [(569,419),(575,466),(580,480)],[(553,361),(559,385)],
            [(1173,347),(1182,419)],[(1173,347),(1166,300)],[(1238,337),(1268,365),(1428,412)]]:
    walks.append(LineString(trace(*pts)).buffer(1.7))
walk=union_all(walks).difference(land.buffer(.3))
A['Footways plaza']=ring(stage.exterior)
E['terrain']['Footways plaza']=patches(walk)
E['landmarks']={'天鹅湖音乐台':xy(343,481),'东苑校训广场':xy(1173,347),'图书馆前广场':xy(574,456)}
E['gates']['中苑南门']=xy(722,604)
E['gates']['东苑东南人行门']=xy(1430,430)
E['source']+=' + M03 北塘、东河道、广场、停车、观测场、门位估读'
for s in E['sports']:
 if s['id']=='1057165401':
    s['grass_patches']=patches(Polygon(s['ring']).difference(land.buffer(.1)))
 if s['id'] in ['1057165400','1245982405','1245982406','478389350']:
    s['grid']={'1057165400':[5,2],'1245982405':[1,5],'1245982406':[3,3],'478389350':[4,4]}[s['id']]
E['sports'][8].update(name='西苑场地（用途待核）',status='历史 OSM 有面，后期地图绿化，2025用途待核')
E['sports'][9]['name']='东苑足球场'
# Long court south of west basketball complex shows tennis markings in F and M03.
for j,name in [(6,'西苑排球场'),(7,'西苑网球场')]:
 s=E['sports'][j];s['v02_name']=s['name'];s['name']=name;s['status']='据M03及F球场划线交换用途，保留原面和OSM标识，2025分区待核'
for b in B:
 i=b['index'];g=face(b)
 b['edit']=b['review'] or ('新增分栋' if i>=142 else ('轮廓重读或拆分' if not g.equals(face(old[i])) else '保留外轮廓')+' / '+b['design'])
 b['confidence_link']='待核' if not b['map']['poi'] or i in [4,47,79,92,94,96,111,144] else '图面候选' if b['map']['offset_m']>35 or i>=95 else '名称及位置支持'
 if not b['name']:b['name']='待定 '+b['id']
 # roof attachment at an interior point for concave or courtyard buildings
 core=face(b).representative_point()
 b['core']=[*core.coords[0],min(3,core.distance(g.boundary)*.65)]
 b['model_ground']=patches(g)
 for cfg in pilot.values():
    if b['id']!=cfg['id']:continue
    rings=[Polygon(t['rings'][0],t['rings'][1:]) for t in cfg['parts'] if t['z']==0]
    body=affinity.translate(affinity.rotate(union_all(rings),cfg['angle'],origin=(0,0)),*cfg['centre'])
    b['model_ground']=patches(body)
    b['pilot']=cfg['metrics']
 b['model_ground_m2']=round(sum(Polygon(r['outer'],r['holes']).area for r in b['model_ground']),2)
 b['delta']={} if i>=142 else dict(shift_m=round(math.dist(b['centre'],old[i]['centre']),2),iou=round(face(old[i]).intersection(g).area/face(old[i]).union(g).area,3),**{k:round(b[k]-old[i][k],3) for k in ['length_m','width_m','footprint_m2','levels_est','height_m']})
assert not after[0] and not any(h[2] for h in after[1])
assert len({b['id'] for b in B})==len(B)
table('match','ID 苑 等级 名称 旧名称 地图POI 地图文字 标签投影距离米 关联 判断',[(b['id'],b['zone'],b['class'],b['name'],old[i]['name'] if i<len(old) else '',b['map']['poi'],b['map']['label'],b['map'].get('offset_m'),b['confidence_link'],b['edit']) for i,b in enumerate(B)])
table('differences','ID 名称 在场 东 北 方位 长 宽 占地 楼层 主高 平移 IoU 长差 宽差 占地差 层差 高差 来源',[(b['id'],b['name'],b['active'],*b['centre'],b['angle_deg'],b['length_m'],b['width_m'],b['footprint_m2'],b['levels_est'],b['height_m'],*[b['delta'].get(k) for k in ('shift_m','iou','length_m','width_m','footprint_m2','levels_est','height_m')],b['model_source']) for b in B])
table('review','ID 名称 分类 说明',[(b['id'],b['name'],b['confidence_link'],b['edit']) for b in B if b['confidence_link']!='名称及位置支持' or not b['active'] or b['index']>=142]+[('526/527','沁园42/43','排除成品','仅施工场地'),('54/55','长望街区','缺失待核','校图南侧组团分栋及2025状态不明'),('8','南气宾馆餐饮部','待核','可能对应科创2号楼'),('279','教师公寓新8幢','待核','无法区分独立楼体与同址标签'),('464–470','毓园','范围外','分离组团')])
table('road_contacts','阶段 建筑 道路 轴线相交米 估宽相交平方米',[(stage,*h) for stage,c in [('V02',before),('V03裁宽前',after)] for h in c[1]])
err=[math.dist(pix(by[k]['centre']),pt)/.708 for k,pt in ties.items()]
write('quality',dict(matrix=M.tolist(),ties=ties,fit_rmse_m=float(np.mean(np.square(err))**.5),active=len(active),linked=sum(bool(b['map']['poi']) for b in active),before_overlap=before[0],after_overlap=after[0],remaining_axes=[h for h in after[1] if h[2]],roads_clipped=sum('surface' in r for r in R),components=[[R[i]['id'] for i in g] for g in network()]))
write('buildings',B);write('roads',R);write('environment',E)
