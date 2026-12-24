"""West plan tracings. No nearest-road inference."""
from align052 import *
from shapely import box,set_precision
import random
def clean(g):
 return set_precision(g,.01).simplify(.018)
def poly(g):return union_all([Polygon(a['ring'],a['holes']) for a in g])
base=read(OUT/'features.json')['features']
fs={f['id']:f for f in base}
blocks=union_all([outline(b)for b in B if b['active']])
sports=union_all([Polygon(s['ring']) for s in E['sports']])
lanes=union_all([LineString(r['line']).buffer(r['width_m']/2,cap_style='flat',join_style='mitre') for r in R])
lake=Polygon(E['areas']['Lake'])
plazas=union_all([poly(f['parts'])for f in base if f['type']=='patch' and not f['id'].startswith(('PATH','KERB','COURT'))])
# Manually interpreted alleys, entrances to connector bays, comb paths and edge lanes.
# Coordinates in flat1 image before wall/junction correction.
trace=[]
def stroke(name,width,*points):
 trace.append(dict(label=name,width=width,px=points,line=[world(p)for p in points]))
stroke('1/2',5,(-100,1107),(64,1084),(188,1071),(399,1046))
stroke('1/19',3.6,(31,1205),(164,1175),(179,1164),(201,1161),(384,1109))
stroke('2/3/4',5,(151,806),(161,922),(183,1044),(200,1166))
stroke('3/4',6,(158,961),(238,948),(372,921),(462,915),(622,892),(715,884),(884,865))
stroke('5/6',4,(392,940),(451,933),(587,912),(618,907))
stroke('6/7',6.4,(353,809),(432,799),(576,782),(626,780),(704,769),(856,748))
stroke('7 东',3,(585,781),(573,722),(610,715))
stroke('8/9',4.2,(620,902),(714,899),(842,873),(873,870))
stroke('10 西',3,(672,770),(666,711),(696,646))
stroke('4 西绿地边',2.8,(166,952),(127,984),(45,980),(-72,1004))
stroke('11 门前',4,(225,546),(436,554),(447,549),(448,425),(578,426))
stroke('11/12 西支路',3.4,(213,361),(362,394),(382,418),(402,422),(457,422))
stroke('12/15',4.7,(352,265),(423,273),(592,285),(782,294),(803,286),(803,126),(782,121))
stroke('13/14',4.6,(612,161),(664,165),(795,174))
stroke('15/16',4.6,(44,125),(192,137),(360,145),(544,156),(616,159))
stroke('16/17',3.7,(353,36),(362,94),(362,145),(386,151),(383,265),(370,391))
stroke('17 西',4,(94,28),(91,124),(106,154),(103,242),(-92,232))
stroke('20/21 东',4.6,(385,146),(375,247),(361,290),(348,384))
stroke('20 南',3.6,(-106,333),(71,350),(225,369),(363,394))
stroke('18 东',4,(586,489),(814,494),(836,500),(853,632))
stroke('18 南',3.2,(572,583),(762,584),(848,582))
stroke('文园北场东侧',3,(440,530),(438,444),(454,421))
for y0,y1,xs in [(102,142,[158,220,282,319,371]),(117,155,[451,474,496,523,545]),(244,276,[464,482,499,516,533,550,567])]:
 for x in xs:stroke('楼前花池间小径',1.55,(x,y0),(x-1,y1))
def road(label,w,*points):
 trace.append(dict(label=label,width=w,line=points))
