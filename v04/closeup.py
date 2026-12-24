from pathlib import Path
from playwright.sync_api import sync_playwright
out=Path(__file__).resolve().parent/'local';out.mkdir(exist_ok=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1280,'height':820})
 p.set_default_timeout(17000)
 for key,url in [('west','DJI0333'),('ding','nxd394')]:
    p.goto('https://map.nuist.edu.cn/qj/'+url+'/index.html',wait_until='domcontentloaded')
    p.wait_for_timeout(6500)
    if key=='west':p.evaluate('pano.setTilt(-77)')
    else:p.evaluate('pano.setFov(30)')
    p.wait_for_timeout(3200)
    p.screenshot(path=out/(key+'.png'))
 p.goto('https://www.youtube.com/watch?v=ZXruKd3IuY4',wait_until='domcontentloaded')
 p.locator('.ytp-large-play-button').first.click()
 p.wait_for_timeout(5200)
 print(p.evaluate("Array.from(document.querySelectorAll('ytd-macro-markers-list-item-renderer')).map(e=>e.innerText.trim().split(/\\s{2,}/).slice(0,3))")[:12],flush=True)
 v=p.locator('video').first
 for t in [685,940]:
    v.evaluate('(v,t)=>{v.muted=true;v.currentTime=t;v.play()}',t)
    try:
        p.wait_for_function('document.querySelector("video").readyState>=3',timeout=19000)
        p.wait_for_timeout(1000)
        v.screenshot(path=out/f'yt{t}.png')
    except Exception as e:print(str(e)[:120])
 b.close()
