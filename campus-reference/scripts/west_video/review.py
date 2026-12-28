"""Assemble a private, file:// review in the ignored working folder."""
from pathlib import Path
import json
from shapely import Polygon,union_all,box,set_precision,get_parts
from PIL import Image,ImageDraw
b=Path('.work/vref')
track=json.loads(Path('data/reconstruction/west_video/track.json').read_bytes())
s=3
image=Image.new('RGB',(640*s,630*s),'#e7eddf')
draw=ImageDraw.Draw(image)
for name,points in reversed(list(json.loads((b/'plan_layers.json').read_bytes()).items())):
    shapes=[Polygon(row) for row in points]
    shapes=[p if p.is_valid else p.buffer(0)for p in shapes if p.area>.03]
    union=union_all(shapes,grid_size=.016)&box(-1050,-320,-410,310)
    def line(r):return [((x+1050)*s,(y+320)*s)for x,y in r.coords]
    for p in get_parts(union):
        if p.geom_type!='Polygon':continue
        c={'roof':'#b3bfb8','water':'#add4dd','sport':'#bbd4b2','paving':'#fffef8'}[name]
        draw.polygon(line(p.exterior),c,outline='#98aaa2' if name=='roof' else c)
        for hole in p.interiors:draw.polygon(line(hole),'#e7eddf')
image.save(b/'review-map.png')
r=[]
for v in track:
    x,z,y,a,p,k=v['pose']
    r.append([v['name'][6:],x,y,z,a,p,k])
html=Path(__file__).with_name('review.html').read_text(encoding='utf-8-sig')
script='section-view.js'
(b/script).write_bytes(Path(__file__).with_name(script).read_bytes())
if not (b/'sections.js').is_file():
    (b/'sections.js').write_text('const cuts=null;',encoding='utf8')
if not (b/'support.js').is_file():
    (b/'support.js').write_text('const supports=null;',encoding='utf8')
(b/'review.html').write_text(html.replace('__DATA__',json.dumps(r,ensure_ascii=False,separators=(',',':'))),encoding='utf8')
print(len(r),'local stations',b/'review.html')

