"""Continuous Qunying channel south of the Zhengqi East Road bridge.
Rebuild inlaid surfaces over the old water and duplicate paths. Units m.
"""
from embankments import *
import toe
from shapely.ops import substring
G='Campus589632384'
T='East · 群英河慢行道'
H='East · 校门、楼前与庭院'
F='Footways plaza'
D='东苑南河 · '
BRIDGE='R11 · 东苑主道 · 侧石和树池'

def curved(points,tolerance=.019):
    knots_,f,u=knots(points,1.46)
    return LineString(f(u)).simplify(tolerance)
def boundaries():
    left=curved([(657.91,239.22),(660.13,232.38),(666.11,213),(679.39,170),(687.96,137),
                 (693.94,115),(698.93,102.601),(704.63,90.68),(711.65,80.03),(719.33,73.9),
                 (731.571,67.416),(755.99,60.076),(830,37.78),(941,-.16+4.55),(956.35,-.12),(964.345,-2.641)])
    right=curved([(678.87,241.83),(679.64,234.91),(680.54,225.2),(685.98,201.94),(695.88,161.3),
                  (699.19,140.48),(703.518,118.51),(706.6,107.4),(712.58,98.4),(718.96,88.93),
                  (730.64,82.617),(741.46,78.45),(773.84,68.34),(859,42.8),(934.5,20.1),
                  (958.68,13.36),(968.126,11.83)])
    return left,right
def xyz(line,y):
    a=np.asarray(line.coords)
    return np.interp(y,*a[::-1,::-1].T)
def roadpath():
    # Keep the current raised street close to its junction, cross the old red path,
    # then run inland as on the campus plan, between the trees and the facade.
    return curved([(682.659,232.703),(683.237,230.22),(685.905,226.167),(689.558,222.5),
                   (692.015,218.71),(695.121,211.96),(701.256,190.2),(705.87,170.8),
                   (706.89,157.15),(708.722,144.65),(714.022,117.094),(715.53,110),
                   (717.051,102.553),(718.742,94.212)],.014)
def touchup(p,sc,right):
    # Repave the short service bridge as one smoothly bending alignment. Keep independent way IDs.
    line=curved([(762.777,94.024),(764.943,75.323),(765.907,68.021),(766.999,62.6),
                 (768.24,56.631),(769.64,45.276),(770.258,39.366)],.008)
    a=Strip(line,[(0,2.5),(4,2.705),(47,2.705),(line.length,2.5)])
    cut=a.station(767.467,64.039)
    def level(x,y):
        u=y+.30*(x-766.6)
        return -9.953+.216*smooth((8.535-abs(u-63.54))/7.943)
    meet=[]
    for i,key,start,stop in [(105,'北桥面',0,cut),(104,'南桥面',cut,line.length)]:
        name=D+key
        mask=compact(a.lane(start,stop)-sc.outline('R11 · 旗阵路')-sc.outline(BRIDGE))
        p.target[name]=sc.key(i)
        edges=merge([a.mark(start,stop,sign*2.268,.094) for sign in (-1,1)])
        chosen=compact(mask&edges)
        add_layer(p.plan,name,compact(mask-chosen),'NUIST_VTarmac',level,regions=[(mask,(3.6,1.64))])
        add_layer(p.plan,name,chosen,'中苑 · chalk',level,regions=[(mask,(3.6,1.64))])
        skirts(p.plan,name,mask,level,-10.285,'桥拱灰石',[(mask,(4,1))])
        for tri in triangles(mask):p.plan.faces[name].append(('桥拱灰石',[(x,y,-10.285)for x,y in tri[::-1]]))
        meet.append(mask)
    p.specs['adminBridge']=[list(pt)for pt in line.coords]
    return merge(meet)
