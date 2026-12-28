"""Follow the outside of each turn as well as its centre, in metres."""
from alignment import axes
from corridors import *

joins=[(11,152),(14,102),(20,24),(34,44),(44,81),(47,141),(54,109),
       (67,149),(78,131),(102,103),(108,109),(125,183),(137,138),
       (151,152),(175,176),(179,179)]
def slope(x,y):
    # Match both downhill grades on the south verge of the lower access road.
    return -1.184-.123*(x-429.871)-.046*(y+75.771)
level=[slope,-9.95,.031,.0335,.037,-9.965,.048,.043,.044,-9.945,.052,.044,-9.947,-9.956,.047,.048]
grass={'Central · 草坪','R11 · 沿路土坡和中央绿带','R11 · 场地外缘','Garden West','West-lawn','Campus589632384'}
def points(src):
    lines=axes(src)
    for (i,j),h in zip(joins,level):
        xy=next(x for x in (lines[i].coords[0],lines[i].coords[-1]) if lines[j].distance(Point(x))<.005)
        w=min(list(roads.values())[n]['width_m']/2 for n in (i,j))
        yield i,j,xy,w,h

def build():
    sc=Scene('wd3')
    p=Grid(sc);total=0
    for i,j,xy,w,h in points('wd3'):
        disk=clean(Point(xy).buffer(w,quad_segs=28))
        hits=sc.project(disk,maxz=-8 if xy[0]>495 else 2)
        lawn=merge([g for k,g in hits.items() if k in grass])
        deck=merge([g for k,g in hits.items() if k not in grass and not k.startswith(('桥栏','D10 · 天鹅湖 · 抱鼓柱帽'))])
        patch=compact(lawn-deck,.0002)
        assert patch.area>.01 and patch.area<5.1
        for k in hits:
            if k in grass:p.add(k,patch)
        mat='West asphalt' if w>2 else 'aggregate'
        if i==137:mat='E5 · 红色慢行道'
        if i==47:mat='walk'
        if i==78:mat='NUIST_VTarmac'
        if i in (54,108):mat='paving'
        name='路口圆角 · '+str(i)+'-'+str(j)
        add_layer(p.plan,name,patch,mat,h,-1.65 if i==11 else -10.19 if h<0 else -.19)
        print(name,round(patch.area,4),mat)
        total+=patch.area
    print('area',total)
    p.complete('corners_plan')

def survey(src):
    from network import Surface,probe_height
    sf=Surface(src)
    defects=[]
    for i,j,xy,w,_ in points(src):
        t=np.linspace(0,2*np.pi,360,endpoint=False)
        q=np.array(xy)+np.dstack([np.cos(t),np.sin(t)])*np.linspace(.05,.98,24)[:,None,None]*w
        cls,z,k=sf.cast(q,probe_height(i,q))
        bad=(cls<1)|(cls>2)
        if bad.any():defects.append([i,j,int(bad.sum()),Counter(sf.keys[t]for t in k[bad]).most_common(2)])
    print(src,defects,sum(r[2] for r in defects),'of',len(joins)*24*360)
if __name__=='__main__':
    if len(sys.argv)==1:build()
    else:survey(sys.argv[1])
