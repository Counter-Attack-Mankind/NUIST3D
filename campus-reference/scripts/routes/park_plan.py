"""Separate redundant straight paths from actual D10 water crossings."""
from lin_plan import *
def bridges(p):
    sc=p.sc
    g=compact(lake|stream)
    foot='Footways plaza'
    lawn='Garden West'
    # The old straight path was left beside both OSM bridges as a second, unsupported deck.
    new=merge([sc.outline(sc.key(i)) for i in [94,95,109,108] if sc.key(i) in sc.db])
    end=merge([sc.outline(k) for k in ['R682188167_0 footway','R971606045_0 footway']])
    cut=merge([box(-667,-59,-629,-31),box(-552,-82,-533,-58)])
    removed=compact(cut&sc.outline(foot))
    p.add(foot,cut)
    print('under old paths',round(removed.area,2))
    repl=merge([spline(v).buffer(1.246) for v in [
        [(-629.72,-35.62),(-626.4,-35.88),(-620.18,-38.2),(-618.1,-42.37)],
        [(-552.93,-73.63),(-551.47,-71.61),(-550.26,-69.96),(-548.56,-69.05)],
        [(-533.37,-67.51),(-534.27,-67.38),(-535.99,-67.11)] ]])
    ok=merge([sc.outline(lawn),removed])
    joint=compact(repl&ok-g-new-end)
    p.add(lawn,joint)
    add_layer(p.plan,'曲桥步道接角',joint,'walk',.019,-.182)
    fill=compact(removed-g-joint-new-end)
    add_layer(p.plan,'曲桥步道草坪收边',fill,'中苑 · 春草',-.08,-.162)
    for name in ['R971606046_0 footway','R971606031_0 footway']:
        # Only D10's -1.156 m vertical closure, never a bridge column.
        ids=[i for i,m,v,uv in sc.sources(name) if abs(min(q[2]for q in v)+1.156)<.0001]
        assert len(ids) in (16,50),ids
        p.specs.setdefault('openBridges',{})[name]=ids
def opposite(p):
    sc=p.sc
    # Existing curved, wider section visible against the sports hall in campus4.
    a=Strip(spline([(-550.61,-245.54),(-549.94,-255.01),(-548.47,-265.36),(-547.34,-274.51),
                    (-545.47,-284.88),(-545.13,-291.3),(-545.11,-302.66),(-545.47,-307.93),(-544.74,-317.6),
                    (-542.05,-323.55),(-539.91,-332.92),(-539.11,-338.07),(-537.191,-344.29)]),
            [(0,1.31),(45.07,1.31),(55,1.73),(58.9,2.673),(69.61,2.673),(74.26,1.43),(120,1.257)])
    # The shore is to the left when travelling south.
    rim=a.lane()
    inside=compact(rim&lake)
    paths=merge([spline(v).buffer(1.227) for v in [
        [(-550.61,-245.54),(-546.18,-245.74),(-540.22,-242.26),(-536.54,-239.12),(-528.871,-237.54),(-520.71,-236.81)],
        [(-537.191,-344.29),(-532.71,-346.23),(-524.87,-345.09),(-516.15,-342.39),(-505.17,-340.62)],
        [(-545.37,-310.01),(-538.82,-310.54),(-524.91,-309.46),(-511.19,-307.04)] ]])
    grass='Central · 草坪'
    hall='JS-W · 见山园西侧临水馆'
    approaches=compact((paths-rim)&(lake|sc.outline(grass))-sc.outline(hall)-sc.outline('Central · 见山园庭院通路'))
    p.add(grass,rim|approaches)
    add_layer(p.plan,pier,rim,'wood deck',.017,-.103,edge='bronze')
    add_layer(p.plan,'见山园 · 栈道两岸接坡',approaches,'paving',.014,-.291)
    print('walk',round(rim.area,1),round(approaches.area,1),round(a.length,2),'clear hall',round(inside.distance(sc.outline(hall)),3))
    p.specs.update(park=list(a.line.coords),profile=a.profile.tolist())
    # Low water tufts in small discontinuous clumps. Restrict to the toe and
    # exclude deck piles, irrigation fittings and abutments.
    shore=clean(sc.outline('Lake'));pond=clean(sc.outline('Pond'))
    margin=[]
    for body,patches in [(shore,[(-587,-274,3),(-577,-297,4),(-574,-321,3),(-563,-346,3),(-556,-368,2),
                              (-549,-396,3),(-555,-413,3),(-542,-365,3),(-538,-387,3),(-550,-248,3),
                              (-639,-29,2),(-653,26,2),(-627,-101,3),(-592,-195,3),(-553,-197,2),(-573,-126,3)]),
                       (pond,[(-292,147,2),(-307,165,3),(-268,178,2),(-287,200,3)])]:
        for x,y,w in patches:
            line=max(pieces(body),key=lambda v:v.area).exterior
            t=line.project(Point(x,y))
            for i in range(-w,w):
                u=t+.62*i
                p1=line.interpolate(u)
                if rim.distance(p1)<1.4:continue
                q=nearest_points(p1,body.buffer(-.146))[1]
                margin.append([q.x,q.y,(-1.14 if body is shore else -.758)-.118])
    p.specs['tufts']=margin
def run():
    p=Grid(Scene('lake1'))
    bridges(p);opposite(p)
    p.complete('park_plan')
if __name__=='__main__':run()
