"""Check local timelines, before/after camera identity, JPEGs and main asset hashes."""
from pathlib import Path
import sys,hashlib,json,csv
sys.path[:0]=['.work/six/packages']
import cv2 as cv,numpy as np
cv.setNumThreads(1)
b=Path('.work/dual')
src=Path('data/reconstruction/dual')
def sha(path):
    with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
current=json.loads(Path('data/verification-current.json').read_bytes())
assert current['sha256']==sha(Path('NUIST.blend'))
old=sha(Path('local-backup/dual-dfc3db3e.blend'))
assert old=='dfc3db3e0b1c5998fbbf91054c7ab460079919bbf9926776323f9c7945230720'
for key,value in current['assets'].items():
    assert value['sha256']==sha(Path('web/public')/key)
    assert value['sha256']==sha(Path('web/dist')/key)
assert not current['projectionFallback']
print('Verified main and all GLB, JSON and BIN assets in public and dist',flush=True)
q=json.loads((b/'all.json').read_bytes())
rows=list(csv.reader((src/'seconds.csv').open(encoding='utf-8-sig')))[1:]
assert len(rows)==1423
keys=[r[0]+r[1]for r in rows if r[5]]
assert keys==list(q) and len(keys)==1260
output=[]
for prefix in ['a','w']:
    input=json.loads((b/(prefix+'-source.json')).read_bytes())
    assert sha(Path(input['path']))==input['sha']
    data=json.loads((src/(prefix+'.json')).read_bytes())
    before,after=[json.loads((b/tag/('all-'+prefix+'.json')).read_bytes())for tag in ['initial-web','final-web']]
    assert before['source']==old and after['source']==current['sha256']
    assert before['actual']==after['actual']==[1280,720]
    for row in data:
        k=row['id'];a=before['results'][k];c=after['results'][k]
        assert q[k]==a['pose']==c['pose']
        x,y,z,yaw,pitch,roll,fov=q[k]
        assert np.allclose(row['pose'],[x,z,-y,*np.radians([-yaw,pitch,roll]),fov],atol=1e-6)
        assert min(a['triangles'],c['triangles'])>0
        pics=[cv.imread(str(b/tag/(k+'.jpg')),cv.IMREAD_REDUCED_GRAYSCALE_8)for tag in ['initial-web','final-web']]
        assert all(p.shape==(90,160)for p in pics)
        output.append([k,*(round(float(p.std()),3) for p in pics),round(float(cv.absdiff(*pics).mean()),3),c['calls'],c['triangles']])
print('Total',len(output),'lowest contrast',sorted(output,key=lambda a:a[2])[:6])
with (b/'matched.csv').open('w',encoding='utf8',newline='')as f:
    csv.writer(f).writerows([['id','before_std','after_std','change_MAD','calls','triangles'],*output])