def flat_section(p,sc,bank,line,near,far,name):
    # Variable berm while approaching the two viewing decks.
    y0,y1=near,far
    ys=np.unique(np.r_[np.linspace(y0,y1,84),np.asarray([y for x,y in line.coords if y0<y<y1])])
    yp=135.3 if bank<0 else 198.65
    out=defaultdict(list)
    road=roadpath()
    for y in ys:
        apex=1-smooth((abs(y-yp)-2.37)/5.)
        hit=toe.phase(y)
        d=2.126-.898*apex
        m=4.421-1.063*apex
        if bank<0:
            m-=.33*(1-smooth((y1-y)/9))
            b=m+3.065
            o=9.49
        else:
            taper=smooth((179-y)/23)
            m-=.663*(1-smooth((215-y)/14))+.48*taper
            b=m+2.903-.36*taper
            # The upper walkway stays nearly level with the street even where the strip narrows.
            o=max(b+.74,min(8.49,xyz(road,y)-xyz(line,y)-2.747))
        z=-9.961+1.04*hit
        x=xyz(line,y)
        v=toe.face(section(d,m,b,o,z,bank),y)
        for j,(dist_,h,mat)in enumerate(v):out[j].append((x+bank*dist_,y,h,mat))
    g=clean(Polygon([(x,y)for x,y,*_ in out[0]+out[len(v)-1][::-1]]))
    p.specs[name]=[[x,y,z]for x,y,z,_ in out[0]]
    return g,out

def ribbon(p,rows,domain,name,trace):
    # Clip only the part intersected by the carriageway or existing bridge.
    label=D+name
    face=p.plan.faces[label]
    sh.prepare(domain)
    for i in range(len(rows)-1):
        for a,b,c,d in zip(rows[i],rows[i+1],rows[i][1:],rows[i+1][1:]):
            for u in [(a,b,c),(c,b,d)]:
                points=np.array([t[:3]for t in u])
                if np.linalg.det(points[1:,:2]-points[0,:2])<0:points=points[::-1]
                t=Polygon(points[:,:2])
                if domain.covers(t):face.append([b[3],points.tolist()])
                elif domain.intersects(t):
                    h=np.linalg.solve(np.c_[points[:,:2],np.ones(3)],points[:,2])
                    for tri in triangles(clean(t&domain)):
                        face.append([b[3],[[x,y,x*h[0]+y*h[1]+h[2]]for x,y in tri]])

    for a,b in zip(rows[0],rows[0][1:]):
        face.append(['桥拱灰石',[a[:3],b[:3],(*b[:2],-10.089-toe.drop(b[1])),(*a[:2],-10.089-toe.drop(a[1]))]])
    # Close cut edges at the street, the plaza landing and the flared end stop.
    contact=domain.boundary.difference(LineString([a[:2]for a in rows[0]]).buffer(.002))
    for part in sh.get_parts(contact):
        if not part.length:continue
        for a,b in zip(part.coords,list(part.coords)[1:]):
            if dist(a,b)<.001:continue
            top=[]
            for x,y in [a,b]:
                profile=np.asarray([[j[0],j[1],j[2]]for j in rows[0]])
                idx=int(np.clip(np.searchsorted(profile[:,1],y),1,len(profile)-1))
                c=np.clip((y-profile[idx-1,1])/(profile[idx,1]-profile[idx-1,1]),0,1)
                interp=np.asarray([np.asarray(r[idx-1][:3])*(1-c)+np.asarray(r[idx][:3])*c for r in rows.values()])
                if interp[-1,0]<interp[0,0]:interp=interp[::-1]
                top.append(float(np.interp(x,interp[:,0],interp[:,2])))
            if max(top)<-10.055:continue
            side=min(min(top)-.01,-10.181)
            face.append(['curb',[[*a,side],[*b,side],[*b,top[1]],[*a,top[0]]]])
    p.specs[trace]=list(LineString([((a[0]+b[0])/2,a[1])for a,b in zip(rows[12],rows[13])]).simplify(.028).coords)



