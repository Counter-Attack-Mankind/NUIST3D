from siteplan import *
# Preserve the residential compound fence, two service entrances and the OSM axis.
def extend(g,src,old,names):
    road=json.loads(Path('data/campus/roads.json').read_bytes())
    coords=np.array(road[13]['line'][::-1][4:]+road[136]['line'][1:]+road[5]['line'][1:3])
    coords=np.vstack([[-445.2,79.24],coords])
    def y(x):return float(np.interp(x,coords[:,0],coords[:,1]))
    def heading(x):return degrees(math.atan2(y(x+1)-y(x-1),2))
    stations=sorted(set([-445.2,-438,-430,-187,-173,-168.803,-153,-133,-119,-111.3,*coords[1:-2,0]]))
    nodes=[(x,y(x))for x in stations]
    line=LineString(nodes)
    def band(a,b,c,d):
        p=[(x,v+np.interp(x,[-445.2,-438,-430,-187,-173,-153,-133,-119,-111.3],[a,(a+b)*.618,b,b,b,c,c,c,d])) for x,v in nodes]
        return p
    def width(w,n):
        north=band(2.606,w,n,2.546)
        south=band(-2.606,-w,-n,-2.546)
        return clean(Polygon(north+south[::-1]))
    area=width(8.316,5.628)
    main=width(5.784,3.514)
    joins=['R682188154_0 service','R682188152_0 service','R971602103_0 service','R971602102_0 service','R682188160_0 service','R682188178_0 footway','R682188174_0 footway']
    ac=sh.from_wkb((root/'ac-mask.wkb').read_bytes())
    print('ac shared area',ac.intersection(area).area)
    g.cut(src,(area|old)|ac,['Central · 草坪'])
    g.cut(src,clean(area|old),[k for k in names if not k.startswith(('R586028701','Central · 草坪'))]+joins+['R404874360_0 service'])
    # Remove transverse kerbs where vehicles need to cross.
    branches=[]
    for k in joins:
        for i,mat,xyz,uv in src[k]:
            if np.ptp(np.array(xyz)[:,2])>.001:continue
            poly=Polygon(np.array(xyz)[:,:2])
            if poly.intersects(area):branches.append(poly)
    branch=clean(sh.union_all(branches).buffer(.268,quad_segs=4))
    pave=clean(area-main-branch)
    cross=[]
    for x in [-426.91,-370.813,-350.72,-284.29,-249.26,-172.464,-120.621]:
        for i in range(-6,7):
            r=rotate(box(-1.614,i*.857-.217,1.614,i*.857+.217),heading(x),origin=(0,0))
            cross.append(translate(r,x,y(x)))
    white=clean(sh.union_all(cross))
    # Parking bays are separated by short strokes, leaving both traffic lanes clear.
    stripes=[]
    for x in np.arange(-419.938,-180,6.037):
        for j in [-1,1]:
            u=translate(rotate(box(-.057,-.88,.057,.88),heading(x),origin=(0,0)),x,y(x)+4.569*j)
            if not u.intersects(branch) and u.distance(white)>2.98:stripes.append(u)
    white=clean((white|sh.union_all(stripes))&main)
    yellow=clean((line.buffer(.061,cap_style='flat')&(main-white.buffer(.369)))-branch.buffer(1.287))
    road=clean(area-pave)
    for k,zone in [('R586028701_0',box(-445.2,46,-168.803,159)),('R1245446547_0',box(-168.803,46,-111.3,159))]:
        obj=clean(zone&road)
        g.surface(k,clean(obj-white-yellow),'asphalt',.032)
        g.surface(k,clean(obj&white),'chalk',.032)
        g.surface(k,clean(obj&yellow),'gold',.032)
        for a,b in sides(obj):g.wall(k,[a,b],'curb',-.183,.032)
    trees=[]
    holes=[]
    for sign in [1,-1]:
        for x in np.r_[np.arange(-430.777,-176,7.03),-166.133,-159.77,-152.77,-145.77,-138.77,-119.477]:
            v=y(x)+sign*np.interp(x,[-445,-430,-187,-173,-153,-119],[5.53,6.896,6.896,6.896,4.523,4.523])
            hole=translate(rotate(box(-.811,-.723,.811,.723),heading(x),origin=(0,0)),x,v)
            if not pave.contains(hole):continue
            trees.append([x,v,sign]);holes.append(hole)
    print('Avenue',len(trees))
    (root/'avenue.json').write_text(json.dumps(trees))
    g.surface('中苑北路 · 铺地',clean(pave-sh.union_all(holes)),'walk',.151)
    g.surface('中苑北路 · 树池',clean(sh.union_all(holes)),'grate',.151)
    for a,b in sides(pave):g.wall('中苑北路 · 铺地',[a,b],'curb',-.174,.151)
    cars=[(x,y(x)+4.611*j,heading(x)+(180 if j>0 else 0))for j,places in [(1,[-420,-411,-400,-391,-384,-377,-341,-333,-305,-297,-266,-259,-238,-220,-201,-191]),(-1,[-423,-416,-409,-394,-384,-377,-364,-342,-328,-309,-301,-279,-266,-258,-237,-216,-195,-188])]for x in places]
    (root/'parked.json').write_text(json.dumps(cars))

