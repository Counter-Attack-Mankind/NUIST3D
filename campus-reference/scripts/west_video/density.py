"""Compare two locally reconstructed passes in the road frame. Fast, repeatable no-RGB checks."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
# 'site' is reserved in the stock Python module search path.
from site_metric import *
def dense(key,a,b,centre,angle):
    s=read(key)
    p=[];votes=[];t=[]
    for path in sorted((work/'stereo'/key).glob('*.npz')):
        if not (a<=int(path.stem)<=b):continue
        d=np.load(path)
        p.append(d['xyz']);votes.append(d['n']);t.append(np.full(len(p[-1]),int(path.stem)))
    if not p:raise ValueError(key)
    s.xyz=np.vstack(p).astype(float)
    anchor(s,a,b)
    f=section(s,centre,angle)
    return f(s.xyz),np.hstack(votes),np.hstack(t),f(s.track3),s.t
def plot(pt,box,name,scale=12):
    x,y,z=pt.T
    l,r,a,b=box
    ny,nx=int((b-a)*scale),int((r-l)*scale)
    channels=[]
    for lo,hi in [(1.55,23),(.48,2),(-1.,.55)]:
        m=(z>=lo)&(z<hi)
        h=np.histogram2d(y[m],x[m],bins=(ny,nx),range=((a,b),(l,r)))[0]
        channels.append(h[::-1])
    img=Image.fromarray(np.uint8(np.clip(np.log1p(np.stack(channels,axis=-1))*66+13,0,255)))
    dr=ImageDraw.Draw(img)
    for y in range(a,b,5):
        for x in range(l,r,5):
            u,v=(x-l)*scale,(b-y)*scale
            dr.line([(u-3,v),(u+3,v)],'#9a9893')
            dr.line([(u,v-3),(u,v+3)],'#9a9893')
        dr.text((0,v),str(y),fill='#c6bbbb',font_size=12)
    for x in range(l,r,5):dr.text(((x-l)*scale,2),str(x),fill='#c6bbbb',font_size=12)
    img.save(work/(name+'.png'))
if __name__=='__main__':
    for name,key,a,b in [('south','fixed/148-175/0',151,174),('north','fixed/177-204/0',180,202)]:
        pt,n,t,c,ts=dense(key,a,b,(-922.8,-116),7.6)
        print(name,len(pt),'points',np.percentile(n,[5,50,95]))
        plot(pt,(-20,20,0,105),name,10)
        np.savez(work/('d'+name+'.npz'),xyz=pt,n=n,t=t,cam=c,time=ts)
