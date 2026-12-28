"""Local-only OpenCV extraction. Keep the hand-drawn route separate from street observations."""
import sys
from pathlib import Path
sys.path.insert(0,'.work/six/packages')
import cv2 as cv, numpy as np, json, hashlib
base=Path('.work/vref')
base.mkdir(parents=True,exist_ok=True)
video=Path('references/参考视频.mp4')
assert hashlib.sha256(video.read_bytes()).hexdigest()=='a6a70e974fd52a54770ce355c5c929b0e2a67304e840c76a7cafbefa86a505a3'
if __name__=='__main__':
    c=cv.VideoCapture(str(video))
    assert c.get(cv.CAP_PROP_FPS)==30
    shots=[]
    while c.grab():
        i=int(c.get(cv.CAP_PROP_POS_FRAMES))-1
        if i%30:continue
        f=c.retrieve()[1]
        cv.imwrite(str(base/f'{i//30:03d}.jpg'),f,[1,96])
        shots.append(f[:420,:260])
    template=shots[15][245:276,164:181]
    track=[]
    for t,f in enumerate(shots):
        _,score,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(f,template,cv.TM_CCOEFF_NORMED))
        track.append([t,x+8,y+41,round(score,3)])
    (base/'markers.json').write_text(json.dumps(track))
    print(len(track),sum(row[3]>.7 for row in track))
    for t,x,y,s in track[::5]:print(f'{t} {x},{y} {s:.2f}',end=' / ')
