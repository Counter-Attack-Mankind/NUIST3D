"""Check every rendered frame against the locally encoded H.264 preview and its neighbours."""
from pathlib import Path
import sys, json, hashlib
sys.path.insert(0,'.work/six/packages')
import cv2 as cv, numpy as np
b=Path('.work/vref')
flight=b/'flight'
n=11752
cv.setNumThreads(2)
with Path('NUIST.blend').open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
assert json.loads((flight/'camera.json').read_bytes())==dict(source=sha,frames=n,fps=30,width=1440,height=1080,track=392,quality='high')
movie=b/'flight.mp4'
assert len(list(flight.glob('*.jpg')))==n
c=cv.VideoCapture(str(movie),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,3])
assert c.isOpened() and c.get(cv.CAP_PROP_FPS)==30 and c.get(cv.CAP_PROP_FRAME_COUNT)==n
scores=[];prev=None;duplicates=[]
def sample(a):
    return cv.resize(cv.cvtColor(a,cv.COLOR_BGR2GRAY),(180,135),interpolation=cv.INTER_AREA)
for i in range(n):
    path=flight/f'{i:05d}.jpg'
    blob=path.read_bytes()
    assert len(blob)>12000 and blob[:2]==bytes.fromhex('ffd8') and blob[-2:]==bytes.fromhex('ffd9'), i
    jpeg=cv.imdecode(np.frombuffer(blob,dtype='u1'),cv.IMREAD_REDUCED_COLOR_8)
    ok,encoded=c.read()
    assert ok and encoded.shape==(1080,1440,3) and jpeg.shape==(135,180,3), i
    a=sample(jpeg)
    check=sample(encoded)
    assert a.std()>8 and 10<a.mean()<245,i
    step=float(cv.absdiff(prev,a).mean()) if i else 0
    error=float(cv.absdiff(a,check).mean())
    if i and step<.015:duplicates.append(i)
    scores.append([step,error,float(a.mean()),float(a.std())])
    prev=a
    if not i%1200:print(i,round(error,3),flush=True)
assert not c.grab()
c.release()
stats=np.array(scores)
np.save(b/'movie-scores.npy',stats)
motion=stats[:,0]
joins=[2154,*range(2160,n,720)]
def ratio(i):
    close=motion[max(1,i-6):i+7]
    return float((motion[i]+.5)/(np.median(close)+.5))
joins={i:round(ratio(i),3)for i in joins}
spikes=sorted(((round(ratio(i),3),i)for i in range(7,11724)),reverse=True)[:10]
summary={'source':sha,'frames':n,'size':movie.stat().st_size,'minContrast':stats[:,3].min(),
    'meanDownsampledError':stats[:,1].mean(),'maxDownsampledError':stats[:,1].max(),
    'nearStillFrames':duplicates,'joins':joins,'largestMotionRatios':spikes}
(b/'movie-report.json').write_text(json.dumps(summary,indent=2))
print('Preview',n,summary['size'],'max error',stats[:,1].max(),'median',np.median(stats[:,1]),
      'near still count',len(duplicates),duplicates[:8],duplicates[-3:],'joins',joins,'spikes',spikes)
assert stats[:,1].max()<6
assert not any(i<=11730 for i in duplicates)
assert max(joins.values())<2
