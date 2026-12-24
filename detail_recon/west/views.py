"""Optional public viewpoint review. No offline tile enumeration."""
from pathlib import Path
from playwright.sync_api import sync_playwright
out=Path(__file__).resolve().parents[1]/'local/west'
out.mkdir(exist_ok=True,parents=True)
ids={204:304,460:298,203:295,228:254,206:315,207:348,461:334,201:290,205:307,505:340,503:388}
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1180,'height':755})
 for k,code in ids.items():
    if (out/f'{k}b.png').exists():continue
    try:
        p.goto(f'https://map.nuist.edu.cn/qj/nxd{code}/index.html',wait_until='domcontentloaded',timeout=15000)
        p.wait_for_timeout(5500)
        p.screenshot(path=out/f'{k}.png')
        p.evaluate('pano.setPan(pano.getPan()+160)')
        p.wait_for_timeout(2000)
        p.screenshot(path=out/f'{k}b.png')
        print(k,flush=True)
    except Exception as e:print(str(e)[:130])
 b.close()
