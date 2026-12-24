"""Draw historical vectors and the reconstructed layer without external map tiles."""
from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
from pyproj import Transformer
root=Path(__file__).resolve().parents[1]
def load(name):return json.loads((root/'data'/name).read_bytes())
B,E,R,G=[load('processed/'+key+'.json') for key in ('buildings','environment','roads','registration')]
osm=load('raw/osm2025.json')
fontpath='C:/Windows/Fonts/msyh.ttc'
def font(size):return ImageFont.truetype(fontpath,size)
def local(p):return [(x-y)*s for x,y,s in zip(p,G['origin'],G['m_per_degree'])]
def px(p):return (round(1400+p[0]*1.08),round(875-p[1]*1.08))
def path(points):return [px(p) for p in points]
img=Image.new('RGB',(2800,1770),'#f9f8f4')
d=ImageDraw.Draw(img)
for name,ring in E['areas'].items():
    if name=='Ground':continue
    color='#e1ebdf' if name.startswith(('Campus','Garden')) else '#add8ea'
    if 'plaza' in name or name.startswith('Site'):color='#e6e0d2'
    d.polygon(path(ring),color)
for s in E['sports']:d.polygon(path(s['ring']),'#efdccb')
for r in R:d.line(path(r['line']),'#bec6c3',max(1,int(r['width_m'])))
for item in B:
    p=path(item['footprint'])
    d.polygon(p,'#438e99' if item['osm_way'] else '#eda559')
    for hole in item['holes']:d.polygon(path(hole),'#f9f8f4')
    if 'tower' in item:d.polygon(path(item['tower']),'#10495d')
for w in osm['ways'].values():
    if 'building' not in w['tags']:continue
    p=path([local(osm['nodes'][i]['xy']) for i in w['refs']])
    if all(10<x<2790 and 180<y<1540 for x,y in p):d.line(p,'#214459',2)
for i in B:
    x,y=px(i['centre'])
    name=i['name'] or i['id'][-4:]
    d.text((x,y),name,font=font(13),anchor='mm',fill='white',stroke_width=1,stroke_fill='#234251')
d.rectangle((0,0,2800,160),'#142e41')
d.text((90,30),'南京信息工程大学   /   南京本部                                      2025.12.31     +08',font=font(45),fill='white')
d.text((90,103),'白模轮廓与历史地图     ·     正北向上     /     WGS84 局部东、北坐标     /     单位 m',font=font(24),fill='#b3d7df')
for i,(c,label) in enumerate([('#214459','历史 OSM 建筑边线（含周边）'),('#438e99','白模 · OSM 外轮廓'),('#eda559','白模 · 校图估读'),('#bec6c3','道路 · 宽度多为估算')]):
    x=90+i*530
    d.rectangle((x,1585,x+36,1615),c)
    d.text((x+50,1583),label,font=font(23),fill='#213d48')
d.rectangle((2320,1594,2536,1603),'#172739')
d.text((2428,1560),'200 m',anchor='mt',font=font(22),fill='#172739')
d.text((90,1680),'© OpenStreetMap contributors · ODbL 1.0     |     橙色建筑单体位置与名称待复核。蓝绿色填充与深色边线同源，重合只验证转换。',font=font(23),fill='#395260')
img.save(root/'renders/Overlay.png')
# Sentinel-2 TCI window, upper left edge in EPSG:32650, 10 m per pixel.
sat=Image.open(root/'data/raw/S2A_20251228.png').resize((1560,1020),Image.Resampling.NEAREST)
to_utm=Transformer.from_crs(4326,32650,always_xy=True)
def pixel(p):
    x,y=to_utm.transform(*[x/s+y for x,s,y in zip(p,G['m_per_degree'],G['origin'])])
    return ((x-659980)*.6,(3565280-y)*.6)
pair=Image.new('RGB',(1560,2240),'#142e41')
pair.paste(sat,(0,80));pair.paste(sat,(0,1160))
d=ImageDraw.Draw(pair)
for item in B:
    d.polygon([(x,1160+y) for x,y in map(pixel,item['footprint'])],outline='#5affef' if item['osm_way'] else '#ffb041',width=2)
for name,p in E['areas'].items():
    if name.startswith('Campus'):d.polygon([(x,1160+y) for x,y in map(pixel,p)],outline='white',width=2)
for y,label in [(18,'Sentinel-2A   /   2025.12.28     ·     南京本部     ·     10 m 像元，仅供组团核对'),(1108,'2025.12.31   /   白模外轮廓     ·     青色 OSM     /     橙色估读     /     白色校园外界'),(2185,'Contains modified Copernicus Sentinel data (2025)    •    © OpenStreetMap contributors / ODbL')]:
    d.text((38,y),label,font=font(27),fill='white')
pair.save(root/'renders/Satellite.png')
