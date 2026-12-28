"""B134–264 distributor roads at Fengyun theatre and Mingde; M8–61, R620–670."""
from bus_east import *
LAWN='Central · 草坪'
YARD='Central · 老校门与公共楼前庭'
KEY='中苑干道 · 车道'
def paths():
    c=Strip(curve(campus,[(567,0),(581,.058),(595,1.86),(601,3.32),(608,2.97),(617,1.12),(636,.17),
          (655,.53),(675,.01),(685,-.26),(694,-.12),(705,.41),(718,-.03),(732,-.27),(741,.02),(751,0)],3.08),
          [(245,2.5),(261,3.38),(282,3.93),(376,4.04),(383,3.21),(391,2.5),
          (572,2.5),(583,3.71),(610,4.08),(634,4.25),(659,3.93),(677,3.66),(684,3.34),
          (707,3.29),(719,3.33),(730,3.21),(742,3.69),(759,3.93),(830,3.96),
          (879,3.84),(902,3.44),(913,2.5)])
    m=Strip(curve(ming,[(182,0),(226,0),(242,.32),(254,0),(296,0),(315,-.42),
                         (342,-.76),(366,-.68),(384,0)],2.63),
                [(174,2.5),(194,3.41),(224,3.56),(248,3.67),(288,3.54),
                 (311,3.70),(325,4.62),(368,4.75),(384,4.21)])
    h=Strip(curve(hill,smooth_length=3.15),[(0,3.79),(16,3.61),(28,3.44),(76,3.38),(126,3.44),(168,3.51),(178,3.74)])
    return c,m,h
def grades(h):
    # The line east of the theatre drops under its raised forecourt, then climbs
    # gently toward the college buildings. The eastern branch ties at grade.
    def ramp(x,y):
        u=h.station(x,y)
        return .033-.49*smooth((u-5)/23.6)+.728*smooth((u-34.5)/33.)-.238*smooth((u-68.5)/41.35)
    def road(x,y):
        v=sh.distance(h.line,sh.points(x,y))
        u=h.station(x,y)
        inner=6.94+np.where(np.abs(u-27.15)<8,1.1,0)
        w=1-smooth((v-inner)/np.where(np.abs(u-27.15)<8,13.56,6.7))
        return .033+(ramp(x,y)-.033)*w
    return road
def terrace(h,t):
    return .069+1.20*smooth((np.asarray(t)-25.73)/4.08)*(1-smooth((np.asarray(t)-62)/26))
def region(h):
    return [(box(115,-17,166,99),(1.16,1.17))]
