"""Fuse the fit with the manual trajectory. Only adopt bounded, locally smooth residuals."""
from pathlib import Path
import json,sys
sys.path.insert(0,'.work/vref/fit')
import numpy as np
from scipy.ndimage import gaussian_filter1d as smooth
base=Path('.work/vref')
trackpath=base/'coarse.json'
track=json.loads(trackpath.read_bytes())
fits=[json.loads(row) for row in (base/'alignment.jsonl').read_text().splitlines()]
assert len(track)==len(fits)==392
prior=np.array([r['prior']for r in fits])
out=np.array([r['pose']for r in fits])
delta=out-prior
# Keep the fixed road and crossing anchors. Do not accept attractive views inside parking spots.
t=np.arange(len(fits))
fix=np.array([20,22,43,46,63,64,92,95,100,132,134,152,174,176,203,222,225,247,249,290,292,327,330,335,337,344,346,380,383])
weight=np.clip(abs(t[:,None]-fix).min(1)/3,0,1)
delta[:,:2]=smooth(delta[:,:2],1.33,axis=0)*weight[:,None]*.77
delta[:,3]=smooth(delta[:,3],1.18)*.64
delta[:,4]=smooth(delta[:,4],.92)*.8
# Sharp bends and the freestanding shop sign must remain on the observed side of the camera.
for t0,t1 in [(44,47),(130,135),(171,177),(220,225),(289,292),(304,310),(325,330),(334,338),(344,347),(380,384)]:
    delta[t0:t1+1,3]*=.21
p=prior+delta
for i,(x,y,z,a,b) in enumerate(p):
    assert abs(x-track[i]['pose'][0])<6 and abs(y+track[i]['pose'][2])<6
    track[i]['pose']=[round(x,3),round(z,3),round(-y,3),round(a,5),round(b,5)]
(base/'prior.json').write_text('[\n'+',\n'.join(json.dumps(v,ensure_ascii=False,separators=(',',':')) for v in track)+'\n]\n',encoding='utf8')
print('Arc length',np.linalg.norm(np.diff(p[:,:3],axis=0),axis=1).sum())

