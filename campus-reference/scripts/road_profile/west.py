"""Constrained inlays. Run with system Shapely after extract.py in background bpy."""
from pathlib import Path
import json,math
import shapely as sh
from shapely.ops import split

R=Path(__file__).resolve().parents[2]
work=R/'.work/six'
cfg=json.loads((R/'data/reconstruction/west/profile.json').read_bytes())
base=cfg['substrateZ']
gate=cfg['entrance']
meshes={}
stats={}

def source(name,z):
    vertices,faces=json.loads((work/(name+'.json')).read_bytes())
    selected={}
    for i,(m,*indices) in enumerate(faces):
        if m or any(abs(vertices[k][2]-z)>.0001 for k in indices):continue
        p=sh.Polygon([vertices[k][:2] for k in indices])
        if p.area>1e-10:selected[i]=p.buffer(0)
    return selected

def triangles(area):
    for p in sh.get_parts(area):
        if p.area<1e-9:continue
        for t in sh.get_parts(sh.constrained_delaunay_triangles(p)):
            if t.area>1e-10:yield list(sh.orient_polygons(t).exterior.coords)[:-1]

def add(name,mat,points):
    meshes.setdefault(name,[]).append([mat,points])

def surface(name,mat,area,height):
    check=0
    for points in triangles(area):
        check+=sh.Polygon(points).area
        add(name,mat,[[x,y,height(x,y)] for x,y in points])
    assert abs(check-area.area)<.001,(name,check,area.area)

def walls(name,mat,area,bottom,height,edge=None):
    for p in sh.get_parts(sh.orient_polygons(area)):
        if p.area<1e-8:continue
        for ring in [p.exterior,*p.interiors]:
            coords=list(ring.coords)
            for a,b in zip(coords,coords[1:]):
                if edge is not None and sh.LineString([a,b]).centroid.distance(edge)>1e-5:continue
                if math.dist(a,b)<.0001:continue
                add(name,mat,[[*a,bottom],[*b,bottom],[*b,height(*b)],[*a,height(*a)]])

def section(line,width,origin,z,cross=0,long=0):
    # Split on the crown so both cross slopes have actual vertices.
    return line.buffer(width/2,cap_style='flat',join_style='mitre'),lambda x,y:(
        z+long*(line.project(sh.Point(x,y))-origin)-cross*line.distance(sh.Point(x,y)))

def highways():
    original=source('substrate',base)
    roads={r['id']:r for r in json.loads((R/'data/campus/roads.json').read_bytes())}
    spans=[]
    for key in cfg['roads']:
        r=roads[key]
        line=sh.LineString(r['line'])
        mask,z=section(line,r['width_m'],line.project(sh.Point(-766,330)),cfg['roadZ'],cfg['crossSlope'],cfg['longSlope'])
        spans.append((key,line,mask,z))
    mask=sh.union_all([s[2] for s in spans])
    stats['merge_m2']=sum(s[2].area for s in spans)-mask.area
    allocated=sh.Polygon()
    # Use the original holes around dashes, pavements and connecting lanes.
    selected={i:p for i,p in original.items() if p.intersects(mask)}
    flat=sh.union_all(list(selected.values()))
    rest=flat-mask
    surface('Ground','Base',rest,lambda x,y:base)
    total=rest.area
    for key,line,band,z in spans:
        region=(band&flat)-allocated
        name='W6 '+key
        pts=list(line.coords)
        def extend(a,b):return (2*a[0]-b[0],2*a[1]-b[1])
        extended=sh.LineString([extend(*pts[:2]),*pts,extend(*pts[:-3:-1])])
        for side in split(band,extended).geoms:
            surface(name,'Asphalt',(side&flat)-allocated,z)
        walls(name,'Asphalt',region,base,z,mask.boundary)
        allocated=allocated.union(band)
        stats[key]=dict(area=region.area,excluded=band.area-region.area,width=roads[key]['width_m'])
        total+=region.area
        assert rest.intersection(region).area<1e-6
    stats['areaDelta']=total-flat.area
    assert abs(stats['areaDelta'])<1e-5
    return list(selected)

