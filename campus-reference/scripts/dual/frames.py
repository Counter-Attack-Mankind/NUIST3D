"""Private input indexing. Only time, camera constraints and derivatives leave the working cache."""
import sys,hashlib,json,time,math
from pathlib import Path
b=Path('.work/dual')
sys.path[:0]=['.work/six/packages']
import cv2 as cv,numpy as np
cv.setNumThreads(3)
clips=dict(a=Path('references/download/南信大航拍).mp4'),w=Path('references/download/随拍.mp4'))
def grab(name,overview=False):
    path=clips[name]
    c=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,5])
    assert c.isOpened() and abs(c.get(5)-30)<.001
    n=int(c.get(7));assert (c.get(3),c.get(4))==(1920,1080)
    (b/name).mkdir(parents=True,exist_ok=True)
    print(name,n,flush=True)
    dest=b/name
    if overview:
        frames=[]
        for i in np.linspace(2,n/30-3,12,dtype=int):
            c.set(1,int(i)*30);ok,f=c.read();assert ok
            tile=cv.resize(f,(368,207),interpolation=cv.INTER_AREA)
            cv.putText(tile,str(i),(7,23),0,.71,(0,220,255),2)
            frames.append(tile)
        cv.imwrite(str(b/(name+'-overview.jpg')),np.vstack([np.hstack(frames[i:i+3])for i in range(0,len(frames),3)]),[1,90])
        return
    with path.open('rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    prev=None
    log=[]
    for i in range(n):
        assert c.grab(),i
        ok,frame=c.retrieve()
        assert ok and frame.shape==(1080,1920,3)
        thumb=cv.resize(frame,(128,72),interpolation=cv.INTER_LINEAR)
        gray=cv.cvtColor(thumb,cv.COLOR_BGR2GRAY)
        change=0 if i==0 else cv.absdiff(thumb,prev).mean()
        log.append([i,round(c.get(0)/1000,6),round(float(change),3),round(float(gray.mean()),1),round(float(gray.std()),2)])
        if i%30==0:assert cv.imwrite(str(dest/f'{i//30}.jpg'),frame,[1,96])
        if i%3000==0:print(name,i,flush=True)
        prev=thumb
    assert not c.grab()
    np.save(b/(name+'-stats.npy'),np.array(log))
    (b/(name+'-source.json')).write_text(json.dumps(dict(path=str(path),sha=sha,n=n,fps=30,shape=[1920,1080],last=log[-1][1]),ensure_ascii=False),encoding='utf8')
    print(name,sha,log[-1])
if __name__=='__main__':
    for nm in clips:grab(nm,'overview' in sys.argv)
