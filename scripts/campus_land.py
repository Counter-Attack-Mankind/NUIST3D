"""Ground features shared with the Blender details via .work/land.json."""
from central_ground import *
from shapely.geometry import box
settings=read(D/'campus_detail.json')
def frame_poly(b,poly):
    from shapely.affinity import translate
    return translate(rotate(poly,b['angle_deg'],origin=(0,0)),*b['centre'])
def ground(groups,shell):
    z=settings['field_z']
    roads=union_all([g for (_,m,_),g in groups.items() if m in ('Road','Walk','Water')])
    buildings_mask=union_all([footprint(b) for b in buildings.values()])
    ring=next(s['ring'] for s in env['sports'] if s['id']=='1057168413')
    a,b,c,d=np.array(ring)[[0,1,3,5]]
    def uv(u,v):return (1-v)*(a+(b-a)*u)+v*(d+(c-d)*u)
    # Extend west only behind the sprint straight for the rostrum.
    west=Polygon([uv(x,y) for x,y in [(-.104,0),(.05,0),(.05,.364),(-.104,.364)]])
    plateau=snap(west.union(shell))
    assert plateau.intersection(buildings_mask).area<.01
    groups['风云赛场 · 司令台地坪','Lawn',z]=snap(plateau.difference(shell))
    masks=[];stairs=[]
    nets=union_all([LineString([uv(*p) for p in line]) for line in settings['fences']])
    assert plateau.covers(nets)
    south_axis=LineString([uv(.52,.77),uv(.52,1)])
    opening=round(2*nets.distance(south_axis)-.114,2)
    assert opening>5
    for i,j,t,w in settings['stairs']:
        p,q=np.array(ring)[[i,j]]
        u=(q-p)/np.linalg.norm(q-p);v=np.array([-u[1],u[0]])
        center=p+(q-p)*t
        def step(y,h):
            return Polygon([center+u*x+v*r for x,r in [(-w/2,y),(w/2,y),(w/2,h),(-w/2,h)]])
        masks.append(step(0,6))
        for n in range(16):
            g=step(n*.32,(n+1)*.32)
            groups['风云赛场 · 台阶','Stone',round(z*(16-n)/16,5)]=groups.get(('风云赛场 · 台阶','Stone',round(z*(16-n)/16,5)),Polygon()).union(g)
        stairs.append(center.tolist())
        approach=step(5.12,19).difference(roads).difference(buildings_mask)
        parts=[g for g in get_parts(approach) if g.distance(step(5,5.12))<.001]
        groups['风云赛场 · 入口'+str(i),'Walk',.018]=snap(union_all(parts))
    for n in range(5):
        bank=plateau.buffer((n+1)*.95,quad_segs=3).difference(plateau.buffer(n*.95,quad_segs=3))
        groups['风云赛场 · 绿色阶坡','Lawn',round(z*(5-n)/6,4)]=snap(bank.difference(union_all(masks)).difference(roads).difference(buildings_mask))
    # Derive the library base from the actual multi-wing model, not the OSM envelope.
    lib=buildings['W862952701']
    from shapely.affinity import translate
    p=lib['centre'];a0=lib['angle_deg']
    base=union_all([Polygon(p).buffer(0) for p in read(L/'input.json')['library']],grid_size=.001)
    base=Polygon(base.exterior).simplify(.004)
    for key in list(groups):
        if key[0]=='Library plaza':groups[key]=snap(groups[key].difference(base.buffer(.002)))
    plinth=[list(g.exterior.coords)[:-1]for g in get_parts(translate(rotate(base,-a0,origin=tuple(p)),-p[0],-p[1]))]
    academic={}
    for k,_,tx,ty,auto in settings['school']:
        b=buildings[k];x,y=b['centre']
        outline=translate(rotate(footprint(b),-b['angle_deg'],origin=(x,y)),-x,-y)
        w,h=settings['auto_clear']
        below=outline.difference(box(10,-w/2,36,w/2)) if auto else outline
        def coords(shape):return [list(g.exterior.coords)[:-1] for g in get_parts(shape)]
        academic[k]=dict(upper=coords(outline),lower=coords(below))
        if auto:
            path=frame_poly(b,box(-33,-2.35,52,2.35)).difference(roads)
            groups['学科3号楼 · 架空通道','Walk',.023]=snap(path)
    farm=dict(centre=settings['farm_origin'],angle_deg=settings['farm_rotation'])
    def local_rect(x,y,u,v):return frame_poly(farm,box(x,y,u,v))
    for key in list(groups):
        if key[0]=='Observatory':groups[key]=local_rect(0,0,131,224)
    # Delimit three instrument lawns, two field blocks and tractor paths.
    lanes=[local_rect(127,0,133,153),local_rect(1,60,133,64),local_rect(0,136,128,140),local_rect(102,69,105,138)]
    for i,(x1,x2) in enumerate([(6,32),(35,61),(64,123)]):
        for j in range(1,5):lanes.append(local_rect(x1+2,13+j*8,x2-2,14+j*8))
        for x0 in ([x1+10] if i<2 else [x1+13,x1+27]):lanes.append(local_rect(x0,16,x0+1,51))
    groups['观测基地 · 样地小径','Walk',.012]=snap(union_all(lanes).difference(roads).difference(buildings_mask))
    raw=union_all([local_rect(2,75,122,135),local_rect(2,141,94,222)])
    crops=raw.difference(buildings_mask.buffer(1)).difference(roads.buffer(1))
    for k in [0,1,2]:
        beds=[]
        for i in range(10):
            for j in range(14):
                if (i*3+j+i//2)%3!=k:continue
                x=2+12*i;y=75+10.6*j
                if x>=86 and y<180:continue
                beds.append(local_rect(x,y,x+11.48,y+10))
        groups['农业气象站 · 田垄',['Crop0','Crop1','Crop2'][k],.004]=snap(union_all(beds).intersection(crops))
    # Keep existing hardscape, buildings and water outside of the research area.
    for key in list(groups):
        if key[0]=='Observatory':groups[key]=snap(groups[key].difference(buildings_mask).difference(roads))
    write(L/'land.json',dict(plinth=plinth,academic=academic,ring=ring,stairs=stairs))
    return dict(field_z=z,raised_area=round(plateau.area,1),stairs=stairs,library_z=settings['library_z'],
                south_gate_clear_m=opening,
                crops_m2=round(sum(g.area for (n,m,h),g in groups.items() if n.startswith('农业气象站')),2))

