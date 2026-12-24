"""Produce a local comparison board. The page and screenshots never leave this folder."""
import json,sys
from pathlib import Path
from shapely.geometry import Polygon
from shapely.ops import unary_union
here=Path(__file__).resolve().parent
results=json.loads((here/'results.json').read_bytes())['models']
models=json.loads((here/'solids.json').read_bytes())
crops={'met':(364,350,384),'wen':(244,290,570),'lib':(332,330,412)}
notes={'met':'两层侧翼  /  高层主楼  /  屋顶雷达  /  正门阶梯',
       'wen':'南北双院  /  分层连廊  /  双侧开敞框架',
       'lib':'后退的入口  /  柱廊  /  四角坡顶  /  采光顶'}
def diagram(model):
    p=Polygon(*[model['original'][0],model['original'][1:]])
    q=unary_union([Polygon(t['rings'][0],t['rings'][1:]) for t in model['parts'] if t['z']==0])
    x,y,X,Y=p.bounds
    def ring(r):
        return 'M'+' L'.join(f'{a:.3f} {-b:.3f}' for a,b in r.coords)+'Z'
    def path(poly):
        return ''.join(ring(r) for item in getattr(poly,'geoms',[poly]) for r in [item.exterior,*item.interiors])
    return f'<svg viewBox="{x-5} {-Y-5} {X-x+10} {Y-y+10}"><path d="{path(p)}" fill="#f4b069"/><path d="{path(q)}" fill-rule="evenodd" fill="#207d79"/><path d="{path(p)}" fill="none" stroke="#183d54" stroke-width=".85"/></svg>'

html="""<!DOCTYPE html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>南京本部 · 三栋白模校正</title><style>
*{box-sizing:border-box}body{margin:0;background:#dce5e9;font:16px "Microsoft YaHei",sans-serif;color:#163349}
main{max-width:1620px;margin:auto}nav{padding:16px 4%;background:#102d43;color:white;display:flex;gap:20px;align-items:center;flex-wrap:wrap}
a{color:inherit}button{border:1px solid #85b4be;background:transparent;color:white;font:inherit;padding:6px 14px;border-radius:4px;cursor:pointer}
button.active{background:#b7e5df;color:#123c44}article{margin:20px 0;background:#f7f9f9;padding:2.7% 3% 2%}
header,footer,.row{display:flex;justify-content:space-between;align-items:center;gap:2%}h1{font-size:34px;margin:0 0 7px}small{color:#507281;font:bold 13px Consolas;letter-spacing:2px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:20px 0 15px}
figure{margin:0;min-width:0}figcaption{padding:12px 16px;background:#163349;color:white;font-size:17px}
figure:last-child figcaption{background:#166b67}.photo{aspect-ratio:4/3;overflow:hidden;position:relative;background:#cad7db}
img{width:100%;display:block}img.tile{position:absolute;max-width:none}
footer{border-top:1px solid #c9d7dd;padding-top:14px;margin-top:12px;font-size:14px;color:#50697b}
svg{width:138px;height:95px}b{font:600 22px Consolas}.metric{display:flex;flex-direction:column;gap:7px;font-size:14px}
.tag{font-weight:bold;color:#137269}.note{line-height:1.7;font-size:15px}.front{display:none}
body.alt .front{display:block}body.alt .oblique{display:none}
@media(max-width:900px){.grid{grid-template-columns:1fr}.row,footer,header{flex-wrap:wrap;gap:20px}.metric{width:42%}}
</style><main><nav>南京信息工程大学　/　南京本部　　<a href="#met">气象楼</a><a href="#wen">文德楼</a><a href="#lib">图书馆</a>
<button class="active" onclick="mode(false)">斜视图</button><button onclick="mode(true)">入口正面</button>
<a href="REPORT.md">资源分析</a></nav>"""
for j,(k,m) in enumerate(models.items(),1):
    r=results[k];x,y,w=crops[k]
    style=f'width:{1280/w*100}%;left:{-x/w*100}%;top:{-y/(w*.75)*100}%'
    html+=f"""<article id="{k}"><header><div><small>NUIST3D　/　2025 STUDY　　 0{j}　·　{m['id']}</small><h1>{m['name']}</h1></div>
    <div class="tag">{notes[k]}</div></header><div class="grid">
    <figure><figcaption>01　官网参考　·　局部</figcaption><div class="photo">
    <a href="local/{k}.png"><img class="tile oblique" style="{style}" src="local/{k}.png"></a>
    <a href="local/{k}front.png"><img class="front" src="local/{k}front.png"></a></div></figure>"""
    for code,title in [('Before','02　原始白模　·　V0.2'),('After','03　精修验证　·　独立副本')]:
        html+=f'<figure><figcaption>{title}</figcaption><div class="photo">'
        for cl,suffix in [('oblique',''),('front','-front')]:
            file=f'renders/{k}{suffix}-{code}.png'
            html+=f'<a href="{file}"><img class="{cl}" src="{file}"></a>'
        html+='</div></figure>'
    html+=f"""</div><div class="row">{diagram(m)}
    <div class="note"><strong>主体平面叠加</strong><br>深蓝线为 OSM 外环<br>青为试验面，橙为扣除区</div>
    <div class="metric">原面 / 试验面（㎡）<b>{r['osm_m2']:,.0f} → {r['trial_m2']:,.0f}</b></div>
    <div class="metric">平面交并比<b>{100*r['iou']:.1f}%</b></div>
    <div class="metric">网格面数（含细部）<b>{r['Before']['faces']:,} → {r['After']['faces']:,}</b></div>
    <div class="metric">试验最高点（估算）<b>{r['After']['top_m']} m</b></div></div>
    <footer><span>两版白模使用相同机位。官网视向近似匹配，截图年代未确认。主体平面不含门廊、构架及台阶。</span>
    <span>© 南京信息工程大学校园地图　·　© OpenStreetMap contributors</span></footer></article>"""
html+='''</main><script>function mode(b){document.body.classList.toggle('alt',b);document.querySelectorAll('button').forEach((t,i)=>t.classList.toggle('active',i===Number(b)))}</script></html>'''
pagefile=here/'compare.html'
pagefile.write_text(html,encoding='utf8')
if '--png' in sys.argv:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',headless=True)
        page=browser.new_page(viewport={'width':1620,'height':930})
        page.goto(pagefile.as_uri())
        assert page.evaluate('Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)')
        for front in (False,True):
            page.evaluate('(b)=>mode(b)',front)
            for key in models:
                page.locator('#'+key).screenshot(path=here/'local'/(key+('-entrance' if front else '-compare')+'.png'))
        browser.close()
