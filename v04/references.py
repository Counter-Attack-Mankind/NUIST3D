"""Optional local-only browser samples. No tile crawling or video export."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import json
out=Path(__file__).resolve().parent/'local'
out.mkdir(exist_ok=True)
pages=["nic.nuist.edu.cn/2473/listm.htm","www.youtube.com/watch?v=ZXruKd3IuY4","www.nuist.edu.cn/index/ysxd/xysp.htm","news.nuist.edu.cn/info/1007/126084.htm","www.nuist.edu.cn/index/mtjz/dy.htm","zs.nuist.edu.cn/xyfc/xyfg.htm","xs.nuist.edu.cn/xszl/fzlc/zxts_2000__j/tjbz.htm","map.nuist.edu.cn/qj/nxd394/index.html"]
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1150,'height':720})
 p.set_default_timeout(12000)
 for i in [7,3,5,1]:
    try:
        resp=p.goto('https://'+pages[i],wait_until='domcontentloaded')
        p.wait_for_timeout(5800 if i in (7,1) else 2200)
        print(i,resp.status,p.title(),flush=True)
        if i==7:
            print(p.evaluate("Object.keys(window).filter(k=>k.includes('pano'))"))
            p.mouse.move(550,350)
            p.mouse.wheel(0,-460);p.wait_for_timeout(2000)
        if i in (3,5):
            p.add_style_tag(content='body * {display:none!important} body{background:white!important}')
            p.evaluate("""() => {let grid=document.createElement('div');grid.style.cssText='display:grid!important;position:fixed;top:0;left:0;grid-template-columns:repeat(5,216px);z-index:1000000';for(let i of [...document.images].filter(i=>i.naturalWidth>480).slice(0,20)){let t=i.cloneNode(false);t.style.cssText='display:block!important;width:216px;height:153px;object-fit:contain';grid.appendChild(t)}document.body.append(grid)}""")
        p.screenshot(path=out/f'ref{i}.png')
    except Exception as e:print(str(e)[:200],flush=True)
 b.close()