def retile(sc,p):
    left,right=boundaries()
    # An uninterrupted waterway between the bridge and the outer campus wall.
    raw=clean(Polygon([*left.coords,*list(right.coords)[::-1]]))
    road=roadpath()
    reserve=merge([sc.outline(k) for k in [BRIDGE,sc.key(37),sc.key(55),'R11 · 旗阵路',sc.key(138)]])
    lane=road.buffer(2.52,cap_style='flat',join_style='round')
    end=clean(Polygon([(716.33,93.33),(718.74,94.21),(721.037,95.22),(720.32,96.82),(721.52,96.91),(721.64,99.91),(716.136,99.2)]))
    lane=compact((lane|end|sc.outline(sc.key(140)).intersection(box(670,229.8,692,238)))-reserve)
    facade=sc.outline('W478391048 · 行政楼')
    print('admin',round(facade.distance(lane),3),'road to hydraulic rim',round(lane.distance(raw),3))
    assert facade.distance(lane)>.445 and lane.intersection(raw).area<.1
    p.specs['service140']=list(road.coords)
    # Reuse the paved entrance of the transverse approach to the administrative building.
    old33=sc.outline(sc.key(33))
    seam=box(691,147,719,164)
    spur=compact((old33&seam)-lane)
    spur=compact(merge([q for q in pieces(spur)if q.bounds[2]>718.6]))
    p.add(sc.key(33),seam)
    carriage=D+'行政楼西街'
    p.target[carriage]=sc.key(140)
    asphalt=merge([lane,spur])
    # Tile the edge lines *inside* the asphalt rather than drawing the former way's markings.
    lines=compact(road.buffer(2.319,cap_style='flat')-road.buffer(2.21,cap_style='flat'))
    lines=compact(lines-box(701,151,718,161)-box(678,222,702,235)-box(712,92,724,101))
    yellow=compact(asphalt&substring(road,7,road.length-2.4).buffer(.073,cap_style='flat'))
    chalk=compact(asphalt&lines-yellow)
    p.plan.surface(carriage,compact(asphalt-chalk-yellow),'NUIST_VTarmac',-9.955)
    p.plan.surface(carriage,chalk,'中苑 · chalk',-9.955)
    p.plan.surface(carriage,yellow,'Yellow11',-9.955)
    skirts(p.plan,carriage,asphalt,-9.955,-10.194,'curb')
    crossing=touchup(p,sc,right)
    ramp=curved([(718.742,94.212),(723.811,89.556),(730.876,85.131),(742.211,81.025),(762.287,74.736),
                (793.803,65.17),(865.407,43.792),(935.073,22.837),(958.483,15.867),(965.023,14.704),(970.418,12.897),
                (969.752,8.571),(972.239,5.689)])
    p.specs['path137']=list(ramp.coords)
    walk=compact(ramp.buffer(1.497,quad_segs=6,cap_style='flat')-asphalt-reserve-crossing)
    assert walk.intersection(raw.buffer(-.3)).area<2
    foot=D+'北侧滨水红道'
    p.target[foot]=sc.key(137)
    p.plan.surface(foot,walk,'E5 · 红色慢行道',-9.958,-10.195,'curb')
    # The original two additional strips of paving sliced up the river. Remove them from the
    # water. Preserve the paths on the other side of the plaza and the official walking loop.
    hint=box(692,7,969,125)
    oldf=compact(sc.outline(F)&hint)
    oldpond=compact(sc.outline('Canal')&box(650,-17,973,235))
    oldpaths=merge([sc.outline(sc.key(i))for i in (137,140,104,105)])
    west,wrows=flat_section(p,sc,-1,left,106,226.34,'left')
    east,erows=flat_section(p,sc,1,right,108,225.81,'right')
    # A narrower low walk on the inside of the bend ties both decks to the public road.
    plaza=clean(Polygon([(676.87,121.477),(683.922,121.477),(683.297,124.096),(676.87,124.096)]))
    inner=curved([(685.62,99.14),(685.91,101.178),(686.95,102.793),(688.5,103.62),(690.12,104.276),(691.551,106.07),(691.58,107.55)]).buffer(1.473,quad_segs=5)
    joining=curved([(693.55,109.23),(696.041,100.83),(703.74,84.801),(708.39,79.83),
                    (717.322,69.96),(728.245,63.031),(739.25,56.271),(739.93,47.32)])
    sidepath=compact(joining.buffer(1.224,quad_segs=4)|inner)
    short=curved([(711.621,109.77),(712.17,108.0),(713.863,101.71),(715.261,97.17),(717.57,94.004),(723.786,89.78)])
    apron=compact(short.buffer(1.441,quad_segs=4))
    outlet=curved([(739.866,47.265),(743.76,54.93),(746.45,57.583),(750.669,57.35),
                   (775.921,49.61),(862.285,23.78),(943.865,-.39),(961.74,-5.553),(966.629,-3.848),(970.212,-1.342)])
    p.specs['outlet']=list(outlet.coords)
    # A retained path bounds the southern lawn. Keep the waterfront walk separate.
    link=LineString([(778.63,48.871),(778.03,37.881)])
    last=compact(outlet.buffer(1.436,quad_segs=4)|link.buffer(1.27))
    closed1=box(650,100,732,226.34)
    old=merge([sc.outline(T)&closed1,sc.outline(sc.key(116))&box(651,102,723,226.34),old33&seam,
               (sc.outline(sc.key(116))&box(778.01,-15,969,47))])
    extra=merge([west,east,raw,plaza,compact(raw.buffer(.726)&box(700,-6,967,103)),old,oldpaths,oldpond,asphalt,crossing,walk,sidepath,apron,oldf,last])
    remove=compact(extra-reserve)
    p.specs['shortLink']=list(short.coords)
    p.cut(remove,[G,F,H,T,116,'East plaza'])
    p.markings(merge([oldpaths.buffer(.019),lane,seam&old33]))
    p.add(sc.key(115),plaza)
    def grade(x,y):return -9.959+.116*smooth((x-677.412)/5.685)
    patch=compact(plaza-reserve)
    add_layer(p.plan,D+'校训广场接坡',patch,'E5 · 前庭拼砖',grade,-10.18,regions=[(plaza,(.28,1.2))])
    pathbase=merge([asphalt,reserve,crossing,walk,raw,plaza])
    w=compact(west-pathbase)
    e=compact(east-pathbase)
    ribbon(p,wrows,w, '西岸坡道','walkingWest')
    ribbon(p,erows,e, '东岸坡道','walkingEast')
    base=merge([pathbase,w,e])
    connect=compact(merge([sidepath,apron,last])-base)
    p.plan.surface(D+'沿河慢行道',connect,'E5 · 红色慢行道',-9.964,-10.188,'curb')
    occupied=merge([base,connect])
    buffer=compact((raw.buffer(.697,quad_segs=4)-occupied)&remove)
    p.plan.surface(D+'岸坡压顶',buffer,'E5 · 芝麻灰',-10.052,-10.167,'curb')
    lawn=compact(remove-occupied-buffer)
    paved=compact(lawn&(asphalt.buffer(.284)|walk.buffer(.129)|crossing.buffer(.127)))
    p.plan.surface(D+'花岗石缘',paved,'E5 · 桥面细石',-9.948,-10.19,'curb')
    add_layer(p.plan,D+'河侧绿地',compact(lawn-paved),'E5 · 地被',-10.08,-10.19,'soil')
    print('channel',raw.area,'ground',lawn.area,'new paths',walk.area,connect.area,w.area,e.area,'bridge',crossing.area)
    p.specs['hydroL']=list(left.coords);p.specs['hydroR']=list(right.coords)
    print('overlaps',crossing.intersection(reserve).area,walk.intersection(raw).area,oldf.area)
    move_plants(p,sc,remove,lawn,asphalt,raw)
    return raw

