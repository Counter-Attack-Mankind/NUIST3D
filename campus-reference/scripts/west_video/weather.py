"""Generate a tileable wear field. Independent channels for aggregate, scuffing and dirt.
Local model-space information only. It is safe to redistribute the generated map.
"""
from pathlib import Path
import numpy as np
from PIL import Image
n=512
rng=np.random.default_rng(3791)
def band(d):
    vals=rng.standard_normal((d,d)).astype('f')
    return np.asarray(Image.fromarray(np.tile(vals,(3,3))).resize((3*n,3*n),Image.Resampling.BICUBIC))[n:2*n,n:2*n]
fine=band(416)+.624*band(132)+.39*band(77)
chips=band(176)+.81*band(58)+.44*band(19)+.23*band(9)
broad=band(8)+.58*band(17)+.32*band(36)+.17*band(78)+.099*band(162)
maps=np.stack([fine,chips,broad],axis=2)
data=np.clip(128+maps/maps.std(axis=(0,1))*47,0,255).astype('uint8')
Image.fromarray(data).save(Path('web/src/west-grain.webp'),quality=92,method=6)