# Anchor the ends at visible junctions. Include tracks outside the flat1 crop.
road('西侧林地横路',4.3,(-1014,-92),(-991,-91),(-940,-85),(-919,-84))
road('1 栋南侧',3,(-1003,-130),(-965,-123),(-929,-120),(-888,-112),(-836,-92))
road('西组团纵路',4,(-936,6),(-930,-48),(-925,-85),(-921,-116))
road('正气路北支',4.3,(-861,78),(-858,102),(-857,118),(-855,119),(-844,120),(-846,151))
road('11 栋西侧',3.5,(-923,84),(-918,126),(-913,160),(-914,167))
road('新食堂后场',4.4,(-1009,174),(-981,173),(-925,168),(-870,162),(-862,164))
road('新食堂西侧',4,(-999,93),(-992,143),(-992,174))
road('老食堂西侧',6,(-1013,94),(-1014,52),(-1015,13))
road('老食堂绿地弧径',2.6,(-931,12),(-914,42),(-905,48),(-899,62),(-894,82))
road('老食堂绿地南支',2.5,(-922,4),(-908,23),(-895,34),(-872,38),(-857,47))
road('老食堂绿地东支',2.3,(-914,42),(-895,34),(-885,18),(-859,14))
road('老食堂绿地中支',2.5,(-933,40),(-916,47),(-889,58),(-861,71))
road('北区纵巷',3.9,(-854,163),(-850,205),(-848,249),(-850,285))
road('北区东巷',3.8,(-779,202),(-763,202),(-699,199),(-695,216),(-697,277))
road('北区西侧',3.6,(-992,245),(-969,244),(-967,258),(-966,280),(-954,287))
road('东侧楼前',3,(-787,94),(-690,92),(-691,122),(-696,122))
road('揽江楼北横道',6.4,(-808,-490),(-777,-471),(-747,-444))
road('滨江楼东引道',4.6,(-664,-415),(-630,-391))
road('南门东侧路',4.2,(-629,-466),(-599,-440))
road('滨江楼北引道',7,(-734,-308),(-722,-330),(-711,-349))
road('球场南缘',4,(-873,-377),(-792,-334))
road('球场东缘',3,(-792,-334),(-803,-287),(-829,-221),(-845,-185),(-870,-123))
# End-bay footways visible beside the projecting stair cores.
road('5–7 西端',3.4,(-833,33),(-830,18),(-833,5),(-826,-12),(-825,-39))
road('8–10 西端',3.3,(-746,43),(-743,32),(-744,14),(-742,-1),(-741,-28))
road('3、4、19 西端',3.5,(-921,-18),(-917,-40),(-917,-66),(-909,-94))
road('1、2 东端',3.4,(-949,-69),(-946,-93),(-945,-102))
road('12 栋南端庭院',4,(-848,154),(-828,153),(-814,153),(-786,151))
road('12 栋楼前',3,(-823,154),(-823,171))
road('11 栋东侧雨棚',4,(-853,152),(-841,151),(-839,132),(-844,120))
road('13 栋前',3.2,(-758,203),(-753,216))
road('6 栋东端',2.6,(-792,-7),(-792,21))
road('9 栋东端',2.6,(-708,4),(-709,30))
road('球场东缘转角',3.4,(-841,-196),(-823,-203),(-804,-201))
road('12 西端与 11 东端',3.8,(-854,142),(-854,153),(-845,155),(-845,168),(-840,173))
road('18 栋南铺地',3,(-738,92),(-738,103))
road('17 西侧',3.1,(-953,259),(-954,281),(-932,280))
# Keep two building IDs; endpoints embedded in their respective masonry.
links=[]
def join(a,b,w,h,*points):
 line=LineString(points)
 g=line.buffer(w/2,cap_style='flat',join_style='mitre')
 for i in (a,b):assert g.intersection(outline(dorm[i])).area>.05,(a,b,i)
 links.append(dict(id=f'WY{a}-{b}',buildings=[dorm[i]['id']for i in (a,b)],axis=points,width=w,
    deck_z=3.64,roof_z=h,levels_est=2,shape=patches(g),evidence='U052 P510 MAP' if a==11 else 'MAP',status='estimated'))
join(11,12,6.8,7.65,(-855,141),(-854,153),(-850,154),(-849,166),(-843,166),(-841,175))
join(1,2,5,6.85,(-947,-97),(-950,-67))
join(19,3,5.6,6.9,(-910,-96),(-908,-61))
join(3,4,5.4,6.9,(-910,-51),(-914,-20))
join(5,6,5.6,7.1,(-824,-42),(-827,-12))
join(6,7,5.6,7.1,(-829,4),(-833,35))
join(8,9,5.6,7.1,(-741,-31),(-742,0))
join(9,10,5.6,7.1,(-744,12),(-745,45))
join(13,14,5.5,7.0,(-757,228),(-753,262))
join(15,16,5.8,7.0,(-790,230),(-789,260))
join(16,17,5.2,7.1,(-835,267),(-869,270))

