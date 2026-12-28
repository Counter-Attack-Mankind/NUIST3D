"""Higher frequency support for fast edited portions, sharp corners and an almost stationary wait."""
from pathlib import Path
import sfm as p
groups=[(0,12),(38,56),(172,182),(88,109),(374,391)]
p.base=p.base/'extra'
p.imgs=p.base/'images'
p.masks=p.base/'masks'
p.db=p.base/'features.db'
p.stride=2
if __name__=='__main__':
    if not p.db.exists():
        p.frames(groups)
        p.extract('300,360,270,.001')
        p.match()
    for a,b in groups:
        p.recover(a,b,'../fast',True)
