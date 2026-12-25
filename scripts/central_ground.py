"""Central plan registration, Qinyuan and Fengyun Stadium. Independent of Blender."""
from pathlib import Path
import json,math
import numpy as np
from shapely import get_parts,Polygon,LineString,Point,union_all,set_precision
from shapely.affinity import scale,rotate
R=Path(__file__).resolve().parents[1]
D=R/'data/central'
L=R/'.work'
def read(p):return json.loads(p.read_bytes())
def write(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=1),encoding='utf8')
cfg=read(D/'review_input.json')
env=read(R/'data/campus/environment.json')
buildings={b['id']:b for b in read(R/'data/campus/buildings.json') if b['zone']=='Central' and b['active']}
south=read(D/'south.json')
for b in south['buildings']:
    buildings[b['id']]=dict(b,source='校图 + Google Earth 2024-05-17',source_date='2024-05-17',design='屋顶轮廓简化',
        basis='低层估高',map=dict(poi=b['poi'],label=b['name'].split('（')[0]))
studio=read(D/'lakeside.json')
site=buildings.pop('W862959362')
hall_ids={h['id'] for h in studio['halls']}
def studio_rect(h):
    x,y=h['xy'];w,l=h['size']
    a=math.radians(site['angle_deg']-90)
    return (np.array([[-w,-l],[w,-l],[w,l],[-w,l]])/2+[x,y])@np.array(
        [[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])+site['centre']
for h in studio['halls']:
    buildings[h['id']]=dict(id=h['id'],name=h['name'],footprint=studio_rect(h).tolist(),holes=[],
        design='独立曲顶',source=studio['studio'],source_date='图像日期未标',basis='沿用原曲顶估高')
def fit(key):
    ties=[t for t in read(D/'controls.json') if t.get(key)]
    xy=np.array([t['xy']+[1] for t in ties])
    uv=np.array([t[key] for t in ties])
    train=np.array([t['role']=='fit' for t in ties])
    matrix=np.linalg.lstsq(xy[train],uv[train],rcond=None)[0]
    inv=np.linalg.inv(matrix[:2])
    errors=np.linalg.norm((xy@matrix-uv)@inv,axis=1)
    def rms(x):return round(float(np.mean(x**2)**.5),2)
    return matrix,dict(world_to_pixels=matrix.tolist(),fit=rms(errors[train]),test=rms(errors[~train]),
                       nfit=int(train.sum()),ntest=int(sum(~train)),residual_m={t['site']:round(float(e),2) for t,e in zip(ties,errors)})
affine,mapqa=fit('map')
def local(points):
    return (np.asarray(points)+cfg['pixel_origin']-affine[2])@np.linalg.inv(affine[:2])
def snap(g):return set_precision(g.buffer(0),.001)
def footprint(b):
    g=Polygon(b['footprint'],b['holes']).buffer(0)
    if b['id'] not in cfg['depth']:return g
    p=tuple(b['centre']);a=b['angle_deg'];ratio=cfg['depth'][b['id']]/b['width_m']
    return rotate(scale(rotate(g,-a,p),1,ratio,origin=p),a,p)
def boundary():
    outer=Polygon(env['areas']['Campus93553391'])
    return snap(outer.intersection(Polygon([(-648.558,530),*cfg['working_edge'],(-538,-680),(480,-680),(480,530)])))
def stadium(groups):
    # Existing OSM outer shell. Inside, trace the four sidelines of the official plan.
    field=next(x for x in env['sports'] if x['id']=='1057168413')
    shell=snap(Polygon(field['ring']))
    old=[k for k in groups if k[0].endswith(' 1057168413')]
    name=old[0][0]
    for key in old:del groups[key]
    a,b,c,d=field['ring'][0],field['ring'][1],field['ring'][3],field['ring'][5]
    def uv(x,y):
        return tuple(((1-y)*(a[i]*(1-x)+b[i]*x)+y*(d[i]*(1-x)+c[i]*x))for i in (0,1))
    parts={}
    def put(m,g):parts.setdefault(m,[]).append(g)
    def line(points,width=.12):put('Trim',LineString([uv(*p)for p in points]).buffer(width/2,cap_style='flat'))
    def rect(x,y,w,h,m,edge=True):
        r=[(x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)]
        put(m,Polygon([uv(*p)for p in r]))
        if edge:line(r)
    def ellipse(x,y,w,h):
        line([(x+w*math.cos(i*math.pi/20),y+h*math.sin(i*math.pi/20))for i in range(41)])
    level=read(D/'campus_detail.json')['field_z']
    rect(.016,.025,.099,.747,'Track',False)
    for i in range(7):line([(.018+.016*i,.025),(.018+.016*i,.77)])
    rect(.173,.072,.523,.473,'Pitch')
    line([(.173,.3085),(.696,.3085)]);ellipse(.4345,.3085,.065,.044)
    for y,s in [(.072,1),(.545,-1)]:
        for w,h in [(.275,.071),(.133,.026)]:line([(.4345-w/2,y),(.4345-w/2,y+s*h),(.4345+w/2,y+s*h),(.4345+w/2,y)])
    rect(.166,.57,.236,.166,'Stone',False)
    for x in [.432,.558]:
        rect(x,.57,.115,.154,'Basket');line([(x,.647),(x+.115,.647)])
    rect(.733,.36,.075,.395,'Basket',False)
    for i in range(8):
        x,y,w,h=(.115+i*.144,.797,.137,.183) if i<6 else (.827,.363+(i-6)*.215,.137,.201)
        rect(x,y,w,h,'Court')
        line([(x,y+h/2),(x+w,y+h/2)]);ellipse(x+w/2,y+h/2,.016,.011)
        for t in [y,y+h*.81]:rect(x+w*.33,t,w*.34,h*.19,'Basket')
    remaining=shell
    for mat in ['Trim','Basket','Track','Pitch','Stone','Court']:
        g=snap(union_all(parts[mat])).intersection(remaining)
        groups[name,mat,level]=g;remaining=remaining.difference(g)
    groups[name,'Lawn',level]=remaining
    return shell
def prepare(groups):
    shell=stadium(groups)
    obs=union_all([footprint(b) for b in buildings.values()]).buffer(.15)
    existing=union_all([g for (k,m,z),g in groups.items() if m in ('Road','Walk','Water') and g.bounds[0]<0 and g.bounds[2]>-460])
    paths=[]
    for w,pts in cfg['paths']:
        g=LineString(local(pts)).buffer(w/2,quad_segs=3)
        paths.append(g)
    # Existing paved plazas and centre lines take precedence. No connector is inferred from distance.
    grass=Polygon(local([(411,331),(459,324),(476,466),(427,476)]))
    garden=Polygon(local([(457,80),(475,89),(500,84),(541,87),(572,93),(565,180),(488,196),(448,174)]))
    grass=snap(union_all([grass,garden]).difference(obs).difference(existing))
    paths=snap(union_all(paths).difference(obs).difference(existing).difference(shell))
    # Do not leave small orphan fragments in the courtyard after footprint clipping.
    paths=union_all([g for g in get_parts(paths) if g.area>2 and g.distance(existing)<.01])
    groups['Central · 园路','Walk',.028]=paths
    groups['Central · 沁园及图书馆东绿地','Lawn',-.028]=grass
    from campus_land import ground
    return dict(detail=ground(groups,shell),path_area=round(paths.area,2),green_area=round(grass.difference(paths).area,2),
                path_building=round(paths.intersection(obs.buffer(-.10)).area,4),
                field_area=round(shell.area,1),depth=cfg['depth'])

def lakeside(groups):
    d=read(D/'lakeside.json')
    bs={b['id']:b for b in read(R/'data/campus/buildings.json') if b['active']}
    bs.update({k:buildings[k] for k in hall_ids})
    def project(k,pts,offset=0):
        b=bs[k];a=math.radians(b['angle_deg']-offset)
        return np.asarray(pts)@np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])+b['centre']
    def bin_poly(pts):return Polygon(project('W862959375',pts))
    # Keep the original steps. The new T-shaped plaza reaches the north edge of the road.
    plaza=bin_poly([(-10,-28.57),(10,-28.57),(10,-43),(23,-43),(23,-59),(-23,-59),(-23,-43),(-10,-43)])
    pole=bin_poly([(-2,-62),(2,-62),(2,-72),(-2,-72)])
    green=bin_poly([(-18,-65),(18,-65),(18,-98),(-18,-98)]).buffer(1.4)
    groups['West plaza','Walk',0.0]=snap(pole)
    groups['West plaza','Walk',.07]=snap(plaza.difference(lanes_bin(groups)))
    groups['滨江楼南 · 旗台草坪','Lawn',.004]=snap(green.difference(pole))
    garden=union_all([LineString(project('W862959362',p,90)).buffer(w/2)for w,p in d['garden']])
    del bs['W862959362']  # the former connected OSM outline must not cut the lane
    halls=[footprint(bs[h['id']]) for h in d['halls']]
    assert all(garden.disjoint(g) for g in halls)
    # Align the open aisles with the retained stand footprint and stop at the track.
    apron=union_all([LineString(project('A08',[(x,y),(u,y)],90)).buffer(.96,cap_style='flat')
                     for y in d['stand_gates'] for x,u in [(-10,-5.7),(5.7,21)]])
    track=union_all([g for (k,m,z),g in groups.items() if k.endswith(' 1057165401') and m=='Track'])
    entry=snap(apron.difference(track).difference(footprint(bs['A08'])))
    groups['Central · 看台进出通道','Walk',.031]=entry
    shore=union_all([LineString(p).buffer(w/2)for w,p in d['walks']])
    water=Polygon(env['areas']['Lake']).buffer(0)
    obstacles=union_all([footprint(b) for b in bs.values() if b['id'] in hall_ids or (-720<b['centre'][0]<-390 and -480<b['centre'][1]<-130)])
    lanes=union_all([g for (k,m,z),g in groups.items() if m=='Road'])
    out={'aisles_to_track':sum(g.distance(track)<.01 for g in get_parts(entry)),
         'aisles_to_road':sum(g.intersects(lanes) for g in get_parts(entry))}
    assert out['aisles_to_track']==out['aisles_to_road']==2
    for label,g in [('见山园庭院通路',garden),('游泳馆桥头及沿湖路',shore)]:
        g=snap(g.difference(obstacles).difference(water))
        assert g.intersects(lanes)
        # Remove slivers on the far side of the intersecting pavement.
        covered=union_all([s for (k,m,z),s in groups.items() if m in ('Road','052 Walk52')])
        g=union_all([p for p in get_parts(g.difference(covered)) if p.area>2])
        groups['Central · '+label,'Walk',.024]=g
        out[label]=round(g.area,2)
    # Use actual source tree centres only, never offset the paths to clear trees.
    clear=union_all([plaza,pole,garden,shore,LineString(d['bridge']).buffer(2.3)])
    out['clear']=[k for k,x,y,*_ in read(L/'input.json')['trees'] if clear.buffer(.18).covers(Point(x,y))]
    out['span_water_m']=round(LineString(d['bridge']).intersection(water).length,2)
    paths=groups['Central · 见山园庭院通路','Walk',.024]
    out['studio_clearance_m']=round(min(g.distance(paths) for g in halls),2)
    out['studio_min_gap_m']=round(min(g.distance(h) for i,g in enumerate(halls) for h in halls[i+1:]),2)
    assert paths.geom_type=='Polygon' and paths.distance(lanes)<.01 and paths.distance(footprint(bs['N01']))<.01
    out['apartments']=check_fence(bs,lanes,groups)
    return out

