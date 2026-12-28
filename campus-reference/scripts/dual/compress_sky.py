"""Red and green encode visibility at the two local surface heights. No photo inputs."""
import sys
sys.path.insert(0,'.work/six/packages')
import cv2 as cv,numpy as np
from pathlib import Path
src=Path('.work/dual')
layers=[]
for name in ['central','east']:
    p=cv.imread(str(src/('visibility-'+name+'.png')),cv.IMREAD_GRAYSCALE)
    assert p.shape==(4096,4096)
    layers.append(cv.resize(p,(3072,3072),interpolation=cv.INTER_AREA))
cv.imwrite('web/src/dual-sky.png',cv.merge([np.zeros_like(layers[0]),layers[1],layers[0]]),[cv.IMWRITE_PNG_COMPRESSION,8])
