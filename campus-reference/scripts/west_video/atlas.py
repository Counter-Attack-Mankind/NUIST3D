"""Pack 8×10 equirectangular probes and a metric nearest-pair lookup.
The images are renders of the project, not photographs. Use lossless PNG for the lookup.
"""
from pathlib import Path
import json,sys
import numpy as np
from PIL import Image
work=Path('.work/vref')/sys.argv[1]
dest=Path('web/src')
data=np.array(json.loads((work/'sites.json').read_bytes()))
assert 2<=len(data)<=80
atlas=Image.new('RGB',(4096,2560))
for i in range(len(data)):
    with Image.open(work/f'{i}.png') as image:
        atlas.paste(image.convert('RGB').resize((512,256),Image.Resampling.LANCZOS),(512*(i%8),256*(i//8)))
atlas.save(dest/'west-glazing.webp',quality=91,method=6)
# World coordinate lookup at 1 m spacing. Encode exact ids with nearest filtering.
rows=[]
for line in range(640):
    xy=np.stack((np.arange(640)-1055.5,np.full(640,319.5-line)),axis=1)
    dist=np.linalg.norm(xy[:,None,:]-data[None,:,:2],axis=-1)
    ids=np.argsort(dist,axis=-1)[:,:2]
    a,b=np.take_along_axis(dist,ids,axis=-1).T
    blend=np.clip(.5-(b-a)*.067,0,.5)
    fade=np.clip((37-a)/13,0,1)
    rows.append(np.column_stack((ids,blend*255,fade*255)))
Image.fromarray(np.round(rows).astype('uint8')).save(dest/'west-probes.png')
print('Atlas',len(data),[p.stat().st_size for p in [dest/'west-glazing.webp',dest/'west-probes.png']])