def frontage():
    # Cut only existing turf between the threshold and the nearest pavement.
    left=(-957,301)
    t=math.radians(-4.35)
    def pt(x,d):return (left[0]+x*math.cos(t)+d*math.sin(t),left[1]+x*math.sin(t)-d*math.cos(t))
    strip=sh.Polygon([pt(x,d) for x,d in [(0,.10),(102,.10),(102,4.5),(0,4.5)]])
    # Tie the existing stair foot directly into WY-WALK.
    def entry(x,d):
        return (-852+.99612985*x-.08789381*d,268.5-.08789381*x-.99612985*d)
    strip=strip.union(sh.Polygon([entry(x,d) for x,d in [(-2.3,5.02),(2.3,5.02),(2.3,5.65),(-2.3,5.65)]]))
    original=source('West-lawn',-.024)
    selected={i:p for i,p in original.items() if p.intersects(strip)}
    flat=sh.union_all(list(selected.values()))
    paving=sh.union_all(list(source('WY-WALK',.062).values()))
    lane=sh.union_all(list(source('R1114843842_0',.0462).values()))
    extension=(flat&strip)-paving-lane
    rest=flat-strip
    stats['front_m2']=extension.area
    surface('West-lawn','052 Grass52',rest,lambda x,y:-.024)
    surface('W6 Forecourt','Granite_Pavement',extension,lambda x,y:.062)
    walls('W6 Forecourt','Granite_Pavement',extension,-.024,lambda x,y:.062,strip.boundary)
    return list(selected)

def entrance():
    lane=gate['id']
    curb='KERB-'+lane
    path='PATH-'+lane
    top=cfg['roadZ']
    pavement=sh.union_all(list(source(path,gate['walkZ']).values()))
    kerb=sh.union_all(list(source(curb,gate['kerbZ']).values()))
    road=sh.union_all(list(source(lane,top).values()))
    # Existing kerbs ran through the walk. Assign shared area once.
    kerb=kerb-road
    walk=pavement-road-kerb
    x,y,r=gate['cover']
    cover=sh.Point(x,y).buffer(r,quad_segs=12)
    assert road.contains(cover)
    for obj,mat,poly in [(lane,'Asphalt',road-cover),(lane,'Metal_Railing',cover-cover.buffer(-.039)),
                         (lane,'Granite_Grey',cover.buffer(-.039)),(path,'Paving_Block',walk),(curb,'Kerbstone',kerb)]:
        def height(x,y):
            if obj==lane:return top
            target=gate['kerbZ'] if obj==curb else gate['walkZ']
            return top+(target-top)*max(0,min(1,(y-288.1)/gate['endTaper'],(326.7-y)/gate['endTaper']))
        # Break the original long strips at the ramp stations.
        cuts=[280,288.1,288.1+gate['endTaper'],326.7-gate['endTaper'],326.7,335]
        for lo,hi in zip(cuts,cuts[1:]):
            part=poly&sh.box(-790,lo,-750,hi)
            surface(obj,mat,part,height)
            if obj!=lane:walls(obj,mat,part,base,height,poly.boundary)
    walls(lane,'Asphalt',road,base,lambda x,y:top)
    stats['gate']={'overlap':(walk&kerb).area+(road&kerb).area+(road&walk).area,'cover':cover.area}
    assert stats['gate']['overlap']<1e-6

if __name__=='__main__':
    remove=highways()
    entrance()
    turf=frontage()
    (work/'profile.json').write_text(json.dumps(dict(remove=remove,turf=turf,meshes=meshes)))
    print(stats)
    (R/'data/reconstruction/west/areas.json').write_text(json.dumps(stats,indent=2)+'\n')
