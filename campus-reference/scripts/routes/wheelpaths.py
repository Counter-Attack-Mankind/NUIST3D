"""Fine lateral probes between the end caps, including both wheel paths.
Classified upper surfaces only. Route 141 passes under projecting canopies.
"""
from alignment import axes
from network import *
from corridors import unit,normal
def check(src):
    sf=Surface(src)
    found=[];totals=Counter()
    for i,g in axes(src).items():
        row=list(roads.values())[i]
        pedestrian=row['tags']['highway'] in ('footway','path','steps','cycleway','pedestrian') or i==67
        width=min(.735 if pedestrian else 1.52,row['width_m']*.35)
        t=np.linspace(.078,g.length-.078,max(2,1+math.ceil(g.length/.149)))
        p=sh.get_coordinates(sh.line_interpolate_point(g,t))
        n=normal(unit(np.gradient(p,axis=0)))
        lateral=np.linspace(-width,width,17)
        xy=p[:,None]+n[:,None]*lateral[None,:,None]
        cls,z,j=sf.cast(xy,probe_height(i,xy))
        good=(cls==1)|(cls==2)
        diff=np.abs(np.diff(z,axis=0,prepend=z[:1]))
        for key,m in [('void',cls==-1),('other',(cls>2)),('jump',diff>.142)]:
            totals[key]+=int(m.sum())
            totals[key+'Axis']+=int(m[:,8].sum())
            for a,b in groups(m.any(1)):
                r,c=np.where(m[a:b])
                q=np.argmin(abs(c-8))
                x,y=xy[r[q]+a,c[q]]
                names=Counter(sf.keys[k]for k in j[r+a,c])
                found.append([i,key,round(t[a],2),round(t[b-1],2),len(r),round(min(abs(lateral[c])),2),round(float(x),3),round(float(y),3),max(names,key=names.get)])
        totals['surveys']+=len(t)
        totals['probes']+=cls.size
    print(src,totals,len(found))
    with (base/src/'wheels.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f)
        w.writerow(['i','kind','start','end','hits','offset','x','y','key']);w.writerows(found)
if __name__=='__main__':check(sys.argv[1])
