"""East hardscape and planted areas, projected in the original campus frame."""
from central_ground import *
from shapely.geometry import box
from campus_land import frame_poly
import random
spec=read(R/'data/east/sites.json')
def prepare(groups):
    bs={b['id']:b for b in read(R/'data/campus/buildings.json') if b['active'] and b['zone']=='East'}
    solids=union_all([Polygon(b['footprint']) for b in bs.values()])
    roads=union_all([g for (_,m,_),g in groups.items() if m in ('Road','Walk','Water')])
    courts=Polygon(env['sports'][0]['ring']) if env['sports'][0]['id']=='478389350' else Polygon(next(s['ring']for s in env['sports']if s['id']=='478389350'))
    void=roads.union(solids).union(courts)
    walks=[frame_poly(bs['W862952691'],box(-5,-30,53,8)),frame_poly(bs['W1316175152'],box(-48,-13,43,1)),
           frame_poly(bs['W862952682'],box(-42,-22,59,1)),box(379,424,407,444)]
    for b in bs.values():
        if b['name'].startswith(('晖园','硕园')):
            ring=Polygon(b['footprint'])
            walks.append(ring.buffer(3.55,join_style='mitre'))
    def path(coords,width):return LineString(coords).buffer(width/2,cap_style='flat',join_style='round')
    for pts,w in [([(390,434),(397,397),(403,372)],9),([(390,420),(505,440)],4),
                  ([(400,379),(518,397)],4),([(422,236),(508,248),(537,254)],5),
                  ([(494,382),(515,258)],4),([(514,410),(545,236)],3.3),
                  ([(775,129),(891,147)],4),([(829,132),(822,168)],5),
                  ([(633,418),(647,375),(672,272),(680,241)],3.3),
                  ([(659,232),(684,141),(701,89),(718,70),(740,54)],3),
                  ([(682,246),(752,257),(812,276)],4),
                  ([(717,156),(706,244)],3.8),([(511,45),(575,58),(596,99)],2.6),
                  ([(401,355),(493,369)],3)]:
        walks.append(path(pts,w))
    c=Point(603.6,106.96)
    walks.extend([c.buffer(34).difference(c.buffer(26)),box(601,80,606,135),box(576,104,631,109),
                  frame_poly(bs['W478390591'],box(-37,-41,36,-16))])
    walks.extend([path([(600,140),(594,176)],6),path([(615,133),(651,142),(674,146)],3)])
    paved=snap(union_all(walks).difference(void.buffer(.01)))
    groups['East · 校门、楼前与庭院','Walk',.025]=paved
    canal=Polygon(env['areas']['Canal'])
    red=canal.buffer(6.2).difference(canal.buffer(3.25)).intersection(box(570,80,732,450))
    groups['East · 群英河慢行道','Track',.028]=snap(red.difference(void))
    # Only assign proxies to open ground. Keep the existing lawn and road priorities.
    trees=[];rng=random.Random(1125)
    exclude=void.union(paved).union(red).buffer(1.35)
    groves=[('文德楼东侧绿地',Polygon([(506,39),(564,52),(562,136),(503,130),(489,83)]),58),
            ('群英河东岸',Polygon([(637,397),(710,396),(761,267),(685,247)]),54),
            ('晖园',box(325,216,425,381),24),('硕园',box(511,243,608,422),24)]
    for title,g,num in groves:
        a,b,c,d=g.bounds
        for i in range(num*40):
            if num==0:break
            x,y=rng.uniform(a,c),rng.uniform(b,d)
            if not g.contains(Point(x,y)) or exclude.contains(Point(x,y)):continue
            if any(math.hypot(x-u,y-v)<6.2 for u,v,*_ in trees):continue
            trees.append([round(x,2),round(y,2),title,round(rng.uniform(6.2,10.7),2)])
            num-=1
    write(L/'east.json',dict(trees=trees,walk_m2=round(paved.area,2)))
