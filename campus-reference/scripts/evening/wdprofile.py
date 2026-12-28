import numpy as np, json
from pathlib import Path
profile=np.array(json.loads(Path('data/central/relief.json').read_text(encoding='utf8'))['crossings']['文达']['profile'])
d=np.diff(profile[:,:2],axis=0)
norm=d[:,::-1]*[-1,1]/np.linalg.norm(d,axis=1)[:,None]
norm=np.vstack([norm[0],(norm[:-1]+norm[1:])/2,norm[-1]])
norm/=np.sum(norm**2,axis=1)[:,None]
def coord(i,t,d,z=None):
    r=profile[i]+t*(profile[i+1]-profile[i]);n=norm[i]+t*(norm[i+1]-norm[i])
    return (*(r[:2]+n*d),r[2]if z is None else z)
def sect(p):
    x,y=p[:2]
    i=max(0,min(8,int(np.searchsorted(profile[:,0],x)-1)))
    for j in [i,min(8,i+1),max(0,i-1)]:
        a=profile[j,:2]
        t,d=np.linalg.solve(np.column_stack([profile[j+1,:2]-a,norm[j]]),np.array([x,y])-a)
        for _ in range(4):t,d=np.linalg.solve(np.column_stack([profile[j+1,:2]-a,norm[j]+(norm[j+1]-norm[j])*t]),np.array([x,y])-a)
        if -1.e-4<=t<=1.0001:return j+t,d
    return -1,100