def apply():
    sc=Scene('east3');p=Grid(sc);plan=p.plan
    c,m,h=paths();region3=region(h)
    H=grades(h)
    print('lengths',c.length,m.length,h.length)
    road=lambda i:clean(sc.outline(sc.key(i)))
    orig=merge([road(83),road(84)])
    # Retain the actual spokes and the tunnel mouths including all earlier D10 handwork.
    a=merge([c.lane(245,391),c.lane(571.9,913.6)])
    d=merge([m.lane(174,385.52),h.lane(),orig])
    forecourt=m.patch(317,377.82,-5.1,8.43)
    street=merge([a,d,forecourt])
    # Close small gaps to the old branches around the two bends.
    spokes=merge([road(i)for i in [5,12,15,21,23,24,45,67,82]]+[sc.outline('R11 · 校内支路 · 中苑')])
    land=clean(sc.outline(LAWN));yard=clean(sc.outline(YARD))
    n=clean(street|spokes)
    joins=compact(((n.buffer(2.38,quad_segs=5).buffer(-2.38,quad_segs=5)-n)&land)&street.buffer(2.5))
    joins=merge([q for q in pieces(joins)if q.area>.22])
    # Regrade feeder 24 only on its existing cross section. The old grade returns by 22 m.
    branch=clean(road(24)&h.patch(19,36,-23,0))
    # The slope around building 21 ties to its earlier alignment.
    sub=merge([road(21),sc.outline('R11 · 校内支路 · 中苑')])
    extra=clean(sub&h.patch(73,85,-14.22,0))
    body=merge([street,joins,branch,extra])
    portal=merge([sc.outline(k)for k in ['文达地下通道 · 纵坡与挡墙','文畅地下通道 · 纵坡与挡墙']])
    cD=merge([sc.outline('D10 · 沁园路口 · '+t)for t in ['路面','白线','黄线','无障碍铺地','行道与转角']])
    body=compact(body-portal-cD)
    f=merge([Polygon(o['footprint'])for o in buildings.values() if -370<o['centre'][0]<362])
    print('overlap',round((body&f).area,3),np.round((body&f).bounds,2).tolist())
    for k,o in buildings.items():
        if not -370<o['centre'][0]<362:continue
        g=Polygon(o['footprint'])&body
        if g.area>.001:print(' wall',k,o['name'],round(g.area,2),np.round(g.bounds,2).tolist())
    cb=[(262.74,3.84),(325,2.04),(375.23,2.1),(395,3.2),(611,4.49),(633.66,4.31),
        (677.72,3.75),(741.73,5.76),(845.1,7.34)]
    mb=[(248.66,6.22),(314,3.13),(380.71,6.1)]
    hb=[(0,5.26),(27.17,4.12),(79.24,3.73),(122.91,3.39),(178.35,5.76)]
    w,y=linework(c,cb,[270.23,327.94],391,245)
    w0,y0=linework(c,cb,[627.6,683,750,836.32],913,572)
    w.extend(w0);y.extend(y0)
    w0,y0=linework(m,mb,[239.38,257.73,376],385,174)
    w.extend(w0);y.extend(y0)
    w0,y0=linework(h,hb,[20.5,83.42,128.38,170.1],178,0,False,True)
    w.extend(w0);y.extend(y0)
    for u in [12.02,161.11]:
        for sign in [-1,1]:w.append(h.arrow(u+.74*sign,sign,1.63,bend=sign<0 and u<13))
    for t in [723.8,757.6]:
        for sign in [-1,1]:w.append(c.arrow(t,sign,1.73,bend=(sign>0)==(t<730)))
    # Loading area in front of Mingde.
    y.extend([m.mark(355,373,7.93),m.mark(355,373,5.21)])
    for u in np.arange(355.8,372.6,2.79):
        y.append(m.local(u).apply(translate(rotate(box(-1.747,-.054,1.747,.054),-49),0,6.52)))
    for way,upto,skip in [(24,22.8,4.4),(21,13.5,4.)]:
        v=Strip(curve(axis(way),smooth_length=1),[(0,2.5)])
        wv,yv=linework(v,[],[],upto,skip)
        w.extend(wv);y.extend(yv)
    # The tree median belongs to the plaza end, not to the through route.
    white=merge(w);gold=merge(y)
    print('new station',np.round(c.point([245,391,572,601,610,633,678,741,845,913]),2).tolist())
    a0=clean(body&h.patch(0,26.23,-26,12)-c.lane(700,793))
    a1=clean(body&h.patch(121.52,178.62,-7.6,6.03)-m.lane(222,275))
    p.target['风云剧场 · 车道']=sc.key(83)
    p.target['理政楼北 · 车道']=sc.key(84)
    for k,q in [('风云剧场 · 车道',a0),('理政楼北 · 车道',a1),(KEY,clean(body-a0-a1))]:
        stripe(plan,k,q,white,gold,H,-.95,region3)
    items=[LAWN,YARD,5,12,15,21,23,24,45,67,82,'R11 · 校内支路 · 中苑','R11 · 校内支路 · 中苑边地','风云赛场 · 入口4','气象谷门岗连接','气象谷门岗广场',
            '气象学院门前环路','Footways plaza']
    for k,q in sc.project(body,lambda k,o:k.split()[0]in roads).items():
        if k not in as_names(sc,items+[83,84]):
            print('add',k,q.area)
            items.append(k)
    p.cut(body,items)
    p.markings(body)
    p.add('交通 · 斑马线',body)
    p.specs.update(central=list(c.line.coords),mingde=list(m.line.coords),rise=list(h.line.coords))
    margins(sc,p,land,yard,body,c,m,h,H,cb,mb,hb,portal,cD)
    p.complete('bus_central')



