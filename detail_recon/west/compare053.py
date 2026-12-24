"""Private side-by-side review, no copies of the map in the public assets."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
D=Path(__file__).resolve().parent
L=D.parent/'local'
out=L/'053/comparison';out.mkdir(exist_ok=True)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',27)
for k,title,ref,box in [
 ('North','文园17栋与长望西街','052/zoom1',(653,12,1150,266)),
 ('CW','长望西街入口','west/505b',None),
 ('DiningPlan','厚真园与服务楼通道','052/dorm',(586,456,1045,719)),
 ('WYPlan','文园3、4栋及南侧组团','052/flat1',(95,751,468,1118)),
 ('CC','文创街区','west/503',None),
 ('Court','运动场西侧与文创街区','052/zoom0',(0,558,370,812)),
 ('SouthD','临江楼南端','052/zoom1',(170,1010,427,1281)),
 ('NEW','厚真园','052/nxd348',None),('OLD','厚贤园','052/nxd315',None),
 ('LAN','揽江楼','west/460',None),('BIN','滨江楼','west/203',None),('LIN','临江楼','west/228',None),
 ('GateN','北门','west/461',None),('GateS','南门','west/201',None)]:
 src=L/(ref+'.png')
 if not src.exists():continue
 panel=Image.new('RGB',(2020,784),'#152b38');draw=ImageDraw.Draw(panel)
 for i,path in enumerate([src,D/'renders/053'/(k+'.png')]):
    with Image.open(path)as im:
        if i==0 and box:im=im.crop(box)
        im=ImageOps.contain(im,(980,625),Image.Resampling.LANCZOS)
        panel.paste(im,(20+i*1000+(980-im.width)//2,83+(625-im.height)//2))
    draw.text((23+i*1000,23),title+('   /   官方地图与全景' if not i else '   /   V0.5.3-West'),fill='#c1eee2',font=font)
 draw.text((23,726),'仅供本地核对    ·    map.nuist.edu.cn    ·    参考方向近似，非标定相机    ·    © OpenStreetMap contributors',font=font,fill='#bed3dd')
 panel.save(out/(k+'.jpg'),quality=92)
