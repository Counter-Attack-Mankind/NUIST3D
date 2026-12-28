"""Join the raised red path to the lower boardwalk. Heights are image estimates in local metres."""
from paving_plan import *
from scipy.spatial import cKDTree
D='R11 · 见山园 · 湖边栈道'
A='R11 · 见山园 · 栈道两岸接坡'
B='R11 · 天鹅湖与支流 · 分段草坡'
H='R11 · 见山园 · 游泳馆北坡与沿水绿地'
def heights(sc,keys,mask):
    allT=[]
    for k in keys:
        v,m=sc.tops(k)
        ii=sh.intersects(sh.polygons(v[:,:,:2]),mask)
        allT.extend(v[ii])
    t=np.array(allT)
    tree=sh.STRtree(sh.polygons(t[:,:,:2]))
    def sample(x,y):
        pts=np.c_[np.ravel(x),np.ravel(y)]
        a=t[tree.nearest(sh.points(pts))]
        dz=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
        h=a[:,0,2]-np.sum((pts-a[:,0,:2])*dz[:,:2],axis=1)/dz[:,2]
        return h.reshape(np.shape(x))
    return sample
def swan():
    sc=Scene('lanes2')
    p=Grid(sc)
    if Path('.work/routes/park_plan.json.gz').is_file():
        r=json.loads(gzip.open('.work/routes/park_plan.json.gz').read())['specs']
    else:
        r=json.loads(gzip.open('data/reconstruction/evening/patches/swan12.json.gz').read())['specs']
    a=Strip(LineString(r['park']),r['profile'])
    p.specs.update(park=r['park'],profile=r['profile'])
    # The staircase in photo 18 faces the enlarged landing. Its side rails
    # close against the rail openings, not against the centre of a travel lane.
    y0=-310.14
    lo=-542.444
    hi=lo+7*.412
    half=1.936
    stair=box(lo,y0-half,hi,y0+half)
    start=compact((box(-543.39,y0-half,lo,y0+half)-sc.outline(D)))
    # Crossing on the upper bank. Socket the existing west path back into the
    # lower south abutment, leaving the studio frontage and exposed water open.
    redpts=[(-538.13,-310.16),(-537.73,-314.54),(-536.92,-318.26),(-535.261,-323.6),
            (-534.37,-329.61),(-533.724,-336.28),(-532.845,-341.62),(-531.83,-346.09)]
    _,h,ts=knots(redpts,.744)
    lane=LineString(h(ts))
    red=compact(lane.buffer(1.04,cap_style='flat'))
    rim=compact(lane.buffer(1.162,cap_style='flat'))
    line=LineString([((hi-.1),y0),(-536.29,y0),(-528.88,-309.95),(-520.41,-309.166)])
    old=compact(sc.outline(A)&box(-548,-320,-518,-304))
    foot=compact(((line.buffer(1.241,cap_style='flat')|box(hi,y0-half,-537.22,y0+half)|old)-stair-start)&box(hi,-316,-518,-306))
    # Keep the original north and south approaches to the deck at their existing low level.
    other=compact(sc.outline(A)-old)
    avail=merge([sc.outline(k)for k in [A,H,B,C]])
    mask=clean(Polygon([(-544.81,-306.68),(-525,-306.68),(-518,-307),(-518,-313),
                        (-527.83,-315.98),(-526.344,-348),(-543.9,-348)]))
    mask=compact((mask|(old.buffer(.12))) - sc.outline(D) - other)
    affected=compact(mask&avail)
    capture=heights(sc,[A,H,B,C],mask.buffer(1.2))
    walks=compact((foot|rim)&affected)
    # Transition in the southern third, and along the central branch to the courtyard.
    top=.017+7*.157
    def surface(x,y):
        return .014+(top-.014)*smooth(np.minimum(np.clip((y+345.06)/15.6,0,1),np.clip((-x-520.51)/14.84,0,1)))
    def bank(x,y):
        pts=sh.points(x,y)
        distance=sh.distance(pts,walks)
        w=smooth((3.18-distance)/2.83)
        oldZ=capture(x,y)
        # No step where we meet prior triangles. Keep the original bank outside the work.
        fade=smooth(sh.distance(pts,affected.boundary)/1.56)
        slope=surface(x,y)-.047-.114*distance
        return oldZ+w*fade*(slope-oldZ)
    p.cut(affected,[A,C,H,B])
    soil=compact(affected-start-stair-walks)
    zones=[(mask.envelope,(.725,.654))]
    terrain(p.plan,'天鹅湖东岸 · 上层红道与栈道间缓坡',soil,'中苑 · 春草',bank,(.718,.682))
    # Re-join exposed soil from paving and stair stringers down to the old stone slope.
    for g,m in [(walks&foot,'paving'),((walks-foot)&red,'E5 · 红色慢行道'),(walks-red-foot,'curb')]:
        add_layer(p.plan,'天鹅湖东岸 · 岸顶步道与上平台',compact(g),m,surface,-.57,regions=zones)
    p.specs.update(start=[list(q.exterior.coords)[:-1] for q in pieces(start)],steps=[lo,y0,half,top])
    print('Bank and walks',affected.area,walks.area,'start',start.area,'cut',stair.area,(stair&affected).area)
    # Re-seat only the existing trees and shrub groups affected by the vertical work.
    for k,o,g in plantings(sc,mask.bounds):
        if not affected.contains(g):continue
        if o['size'][2]>2 and g.distance(walks)<.63:
            g=nearest_points(g,soil.buffer(-.85))[1]
        p.relocate(k,(g.x,g.y),float(bank(g.x,g.y))-.083,'重贴岸顶坡')
    for k,o in sc.objects(mask.bounds):
        if not k.startswith('R11 · 泳馆北坡 · hedge'):continue
        x,y=o['pos'][:2]
        d=lane.project(Point(x,y))
        pt=lane.interpolate(d)
        # Existing cluster follows the slope above the red path; retain inter-plant spacing.
        x=pt.x+1.88+.142*math.cos(y*6.42)
        p.relocate(k,(x,y),float(bank(x,y))-.052,'红道东侧灌木')
    willow=[]
    for x,y,h in [(-540.14,-305.724,8.29),(-538.963,-315.1,10.331),(-537.52,-322.27,8.49),(-536.4,-333.998,8.13)]:
        z=float(bank(x,y))if affected.contains(Point(x,y))else float(capture(x,y))
        willow.append([x,y,z-.059,h])
    p.specs['willow']=willow
    print('willow',willow)
    p.complete('swan12')
if __name__=='__main__':swan()