def check_fence(bs,lanes,groups):
    apt=read(D/'apartments.json')
    fence=union_all([LineString(s) for s in apt['sections']])
    roads={r['id']:LineString(r['line'])for r in read(R/'data/campus/roads.json')}
    water=union_all([g for (_,m,_),g in groups.items() if m=='Water'])
    blocks=union_all([footprint(b) for b in bs.values()])
    openings={};pads=[]
    for gate in apt['gates']:
        n=gate['between'];edge=LineString([apt['sections'][n][-1],apt['sections'][n+1][0]])
        assert edge.crosses(roads[gate['road']])
        openings[gate['id']]=round(edge.length-.94,2)
        # Taper the entrance paving back to the existing road, leaving both post bases clear.
        a,b=map(np.array,edge.coords);u=(b-a)/edge.length
        v=np.array([-u[1],u[0]])
        pads.append(Polygon([a+.5*u-1.2*v,b-.5*u-1.2*v,b-2*u+2*v,a+2*u+2*v]))
    groups['Central · 公寓门口铺装','Walk',.022]=snap(union_all(pads).difference(lanes))
    pad=fence.buffer(.42)
    hits={k:round(pad.intersection(g).area,3)for k,g in [('water',water),('road',lanes),('buildings',blocks)]}
    assert not any(hits.values()),hits
    return dict(length_m=round(fence.length,2),clear_m=openings,conflict_m2=hits)

def lanes_bin(groups):
    return union_all([g for (k,m,z),g in groups.items() if m=='Road' and k.startswith('R971602089')])
