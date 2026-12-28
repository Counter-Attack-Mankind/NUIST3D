from corridors import *
from cuttings import *
from shapely.ops import nearest_points
east=path([101,100,64])
flag=path([37])
ming=axis(5)
hill=path([(83,axis(83).length,0),(15,0,95.7751124273648),84])
campus=axis(12)

E='Campus589632384'
M='东苑主道'
F='旗阵路'
G='群英河 · 东苑主道桥'
def model():
    # Reset the third-lane width at the old outer joints, inside the tree rows.
    a=Strip(curve(east,smooth_length=2.58),[(31,2.5),(41,3.95),(60,4.82),(115,4.85),(177,4.84),(275,4.91),
             (311,5.06),(344,5.06),(368,4.81),(452,4.72),(533,4.87),(553,4.16),(573,2.5)])
    b=Strip(curve(axis(55).reverse(),[(0,0),(32,.05),(45,.22),(61,1.87),(76,2.49),(93,2.05),(109,1.86),(128,1.75),(140,.66),(145.256,0)],2.66),
            [(0,3.67),(29,3.76),(58,3.77),(90,3.57),(116,3.61),(143,3.87)])
    return a,b
def bridge_height(x,y):
    # Rise just above -10.02 m model water level; keep both river walks at their original ties.
    u=(np.asarray(x)-668.78)*.9917+(np.asarray(y)-235.92)*.128
    return -9.959+.414*smooth((16.55-abs(u))/15.7)
