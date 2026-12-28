"""One-channel metric road variation. Fine detail stays tiled. Build the mask
from inlaid roadway polygons; no imagery, annotations or identities appear in it.
The observed damp areas are particular to the reference-day overcast variant.
"""
from pathlib import Path
import json,sys,math
sys.path.insert(0,'.work/six/packages')
import cv2 as cv,numpy as np
from shapely import LineString
b=Path('.work/vref')
size=4096
def xy(v):
    return np.rint((np.asarray(v)[...,:2]-[-1056,320])*[6.4,-6.4]).astype('i')
skip,parts,*_=json.loads((b/'profile.json').read_bytes())
old=json.loads((b/'surfaces.json').read_bytes())['P8 road']
def collect():
    for key in ('P8 road','V9 road','V9 bridge approach'):yield from parts[key]
    removed=set(skip['P8 road'])
    for i,m,p in old:
        if i not in removed:yield m,p
asphalt=np.zeros((size,size),'uint8')
for m,p in collect():
    if not m.removeprefix('NUIST_') in ('VTarmac','VRepair','V yellow','V ink','Road_Marking','Yellow11','Asphalt'):continue
    cv.fillConvexPoly(asphalt,xy(p),1)
rng=np.random.default_rng(41652)
def noise(n):
    return cv.resize(rng.standard_normal((n,n)).astype('f'),(size,size),interpolation=cv.INTER_CUBIC)
grit=noise(377)*.59+noise(1056)*.36+noise(105)*.76
d=cv.distanceTransform(asphalt,cv.DIST_L2,5)*(1/6.4)
# Rain darkening near the curb and two intermittent wheel strips.
edge=np.clip((.76-d)+.095*grit,0,1)
wet=np.zeros_like(asphalt)
flow=np.zeros_like(asphalt)
lines={k:LineString(p) for k,(p,r) in json.loads((b/'lines.json').read_bytes()).items()}
# Low irregular patches at 01:31, 05:43, 05:48–06:06 and 02:16.
for k,t,l,w,u in [('south',125.13,.86,.354,1.41),('turn',7.32,1.37,.474,.946),
 ('rim',8.21,2.411,.411,-1.97),('rim',12.16,.742,.409,.87),('rim',16.56,1.262,.508,1.12),
 ('rim',24.6,1.76,.491,.79),('rim',41.1,.69,.415,.814),('rim',58.31,1.481,.44,1.43),
 ('rim',64,.841,.406,1.19),('rim',85.13,.835,.47,1.63),('rim',93.28,1.19,.41,.31),
 ('rim',102.61,.815,.382,-.024),('west',181.18,3.33,.407,1.371)]:
    line=lines[k]
    poly=[]
    for j in range(40):
        a=j*math.tau/40
        s=t+l*math.cos(a)*rng.uniform(.881,1.119)
        offset=u+w*math.sin(a)*rng.uniform(.58,1.4)
        p=np.array(line.interpolate(s).coords[0])
        r=np.array(line.interpolate(s+.2).coords[0])-p
        poly.append(p+offset*np.array([-r[1],r[0]])/np.linalg.norm(r))
    cv.fillPoly(wet,[xy(poly)],255)
for t0,t1 in [(11,32),(44.1,72.6),(81.7,96.8),(97.1,102)]:
    line=lines['rim']
    pts=[line.interpolate(t).coords[0] for t in np.arange(t0,t1,.5)]
    cv.polylines(flow,[xy(pts)],False,255,36)
rv=np.clip(13.1+grit*6.8+edge*64+flow*(.103+grit*.039),0,108)
rv=np.maximum(rv,wet.astype(float)*np.clip(1+grit*.066,.72,1))
out=np.uint8(np.rint(rv*asphalt))
dst=Path('web/src/west-verge.png')
cv.imwrite(str(dst),out,[cv.IMWRITE_PNG_COMPRESSION,9])
print('Metric weather map',out.shape,dst.stat().st_size,'pixels',np.count_nonzero(asphalt),'wet',np.count_nonzero(out>150))

