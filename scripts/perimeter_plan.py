"""Project user traces onto the campus datum. All raster interpretation is approximate."""
from central_ground import *
from shapely import box,prepare,STRtree
from shapely.affinity import translate
from shapely.ops import substring
import random
spec=read(R/'data/perimeter/plan.json')
roads=read(R/'data/campus/roads.json')
origin=spec['sport_origin']
def local(g):return translate(rotate(g,spec['angle'],origin=(0,0)),*origin)
def courts(groups):
    for name,x,y,w,h in spec['courts']:
        groups[name,'Court',.067]=snap(local(box(x-w/2,y-h/2,x+w/2,y+h/2)))
    groups['气象谷门岗连接','Road',.041]=snap(local(box(-7,-39,7,-1)))
    apron=Polygon([(243,-43),(258,-41),(289,-35),(295,-47),(294,-64),(276,-64),(254,-76),(244,-77)])
    valley=union_all([Polygon(b['footprint']) for b in buildings.values() if '气象谷' in b['name']])
    groups['气象谷入口铺装','Road',.033]=snap(apron.difference(valley.buffer(.65)))
    groups['气象谷门岗广场','Walk',.02]=snap(local(box(-8,-37,8,-3)))
    groups['气象学院门前环路','Walk',.019]=snap(Point(227,7).buffer(8).difference(Point(227,7).buffer(4)).union(box(231,4,242,10)))

def walls(bases):
    west=spec['west_existing']
    legacy=LineString([p for run in west for p in run][::-1])
    assert spec['joint'][0]==west[0][0] and spec['joint'][-1]==west[-1][-1]
    assert all(LineString(run).disjoint(bases) for run in west)
    combined=Polygon(spec['joint']+list(legacy.coords)[1:])
    east=Polygon(spec['east'])
    assert combined.is_valid and east.is_valid and combined.disjoint(east)
    valley=[Polygon(b['footprint']) for b in buildings.values() if '气象谷' in b['name']]
    assert len(valley)==6 and combined.disjoint(union_all(valley))
    out={};qa={}
    for name in ['joint','east']:
        pts=spec[name];line=LineString(pts+pts[:int(name=='east')])
        assert not line.intersects(bases),line.intersection(bases)
        holes=[]
        for title,x,y,w in spec['gates'][name]:
            s=line.project(Point(x,y));holes.append([s-w/2,s+w/2,title])
        holes.sort()
        paths=[];prev=0
        for a,b,key in holes+[(line.length,line.length,'end')]:
            assert a>=prev
            paths.append(substring(line,prev,a))
            prev=b
        length=sum(x.length for x in paths)
        assert abs(length+sum(b-a for a,b,_ in holes)-line.length)<.001
        out[name]=[list(x.coords) for x in paths]
        qa[name]=dict(path_m=round(line.length,2),wall_m=round(length,2),openings=[key for _,_,key in holes])
    qa['west_existing']=dict(wall_m=round(sum(LineString(p).length for p in west),2),openings=['西苑北门','西苑南门'])
    return out,qa,combined.union(east)

def marking(final):
    # Only paint real top faces. Split at seams, including changes of road height.
    from relief import grade
    from surfaces import mesh
    lanes=[(k,z,g) for (k,m,z),g in final.items() if m=='Road' and ('service' in k or k in ('West avenues','气象谷门岗连接'))]
    axes=[LineString(t['line']) for t in roads if t['name']=='service' and t['width_m']>=4 and LineString(t['line']).length>38]
    axes.append(local(LineString([(0,0),(0,-35)])))
    road=union_all([g for k,z,g in lanes])
    junctions=[];tree=STRtree(axes)
    for i,line in enumerate(axes):
        for j in tree.query(line,predicate='intersects'):
            if j<i:junctions.append(line.intersection(axes[j]))
    skip=union_all(junctions).buffer(4)
    zebras=[];locations=[];gaps=[]
    for x,y in spec['crossings']:
        p=Point(x,y)
        for line in sorted(axes,key=p.distance)[:3]:
            if p.distance(line)>10:break
            s=line.project(p)
            for t in [s-6.7,s+6.7,s]:
                if not 2.2<t<line.length-2.2:continue
                u,v=line.interpolate(t-1),line.interpolate(t+1);a=math.degrees(math.atan2(v.y-u.y,v.x-u.x))
                q=line.interpolate(t)
                def place(g):return translate(rotate(g,a,origin=(0,0)),q.x,q.y)
                area=place(box(-2.1,-2.05,2.1,2.05))
                if not road.covers(area) or any(q.distance(r)<10 for r in locations):continue
                if any(q.distance(g)<6 for (k,_,_),g in final.items() if k.startswith('Stripe')):continue
                locations.append(q);gaps.append(place(box(-2.5,-4,2.5,4)))
                zebras.extend(place(box(-1.68,j*.68-.19,1.68,j*.68+.19)) for j in range(-3,4))
                break
            else:continue
            break
    skip=skip.union(union_all(gaps))
    mid=union_all([l.buffer(.065,cap_style='flat') for l in axes if l.length>83]).difference(skip)
    side=union_all([l.offset_curve(t*2.13).buffer(.058,cap_style='flat') for l in axes for t in (-1,1)]).difference(skip).difference(mid.buffer(.22))
    paint={}
    for label,mask in [('中心黄线',mid),('边缘白线',side),('斑马线',union_all(zebras))]:
        vertices=[];faces=[];area=0
        prepare(mask)
        for k,z,g in lanes:
            if not mask.intersects(g):continue
            part=snap(g.intersection(mask))
            if part.area<.01:continue
            def top(p,h):
                vs,fs=mesh(p,h)
                return vs,[f for f in fs if len(f)==3]
            vs,fs=grade(part,z+.013,top);base=len(vertices);area+=part.area
            faces.extend([[j+base for j in f]for f in fs]);vertices.extend(vs)
        paint[label]=[vertices,faces,round(area,2)]
    return paint,[[round(p.x,2),round(p.y,2)] for p in locations]

