"""Local contact sheet. Use --capture with Playwright/Chrome for the three public views."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]
d=R/'.work'
d.mkdir(exist_ok=True)
if '--capture' in sys.argv:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome',headless=True)
        p=b.new_page(viewport=dict(width=1580,height=960))
        for code,angles in [('nxd388',[-88,0]),('nxd307',[260])]:
            p.goto('https://map.nuist.edu.cn/qj/'+code+'/index.html',wait_until='domcontentloaded',timeout=18000)
            p.wait_for_timeout(4700)
            initial=p.evaluate('pano.getPan()')
            for angle in angles:
                p.evaluate(f'pano.setPan({initial+angle});pano.setTilt(7);pano.setFov(97)')
                p.wait_for_timeout(1600);p.screenshot(path=d/f'{code}-{angle}.png')
        b.close()
rows=[
 ('运动场方向看临江楼 · 左图局部放大','nxd307-260','linjiang','tower'),
 ('文创街区北侧门面','nxd388--88','square',''),
 ('街区转角和二层','nxd388-0','square',''),
 ('2023 年报道 · 雕塑、草坪与露台','robot','street','statue')]
out=R/'renders/local';out.mkdir(exist_ok=True,parents=True)
page="""<!doctype html><meta charset="utf-8"><title>西苑实景复核</title>
<style>body{margin:4%;background:#17232e;color:#f7f4e9;font:16px system-ui}
section{display:grid;grid-template-columns:1fr 1fr;gap:12px}div{aspect-ratio:1.6;overflow:hidden}
img{width:100%;height:100%;object-fit:cover}.tower img{transform:scale(3.75);transform-origin:57% 13%}
.statue img{transform:scale(2.12);transform-origin:41% 42%}a{color:#9edccc}</style>
<h1>西苑 · 同方向复核</h1>左栏为全景或照片，右栏为模型。焦距、站位、年代均有差异，无法据此量测。
"""
for title,ref,shot,cls in rows:
    if not (d/(ref+'.png')).exists():continue
    page+=f'<h3>{title}</h3><section><div class="{cls}"><img src="../../.work/{ref}.png"></div><div><img src="../{shot}.png"></div></section>'
page+='<h3>相同机位 · EEVEE 和 Cycles</h3><section><img src="../avenue.png"><img src="../avenue-cycles.png"></section>'
(out/'review.html').write_text(page,encoding='utf8')
