"""Secondary service route at Linjiang, traced against R1750–1793 and campus2–4."""
from lake_plan import *
from PIL import Image,ImageFont,ImageDraw
import cv2
from shapely.affinity import rotate as turn
SOUTH='临江楼 · 湖侧消防通道'
RIM='临江楼 · 侧石与消防区外铺地'
PAT='临江楼 · 架空层出口和湖侧园路'
HILL='临江楼 · 湖岸起伏花境'
pier='见山园 · 湖边栈道'
fore='D10 · 临江楼 · 架空层铺地'
def spline(xy):
    t,fn,s=knots(xy,.97)
    return LineString(fn(s)).simplify(.012)
def drive():
    pts=[(-605.38,-239.55),(-603.78,-243.98),(-603.37,-249.33),(-603.66,-258.5),(-603.32,-272.41),
         (-601.07,-284.92),(-599.67,-296),(-596.69,-303.5),(-590.93,-314.81),
         (-587.57,-323.82),(-582.08,-331.1),(-578.13,-340.25),(-573.26,-354.5),
         (-570.37,-362.7),(-568.26,-373.61),(-565.74,-379.08),(-562.98,-388.95),(-561.13,-397.42),(-562.18,-407.88),(-563.476,-417.84),
         (-565.78,-424.42),(-573.221,-429.39),(-582.472,-434.441),(-589.424,-437.41),(-595.648,-438.469),(-598.731,-439.884)]
    line=spline(pts)
    return Strip(line,[(0,4.6),(3.26,3.34),(8,2.42),(15.6,2.42),(18.2,3.982),(48.97,3.982),
        (52.3,3.41),(59.21,3.41),(66,2.24),(104,2.173),(126,2.047),(130,2.93),(137.09,3.143),
        (140,2.067),(151,2.047),(164,2.184),(178,2.129),(197,2.42),(215,2.25),(221,2.22),(228,3.66),(235,4.47)])
