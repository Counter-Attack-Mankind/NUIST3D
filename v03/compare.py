"""Create comparison sheets from browser captures and Blender renders.
Without local map captures the public V02/V03 sheets can still be built.
"""
from inspect_plan import *
from shapely import Polygon,union_all,make_valid,get_parts
from playwright.sync_api import sync_playwright
import sys
out=root/'renders';local=root/'local';dest=out/'changes';dest.mkdir(exist_ok=True)
def data(name):return json.loads((root/'data'/f'{name}.json').read_bytes())
records=data('buildings')
ground=json.loads((local/'ground.json').read_bytes())
meshes=data('mesh')['meshes']
env=data('environment')
cases=[(b['id'],b['name'],b) for b in records if b['class']=='A']
cases.extend((k,k,None) for k in ['东苑东门','中苑南门','西苑南门'])
has_map=(local/'aerial.png').exists() and (local/'plan.png').exists()
css="""<meta charset="UTF-8"><style>
body{margin:0;background:#eff2f1;font:16px 'Microsoft YaHei',sans-serif;color:#193640}
main{padding:26px 32px}header,footer{display:flex;justify-content:space-between;align-items:center}
header{margin-bottom:22px}small{font-size:14px;letter-spacing:1px;color:#366565}
b{font-size:25px}section{display:grid;gap:10px}figure{margin:0;background:#fff;min-width:0}
figcaption{padding:8px 14px;border-left:5px solid #309286;line-height:22px}
img,svg{width:100%;display:block}footer{font-size:14px;margin-top:18px;color:#436469}
</style>"""
def card(cap,src,old=False):
 return f'<figure><figcaption style="border-color:{"#adc1c2" if old else "#218879"}">{cap}</figcaption>{src}</figure>'
def picture(f):return f'<img src="{f}.png">'
def crop(x,y,w,h):
 return f'<svg viewBox="0 0 {w} {h}"><image href="aerial.png" x="{w/2-x}" y="{h/2-y}" width="3080" height="1660"/></svg>'
def sheet(file,w,n,heading,note,content,foot):
 src=css+f'<main><header><b>{heading}</b><small>{note}</small></header><section style="grid-template-columns:repeat({n},1fr)">{content}</section><footer><span>{foot}</span><span>NUIST3D　/　V0.3　 ·　© OpenStreetMap contributors</span></footer></main>'
 page.set_viewport_size(dict(width=w,height=700))
 path=local/'board.html';path.write_text(src,encoding='utf8')
 page.goto(path.as_uri(),wait_until='load')
 page.evaluate('document.fonts.ready')
 page.locator('main').screenshot(path=str(file)+'.png')
def plan():
 svg='<svg viewBox="0 0 1570 890"><image href="plan.png" x="-300" y="-300" width="2360" height="1380" opacity=".72"/>'
 def pts(r):return ' '.join('%.2f,%.2f'%tuple([x,y,1]@M) for x,y in r)
 for r in data('roads'):
    svg+=f'<polyline points="{pts(r["line"])}" fill="none" stroke="#245194" stroke-width=".9"/>'
 for b in records:
    k=b['id']
    if k in ground:
        for p in get_parts(union_all([make_valid(Polygon(r)) for r in ground[k]])):
            if p.geom_type!='Polygon':continue
            path=''.join(f'M {pts(v.coords)} Z ' for v in [p.exterior,*p.interiors])
            color='#bb3c00' if b['class']=='A' else '#016262'
            svg+=f'<path d="{path}" fill="{color}" fill-rule="evenodd" fill-opacity=".21" stroke="{color}" stroke-width="1.3"/>'
    else:svg+=f'<polygon points="{pts(b["footprint"])}" fill="none" stroke="#c10265" stroke-dasharray="3 2" stroke-width="1.8"/>'
 sheet(local/'PlanOverlay',2420,1,'全校接地轮廓　/　官网二维图','橙　A级　　青　其余单体　　蓝　道路轴线　　红虚线　待核体块',svg+'</svg>','底图 map.nuist.edu.cn　·　17 点仿射拟合，非测绘成果')
with sync_playwright() as pw:
 browser=pw.chromium.launch(channel='chrome',headless=True)
 page=browser.new_page()
 if has_map:
    plan()
    for key,name,u,v,w,h in [('West','西苑',480,575,880,760),('Central','中苑',1390,738,1140,740),('East','东苑',2320,1100,1050,750)]:
        sheet(local/('Compare'+key),w*2+74,2,name+'　/　斜视配准','近似方位 45°　俯角 34.47°',card('官网斜视图',crop(u,v,w,h))+card('Blender　·　2025 复原',picture('../renders/Map'+key)),'map.nuist.edu.cn　·　固定视角示意，非同年实测')
 for k,name,b in cases:
    z=meshes[k]['top_z'] if b else 8
    if (local/f'{k}_new_0.png').exists():
        cards=''.join(card(('V0.2' if m=='old' else 'V0.3')+'　/　'+angle,picture(f'{k}_{m}_{j}'),m=='old') for m in ['old','new'] for j,angle in enumerate(['正向','侧向','背向','鸟瞰']))
        sheet(dest/k,2048,4,name,k+'　 ·　'+(b['design'] if b else '门区示意'),cards,'两行采用相同方位和比例，按各版对象居中。正向按模型入口或主立面选取，门位和尺寸含估算。')
    if not has_map or not (local/f'{k}_map.png').exists():continue
    x,y=b['centre'] if b else env['gates'][k]
    u=1432+.91924*(x+y);v=893+.52043*(x-y)-1.072*z*.46
    w=max(42,math.hypot(b['length_m'],b['width_m']) if b else 55,z*1.63)*1.42*1.30
    if k=='W1245445293':v-=17
    sheet(local/('Reference-'+k),1290,2,name,'固定斜视　/　近似同角度',card('官网局部　·　含周围建筑',crop(u,v,w,w*.75))+card('白模　·　隔离单体',picture(k+'_map')),'map.nuist.edu.cn　·　局部放大，遮挡和标注保留')
 browser.close()