def move_plants(p,sc,area,grass,street,water):
    plantable=compact(merge([grass,sc.outline(G)-area])-street.buffer(.55)-water.buffer(.81))
    for k,o,pt in plantings(sc,area.bounds):
        if not area.buffer(.215).covers(pt) or pt.distance(water)>22:continue
        if pt.distance(area)>.0001 and pt.distance(street)>.2:continue
        place=pt
        if not plantable.covers(place):
            q=nearest_points(pt,plantable.buffer(-.52))[1]
            place=q
        p.relocate(k,place.coords[0],-10.097,'河道调整 · 退树至草地')
    print('riparian plants',len(p.moves))
def lowered_rock(p):
    key='群英河 · 水工砌面'
    out=[]
    # A long original shoreline edge can go through an entire transition zone.
    # Clip triangles using linear interpolation of the position along each edge.
    def process(mat,v,events):
        if not events:
            for j in range(1,len(v)-1):
                t=np.array([v[0],v[j],v[j+1]])
                if abs(np.linalg.det(t[1:,:2]-t[0,:2]))>5e-7:
                    out.append([mat,[(x,y,toe.toe(x,y,z))for x,y,z in t]])
            return
        cut=events[0];low=[];high=[]
        for a,b in zip(v,v[1:]+v[:1]):
            if a[1]<=cut:low.append(a)
            if a[1]>=cut:high.append(a)
            if min(a[1],b[1])<cut<max(a[1],b[1]):
                c=a+(b-a)*((cut-a[1])/(b[1]-a[1]))
                low.append(c);high.append(c)
        for row in [low,high]:
            if len(row)>2:process(mat,row,events[1:])
    stations=np.r_[np.arange(108,124.1,2),np.arange(210.81,225.82,1.875)]
    for mat,v in p.plan.faces[key]:
        y=np.asarray(v)[:,1]
        if max(y)<=108 or min(y)>=225.81:out.append([mat,v]);continue
        events=stations[(stations>y.min())&(stations<y.max())].tolist()
        process(mat,list(np.asarray(v)),events)
    p.plan.faces[key]=out
