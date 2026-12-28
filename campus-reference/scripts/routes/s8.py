"""Information Engineering University metro entrance and the separated crossing.
OSM 2025 supplies positions and level order. Heights and detail are inferred.
"""
from boulevard import *
from letter import words
REF='OSM 2025/12 way 1421104670、1056872859、1421115776、1424977471、1421104668 和学校 2 号口指引；站体竖向、材料与柱网为估算'
s=Site('S8-NUIST',REF,(962.792,-33.844),-12.74349)
# Values in metres, bottom landing, elevated concourse and rail head.
F=-9.956
H=F+7.488
TRACK=4.011
def bent(q,x,y,z,top,w=1.62,d=1.94,spread=4.1):
    q.prism(rect(x,y,w+.414,d+.447),z,.718,'stone')
    q.prism(move(clipped(w,d,.195),x,y),z+.718,top-z-2.015,'aggregate')
    q.loft(rect(x,y,w,d),rect(x,y,spread,d+.537),top-1.297,1.028,'tile')
    q.box(x,y,top-.269,spread,d+.535,.201,'stone')
    for side in [-1,1]:q.box(x+side*spread*.349,y,top-.068,.562,.947,.068,'graphite')
def stairs(q,r,x,start,end,w=2,esc=False,reverse=False):
    # Continuous sawtooth cheek and soffit. 16 steps between level rests.
    n=40 if esc else 48
    flight=1 if esc else 3
    interval=0 if esc else (1.63 if not reverse else 1.355)
    rise=(H-F)/n
    tread=(end-start-interval*(flight-1))/n
    path=[(start,F)]
    hand=[(start-.4,F),(start,F)]
    for j in range(flight):
        for i in range(n//flight):
            y,h=path[-1]
            path.extend([(y,h+rise),(y+tread,h+rise)])
            if not esc:r.box(x,y+.025,h+rise-.009,w-.2,.047,.014,'buff')
        hand.append(path[-1])
        if j<flight-1:
            y,h=path[-1];path.append((y+interval,h));hand.append(path[-1])
    # Bottom and top returns sit under the landing slabs.
    lower=[(y,z-.735) for y,z in hand[1:]]
    q.panel([(x-w/2,y,z)for y,z in path+lower[::-1]],(w,0,0),'graphite'if esc else 'paving')
    hand.append((end+.369,H))
    for sign in [-1,1]:
        u=x+sign*(w/2-.076)
        for (a,b),(c,d) in seg(hand):
            os=.136 if esc else .113
            points=[(u-os/2,a,b-.108),(u-os/2,c,d-.108),(u-os/2,c,d+.308),(u-os/2,a,b+.308)]
            q.panel(points,(os,0,0),'rail'if esc else 'tile')
            if esc:
                q.panel([(u-.018,a,b+.213),(u-.018,c,d+.213),(u-.018,c,d+.978),(u-.018,a,b+.978)],(.036,0,0),'aqua')
            else:
                count=ceil((c-a)/1.13)
                for j in range(count):
                    f=j/count
                    q.round(u,a+(c-a)*f,b+(d-b)*f+.237,.027,.79,'silver',n=6)
                r.line((u,a,b+.69),(u,c,d+.69),.022,'silver',6)
            q.line((u,a,b+1.02),(u,c,d+1.02),.057 if esc else .037,'ink' if esc else 'rail',7)
def entrance():
    stair=Shape();es=Shape();trim=Shape();r=Shape();body=Shape()
    stairs(stair,trim,1.923,-21.804,-2.28,2.263)
    stairs(es,trim,4.137,-16.179,-2.28,1.962,True)
    for x,top,w in [(1.923,-21.804,2.263),(4.137,-16.179,1.962)]:
        # Outside supports sit beneath the higher treads.
        z=F+(H-F)*((top+8.84)/(top+2.28))-.91
        body.box(x,-8.84,F-.267,.512,1.073,z-F+.267,'tile')
        body.box(x,-8.84,z,w-.183,1.12,.318,'stone')
    stair.part(s,target='R1421115776_0 steps')
    es.part(s,target='R1424977471_0 steps')
    # Using the station side of the wall keeps the rail clear of the gateway.
    for y,z in [(-22.77,-5.92),(-18.47,-5.91),(-11.8,-3.19),(-5.62,-.619)]:
        for x in [.663,5.393]:
            body.box(x,y,F-.17,.171,.225,z-F+.17,'rail')
        trim.beam((.53,y,z),(5.53,y,z),.154,'silver')
    # Covered flights. The roof breaks slope at the upper and lower landings.
    path=[(-26.814,-5.92),(-18.47,-5.91),(-3.08,.421),(-1.282,.421)]
    for (a,b),(c,d) in seg(path):
        body.panel([(.384,a,b),(5.703,a,b),(5.703,c,d),(.384,c,d)],(0,0,.116),'frost')
        for x in [.398,1.708,3.018,4.328,5.663]:
            trim.beam((x,a,b),(x,c,d),.094,'silver')
    body.box(3.044,-26.85,-6.749,5.358,.312,.936,'graphite')
    body.box(3.044,-26.85,-6.84,5.358,.319,.095,'orange')
    words(trim,'信息工程大学站',2.46,-27.013,-6.289,.477,.544,'chalk')
    words(trim,'2',5.087,-27.013,-6.297,.625,.516,'chalk')
    # Elevator core, glazed corners and stair down from the other end
    # to the local covered exit corresponding to OSM node 13059317516.
    east=Shape()
    stairs(r,east,0,-20.54,-2.276,2.617,False,True)
    body.join(r,108.671,0,0,180)
    for y,h in [(8.07,H-2.496),(14.3,H-4.992)]:
        body.box(108.671,y,F-.226,.735,.876,h-F-.593,'aggregate')
        body.box(108.671,y,h-.837,2.409,1.023,.24,'stone')
    # Rotate just the brass nosings of the east stair with its mesh.
    trim.join(east,108.671,0,0,180)
    body.box(109.269,.002,H-.842,1.489,4.55,.842,'paving')
    body.box(111.629,.2,F-.36,2.964,3.543,H-F+3.651,'stone')
    for y in [-1.63,2.028]:
        body.box(111.63,y,F+.046,2.851,.116,H-F+2.993,'lin teal')
        for x in [110.28,111.16,112.09,112.99]:trim.box(x,y,F,.068,.158,H-F+3.087,'silver')
    for h in [F,H]:
        for sign in [-1,1]:body.box(110.105,.17+sign*.376,h,.095,.733,2.31,'silver')
        body.box(110.06,.17,h+2.31,.192,2.016,.183,'rail')
    body.box(111.645,.21,H+3.282,3.342,3.997,.257,'tile')
    for y in [-2,2.74,8.79,14.9,20.8]:
        for x in [105.54,113.75]:
            body.box(x,y,F-.338,.388,.404,H-F+3.756,'porcelain')
        trim.box(109.65,y,H+3.099,8.17,.216,.36,'silver')
    body.box(109.65,9.653,H+3.418,9.35,24.588,.321,'tile')
    body.box(109.67,21.961,H+2.431,8.9,.159,.97,'graphite')
    words(trim,'信息工程大学站 1',109.63,22.047,H+2.927,.553,.684,'chalk',180)
    body.part(s,'信息工程大学站 · 两侧出入口')
    trim.part(s,'R11.M 地铁导向、檐条和梯边',False)


def walkway():
    # Deck, fascia and covered side trusses. Landings and deck share edges.
    q=Shape();r=Shape();d=Shape()
    for a,b in [(.337,44.882),(66.204,108.535)]:
        length=b-a
        q.box((a+b)/2,0,H-.896,length,4.56,.896,'paving')
        q.box((a+b)/2,0,H-.988,length,4.347,.092,'graphite')
        for side in [-1,1]:
            y=side*2.22
            x0=5.41 if a<1 and side<0 else a
            x1=107.207 if b>100 and side>0 else b
            r.box((x0+x1)/2,y,H,x1-x0,.147,1.019,'porcelain')
            r.box((x0+x1)/2,y,H+1.019,x1-x0,.161,.109,'rail')
            r.box((a+b)/2,y,H-.631,length,.149,.542,'tile')
            d.box((a+b)/2,y,H-.721,length,.15,.09,'orange')
            r.box((a+b)/2,y,H+2.823,length,.167,.296,'silver')
            n=round(length/3.18)
            for i,x in enumerate(np.linspace(a,b,n+1)):
                r.box(x,y,H,.151,.17,2.843,'silver')
                if i:
                    if prev>=x0 and x<=x1:
                        r.box((prev+x)/2,y,H+1.13,x-prev-.148,.061,1.695,'frost')
                    h,k=(H+.16,H+2.804) if i%2 else (H+2.804,H+.16)
                    if x>x0+.78 and x<x1+.67:d.beam((prev,y+side*.106,h),(x,y+side*.106,k),.114,'chalk')
                prev=x
        q.box((a+b)/2,0,H+3.118,length,4.922,.183,'porcelain')
        for y in [-1.819,1.819]:
            d.box((a+b)/2,y,H+3.299,length,.149,.088,'silver')
        for x in np.linspace(a,b,round(length/2.828)):
            d.box(x,0,H+3.283,.054,4.793,.039,'silver')
            d.box(x,0,H+3.036,.103,4.528,.093,'rail')
    r.box(.337,0,H,.174,4.56,3.117,'lin slate')
    for x in [3.31,14.722,82.21,105.234]:
        bent(q,x,0,F-.32,H-.988,1.3,1.727,3.37)
    q.part(s,target='R1421104670_0 footway')
    r.part(s,target='桥栏 R1421104670_0')
    d.part(s,'R11.M 过街桥 · 斜撑、压条和雨槽',False)
# Centre of the two railways in the campus frame. Upper deck is continuous
# through the station. The station slab sits off-centre over the narrow median.
def centre(y):return 54.73+.0192*y
def median(y):
    return float(np.interp(y,[-90,-32,0,62,160,300,398,502,610],[49.33,51.09,51.85,53.6,56.72,60.35,62.06,65.18,68.08]))
def passage():
    q=Shape();d=Shape();a=Shape()
    q.box(55.543,0,H-.987,21.322,4.56,.987,'paving')
    for x in [46.224,64.881]:
        for y in [-2.62,2.62]:
            q.box(x,y,H,1.563,.688,4.814,'tile')
    # Lower concourse. OSM 1056872859 v3. Glazing returns at the chamfered ends.
    outline=[(43.563,-43.65),(48.94,-46.47),(60.42,-46.343),(65.716,-43.799),
             (67.10,50.89),(64.852,52.85),(59.458,54.619),(53.765,53.861),(45.61,50.066)]
    for north in [True,False]:
        g=[(44.619,2.28),(66.389,2.28),*outline[4:]]if north else [*outline[:4],(66.322,-2.28),(44.467,-2.28)]
        q.prism(g,H-1.062,1.062,'aggregate',top='tile')
        # Queue-side wall leaves a clear public crossing and a real passage below.
        sign=1 if north else -1
        q.box(55.398,sign*2.398,H,21.851,.162,4.859,'lin slate')
        for x in np.arange(45.242,65.,2.015):d.box(x,sign*2.329,H,.135,.198,4.849,'silver')
    q.prism(outline,TRACK-2.061,1.046,'aggregate')
    for y in [-40.06,-21.9,-3.752,12.803,30.714,47.08]:
        x=median(y)
        # The cantilever head supports the overhanging concourse.
        q.prism(move(clipped(2.769,2.686,.38),x,y),F-.313,H-F-2.384,'aggregate')
        q.loft(rect(x,y,2.77,2.686),rect(centre(y),y,19.743,2.812),H-2.697,1.421,'porcelain')
        q.box(centre(y),y,H-1.276,19.875,2.894,.214,'rail')
        for side in [-1,1]:q.box(centre(y)+side*6.25,y,H,1.137,1.103,TRACK-H-2.061,'tile')
    # Two lateral platforms above the concourse, centred on the pair of tracks.
    for side in [-1,1]:
        x=side*7.397
        strip=[(centre(y)+x+u,y)for y,u in [(-43,-3.555),(-43,3.555),(49.95,3.555),(49.95,-3.555)]]
        q.prism(strip,TRACK-1.015,2.042,'aggregate',top='paving')
        for offset in [3.881,4.445]:
            xa=centre(-43)+side*offset
            a.segment((xa,-43),(centre(50)+side*offset,50),.106,TRACK+1.03,.013,'buff')
    # Envelopes follow the surveyed polygon. Keep upper end portals open.
    for j,(p,b) in enumerate(seg(outline,True)):
        length=dist(p,b);k=round(length/2.684)
        theta=degrees(atan2(b[1]-p[1],b[0]-p[0]))
        long=length>70
        for level,z0,z1 in [(0,H,TRACK-2.042),(1,TRACK+1.029,TRACK+6.012)]:
            body=Shape();edge=Shape()
            for i in range(k):
                x0=length*i/k;x1=length*(i+1)/k
                x=(x0+x1)/2
                if not level and long and abs((p[1]+b[1])/2+(x-length/2)*sin(radians(theta)))<3.717:continue
                if level and not long and abs((p[0]+b[0])/2+(x-length/2)*cos(radians(theta))-centre(p[1]))<4.15:continue
                body.box(x,.033,z0,x1-x0,.19,1.041,'porcelain')
                body.box(x,.08,z0+1.041,x1-x0,.131,z1-z0-1.812,'lin slate'if (i%7 or not long)else'lin teal')
                body.box(x,.025,z1-.771,x1-x0,.226,.771,'silver')
                edge.box(x0,-.025,z0,.124,.244,z1-z0,'chalk')
                edge.box(x,-.057,z0+2.604,x1-x0,.117,.092,'silver')
                if level:
                    for l in range(4):edge.box(x,-.131,z1-.73+l*.179,x1-x0-.117,.162,.067,'rail')
                if not level and long and i%3==0:
                    edge.box(x,-.159,H-.117,.404,.307,TRACK-H+5.806,'tile')
            q.join(body,*p,0,theta);d.join(edge,*p,0,theta)
        if long:
            for z,w,h,m in [(H-.408,.285,.416,'chalk'),(TRACK-2.132,.325,1.063,'tile'),
                           (TRACK-1.069,.259,.169,'orange'),(TRACK-.9,.316,1.945,'porcelain')]:
                q.segment(p,b,w,z,h,m)
            sign=Shape()
            sign.box(0,-.188,TRACK-.796,17.876,.164,1.754,'shade')
            words(sign,'信息工程大学站',0,-.278,TRACK+.161,1.152,2.142,'chalk')
            d.join(sign,(p[0]+b[0])/2,(p[1]+b[1])/2,0,theta)
    # Shallow barrel canopy. Metal roof ribs are distance culled with the lettering.
    def roof(x,y,z=0):
        return centre(y)+x,y,TRACK+5.784+1.564*(1-(x/11.44)**2)+z
    for x0,x1 in seg(np.linspace(-11.64,11.64,17).tolist()):
        ring=[roof(x,y)for x,y in [(x0,-44.011),(x1,-44.011),(x1,50.87),(x0,50.87)]]
        q.panel(ring,(0,0,.186),'silver')
        a.beam(roof(x0,-44,.19),roof(x0,50.9,.19),.062,'chalk')
        for y in [-44.01,50.87]:d.beam(roof(x0,y),roof(x1,y),.241,'porcelain')
    for y in [-43,50]:
        for x in [-8.73,8.73]:
            q.box(centre(y)+x,y,TRACK+1.028,.462,.417,5.597,'silver')
    a.part(s,'R11.F 站顶细缝和站台导向',False)
    q.part(s,'信息工程大学站 · 站房、柱网和两侧站台')
    d.part(s,'R11.M 信息工程大学站 · 檐口、铝框和百叶',False)

def rail_axis(y):
    return float(np.interp(y,[-88,-44,50,120,270,333,525,627],[51.65,centre(-44),centre(50),56.885,59.83,60.89,65.37,67.361]))
def viaduct():
    # Cut the exposed rail ends at the same perimeter as the road decks.
    for i,ticks in enumerate([[-76.1,-44.,-22,0,25,50.,80.,110.,140.],[140.,171.,202.,233.,264.,290.,326.,354.],
                               [354.,382.,411.,440.,469.,498.,527.],[527.,555.,581.,610.,624.]]):
        q=Shape();d=Shape();a=Shape()
        for t,u in seg(ticks):
            visible=t>=50 or u<=-44
            def at(y,x,z):return (rail_axis(y)+x,y,TRACK+z)
            def rect_track(x1,x2,z,h,m):
                v=[at(y,x,z)for x,y in [(x1,t),(x2,t),(x2,u),(x1,u)]]
                q.panel(v,(0,0,h),m)
            if visible:
                rect_track(-4.745,4.745,-1.167,.897,'aggregate')
                rect_track(-3.433,3.433,-1.577,.41,'tile')
                if t<0:
                    bent(q,median(-66),-66,-10.247,TRACK-1.577,1.866,2.269,6.763)
                if t>=50:
                    # The pier fits inside the central reservation and avoids
                    # the at-grade turn of the divided carriageway.
                    x=median(t)
                    assert not 290.1<t<325
                    bent(q,x,t,-10.247,TRACK-1.577,1.866,2.269,6.763)
            else:
                rect_track(-3.786,3.786,-1.014,.744,'slate')
            for sign in [-1,1]:
                if visible:
                    x=sign*4.666
                    rect_track(x-.093,x+.093,-.27,1.083,'tile')
                    d.beam(at(t,x,.93),at(u,x,.93),.083,'rail')
                    for y in np.linspace(t,u,10,endpoint=False):
                        d.beam(at(y,x,.806),at(y,x,.942),.07,'rail')
                offset=sign*2.187
                for v in [-.7175,.7175]:
                    x=offset+v
                    q.segment(at(t,x,0)[:2],at(u,x,0)[:2],.142,TRACK-.27,.204,'graphite')
                    d.segment(at(t,x,0)[:2],at(u,x,0)[:2],.088,TRACK-.066,.066,'silver')
                if visible:
                    # Small repeated clips and the catenary move to the fine tier.
                    for y in np.arange(t,u-.44,1.174):
                        a.box(rail_axis(y)+offset,y,TRACK-.268,2.283,.215,.068,'stone')
                    x=sign*4.484
                    d.box(rail_axis(t)+x,t,TRACK-.217,.159,.179,6.978,'silver')
                    d.line(at(t,x,6.491),at(t,sign*1.597,5.655),.046,'rail',5)
                    d.line(at(t,x,5.421),at(t,offset,5.81),.037,'rail',5)
                    a.line(at(t,offset,5.728),at(u,offset,5.728),.018,'ink',5)
        q.part(s,'S8 · 东缘高架 '+str(i))
        d.part(s,'R11.M S8 · 轨边 '+str(i),False)
        a.part(s,'R11.F S8 · 接触线 '+str(i),False)
def foot_gate():
    # The historical wall route and its end coordinates are retained. Bow
    # the actual bays round the bridge railing; the measured clear width
    # is between the two innermost bars, not the full 7 m reserve.
    wall=S.objects['东苑围墙 · 05']
    assert wall.data.users==1
    inv=s.matrix().inverted()
    def widen(p):
        x,y,z=inv@p
        dx=2.244*min(1,max(0,(69.416-y)/(69.416-46.545)))
        return Vector(s.point(x+dx,y,z))
    for v in wall.data.vertices:v.co=widen(v.co)
    wall.data.update()
    wall['r11Plan']='2025 图上折线保留在 route，最南约41米移至小桥栏杆外，支距 0–2.244m'
    log(wall,s,'桥端墙退让')
    u=Vector((968.12836,-13.38973,-10));v=widen(Vector((969.89486,-6.61633,-10)))
    length=(v-u).length
    door=Site('R11-SE',REF,tuple((u+v)[:2][i]/2 for i in range(2)),degrees(atan2((v-u).y,(v-u).x)),-10)
    q=Shape()
    for sign in [-1,1]:
        x=sign*(length*.5-.397)
        q.box(x,0,-.19,.608,.629,2.711,'stone')
        q.box(x,0,2.52,.683,.721,.146,'ivory')
        q.box(x,0,.042,.688,.741,.319,'basalt')
        for level in [.39,.49,1.396,1.74]:
            q.box(x-sign*.861,0,level,1.169,.086,.072,'graphite')
        for i in range(7):q.box(x-sign*(.374+i*.176),0,.29,.041,.042,1.639,'graphite')
        q.box(x-sign*1.47,0,.07,.092,.109,1.913,'graphite')
    obj=q.part(door,'东苑小门',target='东苑东南人行门')
    obj['r11Pass']=length-3.834
    obj['source']='围墙点与河侧人行接线推断，可通行状态未核实'
    # Local OSM platform 11811662062. Only a stop pole, not a guessed shelter.
    q=Shape()
    x=20.71;y=60.27
    q.round(x,y,-10.081,.117,.35,'stone',n=10)
    q.round(x,y,-9.73,.057,3.29,'graphite',n=9)
    q.box(x,y,-8.82,.129,.952,2.03,'chalk')
    for sign in [-1,1]:
        q.box(x+.073*sign,y,-7.411,.024,.956,.617,'azur')
        q.box(x+.073*sign,y,-8.64,.021,.816,1.05,'tile')
        d=Shape()
        words(d,'D10',0,0,-7.104,.224,.207,'chalk')
        q.join(d,x+.092*sign,y,0,90*sign)
    q.part(s,'六合大道 · 公交站位')
def run():
    applygrid(Site(s.key,REF,(0,0),0),'s8_plan')
    entrance()
    walkway()
    passage()
    viaduct()
    foot_gate()