def run():
    sc=Scene('lr1');p=Grid(sc);plan=p.plan
    a,b=model()
    ab=[(37,3.61),(91,3.82),(161,3.3),(207,3.42),(346,3.84),(449,3.8),(484,3.74),(535,5.3)]
    bb=[(0,3.79),(30.65,3.68),(66.19,3.29),(94,4.33),(145,5.4)]
    c=Strip(curve(flag,smooth_length=2.31),[(20,2.5),(39,3.23),(80,3.61),(101,2.5),(200,2.5)])
    bw,by=linework(c,[(44,3.1),(80,4.13)],[],101,20)
    zebras=[47,99.3,153,213,286.7,354,457.3,491.5,526.33,542.65]
    w,y=linework(a,ab,zebras,573,32,True)
    w1,y1=linework(b,bb,[137.61],144,0,False)
    # Stop boxes are outside the straight-running lanes.
    for sign,u in [(-1,126),(1,139)]:
        w.append(a.mark(u-7,u+7,3.22*sign))
        for t in np.arange(u-6.95,u+6.99,1.79):
            y.append(a.local(t).apply(translate(rotate(box(-.89,-.063,.89,.063),-sign*42),0,3.995*sign)))
    for u in [10,37.3,127.6]:
        for sign in [1,-1]:w1.append(b.arrow(u+sign*.7,sign,1.77,bend=(u>125 and sign>0)or (u<11 and sign<0)))
    g1=a.lane(31.714,573)
    # The west facade and the original outline meet in different places.
    g2=merge([b.lane(),c.lane(20,101),sc.outline(sc.key(55))])
    # No surplus asphalt along the facade after the alignment changes.
    street=b.lane()
    residual=compact(g2-street-c.lane(20,101))
    g2=merge([street,c.lane(20,101)])
    print('West edge',residual.area)
    # Preserve exact former end joints on both sides of the bridge.
    g1=merge([g1,sc.outline(sc.key(101)),sc.outline(sc.key(100))])
    # Corners flared into the old spokes, never into the building courtyards.
    branchkeys=[56,62,140,124,43,47,53,33,105]
    radial=merge([sc.outline(q) for q in as_names(sc,branchkeys)])
    g=merge([g1,g2])
    land=sc.outline(E)
    e=clean(g|radial)
    radius=2.12
    fillets=compact((e.buffer(radius,quad_segs=4).buffer(-radius,quad_segs=4)-e)&land&g.buffer(2.25))
    fillets=merge([h for h in pieces(fillets)if h.area>.2])
    g=merge([g,fillets])
    # Do not rebuild the grade of the original tunnel or eastern gate approach.
    first=clean(g&sc.outline('文达地下通道 · 纵坡与挡墙'))
    print('Entry',first.area,'envelope',g.area)
    if first.area>.0001:g=clean(g-first)
    allkeys=[E,37,64,56,55,62,140,124,53,105,46,139,116,43,47,41, 'Gym plaza','D10 · 雷丁 · 入院铺地',
             'East · 群英河慢行道','East · 校门、楼前与庭院','R11 · 校内支路 · 东苑','R11 · 校内支路 · 东苑边地']
    # Resolve the other old axis names by intersection, including the short unnamed paths.
    for k,h in sc.project(g,lambda k,o:k.split()[0]in roads).items():
        if k in (sc.key(100),sc.key(101),sc.key(55)):continue
        if sc.outline(k).difference(g).area<.01:print('Would erase',k);continue
        if h.area>.005:
            p.add(k,g)
            if not k in as_names(sc,allkeys):print('additional junction',k,round(h.area,2))
    p.cut(g,[k for k in allkeys if type(k)==str and k not in p.cuts])
    p.markings(merge([g,residual.buffer(.004)]))
    p.add('交通 · 斑马线',g.buffer(.08))
    # The central span and sidewalks are a bridge above water. Both abutments
    # are modelled, so remove only the original surface over the cut.
    deck=clean(g&a.patch(310.6,346.18,-9,9))
    eastway=clean((g-deck)&a.lane(28,310.6,4.6))
    remainder=clean(g-deck-eastway)
    print('Deck, western run and east including bend',round(deck.area),round(eastway.area),round(remainder.area))
    p.target[G]=sc.key(100)
    p.target[M]=sc.key(101)
    reading=clean((remainder-a.lane(420,480))&b.lane(0,146,1.82))
    remainder=compact(remainder-reading)
    p.target['雷丁楼西 · 路面']=sc.key(55)
    # Clip the left turn paint at shared intersections.
    gap=a.lane(420,475)
    w1.extend(bw);y1.extend(by)
    white=clean((merge(w)|clean(merge(w1)-gap)))
    gold=clean((merge(y)|clean(merge(y1)-gap)))
    grade=[(box(650,220,688,254),(1.6,3.2))]
    for key,h in [(M,eastway),(G,deck),(F,remainder),('雷丁楼西 · 路面',reading)]:
        stripe(plan,key,h,white,gold,bridge_height,-10.21,grade)
    # Sidewalks, street tree openings, end ramps and parking are all cut from
    # the same terrain and step down at existing cross roads.
    bounds=clean((a.lane(48.4,562,2.81)|b.lane(0,b.length,2.07)|c.lane(32,94,1.83))-g)
    extra=clean((b.lane(0,b.length,2.53)-g)&merge([sc.outline(k) for k in ['R11 · 校内支路 · 东苑','R11 · 校内支路 · 东苑边地']]))
    verge=merge([land&bounds,residual,extra])
    for k in ['R11 · 校内支路 · 东苑','R11 · 校内支路 · 东苑边地']:p.add(k,extra)
    residual=clean(residual-g)
    from forecourt import forecourt
    excl=forecourt(sc,p,g,b,a)
    verge=compact(verge-excl)
    bounds=clean(bounds-excl)
    # Preserve the two bank paths, including their clearance under the railing.
    span=clean(a.patch(319.42,345.28,-7.63,7.63)-g)
    span=clean(span&sc.outline('Canal'))
    tips=clean((bounds&box(651,226,683,246))&(sc.outline('East · 群英河慢行道')|sc.outline(sc.key(116))))
    walk=merge([verge,span,tips])
    # include the solid shoulders over the water.
    islands=[];kerbs=[];planted=[]
    for k,o,pt in plantings(sc,bounds.bounds):
        if pt.distance(g)>3.97 or k in p.moves or k in p.specs['reserve']:continue
        cand=min([a,b,c],key=lambda x:pt.distance(x.line))
        t,d=tree_near(cand,pt.coords[0])
        w0=cand.width(t)
        if abs(d)<w0+1.0 or pt.distance(g)<.93:
            dst=cand.point(t,(w0+1.37)*np.sign(d))
            # Near a crossing filter both routes.
            if Point(dst).distance(g)<.91:
                trial=[cand.point(t+offset,(w0+1.37)*np.sign(d)) for offset in [2,-2,4,-4,6,-6]]
                dst=max(trial,key=lambda v:Point(v).distance(g))
            if Point(dst).distance(g)>.84 and land.buffer(-.15).contains(Point(dst)):
                p.relocate(k,dst,-10.038,'行道树退界')
                pt=Point(dst);t,d=tree_near(cand,dst)
        if pt.distance(walk)<.56:
            rect=cand.local(t).apply(translate(box(-.815,-.75,.815,.75),0,d))
            islands.append(rect.buffer(.056,quad_segs=2));planted.append(rect.buffer(-.087))
    beds=clean(walk&merge(islands))
    dirt=clean(beds&merge(planted))
    print('Tree pits',len(islands),'shifts',len(p.moves))
    side=clean(walk-g);edge=clean(side&g.buffer(.18,quad_segs=3))
    paving=clean(side-beds-edge)
    band=clean(beds-dirt-edge)
    dirt=clean(dirt-edge)
    p.add(E,verge)
    p.add('East · 群英河慢行道',tips)
    p.add(sc.key(116),tips)
    def level(x,y):
        u=a.station(x,y);v=b.station(x,y)
        ramp=np.ones(np.shape(u))
        for strip,stations in [(a,[*ab,*[(s,1.81) for s in zebras]]),(b,bb),(c,[(44,3.4),(80,4.26)])]:
            t=u if strip is a else v if strip is b else c.station(x,y)
            edge=sh.distance(sh.points(x,y),strip.line)
            for t0,l in stations:
                f=smooth((abs(t-t0)-l-.09)/1.57)
                ramp=np.minimum(ramp,np.maximum(f,smooth((edge-9.1)/.6)))
        return bridge_height(x,y)+.021+.132*ramp
    breaks=grade+[(box(360,176,934,272),(2.62,3.45)),(box(720,79,911,176),(3.4,2.6))]
    key='东苑主道 · 侧石和树池'
    # The old identifier remains attached to its own approach.
    rect=b.lane(0,b.length,3.1)
    walkkey='雷丁楼西 · 侧石和树池'
    for q,m,h in [(edge,'curb',level),(paving,'walk',level),(dirt,'soil',lambda x,y:level(x,y)-.071),(band,'stone',level)]:
        add_layer(plan,key,clean(q-rect),m,h,regions=breaks)
        add_layer(plan,walkkey,clean(q&rect),m,h,regions=breaks)
    skirts(plan,key,walk,level,-10.242,'curb',breaks)
    skirts(plan,key,dirt,level,lambda x,y:level(x,y)-.079,'stone',breaks)
    p.specs['boulevard']=list(a.line.coords)
    p.specs['flagstreet']=list(b.line.coords)
    p.complete('bus_east')
if __name__=='__main__':run()
