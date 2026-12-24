from pathlib import Path
from playwright.sync_api import sync_playwright
out=Path(__file__).resolve().parent/'local';out.mkdir(exist_ok=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1250,'height':820})
 p.goto('https://www.youtube.com/watch?v=ZXruKd3IuY4',wait_until='domcontentloaded')
 p.locator('.ytp-large-play-button').first.click()
 p.wait_for_timeout(4100)
 v=p.locator('video').first
 for t in (586,600,625,678):
    v.evaluate('(v,t)=>{v.muted=true;v.currentTime=t;v.play()}',t)
    for _ in range(16):
        p.wait_for_timeout(1000)
        ready,now=v.evaluate('v=>[v.readyState,v.currentTime]')
        if ready>=3 and t<now<t+15:
            v.screenshot(path=out/f'library{t}.png')
            break
    print(t,now,ready,flush=True)
 b.close()
