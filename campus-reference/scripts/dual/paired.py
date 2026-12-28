"""Generate matched local screenshots and a reference strip without copying source images."""
from pathlib import Path
import json,math
b=Path('.work/dual')
source=Path('data/reconstruction/dual')
picks={'a':[1,3,5,7,11,16,21,22,24,26,27,29,31,32,36,41,42,46,51,52,55,59,64,69,74,78,79,82,85,90,94,96,97,101,106,107,113,118,120,121,125,130,134,136,139,142,143,146,150,153,154,157,161,165,167,170,174,179,180,183,187,191,192,195,199,203,204,207,210],
       'w':[0,9,19,31,42,51,56,62,66,69,73,78,82,85,89,191,199,206,215,222,230,239,245,252,263,275,281,287,300,314,323,338,345,362,382,397,407,421,433,448,462,476,483,496,505,516,521,530,548,563,577,592,610,635,657,684,703,737,758,770,781,799,817,839,851,865,876,887,898,913,923,935,944,951,959,967,979,993,1006,1019,1033,1044,1053,1066,1078,1098,1108,1118,1121,1128,1141,1150]}
# Keep the short selection as a fast tour while reviewing every exterior second.
highlights=[k+str(t)for k,seconds in picks.items()for t in seconds]
(b/'highlights.json').write_text(json.dumps(highlights))
items={}
for k,ts in picks.items():
    alluv={v['id']:v for v in json.loads((source/(k+'.json')).read_bytes())}
    segment={}
    for key in alluv:
        v=alluv[key]
        x,z,my,yaw,pitch,roll,fov=v['pose']
        segment[key]=items[key]=[x,-my,z,-math.degrees(yaw),math.degrees(pitch),math.degrees(roll),fov]
    (b/('all-'+k+'.json')).write_text(json.dumps(segment))
(b/'all.json').write_text(json.dumps(items))
print(len(items))

