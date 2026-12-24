"""Optional recheck of POI links against the local reference capture."""
from inspect_plan import *
import csv,re
L=json.loads((root/'local/labels.json').read_bytes())
anchors={4:0,10:1,71:32,140:75,320:67,287:90,537:26,12:6,6:3,25:2,139:5,29:20,36:120,131:110,160:55,177:93,11:76,134:45}
def point(k):return [*map(float,L[str(k)][1:]),1]
T=np.linalg.lstsq([point(k) for k in anchors],[pix(B[i]['centre']) for i in anchors.values()],rcond=None)[0]
manual={0:4,4:5,15:9,23:26,24:20,28:539,30:37,44:129,47:120,55:160,79:45,80:133,81:157,82:136,85:48,92:274,93:177,94:'49+50',95:544,96:322,97:59,99:542,100:541,101:545,102:540,103:543,106:89,107:88,108:87,109:86,110:131,111:158,115:127,116:125,117:325,120:36,**dict(enumerate([84,278,277,276,85,111,109,112,110,113,82,80,114,115,77,None,None,76,75,74,72],121))}
def norm(s):return re.sub('幢|栋','',''.join(s.split('-')[:1]).replace('东苑晖园','晖园'))
ref={norm(v[0]):k for k,v in L.items()}
with (root/'links.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['id','poi','label','label_px_x','label_px_y'])
 for i,b in enumerate(B+[dict(id='N01'),dict(id='N02'),dict(id='N03')]):
    ids={142:197,143:73,144:323}.get(i,manual.get(i,ref.get(norm(b.get('name') or '?'))))
    if ids:
        keys=str(ids).split('+')
        w.writerow([b['id'],ids,' / '.join(L[k][0] for k in keys),*np.round(np.mean([point(k)@T for k in keys],axis=0),1)])
    else:
        print(i,b.get('name'));w.writerow([b['id'],'','','',''])
