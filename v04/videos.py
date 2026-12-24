"""Sample public player frames locally, without downloading videos."""
from playwright.sync_api import sync_playwright
from pathlib import Path
out=Path(__file__).resolve().parent/'local';out.mkdir(exist_ok=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 for tag,url in [('autumn','https://www.bilibili.com/video/BV1uHyMBjEKo/'),('walk','https://www.bilibili.com/video/BV1dnkSBgEXg/'),('tour','https://www.youtube.com/watch?v=ZXruKd3IuY4')]:
    p=b.new_page(viewport={'width':1200,'height':760})
    p.set_default_timeout(15000)
    try:
        r=p.goto(url,wait_until='domcontentloaded')
        p.wait_for_timeout(3900)
        if tag=='tour':
            p.locator('.ytp-large-play-button').first.click(timeout=4000)
            p.wait_for_timeout(4500)
            print(p.locator('body').inner_text()[:480])
            print(p.evaluate("Array.from(document.querySelectorAll('meta[itemprop]')).map(e=>e.content).filter(s=>s.startsWith('202'))"))
            print(p.evaluate("Array.from(document.querySelectorAll('ytd-macro-markers-list-item-renderer')).map(e=>e.innerText)"))
        print(tag,r.status,p.title(),flush=True)
        video=p.locator('video').first
        d=video.evaluate("v=>v.duration",timeout=3800)
        print(d,flush=True)
        if not d or d!=d or abs(d)>1500:continue
        for f in ([.16,.36,.6,.8] if tag!='tour' else [.24,.5,.7]):
            video.evaluate("(v,t)=>{v.muted=true;v.currentTime=t;v.play()}",d*f)
            p.wait_for_timeout(2700)
            print(video.evaluate('v=>[v.currentTime,v.readyState]'),flush=True)
            video.screenshot(path=out/f'{tag}{int(d*f)}.png',timeout=5000)
    except Exception as e:print(str(e)[:170],flush=True)
    p.close()
 b.close()