def plan(final):
    allb=list(buildings.values())+[b for b in read(R/'data/campus/buildings.json') if b['active'] and b['zone']!='Central']
    solids=union_all([Polygon(b['footprint']).buffer(0) for b in allb])
    courts_mask=union_all([g for (name,_,_),g in final.items() if name in ('匹克球场','蓝色轮滑场')])
    assert abs(courts_mask.area-1232)<.1
    paths,qa,area=walls(solids.union(courts_mask))
    paint,locations=marking(final)
    plots=[(g,z) for (k,m,z),g in final.items() if m in ('Grass','Lawn','052 Grass52','052 Turf') and '赛场' not in k]
    lawn=union_all([g for g,z in plots]).intersection(area.buffer(-1.45))
    exclusion=union_all([solids.buffer(3.2),box(484,77,513,111),box(-653,85,-504,297),
        box(212,-46,288,16),box(252,170,378,209),box(308,-18,410,29),box(428,-47,453,-18),
        box(1007,264,1028,322),box(737,-21,790,0),box(374,429,401,445),
        *[Polygon(t['ring']).buffer(1)for t in env['sports']]])
    land=lawn.difference(exclusion)
    safe=land.buffer(-1.08,quad_segs=2);prepare(safe)
    prepare(land);lawn_edge=lawn.boundary
    rng=random.Random(spec['planting_seed']);plants=[]
    def propose(q,kind,h):
        if not safe.contains(q):return False
        z=max(z for g,z in plots if g.contains(q))
        plants.append([round(q.x,3),round(q.y,3),z,kind,round(h,2)])
        return True
    row=LineString(spec['ginkgo'])
    for s in np.arange(0,row.length,6.15):
        for dx in [0,1,-1,2,-2,3,-3]:
            if propose(translate(row.interpolate(s),dx,0),'银杏',rng.uniform(8.5,11.6)):break
    for region in ['east','joint']:
        pts=spec[region]
        l=LineString(pts+pts[:int(region=='east')])
        for s in np.arange(0,l.length,9):
            q=l.interpolate(s);v=l.interpolate(s+1.0)
            if v.distance(q)<.01:continue
            a=math.atan2(v.y-q.y,v.x-q.x)-math.pi/2
            d=rng.uniform(4,10)
            propose(translate(q,d*math.cos(a),d*math.sin(a)),'林带',rng.uniform(6,11))
    for t in roads:
        if t['name']!='service':continue
        l=LineString(t['line'])
        if l.length<85:continue
        for side in (-1,1):
            line=l.offset_curve(side*5.9)
            if line.is_empty:continue
            for s in np.arange(5,line.length,11.7):
                q=line.interpolate(s+rng.uniform(-1.1,1.1))
                propose(q,'行道',rng.uniform(7.6,10.9))
    for xmin,ymin,xmax,ymax,n in [(-1025,-570,-602,310,490),(-560,-390,308,340,580),(314,0,1016,529,660)]:
        for i in range(n):
            q=Point(rng.uniform(xmin,xmax),rng.uniform(ymin,ymax))
            if i%4==0:propose(q,'林带',rng.uniform(5.5,9.7))
            elif i%4==1:propose(q,'灌木',rng.uniform(.8,1.65))
            elif land.contains(q.buffer(2.9,quad_segs=4)) and lawn_edge.distance(q)<8:propose(q,'花坛',rng.uniform(1.3,2.3))
    # Denser clumps at the eastern recreation belt, both riverbanks and the West perimeter.
    for xmin,ymin,xmax,ymax,n in [(891,22,1008,440,66),(807,32,917,138,24),(645,248,753,405,21),
            (540,25,704,86,12),(-1018,-169,-960,230,21),(-689,-300,-569,34,26),(-521,-221,-289,143,21)]:
        for _ in range(n):
            x=rng.uniform(xmin,xmax);y=rng.uniform(ymin,ymax)
            for j in range(5):
                q=Point(x+rng.gauss(0,7.3),y+rng.gauss(0,7.3))
                propose(q,'林带' if j<3 else '林下',rng.uniform(7,12) if j<3 else rng.uniform(1.1,2.1))
    print('Boundary',qa,'zebras',len(locations),'plant candidates',len(plants),flush=True)
    write(L/'perimeter.json',dict(paths=paths,qa=qa,plants=plants,paint=paint,crossings=locations))