campus=Polygon(E['areas']['Campus93553391'])
area=Polygon([(-1039,324),(-677,324),(-659,70),(-649,-190),(-603,-250),(-551,-458),(-580,-559),(-733,-637),(-1038,-112)])
border=campus.intersection(area)
# Lawn masks for the library of mapped crowns. Leave manual WY fixtures intact.
reserve=union_all([blocks.buffer(.1),sports.buffer(.065),lake,plazas.buffer(-.08),box(-917,83,-869,98)])
paths=union_all([LineString(t['line']).buffer(t['width']/2,quad_segs=3) for t in trace])
# Broad paved forecourts evident in the plan.
pads=[[(448,373),(524,376),(524,414),(450,411)],[(382,520),(435,521),(432,596),(383,590)],[(78,160),(106,159),(98,226),(76,226)],[(601,112),(661,113),(658,196),(601,191)]]
paths=union_all([paths]+[Polygon([world(p)for p in r])for r in pads])
# Exclude pier bases from the hardstanding, mirroring the support sections in delta052.
piers=[]
for l in links:
 pts=np.asarray(l['axis'],float)
 for a,b in [(pts[0],pts[1]),(pts[-1],pts[-2])]:
    t=(b-a)/np.linalg.norm(b-a)
    for s in (-1,1):
        p=a+np.array([t[1],-t[0]])*s*(l['width']/2-.36)
        piers.append(LineString([p,p+t*3.55]).buffer(.29,cap_style='square'))
for y in (156,164):piers.append(box(-847.13,y-.36,-846.57,y+.36))
piers.append(box(-847.03,155.9,-846.57,164.1))
paths=paths.difference(union_all(piers))
paths=clean(paths.intersection(border).difference(reserve).difference(lanes.buffer(-.16)))
connected=union_all([lanes,plazas,paths])
keep=union_all([g for g in get_parts(connected) if g.intersection(lanes).area>1])
paths=clean(union_all([g for g in get_parts(paths)if g.area>2 and g.intersection(keep).area>1]))
def cutbacks():
 result={}
 for f in base:
    k=f['id']
    if k.startswith(('PATH','KERB')):
        old=poly(f['parts'])
        if old.intersects(paths):
            result[k]=patches(clean(old.difference(paths.buffer(.14 if k.startswith('KERB')else .01))))
 return result
def pavement(g):
 from shapely import constrained_delaunay_triangles
 result=[]
 for part in get_parts(g):
    if part.area<.03:continue
    rec=patches(part)[0]
    verts=[tuple(p)for r in [rec['ring'],*rec['holes']]for p in r]
    ids={p:i for i,p in enumerate(verts)}
    rec['triangles']=[[ids[p]for p in list(t.exterior.coords)[:3]] for t in get_parts(constrained_delaunay_triangles(part))]
    result.append(rec)
 return result
# Crossings seen on the plan; chainage fixed to visible junctions, no lateral road shifts.
crossings=[]
for k,p in [('R971606043_0',(-913,82)),('R971606043_0',(-849,78)),('R971606043_0',(-768,74)),('R971606043_0',(-696,71)),('R682188149_0',(-859,56)),('R971602091_0',(-930,75)),('R971606036_0',(-708,-294)),('R682188144_0',(-677,-298)),('R682188164_0',(-791,-359))]:
 idx,r=next((i,r)for i,r in enumerate(R)if r['id']==k)
 line=LineString(r['line']);t=line.project(Point(p));a,b=line.interpolate(t-1),line.interpolate(t+1)
 crossings.append(dict(road=k,xy=list(line.interpolate(t).coords[0]),heading=math.degrees(math.atan2(b.y-a.y,b.x-a.x)),top=.018+r['width_m']*.002+idx*.00014+.006))
def write():
 save_json(D/'manual.json',dict(id='U052',period='2024–2025',buildings=links[0]['buildings'],confirmed='11 与 12 栋有建筑连接',unconfirmed='层数、位置、通行净空和尺寸',preserve=['1316148870',*links[0]['buildings']]))
 save_json(D/'alignment.json',dict(north=north,south=south,centres=centres,corners=corners,source='MAP flat1 2360x1380',projection='plan px -> local metres'))
 save_json(D/'roads.json',dict(status='estimated',source='MAP P475 P510',traces=trace,crossings=crossings,pads_px=pads,polygons=pavement(paths),z=.062,trim=cutbacks()))
 save_json(D/'links.json',dict(links=links,old=dict(id='OLD-EXT',origin=xy(B[81]['centre'],angle(B[81]),14,-27.6),heading=angle(B[81])+90,levels_est=[1,3],count=48,rise=.169,tread=.304,width=3.35,z=.07,source='P206 MAP FOODOLD24',status='estimated')))
 print('roads',len(trace),round(paths.area),'links',len(links),'distances',[(n,round(outline(b).distance(paths),1))for n,b in dorm.items()])
if __name__=='__main__':write()
