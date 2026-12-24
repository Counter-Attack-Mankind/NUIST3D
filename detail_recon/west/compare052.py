"""Local review sheets. Do not redistribute official captures."""
from pathlib import Path
import os
from PIL import Image,ImageDraw,ImageFont,ImageOps
D=Path(__file__).resolve().parent
L=D.parent/'local/052'
out=L/'comparison';out.mkdir(parents=True,exist_ok=True)
font=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/msyh.ttc'
def label(size):return ImageFont.truetype(str(font) if font.exists()else 'DejaVuSans.ttf',size)
def sheet(k,ref,title,crop=None,plan=False):
 p=L/(ref+'.png')
 if not p.exists():return
 with Image.open(p)as im:a=im.crop(crop) if crop else im.copy()
 b=Image.open(D/'renders/052'/(k+'.png'))
 w=890;h=1520 if k=='West'else 900 if k=='North'else 600
 canvas=Image.new('RGB',(1840,h+204),'#102936')
 d=ImageDraw.Draw(canvas)
 d.text((24,17),title,font=label(35),fill='white')
 d.text((1550,24),'NUIST3D    /    052',font=label(25),fill='#a3d9c9')
 for i,(img,caption) in enumerate([(a,'校方地图参考   /   '+ref),(b,'Blender   /   西苑候选模型')]):
    x=22+i*906
    d.text((x,83),caption,font=label(25),fill='#bce1d5')
    img=ImageOps.contain(img,(w,h),Image.Resampling.LANCZOS)
    canvas.paste(img,(x+(w-img.width)//2,136+(h-img.height)//2))
 d.text((24,h+154),'参考图 © 南京信息工程大学校园地图   ·   map.nuist.edu.cn   |   仅供本机核对   ·   近似视角，未标定相机   |   模型 © OpenStreetMap contributors',font=label(21),fill='#bed0d0')
 canvas.save(out/(k+'.jpg'),quality=92)
for case in [
 ('North','dorm','文园宿舍组团与步行路网  /  北向平面',(440,15,1850,1380)),
 ('Dorm','zoom1','文园宿舍群  /  东南斜视',(0,0,1210,746)),
 ('Link','link','文园 11—12 栋  /  连接体与东侧雨棚',(0,0,1250,950)),
 ('Garden','DJI0333b','文园北侧绿地  /  航拍'),
 ('Alley','nxd396','文园楼间铺装与绿化  /  宿舍群类型参考，具体巷道待核'),
 ('Old','nxd315','厚贤园  /  老食堂转角'),
 ('Stairs','nxd315b','厚贤园  /  斜棚与外楼梯'),
 ('New','nxd348','厚真园  /  新食堂入口'),
 ('Service','nxd352','文园学生生活服务楼  /  南侧'),
 ('Avenue','nxd352b','正气路  /  沿街绿化与步行空间'),
 ('Sport','nxd307','运动场  /  外围林带'),
 ('Campus','base','西苑全景  /  东南斜视',(105,140,1115,890)),
 ('West','flat','西苑总览  /  北向平面',(306,468,679,1124))]:sheet(*case)
print('Local comparisons:',out)