def diagram(dest):
    """North-up check drawing using the wall and gate schedule consumed by Blender."""
    data=read(L/'perimeter.json')
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1120 -705 2250 1440" font-family="Microsoft YaHei, sans-serif">',
        '<rect x="-1120" y="-705" width="2250" height="1440" fill="#faf9f2"/>',
        '<text x="-1060" y="-611" font-size="42" fill="#113d40">南京信息工程大学　外围墙与出入口</text>',
        '<text x="-1058" y="-553" font-size="24" fill="#496160">北向上　·　2024–2025 模型估绘　·　米制局部坐标</text>']
    def draw(pts,color,w=1,fill='none'):
        coords=' '.join(f'{x:.1f},{-y:.1f}' for x,y in pts)
        svg.append(f'<polyline points="{coords}" fill="{fill}" stroke="{color}" stroke-width="{w}" stroke-linejoin="round"/>')
    legacy=[p for run in spec['west_existing'] for p in run][::-1]
    for ring in [spec['joint']+legacy,spec['east']+spec['east'][:1]]:draw(ring,'#c2dbce',1,'#e1eee4')
    for name in ('Stream','Lake','Pond','Pool','Canal'):draw(env['areas'][name],'#add6e2',1,'#add6e2')
    for t in roads:
        if t['name'] in ('service','盘城新街'):draw(t['line'],'#ffffff',t['width_m'])
    for b in list(buildings.values())+[b for b in read(R/'data/campus/buildings.json') if b['active'] and b['zone']!='Central']:
        draw(b['footprint'],'none',0,'#d2825e' if '气象谷' in b['name'] else '#a5b5b2')
    for run in spec['west_existing']:draw(run,'#26489c',5)
    for runs in data['paths'].values():
        for run in runs:draw(run,'#07746d',5)
    for x,y in data['crossings']:svg.append(f'<rect x="{x-3}" y="{-y-3}" width="6" height="6" fill="#526079"/>')
    for group in spec['gates'].values():
        for name,x,y,w in group:svg.append(f'<circle cx="{x}" cy="{-y}" r="7" fill="#cc4136"><title>{name}</title></circle>')
    for x,y in [(-766,307),(-614,-576)]:svg.append(f'<circle cx="{x}" cy="{-y}" r="7" fill="#cc4136"/>')
    draw(spec['ginkgo'],'#eeb71e',7)
    for x,y,title in [(225,201,'气象谷 · 界外'),(395,315,'西侧银杏行列'),(751,146,'东苑南门'),(-113,360,'中苑南门'),(-947,597,'西苑南门')]:
        svg.append(f'<text x="{x}" y="{y}" font-size="22" fill="#203d42">{title}</text>')
    for x,y,a,b in [(251,42,238,175),(404,-80,426,288),(766,10,792,122),(-45,262,-41,334),(-614,576,-842,590)]:
        svg.append(f'<path d="M{x} {y} L{a} {b}" stroke="#455959" stroke-width="1.2" fill="none"/>')
    for j,(c,name) in enumerate([('#26489c','保留西苑围墙'),('#07746d','本轮围墙'),('#cc4136','出入口及预留开口'),('#d2825e','气象谷建筑'),('#eeb71e','银杏行列'),('#526079','新增斑马线')]):
        x=-490+255*j
        svg.append(f'<circle cx="{x}" cy="650" r="9" fill="{c}"/><text x="{x+19}" y="658" font-size="22" fill="#213a3d">{name}</text>')
    svg.append('<text x="-1060" y="697" font-size="17">© OpenStreetMap contributors · ODbL　/　用户标注与学校地图判读</text></svg>')
    dest.write_text('\n'.join(svg),encoding='utf8')
