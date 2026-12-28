"""Compare central road luminance in local, matched images. No pixels are shipped.
Not a similarity score: the bottom centre occasionally contains tyres, shadows and markings.
"""
from pathlib import Path
import sys, numpy as np
from PIL import Image
base=Path('.work/vref')
def measure(name,a,b):
    vr=[];vg=[]
    for t in range(a,b):
        p=base/name/f'{t}.jpg'
        if not p.exists():continue
        def rgb(im):
            cropped=im.resize((240,180)).crop((79,104,160,157))
            return np.float32(cropped)
        real=rgb(Image.open(base/f'{t:03d}.jpg').crop((0,420,720,960)))
        model=rgb(Image.open(p))
        vr.append(np.percentile(real,[10,50,90]));vg.append(np.percentile(model,[10,50,90]))
    if len(vr)>0:
        print('%03d–%03d'%(a,b-1),str(len(vr)).rjust(3),np.round(np.median(vr,axis=0),1),'->',np.round(np.median(vg,axis=0),1))
if __name__=='__main__':
    for arg in sys.argv[1:]:
        print(arg)
        for a,b in [(0,26),(26,45),(45,65),(65,95),(102,134),(135,160),(161,203),(204,224),
                    (224,246),(248,290),(291,310),(311,327),(328,345),(346,380),(381,391)]:measure(arg,a,b)
