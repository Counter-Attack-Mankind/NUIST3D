"""Supplementary, same-weather test of perceived depth and road brightness in Chrome.
Estimates from the same network can agree on biases. This is not a site accuracy estimate.
"""
from pathlib import Path
import os,sys,json,csv
os.environ['OPENBLAS_NUM_THREADS']='1'
sys.path.insert(0,'.work/vref/fit')
from scipy.stats import rankdata
import numpy as np
from PIL import Image
b=Path('.work/vref')
rows=[]
for i in range(392):
    with Image.open(b/'sfm/masks'/f'{i*30:05d}.png.png') as im:
        mask=np.asarray(im.resize((160,120),Image.Resampling.BOX))==255
    zone=np.zeros_like(mask)
    zone[28:92,5:155]=True
    road=np.zeros_like(mask)
    road[74:103,54:106]=True
    valid=zone & mask
    compare=road & mask
    stats=[]
    for key in ['real','cloudbase','after']:
        dep=np.load(b/('depth-'+key)/f'{i}.npy')
        path=b/f'{i:03d}.jpg' if key=='real' else b/key/f'{i}.jpg'
        with Image.open(path)as im:
            if key=='real':im=im.crop((0,420,720,960))
            light=np.array(im.convert('L').resize((160,120),Image.Resampling.BOX))
        stats.append([rankdata(dep[valid]),float(np.median(light[compare])) if compare.sum()>400 else np.nan])
    scores=[np.corrcoef(stats[0][0],m[0])[0,1] for m in stats[1:]]
    rows.append([i,*scores,*[m[1] for m in stats]])
with (b/'visual-check.csv').open('w',encoding='utf8',newline='')as file:
    w=csv.writer(file)
    w.writerow(['sec','old_rgb_depth_rank','new_rgb_depth_rank','source_road_luma','old_road_luma','new_road_luma'])
    w.writerows(rows)
a=np.array(rows)
assert np.isfinite(a[:,:3]).all()
print('Median depth ranks',np.median(a[:,1:3],axis=0),'improved',np.sum(a[:,2]>a[:,1]))
print('Unmasked central patch',np.isfinite(a[:,3]).sum(),'median luma',np.nanmedian(a[:,3:],axis=0),
      'median abs delta',np.nanmedian(abs(a[:,4:]-a[:,3:4]),axis=0))
for label,idx in [('low',np.argsort(a[:,2])),('down',np.argsort(a[:,2]-a[:,1])),('up',np.argsort(a[:,1]-a[:,2]))]:
    print(label,idx[:10])
