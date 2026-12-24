"""Small public viewport sample, no tile enumeration. Keep images local."""
from pathlib import Path
import json,xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright
out=Path(__file__).resolve().parent/'local'
out.mkdir(exist_ok=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',headless=True)
    p=browser.new_page(viewport=dict(width=2360,height=1380),locale='zh-CN')
    p.goto('https://map.nuist.edu.cn/maps/index.html',wait_until='domcontentloaded')
    for mode in ('plan','oblique'):
        if mode=='oblique':p.get_by_text('三维地图',exact=True).click()
        p.wait_for_timeout(7800)
        p.screenshot(path=out/(mode+'.png'))
    p.set_viewport_size(dict(width=1500,height=970))
    xml=[]
    p.on('response',lambda r:xml.append(r) if '/xml/gadgets/' in r.url and r.status==200 else None)
    p.goto('https://map.nuist.edu.cn/',wait_until='domcontentloaded')
    p.wait_for_timeout(4200)
    p.mouse.click(87,309)
    p.wait_for_timeout(3500)
    for i in range(3):
        if i:
            p.mouse.move(185,485)
            p.mouse.down();p.mouse.move(1130,700,steps=8);p.mouse.up()
            p.wait_for_timeout(4300)
        p.screenshot(path=out/f'zone{i}.png')
    labels={}
    for r in xml:
        try:root=ET.fromstring(r.body())
        except Exception:continue
        for g in root:
            if g.findtext('type')=='1':labels[g.findtext('id')]=[g.findtext(t) for t in ('title','x0','y0')]
    print(len(xml),len(labels))
    (out/'labels.json').write_text(json.dumps(labels,ensure_ascii=False),encoding='utf8')
    browser.close()
