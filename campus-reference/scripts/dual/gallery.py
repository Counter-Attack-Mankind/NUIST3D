"""Contact sheet of the real-time model only. No source photos in renders/."""
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
dest=Path('renders/dual-campus.jpg')
save=Path('.work/dual/final-web')
frame=Image.new('RGB',(2528,2160),'#f6f6f1')
draw=ImageDraw.Draw(frame)
def font(size,bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd.ttc' if bold else 'msyh.ttc'),size)
draw.text((40,22),'南京信息工程大学   /   南京本部',font=font(41,True),fill='#142e32')
draw.text((2486,34),'NUIST3D     ·     Chrome  实机画面     /     D10',font=font(28),fill='#295253',anchor='ra')
draw.line((40,95,2488,95),fill='#bac8bc',width=2)
items=[('a3','东大门'),('a29','体育馆'),('a46','雷丁学院'),('a55','气象楼南面'),('a113','藕舫楼内院'),('a138','图书馆'),('a150','学科楼'),('a157','见山园'),('a169','水雲方'),('w72','沁园路口'),('w283','藕舫园北门'),('w421','图书馆北路')]
for n,(k,name)in enumerate(items):
    x,y=40+(n%3)*824,119+(n//3)*507
    path=save/(k+'.jpg')
    img=Image.open(path)
    frame.paste(img.resize((800,450),Image.Resampling.LANCZOS),(x,y))
    draw.text((x,y+456),name,font=font(25,True),fill='#182f2f')
    s=int(k[1:])
    draw.text((x+800,y+456),('航拍'if k[0]=='a'else '随拍')+f'    {s//60:02}:{s%60:02}',font=font(23),fill='#506869',anchor='ra')
frame.save(dest,quality=94,subsampling=0)
frame.thumbnail((824,750))
frame.save('.work/dual/gallery.jpg',quality=92)
