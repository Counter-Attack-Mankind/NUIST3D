from pathlib import Path
import json
from math import *
root=Path(__file__).resolve().parents[1]
out=root/'data/processed'
def read(n):return json.loads((out/(n+'.json')).read_text(encoding='utf8'))
B,R,E,G=map(read,['buildings','roads','environment','registration'])
angle=radians(G['rotation'])
def local(p,x,y,t=0):
    a=angle+radians(t)
    return [p[0]+x*cos(a)-y*sin(a),p[1]+y*cos(a)+x*sin(a)]
def seg(p,closed=False):return list(zip(p,p[1:]+(p[:1] if closed else [])))
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def distline(p,a,b):
    x,y=b[0]-a[0],b[1]-a[1]
    t=max(0,min(1,((p[0]-a[0])*x+(p[1]-a[1])*y)/(x*x+y*y or 1)))
    return hypot(p[0]-a[0]-t*x,p[1]-a[1]-t*y)
def gap(a,b,c,d):
    if cross(a,b,c)*cross(a,b,d)<0 and cross(c,d,a)*cross(c,d,b)<0:return 0
    return min(distline(a,c,d),distline(b,c,d),distline(c,a,b),distline(d,a,b))
def inside(p,ring):
    x,y=p
    return sum((a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0] for a,b in seg(ring,True))%2
def rect(p,w,h,t=0):return [local(p,i*w/2,j*h/2,t) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def oval(p,r,length=87,n=32):
    return [local(p,r*cos(pi*(j/n+i)),r*sin(pi*(j/n+i))+length*(.5-i)) for i in range(2) for j in range(n+1) if length or j<n]
def box(p):
    x,y=zip(*p)
    return min(x),min(y),max(x),max(y)
def contacts(p,q,w=0):
    a,b,c,d=box(p)
    e,f,g,h=box(q)
    if a>g+w or e>c+w or b>h+w or f>d+w:return False
    return inside(q[0],p) or (not w and inside(p[0],q)) or any(gap(*s,*t)<=w for s in seg(p,True) for t in seg(q,not w))
sports=[item['ring'] for item in E['sports']]
def audit():
    features=[(b['id'],b['footprint']) for b in B]+[('sport'+str(i),p) for i,p in enumerate(sports)]
    issues=[]
    for i,(n,p) in enumerate(features):
        for m,q in features[:i]:
            if contacts(p,q):issues.append([n,m])
        for r in R:
            if contacts(p,r['line'],r['width_m']/2):issues.append([n,r['id']])
    groups=[{r['id']} for r in R]
    for i,r in enumerate(R):
        for t in R[:i]:
            if any(gap(*s,*v)<(r['width_m']+t['width_m'])/2 for s in seg(r['line']) for v in seg(t['line'])):
                u,v=[next(g for g in groups if k['id'] in g) for k in (r,t)]
                if u!=v:groups.remove(v);u.update(v)
    result=dict(contacts=issues,road_components=[sorted(g) for g in groups])
    (out/'audit.json').write_text(json.dumps(result,indent=2))
    print('Plan contacts',len(issues),'components',[len(g) for g in groups])
    # Real source conflicts are retained. Fail on new, unreviewed contacts.
    baseline=json.loads((root/'data/raw/review.json').read_text(encoding='utf8'))
    return result==baseline['plan'] and all(len(b['footprint'])>=3 and b['height_m']>0 for b in B)
if __name__=='__main__':assert audit()