def textshape(c):
    font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',504)
    im=Image.new('L',(600,600))
    ImageDraw.Draw(im).text((300,300),c,font=font,fill=255,anchor='mm')
    rings,par=cv2.findContours((np.asarray(im)>128).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
    pts=[(cv2.approxPolyDP(x,3.7,True).reshape(-1,2)-300)/490 for x in rings]
    return merge([Polygon(r,[pts[k] for k,line in enumerate(par[0]) if line[3]==i and len(pts[k])>=3]).buffer(0)
                   for i,r in enumerate(pts) if par[0,i,3]<0 and len(r)>=3])
def no_parking(a,t):
    # Inlay the paint and leave the asphalt in letter counters.
    result=[a.patch(t-1.8,t+1.8,-1.92,1.92)-a.patch(t-1.651,t+1.651,-1.766,1.766)]
    for v,text in [(.52,'消防车道'),(-.52,'禁止停车')]:
        for i,c in enumerate(text):
            raw=turn(textshape(c),-90,origin=(0,0))
            xy=sh.get_coordinates(raw)*.48+[-v,.818*(1.5-i)]
            g=sh.set_coordinates(raw,a.point(t-xy[:,0],xy[:,1]))
            result.append(g)
    return merge(result)
def layers(p,a):
    sc=p.sc;plan=p.plan
    # Trim the old estimate where the new view resolves the footway as a drive.
    trim=merge([box(-618,-393.81,-552,-267),box(-597.564,-443,-544,-393.81)])
    red='水云方 · 西苑红色步行桥'
    access='Central · 游泳馆桥头及沿湖路'
    drivewayEdge=clean(sc.outline('R682188144_0 service'))
    span=clean(sc.outline(red)&trim)
    previous=compact(sc.outline(access)&trim)
    p.add(access,trim)
    old=compact(sc.outline('WY-WALK')&trim)
    p.add('WY-WALK',trim)
    # Drop the kerb to carriageway height at the bridge approach.
    v,m=sc.tops('P8 road')
    stop=compact(sh.union_all(sh.polygons(v[m<3,:,:2]))&box(-623,-260,-585,-224)).buffer(.001)
    end=merge([compact(sc.outline('WY-WALK')-trim),span,drivewayEdge])
    driveway=a.lane()
    border=a.lane(expand=.202)
    base=compact(border-stop-end)
    tar=compact(driveway&base)
    for k in ['PATH-R682188144_0','KERB-R682188144_0','交通 · 边缘白线']:
        p.add(k,base)
    p.add('P8 avenue',border.buffer(.163))
    p.add('P8 road',base)
    p.add('P8 banks',border)
    p.specs['lin']=list(a.line.coords)
    def level(x,y):
        return .052+.02*smooth((y+249.9)/6.8)-.019*smooth((-y-416)/9)+.146*smooth((-y-295)/18)*smooth((342+y)/22)
    zones=[(box(-617,-344,-570,-293),(1.75,1.23)),(box(-617,-251,-594,-238),(1.88,1.09)),(box(-579,-427,-557,-415),(1.53,1.42))]
    yellow=merge([no_parking(a,t)for t in [32.8,111.83,149.45,180.77,219.01]])
    stripe(plan,SOUTH,tar,Polygon(),yellow,level,-.142,zones)
    add_layer(plan,RIM,base-tar,'curb',lambda x,y:level(x,y)+.023,-.132,regions=zones)
    # Connect from the arcade to the road, rather than dead-ending on the lawn.
    spur=[ [(-614.1,-259.7),(-609,-259.1),(-602,-262)],
           [(-613.5,-278.46),(-606.15,-279.13),(-602,-278)],
           [(-613.18,-296.4),(-607,-296.2),(-598,-293.2)],
           [(-611.11,-309),(-605.14,-306.9),(-599.52,-308.16),(-593.14,-312.7)],
           [(-605,-322.22),(-599,-318.23),(-594,-319.64),(-588,-322.8)],
           [(-595.6,-341.11),(-587.05,-344.31),(-580.68,-343.67),(-575.56,-341.53)],
           [(-584,-361.86),(-578.11,-360.55),(-572,-357.8)],
           [(-582.6,-381),(-575,-377.19),(-568,-378.9)] ]
    paths=[spline(xy).buffer(w,quad_segs=7)for xy,w in zip(spur,[1.52,1.78,1.59,1.37,1.41,1.39,1.13,1.5])]
    paths.append(Polygon([(-578.08,-394.52),(-569.4,-394.5),(-565.13,-391.36),(-561.24,-391.9),(-561.9,-400.36),(-578,-399.57)]))
    paths.append(Polygon([(-566.22,-422.21),(-562.44,-422.47),(-563.36,-427.45),(-569.06,-428.08)]))
    paths.append(Polygon([(-592.12,-320.04),(-594.28,-324.11),(-591.75,-325.02),(-585.72,-325.13),(-587.94,-319.8)]))
    paths.append(spline([(-587,-299.89),(-586.47,-302.62),(-587.34,-307.82),(-585.32,-312.17),(-584.1,-319.52),(-579.06,-324.52),(-572.5,-338.5),(-564.48,-353.34),(-559.51,-367.04),(-559.22,-375.75),(-560.36,-384.8),(-562.15,-390.62)]).buffer(1.027))
    # Timber landings and their necks.
    decks=[];timber=[]
    edge=compact(sc.outline('Lake')&box(-610,-410,-525,-228))
    for y,w,d in [(-257.28,8.71,4.17),(-288.41,8.77,4.39),(-317.48,9.841,4.09),(-341.46,9.37,5.41),(-376.88,7.27,3.76)]:
        def xat(y):return (edge&LineString([(-615,y),(-527,y)])).bounds[0]
        ang=math.degrees(math.atan2(-10,xat(y-5)-xat(y+5)))
        x=xat(y)-.531
        unit=Plan((x,y),ang)
        footprint=unit.apply(box(-w*.5,-d*.5,w*.5,d*.5))
        t=a.station(x,y)
        paths.append(LineString([a.point(t),(x,y)]).buffer(1.34))
        decks.append([x,y,ang,w,d,float(t)])
        timber.append(footprint)
    p.specs['decks']=decks
    woods=merge(timber)
    existing=merge([sc.outline(k)&box(-625,-398,-538,-230)for k in ['P8 banks',fore,'V9 LIN apron']])
    aprons=compact(merge(paths)-base-existing-woods-end)
    def height(x,y):
        distance=sh.distance(sh.points(x,y),base)
        rise=smooth(1-distance/4.8)
        return .062+rise*(level(x,y)-.062)
    add_layer(plan,PAT,aprons,'paving',height,-.14,regions=zones)
    # D10 and P8 apron heights are fixed. Rise into the outside stair and duck down by the tower.
    print('decks',np.round(decks,2),'area',round(tar.area),round(aprons.area),'overlap',woods.intersection(base).area,woods.intersection(existing).area,base.intersection(sc.outline(fore)).area)
    hard=merge([base,aprons,existing,end])
    soil=merge([old,previous])
    earth=merge([soil,base.buffer(6.39)&box(-623,-394,-537,-232),aprons.buffer(1.16)&box(-623,-394,-537,-232)])
    space=compact(earth&merge([sc.outline(k)for k in ['West-lawn','Campus93553391']]+[soil]))
    garden=compact(space-hard-sc.outline('P8 road')-sc.outline('Lake')-sc.outline('R11 · 天鹅湖与支流 · 分段草坡'))
    lobe=merge([base,aprons,garden])
    p.cut(lobe,['West-lawn','Campus93553391'])
    def plants(x,y):
        pts=sh.points(x,y)
        dist=sh.distance(pts,hard|woods)
        height=level(x,y)
        roll=.158+.137*np.sin(.289*x+.082*y)+.093*np.cos(.345*y-.11*x)
        blend=smooth(sh.distance(pts,space.boundary)/1.07)
        return -.08+blend*(height+.053+roll*smooth(dist/2.11))*smooth(sh.distance(pts,woods)/.93)
    add_layer(plan,HILL,garden,'NUIST_Grass',plants,-.142,regions=[(box(-621,-423,-545,-219),(1.1,1.1))])
    for k,o in sc.objects(garden.bounds):
        if o['users']<2:continue
        point=Point(o['pos'][:2])
        if point.distance(hard-garden)>.421 and point.distance(earth)>1:continue
        if point.distance(garden)>8.5 or point.distance(earth)>.2:continue
        if point.distance(aprons|base)<.49 or (point.distance(garden)<.001 and point.distance(woods)<1.25):
            seed=compact(garden.buffer(-.742)-woods.buffer(.45))
            dest=nearest_points(point,seed)[1]
            print('move',k,round(dest.distance(point),2),np.round(dest.coords[0],2))
            point=dest
        elif point.distance(garden)>.001:continue
        x,y=point.coords[0]
        p.relocate(k,[x,y],float(plants(x,y))-.047,'临江楼 · 树穴退让、贴合花境')
    print('Exit on WY',a.length,'red',base.distance(span),'corner',base.distance(sc.outline('LIN-D')),base.intersection(sc.outline('LIN-D')).area)
    # Roadside constrained planting slots. Keep trunks, scooter parking,
    # deck entries, paved paths, water and existing stairs separate.
    shelters=[];hedges=[];poles=[];support=[]
    avoid=woods.buffer(.77)
    for side in [1,-1]:
        bed=compact(garden.buffer(-.34)-avoid)
        for t in np.arange(11.11,161,1.31):
            if 18<t<59 and side<0:continue
            x,y=a.point(t,(a.width(t)+.821)*side)
            if bed.contains(Point(x,y)):hedges.append([x,y,float(plants(x,y))-.058])
        if side<0:continue
        for t in [11.572,16.19,25.68,31.77,37.69,44,55.66,61.81,69.31,80.61,91.13,103.79,114.18,125.82,132.04,140.67,151.18,159.19]:
            for off in [0,1.129,-1.362,2.441,-2.814]:
                u=t+off
                x,y=a.point(u,a.width(u)+1.48)
                if Point(x,y).distance(avoid)>.58 and garden.buffer(-.87).contains(Point(x,y)):
                    support.append([x,y,float(plants(x,y))-.075])
                    break
        for t in [9.33,27.32,43.666,63.33,84.8,99.119,118.39,136,157.937]:
            for off in [0,1.24,-1.54,2.595,-2.58]:
                u=t+off
                x,y=a.point(u,a.width(u)+.622)
                if garden.buffer(-.224).contains(Point(x,y)) and not any(dist((x,y),pt[:2])<1.22 for pt in support):
                    poles.append([x,y,float(plants(x,y))-.042])
                    break
    print('plantings',len(hedges),len(support),len(poles))
    p.specs.update(linHedge=hedges,linPoles=poles,linTrees=support)
    for n,row in enumerate([(-259,-265,-274,-282,-297,-307,-326,-336,-349,-360,-367,-384,-395)]):
        for y in row:
            x=(edge&LineString([(-618,y),(-523,y)])).bounds[0]-3.09
            pt=Point(x,y)
            if pt.distance(hard)<.49 or pt.distance(woods)<1:continue
            h=float(plants(x,y)) if garden.contains(pt) else -.08
            shelters.append([x,y,h-.062])
    print('willow',np.round(shelters,2))
    p.specs.update(linWillows=shelters)
    return decks
def run():
    p=Grid(Scene('lake1'))
    layers(p,drive())
    p.complete('lin_plan')
if __name__=='__main__':run()

