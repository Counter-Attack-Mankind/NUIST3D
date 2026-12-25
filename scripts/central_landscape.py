"""Local road offsets, campus tree filtering and map-derived planting zones."""
from central_ground import *
from shapely import prepare as index
from shapely.geometry import box
from campus_land import frame_poly
import random

def forecourts(groups,roads):
    # Local approaches read from the 2D map. Roads retain priority at joins.
    info=read(D/'landmarks.json')['gate']
    u,v=np.array(next(r['line'] for r in roads if r['id']==info['axis'])[-2:])
    p=u+(v-u)*(info['y']-u[1])/(v[1]-u[1])
    a=math.degrees(math.atan2(v[0]-u[0],u[1]-v[1]))
    gate=frame_poly(dict(centre=p,angle_deg=a),box(-11.8,-6.8,11.8,7.6))
    aprons=[gate]
    for k,rectangles in {
        'W862952697':[(25,-20,37,17)],
        'W1057168414':[(-36,-16,26,-7)],
        'W862952689':[(-42,-13,-20,29)],
        'W862952690':[(-35,-24,26,-7)],
        'W862952687':[(-19,-15,35,-7)],
        'W862952700':[(-25,-19,30,-14)],
        'W1114839561':[(-22,-34,-1,-18)],
        'W862952692':[(-27,-33,34,-24),(24,-32,40,25)],
        'W1114839562':[(22,-29,35,25),(-26,-30,25,-24)],
        'W862959350':[(-36,-22,52,-9)],
        'W862959351':[(-14,-13,22,-1)]
    }.items():
        for r in rectangles:aprons.append(frame_poly(buildings[k],box(*r)))
    mask=union_all([footprint(b) for b in buildings.values()]+[
        g for (_,m,_),g in groups.items() if m in ('Water','Road','Walk','Track','Pitch','Court')])
    paving=snap(union_all(aprons).difference(mask.buffer(.002)))
    groups['Central · 老校门与公共楼前庭','Walk',.017]=paving
    return paving

