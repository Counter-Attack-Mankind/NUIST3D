from pathlib import Path
import json
from playwright.sync_api import sync_playwright
out=Path(__file__).resolve().parent/'local'
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',headless=True)
    p=b.new_page(viewport=dict(width=3080,height=1660))
    p.goto('https://map.nuist.edu.cn/maps/index.html',wait_until='domcontentloaded')
    p.get_by_text('三维地图',exact=True).click()
    p.mouse.move(1540,830)
    p.mouse.wheel(0,-300)
    p.wait_for_timeout(10000)
    p.screenshot(path=out/'aerial.png')
    p.set_viewport_size(dict(width=880,height=600))
    for label in json.loads((out.parents[1]/'pilot/labels.json').read_bytes()).values():
        if label['type']=='6' and label['title'] in ['临江楼','行政楼','明德楼','藕舫楼','长望塔']:
            try:
                p.goto('https://map.nuist.edu.cn/'+label['url'],wait_until='domcontentloaded')
                p.wait_for_timeout(8200)
                p.screenshot(path=out/(label['title']+'.png'))
            except Exception as e:print(str(e)[:120])
    b.close()
