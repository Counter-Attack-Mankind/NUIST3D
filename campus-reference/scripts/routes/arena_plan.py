"""R819–R912, inner gate and gym circuit, from recorded split roads."""
from corridors import *
def circuit():
    a=Strip(axis(39),[(0,2.5),(14,2.5),(23,3.39),(29,3.39),(36,4.2),(57,4.09),(91,3.82),(105,3.82),(133,3.93),(209,3.85),(228,2.5)])
    b=Strip(axis(56),[(0,2.5),(87,2.5),(101,3.78),(270,3.78),(284,4.13)])
    c=Strip(axis(66),[(0,2.5),(77,2.5),(93,3.93),(107,4.1),(183,4.19),(192,4.21),(209,3.65),(223,2.5)])
    return a,b,c
def generate(sc):
    p=Grid(sc);plan=p.plan
    a,b,c=circuit()
    offset=lambda t:np.interp(t,[77,91,104,122,176,193,206,223],[0,0,4.62,8.17,5.32,2.26,0,0])
    tt=np.unique(np.r_[np.arange(77,223,1),c.t[2:4],223.])
    cross=Strip(curve(LineString(c.point(tt,offset(tt))),smooth_length=4),[(0,2.5),(16,3.96),(89,4.1),(112,4.16),(130,3.56),(145,2.5)])
    print('cross',cross.length)
    # Shoulder bays are separate from the full width of the two through lanes.
    west=[(52,91),(106,185)]
    east=[(108,174),(194,272)]
    road=merge([a.lane(14,228),b.lane(87,284),cross.lane(),a.patch(29,47,-6.4,3.96),
            *[s.patch(u,v,-5.58,-2.86) for s,ab in [(a,west),(b,east)]for u,v in ab]])
    road=safe(road.buffer(2.57,quad_segs=5).buffer(-2.57,quad_segs=5))
    old=compact(sc.outline(sc.key(66))&c.patch(77,223,-3,3))
    # Original #66 centreline stays on solid paving, while the painted axis follows the building.
    apron=c.patch(99,188,-6.72,6.82)
    for k in [39,56]:
        s=a if k==39 else b
        road=merge([road,sc.outline(sc.key(k))&s.patch(*( (14,228)if k==39 else (87,284)),-3,3)])
    white=[];yellow=[]
    for s,lo,hi,blocks in [(a,14,228,[(40,9),(97.8,3.95)]),(b,87,b.length,[(b.length,3.4)]),(cross,0,cross.length,[(24.6,6),(115.4,5.22)])]:
        for u,v in openings(s,blocks,lo,hi):
            if v<=u+.04:continue
            if s!=a or u>31:yellow.append(s.mark(u,v,0,.132))
            for side in (-1,1):
                white.append(s.mark(u,v,lambda w:side*(w-.28),.115))
    for s,t,sign,bend in [(a,55.2,-1,True),(a,209,1,False),(b,250,1,False),(cross,102,1,True)]:
        white.append(s.arrow(t,sign,1.65,bend))
    apron=merge([apron,old,c.patch(111,171,-23.42,0),a.patch(25,36,-12,11),a.patch(36,45,-10,-3)])-road
    # Low footway and turf edge. Protect the existing entrance ramps and the athletics track.
    walks=merge([a.patch(46,209,3.65,5.04),b.patch(103,274,3.45,5.34)])-road-apron
    omit=merge([sc.outline('东苑田径场 1057168417'),sc.project(box(740,300,880,481),lambda k,o:k=='W478388467 · 东苑体育馆',maxz=-7)['W478388467 · 东苑体育馆']])
    print('intersect', (road&omit).area,(road&omit).bounds);road=compact(road-omit)
    apron=compact(apron-omit)
    walks=compact(walks-omit-sc.outline('D10 · 体育馆 · 下穿地坪').buffer(.15))
    curb=compact(walks&road.buffer(.168))
    footprint=merge([road,apron,walks])
    allowed=as_names(sc,[39,56,66,103,'Campus589632384','D10 · 体育馆 · 下穿地坪','East · 校门、楼前与庭院','Garden East','交通 · 中心黄线','交通 · 边缘白线','R11 · 沿路土坡和中央绿带','R11 · 场地外缘'])
    hits=sc.project(footprint,maxz=-8,report=True)
    for k,g in hits.items():
        if k in allowed:p.add(k,footprint)
        else:print('Other',k,g.area);assert g.area<.15
    stripe(plan,'体育馆环道及科创楼前',road,merge(white),merge(yellow),-9.964,-10.18)
    add_layer(plan,'体育馆 · 北坪与门楼前',apron,'paving',-9.937,-10.18)
    add_layer(plan,'体育馆 · 侧廊',walks-curb,'walk',-9.855,-10.18)
    add_layer(plan,'体育馆 · 侧廊',curb,'curb',-9.855,-10.18)
    p.specs['axis']=[s.p.tolist()for s in (a,b,cross)]
    print('Paved',road.area,apron.area,walks.area)
    retire=[]
    for k,o,pt in plantings(sc,footprint.buffer(12).bounds):
        ta,da=tree_near(a,o['pos'][:2]);tc,dc=tree_near(c,o['pos'][:2])
        if (80<tc<190 and -23<dc<15) or (18<ta<39 and abs(da)<13):
            retire.append(k);continue
        if pt.distance(footprint)>.63:continue
        s=min((a,b,c),key=lambda line:pt.distance(line.line))
        u,d=tree_near(s,o['pos'][:2])
        xy=s.point(u,math.copysign(6.95 if s==c else 6.27,d))
        if Point(xy).distance(footprint)<.47 or Point(xy).distance(omit)<.5:retire.append(k);continue
        p.relocate(k,xy,-10.063,'侧带净空')
    # Place the same individuals along the documented rows. Projecting upper
    # volumes disallow crowns where a trunk alone could have fitted.
    canopy=sc.outline('W478388467 · 东苑体育馆')
    for k,v in list(p.moves.items()):
        if Point(v[:2]).distance(canopy)<1.1:
            retire.append(k);p.moves.pop(k)
    from network import Surface
    sf=Surface(sc.name)
    # Candidate planting bands follow R834 (west verge), R878 (track corner)
    # and R885–910. Exclude all hard surfaces and keep access to the track.
    pts=[a.point(t,d)for d in [-9.37,-13.12] for t in np.arange(52,215,2.02)]
    pts+=[b.point(t,d)for d in [-8.86,-12.19]for t in np.arange(103,278,2.05)]
    pts+=[c.point(t,d)for d in [-9.31,9.24]for t in np.arange(195,238,2.05)]
    pts+=[a.point(t,d)for d in [6.54,9.44] for t in np.arange(52,75,1.98)]
    pts+=[a.point(t,d)for d in [-14.7,-18.7] for t in np.arange(30,40,1.85)]
    pts=np.array(pts)
    tp,h,key=sf.cast(pts,-7.4)
    use=(tp==3)&(np.abs(h+10)<.28)
    pts=pts[use];h=h[use]
    roots=np.array([p.moves.get(k,o['pos'])[:2] for k,o,pt in plantings(sc,(690,274,895,530)) if k not in retire])
    margin=np.linalg.norm(pts[:,None,:]-roots,axis=-1).min(axis=1)
    avoid=merge([footprint,canopy,*[sc.outline(k) for k in ['W862952681 · 科创3号楼','W862952682 · 南气宾馆','W862952683 · 科创2号楼','东苑田径场 1057168417']]])
    fit=sh.distance(sh.points(pts),avoid)>1.21
    relief={}
    for k in sorted(retire,key=lambda k:(sc.db[k]['size'][2],k),reverse=True):
        o=sc.db[k]
        legal=np.where(fit&(margin>(3.8 if o['size'][2]>2 else 1.13)))[0]
        assert len(legal)>0,k
        cost=np.linalg.norm(pts[legal]-o['pos'][:2],axis=1)-np.minimum(margin[legal],7)*2.6
        i=legal[cost.argmin()]
        p.relocate(k,pts[i],h[i]-.046,'R834 / 878 / 885 阔叶侧列')
        if o['size'][2]>2:relief[k]=round(max(8.8,min(13.1,o['size'][2]*1.216)),3)
        margin=np.minimum(margin,np.linalg.norm(pts-pts[i],axis=1))
    p.specs['relief']=relief
    print('moves',len(p.moves),'perimeter rows',len(retire))
    p.complete('gym_plan')
if __name__=='__main__':generate(Scene('s82'))

