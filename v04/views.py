from pathlib import Path
from playwright.sync_api import sync_playwright
out=Path(__file__).resolve().parent/'local'
out.mkdir(exist_ok=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1300,'height':800})
 for k,code in [(510,'DJI0333'),(209,'nxd352'),(475,'nxd396'),(496,'nxd419'),(500,'nxd378'),(524,'nxd408'),(499,'nxd379'),(487,'nxd117'),(480,'nxd241')]:
    if (out/f'{k}.png').exists():continue
    try:
        p.goto('https://map.nuist.edu.cn/qj/'+code+'/index.html',wait_until='domcontentloaded',timeout=12000)
        p.wait_for_timeout(7500)
        p.screenshot(path=out/f'{k}.png')
        if k in (209,475,510):
            p.evaluate("pano.setPan(pano.getPan()+165)")
            p.wait_for_timeout(2400)
            p.screenshot(path=out/f'{k}b.png')
    except Exception as e:print(str(e)[:140])
 b.close()
