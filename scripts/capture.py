"""Read a few public map viewports and panorama angles, keep screenshots local."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
out=Path(__file__).resolve().parents[1]/'.work/map'
out.mkdir(exist_ok=True,parents=True)
def snap(name,delay=3800):
 p.wait_for_timeout(delay)
 p.screenshot(path=out/(name+'.png'))
 print(name,flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport=dict(width=3080,height=1660))
 base='https://map.nuist.edu.cn/'
 if 'central' in sys.argv:
    p.set_viewport_size(dict(width=2360,height=1380))
    p.goto(base+'maps/index.html',wait_until='domcontentloaded')
    p.wait_for_timeout(5200)
    p.mouse.move(980,745)
    p.mouse.wheel(0,-320)
    p.wait_for_timeout(4400)
    p.screenshot(path=out.parent/'central0.png')
 if 'sector' in sys.argv:
    p.set_viewport_size(dict(width=2360,height=1380))
    p.goto(base+'maps/index.html',wait_until='domcontentloaded')
    p.wait_for_timeout(4500)
    p.mouse.move(460,680)
    for j in range(2):
        p.mouse.wheel(0,-300);p.wait_for_timeout(4100)
    for name,dx,dy in [('dorm',610,85),('sport',-175,-845),('academic',-345,-850)]:
        p.mouse.move(850,1060);p.mouse.down();p.mouse.move(850+dx,1060+dy,steps=45)
        p.wait_for_timeout(650);p.mouse.up();snap(name,4400)
 if 'link' in sys.argv:
    p.set_viewport_size(dict(width=1960,height=1260))
    p.goto(base+'qj/DJI0333/index.html',wait_until='domcontentloaded')
    p.wait_for_timeout(5500)
    p.evaluate('pano.setTilt(-58);pano.setFov(72)')
    snap('link',3000)
 if 'plan' in sys.argv:
    p.set_viewport_size(dict(width=2360,height=1380))
    p.goto(base+'maps/index.html',wait_until='domcontentloaded')
    snap('flat',5500)
    p.mouse.move(460,680)
    for j in range(3):
        p.mouse.wheel(0,-300);snap('flat'+str(j),4500)
 if 'map' in sys.argv:
    p.set_viewport_size(dict(width=3080,height=1660))
    p.goto(base+'maps/index.html',wait_until='domcontentloaded')
    p.get_by_text('三维地图',exact=True).click()
    p.mouse.move(1540,830);p.mouse.wheel(0,-300);snap('base',7500)
    p.mouse.move(766,350)
    for j in range(3):
        p.mouse.wheel(0,-360);snap('zoom'+str(j),5200)
 if 'pano' in sys.argv:
    p.set_viewport_size(dict(width=1960,height=1260))
    for code in ['nxd315','DJI0333','nxd396','nxd348','nxd352','nxd307']:
        p.goto(base+'qj/'+code+'/index.html',wait_until='domcontentloaded')
        snap(code,5800)
        print(p.evaluate('[pano.getPan(),pano.getTilt(),pano.getFov()]'),flush=True)
        if code=='DJI0333':p.evaluate('pano.setTilt(-85)')
        else:p.evaluate('pano.setPan(pano.getPan()+35);pano.setFov(58)')
        snap(code+'b',2000)
 b.close()
