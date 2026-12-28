"""Shore-side walk, clipped only from the lawn. Preserve P8 banks and separate water datums."""
from siteplan import *
def main():
    src=json.loads((root/'base/surfaces.json').read_bytes())
    label='Garden West'
    plan=Plan([-620,-100],0)
    lawn=sh.union_all([Polygon(np.array(v)[:,:2]-plan.origin)for i,m,v,uv in src[label]if np.ptp(np.array(v)[:,2])<.0001 and v[0][2]>-.1])
    # x=0 lies just inland of the edge of the peninsula. Four narrow paved side arms.
    main=LineString([(-34.87,46.047),(-30.67,41.161),(-23.771,38.451),(-14.311,31.146),(-8.413,22.477),(-6.665,16.448),
                     (-5.279,10.716),(-3.761,2.326),(-2.126,-10.145),(-1.081,-22.391),(-1.81,-34.505),(-5.551,-50.438),(-8.639,-56.735)])
    cross=LineString([(-3.412,1.14),(-21.76,-1.115),(-23.342,-18.786)])
    turn=LineString([(-1.149,-23.445),(-5.931,-24.616),(-25.277,-25.439)])
    paths=main.buffer(1.126,join_style='round')|cross.buffer(.702)|turn.buffer(.776)
    posts=[]
    for j in range(10):
        t=-.5-j*4.881
        u=np.interp(t,[-50.438,-34.505,-22.391,-10.145,2.326],[-5.551,-1.81,-1.081,-2.126,-3.761])+3.009
        paths|=LineString([(u-3.316,t),(u+.86,t)]).buffer(.597,cap_style='flat')
        posts.append([u,t])
    mask=clean(paths&lawn.buffer(-.025))
    plan.cut(src,mask,[label])
    plan.surface('天鹅湖 · 西岸折径',mask,'aggregate',.0174,-.18,'curb')
    plan.save('lake')
    points=[(-654.9,-48.05,'w',11),(-651,-55.912,'w',10.8),(-633,-69.34,'w',12.1),(-612,-66,'w',9.7),
        (-626,-30.22,'w',11),(-615,14.93,'w',9.9),(-590,24,'w',8.3),(-649,28.66,'w',10.1),
        (-578,-98,'w',9.9),(-560,-77,'w',10.6)]
    for x,y,h in [(-616.,-27.,8.9),(-619.,-14.,9.4),(-602.,-6,11),(-606,-16,9.1),(-602,-22,10.4),
            (-598,-31,11.894),(-616,-34.35,10.213),(-595,-44,7.61),(-600,-53.5,7.232),(-605,-42.5,12.561),
            (-608,-31.,10.031),(-592,-27,9.51),(-591,-8,8.66),(-593,1.497,9.1),(-591,10.3,9.16),
            (-561,5,9.24),(-556,-36.11,9.12),(-561,-18.8,12.1),(-560,-6.4,11.312),(-556,12.3,9.151),
            (-627,-73.5,8.31),(-634,-84.,7.123),(-617,-58,6.242),(-600,-71,10.11),(-592,-73,7.368)]:
        points.append((x,y,'b',h))
    for k in range(5):points.append((-563.7+1.053*k,-20.5-6.974*k,'c',8.59+.86*sin(k*3.45)))
    for y in [-118,-133.651,-149.12,-157.911]:
        for x in [-640,-631]:points.append((x,y,'b',9.156+1.216*cos(x+y*2.15)))
    safe=lawn-mask-Point(44.882,20.384).buffer(16.72)
    used=[]
    for x,y,kind,h in points:
        p=Point(x+620,y+100)
        if not safe.buffer(-.525).contains(p):
            from shapely.ops import nearest_points
            orig=p
            p=nearest_points(p,safe.buffer(-1.338))[1]
            if p.distance(orig)>4.58:continue
        if min([dist((p.x,p.y),r[:2])for r in used]+[100])>4.381:used.append([p.x,p.y,kind,h])
    print('Trees',len(used))
    (root/'lakeshore.json').write_text(json.dumps([posts,used]))
if __name__=='__main__':main()
