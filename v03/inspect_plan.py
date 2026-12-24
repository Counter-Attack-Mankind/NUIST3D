from pathlib import Path
import json,math,numpy as np
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parent
B=json.loads((root.parent/'data/processed/buildings.json').read_bytes())
R=json.loads((root.parent/'data/processed/roads.json').read_bytes())
E=json.loads((root.parent/'data/processed/environment.json').read_bytes())
by={b['name']:b for b in B}
ties={'图书馆':(568,411),'气象楼':(1164,294),'文德楼':(1068,360),'阅江楼':(174,711),'揽江楼':(214,788),'东苑体育馆':(1310,135),'行政楼':(1279,331),'文园1栋':(65,500),'文园21幢':(105,258),'沁园41栋':(677,609),'沁园29栋':(694,540),'沁园22栋':(808,337),'硕园1栋':(1147,204),'藕舫楼':(897,226),'学科1号楼':(472,398),'滨江楼':(244,686),'明德楼':(902,274)}
M=np.linalg.lstsq([by[k]['centre']+[1] for k in ties],list(ties.values()),rcond=None)[0]
def pix(p):return tuple(np.rint(np.array([*p,1])@M).astype(int))
if __name__=='__main__':
 print(M)
 im=Image.open(root/'local/plan.png').crop((300,300,1870,1190))
 d=ImageDraw.Draw(im)
 for r in R:d.line([pix(p) for p in r['line']],fill='#f4ff00',width=1)
 for j,b in enumerate(B):
    xy=pix(b['centre'])
    d.polygon([pix(p) for p in b['footprint']],outline='#fe13ff')
    d.text(xy,str(j),fill='white',stroke_width=1,stroke_fill='black',anchor='mm')
    print(j,b['name'] or b['id'],*xy)
 im.save(root/'local/match.png')
 print(' '.join(k+':'+v[0] for k,v in json.loads((root/'local/labels.json').read_bytes()).items() if '文园' in v[0] or int(k) <20 or '食堂' in v[0]))
