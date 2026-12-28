"""Road joins keyed to the 17 camera stations. Work in the R11 / north courtyard inventory."""
from survey import *
from scipy.interpolate import CubicSpline
C='Central · 草坪'
W='West-lawn'
Y='交通 · 中心黄线'
L='交通 · 边缘白线'
D='交通 · 斑马线'
AV='R11 · 中苑干道 · 车道'
SW='R11 · 中苑干道 · 路缘与人行道'
SL='R11 · 校内支路 · 西苑'
BIN='E12 · 滨江楼北 · 自行车场与穿堂引路'
OLD='Central · 老校门与公共楼前庭'
AS='NUIST_VTarmac'
def sq(g):
    return clean(g)
def round_in(g,r):
    return compact(g.buffer(r,quad_segs=8,join_style='round').buffer(-r,quad_segs=8))
def fuse(g):
    return compact(g.buffer(.002,quad_segs=1,join_style='mitre').buffer(-.002,quad_segs=1,join_style='mitre'))
def roadsheet(p,title,g,z,white=(),yellow=(),lo=-.206,size=(2.1,2.1)):
    g=compact(g)
    w=compact(merge(white)&g) if white else Polygon()
    y=compact((merge(yellow)&g)-w)if yellow else Polygon()
    zones=[(g.envelope,size)] if size and callable(z) else []
    for part,m in [(g-w-y,AS),(w,'中苑 · chalk'),(y,'Yellow11')]:
        if part.area>.0002:add_layer(p.plan,title,part,m,z,regions=zones)
    if lo!=None:skirts(p.plan,title,g,z,lo,'curb',zones)
def paving(p,k,g,m,z,low=-.21,sz=(2.,2.)):
    g=compact(g)
    if g.area<.00014:return
    add_layer(p.plan,k,g,m,z,low,regions=[(g.envelope,sz)] if callable(z) else [])
def roadpos(i):return Strip(axis(i),[(0,2.5)])
def material(sc,k,n):
    t,m=sc.tops(k)
    allowed=[sc.db[k]['mats'].index(a) for a in n]
    return compact(sh.union_all(sh.polygons(t[np.isin(m,allowed),:,:2])))
