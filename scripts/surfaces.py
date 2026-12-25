"""Metric overlay of horizontal finish layers. Run with system Python, outside bpy."""
import json,math
from pathlib import Path
from collections import defaultdict
from shapely import (Polygon,Point,LineString,box,union_all,STRtree,set_precision,
                     constrained_delaunay_triangles,get_parts,orient_polygons)
from shapely.affinity import rotate,translate
R=Path(__file__).resolve().parents[1]
L=R/'.work'
def read(p):return json.loads((R/p).read_bytes())
def clean(g):return set_precision(g.buffer(0),.001)
def merge(gs):return union_all(list(gs),grid_size=.001)
def cc(g):
    c=cfg['CC']
    return translate(rotate(g,c['angle'],(0,0)),*c['origin'])
def flare(line,profile):
    def width(t):
        for (a,w),(b,v) in zip(profile,profile[1:]):
            if t<=b:return (w+(v-w)*(t-a)/(b-a))/2
        return profile[-1][1]/2
    stations=sorted(set([t*line.length for t,_ in profile]+[line.project(Point(p)) for p in line.coords]))
    sections=[]
    for d in stations:
        x,y=line.interpolate(d).coords[0]
        a,b=line.interpolate(max(0,d-1)).coords[0]
        c,e=line.interpolate(d+1).coords[0]
        f=width(d/line.length)/math.hypot(c-a,e-b)
        sections.append([(x+s*f*(e-b),y-s*f*(c-a)) for s in [-1,1]])
    return clean(Polygon([p[0] for p in sections]+[p[1] for p in sections[::-1]]))
def stairs(side):
    u,v=next(i['axis'] for i in read('data/west/links.json')['links'] if i['id']=='WY9-10')
    a=math.degrees(math.atan2(v[1]-u[1],v[0]-u[0]))
    return translate(rotate(box(-2.45,2.77,2.45,5.28),a+side*180,(0,0)),(u[0]+v[0])/2,(u[1]+v[1])/2)
def overlap(groups):
    tree=STRtree(groups)
    return round(sum(p.intersection(groups[j]).area for i,p in enumerate(groups)
                     for j in tree.query(p) if j<i),4)
def mesh(g,z):
    # Boundaries are skirted down to the base, with no buried horizontal caps.
    faces=[];vs={};bottom=-.18
    def index(p,h):return vs.setdefault((*p,h),len(vs))
    for part in get_parts(orient_polygons(g)):
        if part.area<.000002:continue
        for t in get_parts(constrained_delaunay_triangles(part)):
            coords=list(t.exterior.coords)[:3]
            if t.area>1e-8:faces.append([index(p,z) for p in (coords if t.exterior.is_ccw else coords[::-1])])
        if z>bottom:
            for ring in [part.exterior,*part.interiors]:
                for p,q in zip(ring.coords,ring.coords[1:]):
                    # Slightly inset lower rim avoids coincident side walls at shared edges.
                    dx,dy=q[0]-p[0],q[1]-p[1];s=.0005/math.hypot(dx,dy)
                    faces.append([index(p,z),index((p[0]-dy*s,p[1]+dx*s),bottom),
                                  index((q[0]-dy*s,q[1]+dx*s),bottom),index(q,z)])
    return list(vs),faces