def margins(sc,p,land,yard,body,c,m,h,H,cb,mb,hb,portal,cD):
    plan=p.plan
    # Sidewalks merge into the surviving plazas where geometrically possible.
    # Match the measured ground footprint, not the historic OSM block.
    bounds=merge([m.lane(186,380,3.87),c.lane(249,384,2.97),c.lane(573,910,3.69),h.lane(0,h.length,4.34),
                  h.patch(28.2,80,3.45,10.9),h.patch(20,36,-20,-1.52),h.patch(74,83,-15.8,-1.58)])
    terrain_keys=[LAWN,YARD]
    retain=merge([portal,cD,body])
    walk=compact((bounds&merge([land,yard]))-retain)
    # Kerbside strip at Mingde runs to the foot of the entrance.
    plaza=compact(m.patch(315,373.42,3.72,11.65)&(land|yard)-retain)
    walk=merge([walk,plaza])
    # West terrace faces the sloping road; tie into the existing theatre stair.
    upper=compact(walk&h.patch(29.99,90,3.40,11.61))
    steps=[compact(h.patch(26.25+j*.34,26.25+(j+1)*.34,3.79,7.51)&walk)for j in range(11)]
    step=merge(steps)
    for j,q in enumerate(steps):
        assert q.area>1.13,q.area
        z=-.412+(j+1)*1.696/11
        add_layer(plan,'风云剧场 · 接坡台阶',q,'paving',z)
        skirts(plan,'风云剧场 · 接坡台阶',q,z,-.542,'curb')
    walk=compact(walk-step)
    crest=compact(upper&h.patch(29.99,90,3.40,3.71))
    # North side of wind and cloud stadium. B205 and B220 raised grass strip.
    strip=compact(walk&c.patch(576,675,lambda w:w+.126,lambda w:w+2.48))
    # Leave access at the former gateways.
    strip=compact(strip-c.lane(601.67,619.38,2.87)-c.lane(630.26,637.81,3.05))
    island=clean(m.local(302).apply(translate(box(-11.54,-.042,11.54,.042).buffer(1.396,quad_segs=8),0,5.516))&walk)
    # Trees need a real recessed planting surface, not pavement clipping the trunks.
    top=compact((walk&h.patch(32,85,4.8,10.92))|strip|island)
    curb=compact(walk&body.buffer(.163,quad_segs=4)-upper-strip)
    pits=[];earth=[];trees={}
    for k,o,pt in plantings(sc,walk.bounds):
        if pt.distance(walk)>5.85:continue
        q=min([h,m,c],key=lambda s:pt.distance(s.line))
        u,d=tree_near(q,pt.coords[0])
        x,y=pt.coords[0]
        # Shift previously registered trunks just enough for the widened approaches.
        if pt.distance(body)<.85 or q==h and d<0 and 35<u<175 and -7.9<d:
            choice=None
            for du in [0,-1.6,1.6,-3.44,3.44,-5,5]:
                if choice is not None:break
                for val in [1.39,2,2.65,3.16,4.28]:
                    z=q.point(u+du,(q.width(u+du)+val)*np.sign(d));pool=Point(z)
                    if pool.distance(body)>1 and walk.buffer(-.39).contains(pool) and not any(np.linalg.norm(np.array([i,j])-z)<2.19 for i,j,_ in trees.values()):
                        choice=z;break
            if choice is not None:
                x,y=choice;pt=Point(x,y);u,d=tree_near(q,choice)
            else:print('CHECK_TREE',k,pt,pt.distance(body))
        if pt.distance(walk)>.52:continue
        trees[k]=[float(x),float(y),q]
        if pt.distance(top)<.07:continue
        rect=q.local(u).apply(translate(box(-.801,-.702,.801,.702),0,d))
        pits.append(rect.buffer(.044,quad_segs=2));earth.append(rect.buffer(-.073))
    for t in [58.74,68.39]:
        rect=h.local(t).apply(translate(box(-.805,-.706,.805,.706),0,-4.82))
        pits.append(rect.buffer(.039,quad_segs=2));earth.append(rect.buffer(-.064))
    rv=merge([curb,top,upper])
    recess=compact((merge(pits)&walk)-rv)
    dirt=compact(recess&merge(earth))
    rim=compact(recess-dirt)
    normal=compact(walk-merge([top,curb,recess,upper]))
    rose=compact(normal&merge([h.patch(8,177,-12,-.142),c.patch(574,682,-12,-.1)]))
    print('Walk, high side, turf, pits',round(walk.area),round(upper.area),round(top.area),len(pits))
    # Sidewalk and the ramped foot at junctions share one height function.
    def sidewalk(x,y):
        level=H(x,y)
        pt=sh.points(x,y)
        ramp=np.ones(np.shape(x))
        for a,junctions in [(c,cb),(m,mb),(h,hb)]:
            t=a.station(x,y)
            r=sh.distance(pt,a.line)
            f=np.ones(np.shape(t))
            for t0,d in junctions:
                f=np.minimum(f,smooth((abs(t-t0)-d+.07)/1.47))
            ramp=np.minimum(ramp,np.maximum(f,smooth((r-8.27)/1.37)))
        return level+.019+.123*ramp
    def high(x,y):
        t=h.station(x,y)
        d=sh.distance(sh.points(x,y),h.line)
        return terrace(h,t)*(1-.965*smooth((d-7.16)/3.41))+.015
    def soil(x,y):
        pt=sh.points(x,y)
        return np.where(sh.distance(pt,upper)<.004,high(x,y)-.048,
                  np.where(sh.distance(pt,island)<.004,sidewalk(x,y)+.188,sidewalk(x,y)+.098))
    def bottom(x,y):return sidewalk(x,y)-.07
    def crown(x,y):return high(x,y)+.043
    cap=compact(upper-top-crest)
    regions=region(h)+[(box(112,80,260,206),(2.36,2)),(box(-25,-62,315,35),(2.6,2.02)),
                       (box(-356,-128,-191,-61),(2.43,1.99))]
    # Independent real vertical cuts where surfaces change level.
    pieces0=[(normal-rose,'walk',sidewalk),(rose,'block',sidewalk),(curb,'curb',sidewalk),(rim,'stone',sidewalk),
             (dirt,'soil',bottom),(cap,'paving',high),(crest,'paving',crown),(top,'grass',soil)]
    key='中苑干道 · 路缘与人行道'
    for v,mat,fn in pieces0:add_layer(plan,key,compact(v),mat,fn,regions=regions)
    skirts(plan,key,walk-upper-top,sidewalk,-.782,'curb',regions)
    skirts(plan,key,upper,high,-.725,'paving',regions)
    skirts(plan,key,crest,crown,lambda x,y:high(x,y)-.028,'curb',regions)
    skirts(plan,key,top,soil,-.179,'stone',regions)
    skirts(plan,key,dirt,sidewalk,lambda x,y:bottom(x,y)-.006,'stone',regions)
    p.cut(merge([walk,step]),terrain_keys)
    for k,(x,y,q) in trees.items():
        pt=Point(x,y)
        z=(soil if pt.distance(top)<.005 else high if pt.distance(upper)<.007 else bottom)(float(x),float(y))
        p.relocate(k,(x,y),float(z)-.061,'人行道树池贴地')
    # Evaluate pole and wall control nodes at the exact terrain levels.
    for t in [30,33,40,52,65,79,87]:
        print('levels',t,round(H(*h.point(t)),3),round(high(*h.point(t,3.75)),3))
    p.specs['west']=[[float(t),float(h.width(t)),float(crown(*h.point(t,3.56)))] for t in np.linspace(30.24,87.33,44)]
    # Actual substrate of new street furniture.
    p.specs['fresh']=[[*h.point(t,-4.82),float(bottom(*h.point(t,-4.82)))-.053]for t in [58.74,68.39]]
    p.specs['sidegrade']=[[float(t),float(sidewalk(*h.point(t,-7.27)))]for t in np.arange(0,178,.4)]
    p.specs['east']=[[float(t),float(sidewalk(*h.point(t,-4.74)))]for t in np.arange(.1,178,.43)]
    p.specs['slope']=[[float(t),float(H(*h.point(t)))]for t in np.arange(.1,178,.43)]
    print('Planted',len(trees),len(p.moves))
if __name__=='__main__':apply()