def bus(p):
    # Bus turning north of Binjiang, R1716–1731. Crossfall gives way to
    # P8's raised bridge approach. The final cut is perpendicular to axis 99.
    sc=p.sc
    a=roadpos(99)
    t0=96.
    te=215.
    ts=np.unique(np.r_[np.arange(t0,215,.82),a.t[(a.t>t0)&(a.t<te)],te])
    off=PchipInterpolator([t0,145,185,195,201,207.5,te,220],[0.,0.,0.,-.127,-.216,.22,2.144,3.425])(ts)
    off[ts>207.5]=2.144+(ts[ts>207.5]-215)*.2563
    width=2.444+smooth((ts-t0)/18.2)*1.607+.1005*smooth((ts-190)/19)
    walk=1.90+.201*smooth((ts-170)/25)
    def band(arr):
        return clean(Polygon(np.vstack([a.point(ts,arr[0]),a.point(ts,arr[1])[::-1]])))
    lane=band([off-width,off+width])
    section=band([off-width-walk,off+width+walk])
    keep=band([off-width-.164,off+width+.164])
    # Never leave kerbs across mouths. Use original side street widths.
    opA=a.patch(117,132,0,9)
    opB=a.patch(200,214,-10,0)
    north=compact(opA&sc.outline('West avenues'))
    south=compact(opB&material(sc,SL,[AS,'West asphalt','中苑 · chalk','Yellow11']))
    road=compact(round_in(lane|north|south,1.97)&section)
    # Original road, kerb, guide strips and paving are fully replaced within the work strip.
    k=sc.key(99)
    path='PATH-R971606036_0';kerb='KERB-R971606036_0'
    zone=compact(a.patch(t0,te,-8,10))
    old=merge([sc.outline(v)&zone for v in [k,path,kerb]])
    deck=compact(fuse(section|old))
    main=p.sc.project(deck,maxz=.575)
    allowed=[W,k,path,kerb,'P8 road','West avenues','WY-WALK','Stripe06',SL,L,Y,D,
             'PATH-R682188144_0','KERB-R682188144_0','PATH-R682188149_0','KERB-R682188149_0',
             BIN,'E12 · 滨江楼北 · 人行道补齐','E12 · 滨江楼北 · 原支路复绿']
    for k0,g in main.items():
        if k0 in allowed:
            if k0 in (L,Y,D,'Stripe06'):p.add(k0,deck.buffer(.001))
            else:p.add(k0,deck)
        elif g.area>.003:raise ValueError((k0,g.area))
    # Same elevation as P8's first split triangle to submillimetre precision.
    def z(x,y):
        t=a.station(x,y)
        return np.interp(t,[t0,123.,137.,181.,197.,204.,209.,te],[.0419,.034,.0419,.0419,.042,.055,.096,.27492])
    def sidewalk(x,y):
        t=a.station(x,y)
        pos,n=a.frame(t)
        d=np.stack((x,y),axis=-1)-pos
        side=np.sum(d*n,axis=-1)
        height=np.interp(t,[t0,115.,148.,193.,204.,te],[.094,.167,.166,.175,.191,.41])
        ramp=np.maximum(smooth((7.11-abs(t-135.48))/1.45)*(side<0),
                        np.maximum(smooth((6.02-abs(t-125.15))/1.53)*(side>0),
                                   smooth((4.76-abs(t-208.05))/1.59)*(side<0)))
        return height+(z(x,y)+.011-height)*ramp
    openings=[(125.,5.14),(135.67,2.44),(183.67,2.19),(207.99,5.55)]
    white=[];yellow=[]
    def stripe(values,w):
        return band([values-w/2,values+w/2])
    blank=merge([a.patch(t-r,t+r,-11,11)for t,r in openings])
    for sign in [-1,1]:
        offset=width-.31-.49*smooth((ts-111.)/20.)
        white.append(stripe(off+sign*offset,.132)-blank)
    yellow.append(stripe(off,.132)-blank)
    for t,width0 in [(135.65,3.58),(183.65,3.38)]:
        for b0 in np.arange(-3.69,3.65,.702):
            white.append(a.patch(t-width0/2,t+width0/2,b0,b0+.388))
    roadsheet(p,'滨江楼北路 · 渐变车道与斑马线',road,z,white,yellow,size=(1.037,1.036))
    pavement=compact(deck-road)
    rim=compact(pavement&keep)
    paving(p,'滨江楼北路 · 人行道与切坡路缘',rim,'curb',sidewalk,sz=(.62,.62))
    paving(p,'滨江楼北路 · 人行道与切坡路缘',pavement-rim,'walk',sidewalk,sz=(.75,.75))
    print('Binjiang road',road.area,'sidewalk',pavement.area)
    for name,o in sc.objects(deck.buffer(1.02).bounds):
        if o['users']<2 or not o['mesh'].startswith(('Tevy','Kiln')) or o['size'][2]<1.8:continue
        u=Point(o['pos'][:2])
        if u.distance(section)>.68:continue
        t,d=tree_near(a,np.array(u.coords[0]))
        if not t0<=t<=te:continue
        if name in ['T0162','西苑 · 行道.156','T0163']:t={'T0162':120.14,'西苑 · 行道.156':126.63,'T0163':144.11}[name]
        if 201<t<214 and d<0:t=199.17
        xy=a.point(t,np.interp(t,ts,off+np.sign(d)*(width+walk+.828)))
        if deck.distance(Point(xy))<.6:print('verify root',name)
        p.relocate(name,xy,o['pos'][2],'R1720 行道树退到铺装外')
def build():
    sc=Scene('courtyard')
    p=Grid(sc)
    bus(p)
    import branches
    branches.run(p)
    import joins
    joins.run(p)
    p.complete('paving12')
if __name__=='__main__':build()