def stairs(p):
    cuts=[]
    def between(pt,a,rect):
        cuts.append(clean(Plan(pt,a).apply(box(*rect))))
    between((630.56097,333),-74.7,(-1.742,-1.598,1.742,.646))
    between((east(288.73)+1.924,288.73),90+degrees(math.atan2(13.751,48.4)),(-1.741,-1.597,1.741,.645))
    between((651.1925,341.38),14.69,(2.455,-1.611,4.891,1.611))
    for y,side,name,a in [(135.3,-1,'hydroL',-75.642),(198.65,1,'hydroR',104.6)]:
        x=xyz(LineString(p.specs[name]),y)
        between((x+side*1.913,y),a,(-1.742,-1.597,1.742,.646))
    between((679.7024,168.84),195.33,(2.026,-1.508,4.371,1.508))
    mask=merge(cuts)
    sh.prepare(mask)
    n=0
    for name,faces in p.plan.faces.items():
        if not name.endswith(('二级步道及草坡','岸坡道')):continue
        revised=[]
        for material,tri in faces:
            if len(tri)!=3:
                revised.append((material,tri));continue
            pts=np.array(tri)
            q=Polygon(pts[:,:2])
            if not mask.intersects(q):
                revised.append((material,tri));continue
            n+=1
            h=np.linalg.solve(np.c_[pts[:,:2],np.ones(3)],pts[:,2])
            for u in triangles(q-mask):
                vertices=[[x,y,x*h[0]+y*h[1]+h[2]]for x,y in u]
                if Polygon(np.float32(vertices)).area>1e-7:revised.append((material,vertices))
        p.plan.faces[name]=revised
    print('stair inlay',len(cuts),n)
def assemble():
    sc=Scene('short1');p=Grid(sc)
    bottom=retile(sc,p)
    north(sc,p,bottom)
    lowered_rock(p)
    for bank in [-1,1]:avenue(sc,p,bank)
    tip(sc,p)
    p.target['群英水面']='Canal'
    stairs(p)
    p.complete('embankments')
if __name__=='__main__':assemble()