def build():
    d=read('.work/input.json')
    raw=defaultdict(list)
    for k,m,z,pts in d['rows']:raw[k,m,z].append(clean(Polygon(pts)))
    groups={key:merge(gs) for key,gs in raw.items()}
    before=overlap(list(groups.values()))
    from courts import repaint
    repaint(groups,read('data/campus/environment.json')['sports'])
    solids=merge(clean(Polygon(p)) for p in d['solid'])
    steps=merge(stairs(i)for i in [0,1])
    obstacles=merge([solids,steps])
    treeholes=merge(Point(x,y).buffer(.42,quad_segs=5)for _,x,y,*_ in d['trees'])
    profiles=cfg['street']['profiles']
    paths={r['id']:LineString(r['line'])for r in read('data/campus/roads.json')if r['id'] in profiles}
    roads=merge(flare(paths[k],v) for k,v in profiles.items())
    # Soften only concave mouths, retain the registered center lines.
    roads=clean(roads.buffer(2.2,quad_segs=5).buffer(-2.2,quad_segs=5)).difference(obstacles)
    keys=[k for k in groups if k[0].split()[0] in profiles]
    assert len(keys)==4
    for k in keys:del groups[k]
    main=('West avenues','Road',.034)
    groups[main]=roads
    entrances=merge(Polygon(cfg['WY9-10'][i+'_path']) for i in ('east','west')).difference(obstacles)
    grass=clean(cc(Polygon([(8.68,-14),(16,-14),(16,-8),(14,-6),(9,-7)])))
    groups['CC green','052 Turf',.075]=grass
    # Edge planting on the avenue only where existing crown centres form a row.
    avenue=paths['R682188149_0']
    verge=avenue.buffer(6.55).difference(avenue.buffer(5.45))
    clusters=merge(Point(x,y).buffer(4.2,quad_segs=5) for _,x,y,*_ in d['trees']
                   if 5<avenue.distance(Point(x,y))<10 and -36<y<65)
    verge=verge.intersection(clusters).difference(obstacles)
    keep=merge(g for (k,m,z),g in groups.items() if k.startswith(('PATH','WY-WALK','Stripe','R','KERB')))
    verge=clean(verge.difference(keep.buffer(.18)))
    groups['Avenue beds','052 Turf',.032]=verge
    groups['CC terrace','Pavers',.068]=clean(cc(box(-10,-18,17,9))).difference(obstacles)
    walk=next(k for k in groups if k[0]=='WY-WALK')
    groups[walk]=merge([groups[walk],entrances]).difference(obstacles)
    cuts=merge([entrances,groups[walk],roads])
    # Move curb strips out to the new pavement edge, open at traced pedestrian crossings.
    crossings=merge(g for (k,m,z),g in groups.items() if k.startswith('Stripe'))
    open_at=merge([groups[walk],crossings.buffer(.5),obstacles,treeholes])
    for key,g in list(groups.items()):
        k,m,z=key
        if k.startswith('KERB-'):
            if k[5:] in profiles:
                side=g.buffer(1.65).intersection(roads.buffer(.205).difference(roads))
                groups[key]=clean(side.difference(open_at))
            else:groups[key]=g.difference(cuts)
        if k.startswith('PATH-') or k=='WY-WALK':
            groups[key]=g.difference(roads).difference(obstacles.buffer(.004))
    from central_ground import prepare,lakeside
    central=prepare(groups)
    central['lakeside']=lakeside(groups)
    import central_landscape
    central_landscape.plan(groups)
    import east_ground
    east_ground.prepare(groups)
    import perimeter_plan
    perimeter_plan.courts(groups)
    def priority(key):
        k,m,z=key
        if m=='Trim':return .4
        if k=='CC green':return .135
        if k=='CC terrace':return .126
        if key==main:return .14
        if k=='WY-WALK':return .105
        return z
    ordered=sorted(groups,key=priority,reverse=True)
    layers=[groups[k] for k in ordered];tree=STRtree(layers)
    out=[];final={};per_id=defaultdict(float)
    for i,(key,g) in enumerate(zip(ordered,layers)):
        mask=union_all([set_precision(layers[j],0) for j in tree.query(g) if j<i])
        visible=set_precision(g,0).difference(mask).buffer(0)
        if visible.area<.000002:continue
        final[key]=visible
        k,m,z=key;per_id[k]+=visible.area
        if m=='Trim' and k.startswith('Stripe'):z=.041
        from relief import grade
        vertices,faces=grade(visible,z,mesh)
        if '盘城新街' in k:
            from relief import cfg9
            # Physical underside of the deck, including over both excavations.
            vertices=[(x,y,h if h>0 else cfg9['soffit'])for x,y,h in vertices]
            bottom={};underside=[]
            for f in faces:
                if len(f)!=3:continue
                for j in f:
                    if j not in bottom:
                        bottom[j]=len(vertices)
                        vertices.append((*vertices[j][:2],cfg9['soffit']))
                underside.append([bottom[j] for j in reversed(f)])
            faces.extend(underside)
        out.append([k,m,z,vertices,faces])
    perimeter_plan.plan(final)
    after=overlap(list(final.values()))
    conn=merge([final[walk],final[main]])
    access=[round(stairs(i).boundary.intersection(final[walk].buffer(.015)).length,2) for i in [0,1]]
    qa=dict(central=central,avenue_trees=[k for k,x,y,r,h in d['trees'] if -312<y<-105 and 5<avenue.distance(Point(x,y))<10],
            before_pair_m2=before,after_pair_m2=after,wy_solid_m2=round(final[walk].intersection(obstacles).area,5),
            wy_access_m=access,through=any(g.distance(stairs(0))<.03 and g.intersection(roads).area>50 for g in get_parts(conn.buffer(.003))),
            terrace_grass_m2=round(final['CC green','052 Turf',.075].area,1),verge_m2=round(verge.area,1),road_m2=round(roads.area,1),trunks_on_avenues=[k for k,x,y,*_ in d['trees']if roads.covers(Point(x,y))],
            consumed=sorted(set(x[0] for x in raw)-set(per_id)),layers=len(final))
    print(qa,flush=True)
    if (L/'logo.png').exists():
        from PIL import Image
        # Trace the official alpha, so both the solid viewport and renders carry the inscription.
        alpha=Image.open(L/'logo.png').getchannel('A')
        strips=[]
        for y in range(66):
            start=None
            for x in range(331):
                on=x<330 and (x<66 or (x>=87 and y<44)) and alpha.getpixel((x,y))>=95
                if on and start is None:start=x
                if not on and start is not None:
                    strips.append(box(start,65-y,x,66-y));start=None
        logo=union_all(strips).buffer(.34,quad_segs=2).buffer(-.33,quad_segs=2).simplify(.29)
        triangles=[list(t.exterior.coords)[:3] for t in get_parts(constrained_delaunay_triangles(logo))]
        (L/'mark.json').write_text(json.dumps(triangles))
        rim=logo.intersection(box(86,20,331,67)).buffer(.71,quad_segs=2).simplify(.22)
        edges=[list(t.exterior.coords)[:3] for t in get_parts(constrained_delaunay_triangles(rim))]
        (L/'rim.json').write_text(json.dumps(edges))
    (L/'surface.json').write_text(json.dumps([sorted(set(x[0] for x in raw)),out,qa],ensure_ascii=False),encoding='utf8')
cfg=read('data/west/corrections.json')
if __name__=='__main__':build()