def plan(groups):
    data=read(D/'spring.json')
    area=boundary()
    old=read(L/'input.json')['oldtrees']
    roads=read(R/'data/campus/roads.json')
    axis=LineString(next(r['line'] for r in roads if r['id']==data['road']))
    library=buildings['W862952701']
    # South forecourt flanked by lawns, a loop and radial walks (ref/3).
    beds=[]
    for side in (-1,1):
        garden=box(15,-88,63,-38).buffer(-3).buffer(3)
        garden=garden.difference(Point(0,0).buffer(61).difference(Point(0,0).buffer(57)))
        garden=garden.difference(LineString([(15,-45),(24,-49),(29,-59),(34,-87)]).buffer(1.7))
        garden=garden.difference(box(15,-53,22,-37))
        beds.append(frame_poly(library,scale(garden,xfact=side,origin=(0,0))))
    plaza=next(key for key in groups if key[0]=='Library plaza')
    lawn=snap(union_all(beds).intersection(groups[plaza]))
    groups[plaza]=snap(groups[plaza].difference(lawn))
    groups['Central · 图书馆前草坪','Grass',-.012]=lawn
    # Split the existing lawn in place. Preserve its elevation and all higher priority cuts.
    for key,g in list(groups.items()):
        if key[0]=='Campus93553391':
            groups[key]=snap(g.difference(area))
            groups['Central · 草坪','Grass',key[2]]=snap(g.intersection(area))
    blocks=union_all([footprint(b) for b in buildings.values()]).buffer(1.25)
    masks=[blocks]
    for (name,m,z),g in groups.items():
        if name=='Library plaza':
            masks.append(g.buffer(.3));continue
        if m in ('Walk','Road','Water','Track','Court','Pitch','Basket','Stone') or '105716' in name or name.startswith(('风云赛场','观测基地','农业气象站','Site')):
            if g.intersects(area):masks.append(g.buffer(.32))
    # Allow cherry trees at the south margin of the plaza, outside the central approach.
    forbidden=union_all(masks)
    index(forbidden);index(area)
    rng=random.Random(731)
    plants=[];retire=[];xy=[]
    def put(x,y,asset,height,reason,oldname=''):
        xy.append(complex(x,y))
        plants.append([oldname,asset,round(x,3),round(y,3),round(height,2),round(rng.uniform(0,6.28),3),reason])
    for side in [-1,1]:
        for u,v in [(42,-46),(54,-61),(46,-69),(38,-74),(23,-69),(50,-47),(26,-55)]:
            pt=frame_poly(library,Point(u*side,v))
            if not lawn.covers(pt) or forbidden.covers(pt) or axis.distance(pt)<10:continue
            put(pt.x,pt.y,'pruned-garden-pine',rng.uniform(2.9,4.1),'图书馆前庭')
            for j in range(4):
                loc=Point(pt.x+2*math.cos(j),pt.y+2*math.sin(j))
                if lawn.covers(loc):put(loc.x,loc.y,'hazel-shrub',1.05,'图书馆前庭')
    for side in (-1,1):
        row=axis.offset_curve(side*data['cherry_offset'])
        for t in np.arange(0,row.length,data['cherry_spacing']):
            pt=row.interpolate(t)
            if not data['cherry_extent'][0]<pt.x<data['cherry_extent'][1]:continue
            if forbidden.covers(pt):continue
            if -256<pt.x<-230 and side==1:continue
            put(pt.x,pt.y,'cherry-blossom-tree',rng.uniform(5,6.35),'樱花大道'+('北' if side==1 else '南'))
    for name,x,y,h in old:
        pt=Point(x,y)
        if not area.covers(pt):continue
        if -335<x<-133 and axis.distance(pt)<11:
            retire.append(name);continue
        if forbidden.covers(pt) or (-320<x<-192 and -68<y<58):
            retire.append(name);continue
        species=rng.choice(['plane-tree','plane-tree','european-beech'])
        put(x,y,species,min(15,max(7.4,h*rng.uniform(.94,1.27))),'原有树位',name)
    for zone,ring,n in data['areas']:
        region=Polygon(ring).intersection(area)
        x0,y0,x1,y1=region.bounds
        for _ in range(n*17):
            x,y=rng.uniform(x0,x1),rng.uniform(y0,y1)
            if n<=0:break
            pt=Point(x,y)
            if not region.covers(pt) or forbidden.covers(pt):continue
            if -335<x<-133 and axis.distance(pt)<10:continue
            if -316<x<-193 and -71<y<59:continue
            if min(abs(complex(x,y)-v) for v in xy)<5:continue
            kind=rng.choice(['european-beech','plane-tree','pruned-garden-pine','european-beech'])
            put(x,y,kind,rng.uniform(3,4.5) if kind=='pruned-garden-pine' else rng.uniform(7,12),zone)
            n-=1
            if rng.random()<.36:
                for j in range(rng.randint(2,4)):
                    xx=x+2.5*math.cos(j*1.1);yy=y+2.5*math.sin(j*1.1)
                    if not forbidden.covers(Point(xx,yy)) and region.covers(Point(xx,yy)):
                        put(xx,yy,rng.choice(['hazel-shrub','juniper-shrub']),rng.uniform(1,1.9),zone)
    # Apply new exclusions last so unchanged gardens keep their previous random sequence.
    from relief import prepare_site
    exclusion=forecourts(groups,roads).union(prepare_site(groups)).buffer(.4)
    index(exclusion)
    retained=[]
    for plant in plants:
        if exclusion.covers(Point(*plant[2:4])):
            if plant[0]:retire.append(plant[0])
        else:retained.append(plant)
    # Rows either side of the pergola, north garden and Nanqi's perimeter.
    trees=[(108,232),(114,232),(120,231),(139,233),(146,234),(154,236),(159,245),
           (161,255),(158,268),(111,281),(126,288),(143,293),(155,286),(164,287),
           (276,193),(301,201),(307,210),(305,219),(299,229),(305,234),(306,247),
           (282,231),(296,263),(310,223),(269,202),
           (284,207),(295,210),(281,214),(288,202),(289,220),(298,205),
           (281,235),(287,243),(294,249),(293,254),(309,217),(315,205),
           (309,231),(304,247),(271,230),(264,225),(275,226),
           (299,221),(304,224),(306,217),(304,237),(307,229),(311,221),
           (311,213),(315,201),(308,208),(310,203),(279,238),(262,217),
           (115,226),(127,226),(136,228),(144,230),(152,231),(161,239),
           (106,241),(103,249),(101,258),(102,271),(107,278),(123,282),(138,285)]
    keepout=union_all([exclusion,blocks,Polygon(env['areas']['Pool']),Point(291,217).buffer(3.6)]+[
        g for (_,m,_),g in groups.items() if m in ('Road','Walk','Water')])
    for i,(x,y) in enumerate(trees):
        if keepout.covers(Point(x,y)) or any(math.hypot(x-t[2],y-t[3])<3 for t in retained):continue
        retained.append(['',['plane-tree','european-beech','pruned-garden-pine'][i%3],x,y,
                         4 if i%3==2 else 7+i%4,i*1.7,'藕舫园' if x<200 else '南气园'])
        for t in range(3):
            u=x+2.2*math.cos(i+t);v=y+2.2*math.sin(i+t)
            if not keepout.covers(Point(u,v)):
                retained.append(['','hazel-shrub' if i%2 else 'juniper-shrub',round(u,3),round(v,3),
                                 1.3,t,'藕舫园' if x<200 else '南气园'])
    # The restored gate approach and fenced courts occupy some old proxy tree positions.
    for t in retained[:]:
        if 209<t[2]<287 and -45<t[3]<0:
            if t[0]:retire.append(t[0])
            retained.remove(t)
    write(L/'plant7.json',dict(plants=retained,retire=retire))
