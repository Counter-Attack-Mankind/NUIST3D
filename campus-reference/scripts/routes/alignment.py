"""Second survey, using the built centerlines in addition to the immutable historical axes."""
from corridors import *
from lanes import profiles,fix_path
from south_profile import walkline,profile
from shapely.ops import substring
def tower():
    p=Plan([28.001,284.082],9.482)
    # D10 cw_plan.py. Follow the carriageway around the existing lawn.
    def spline(pts,n):
        return [(np.array([(1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3])@pts).tolist() for t in np.linspace(0,1,n+1)]
    pts=[(135,-3.431),(122,-.12),(86,.39),(58,-.126),*spline([(36,-.506),(15.899,-.702),(9.061,-10.06),(8.116,-28.651)],33),*spline([(8.116,-28.651),(7.62,-38.312),(5.331,-41.842),(5.308,-56.34)],22)]
    return LineString([*p.apply(LineString(pts[::-1])).coords,*list(axis(85).coords)[11:]])
def gate(north=False):
    # Both round the medallion. Keep separate traces for the two directions.
    p=Plan([1016.048,293.127],84.25)
    east=[(2.06,-32),(7.48,-25),(13.46,-17),(16.14,-9),(17.1,1),(14.26,9),(8,15),(0,22),(-12.52,29),(-20,35)] if north else [
      (.45,-34),(-.25,-29.8),(-5.6,-26.04),(-10.73,-21.957),(-13.77,-17.78),(-15.43,-12.61),(-15.96,-8.44),
      (-15.77,-2.05),(-15.69,1.8),(-15.13,5.27),(-13.79,9.33),(-12.736,13.02),(-13.71,17.95),(-16.33,23.5),(-21.79,32)]
    return LineString([*list(axis(18).coords)[:2],*p.apply(LineString(east)).coords,axis(18).coords[-1]])
def waterwalk():
    # East red trail centre, across the Juxian landing. Use the inlaid route, not the toe.
    return LineString([(625.86,450.84),(628.02,449.84),(632.03,434),(637.22,414),(640.56,402),
                        (660.52,330),(677.15,270),(683.8,246),(683.84,240.1),(681.61,237.68)])
def pool():
    from pool_plan import angle,origin
    p=Plan(origin,angle)
    return LineString([*p.apply(LineString([(3.41,-11.1),(3.41,-29),(.78,-36),(-2.68,-40.6),(-3.48,-43.44),(-.87,-45.04),(1.57,-46.58)])).coords,*list(axis(58).coords)[4:]])
def branch(i,q):
    g=axis(i)
    a,b=[g.project(Point(t))for t in [q.coords[0],q.coords[-1]]]
    ls=[]
    if a>1:ls.extend(substring(g,0,a).coords[:-1])
    ls.extend(q.coords)
    if b<g.length-1:ls.extend(substring(g,b,g.length).coords[1:])
    return LineString(ls)
def axes(src=None):
    lines={i:axis(i)for i in range(len(roads))}
    for i in profiles:
        lines[i]=branch(i,fix_path(i)[2])
    def spec(name):
        with gzip.open(base/(name+'.json.gz'),'rt',encoding='utf8')as f:
            return json.load(f)['specs']
    c=spec('bus_central');b=spec('bus_east')
    lines[12]=LineString(c['central'])
    lines[5]=LineString(c['mingde'])
    lines[55]=LineString(b['flagstreet']).reverse()
    e=LineString(b['boulevard'])
    for i in [101,100,64]:
        g=axis(i)
        lines[i]=substring(e,*[e.project(Point(g.coords[j]))for j in [0,-1]])
    lines.update({85:tower(),18:gate(),139:waterwalk(),124:branch(124,walkline()),58:pool()})
    tunnel=LineString(profile()[0][:,1:3])
    for i in [112,113,114]:
        lines[i]=substring(tunnel,*[tunnel.project(Point(axis(i).coords[j]))for j in [0,-1]])
    if src and 'R11 · 桥头和步道 · 接坡' in read(base/src/'items.json'):
        lines[41]=substring(axis(41),0,22.33)
        lines[50]=LineString([*axis(50).coords[:-3],(-475.26,62.88),(-474.91,64.28),(-473.62,65.33),
                              (-470.94,65.67),(-464.16,66.37),(-463,66.96),(-462.71,70.68),axis(50).coords[-1]])
        lines[183]=LineString([axis(183).coords[0],(-641.192,79.521),(-639,79.495),(-633.54,79.119),
                               (-632.52,78.85),(-632.22,77.11),(-632.39,70.1)])
        lines[141]=curve(axis(141),[(0,0),(31,-.92),(64,-.97),(78,-.81),(88,-.61),(93,-.38),(98,0)])
    if src and 'R11 · 群英河 · 西岸二级步道及草坡' in read(base/src/'items.json'):
        bank=spec('embankments')
        lines[139]=LineString([*list(waterwalk().coords)[:4],(640.82,402),*bank['east'][::-1],(683.8,240.1),(681.61,237.68)])
        lines[116]=branch(116,LineString(bank['west']))
        if 'R11 · 东苑南河 · 岸坡压顶' in read(base/src/'items.json'):
            lines[140]=LineString([axis(140).coords[0],*bank['service140']])
            lines[33]=substring(axis(33),axis(33).project(lines[140].intersection(axis(33))),axis(33).length)
            bridge=LineString(bank['adminBridge'])
            cut=bridge.project(Point(767.467,64.039))
            lines[105]=LineString([axis(105).coords[0],*substring(bridge,0,cut).coords])
            lines[104]=substring(bridge,cut,bridge.length)
            lines[137]=LineString(bank['path137'])
            lines[116]=LineString([*bank['outlet'][::-1],*list(axis(116).coords)[11:19],(685.819,100.999),(687,102.79),(690.12,104.276),*bank['walkingWest'],
                                   (655.042,226.88),(654.637,229.831),(653.725,234.079),*bank['west'],*list(axis(116).coords)[36:]])
    if src and 'R11 · 滨江楼 · 环坪沥青车道' in read(base/src/'items.json'):
        # The OSM axis runs along the new parking bays here. Use the
        # right-hand lane between the kerb and the inside edge of the bays.
        b=buildings['W862959375']
        fp=Plan(b['centre'],b['angle_deg'])
        by=fp.apply(LineString([(-32,-60.86),(20.13,-60.86),(22.85,-61.35),(24.44,-62.91),
              (25.176,-65.04),(25.257,-100.81),(28.71,-115)]))
        lines[77]=LineString([axis(77).coords[0],*by.coords,*list(axis(77).coords)[6:]])
        # P8, V9, D10 and R11 replacement centrelines. Keep the raw results
        # separately so that all changes to the sampled route are visible.
        for i,offsets in [
          (99,[(0,0),(204,0),(222,3.168),(258,3.46),(276,3.36),(304,0)]),
          (130,[(0,0),(38,0),(52,1.32),(132,1.28),(151,.63),(166,0),(193,.317),(201,0)]),
          (42,[(0,0),(603,0),(617,-1.27),(626,-.94),(634,.54),(639,1.64),(643.5,0)]),
          (85,[(0,0),(164,0),(181,-1.81),(186,-.862),(190,.23),(199,0)]),
          (67,[(0,0),(4,.68),(12,.522),(18,.423),(30,0)]),
          (58,[(0,0),(22,0),(30,-.63),(32,-.95),(36,0)]),
          (80,[(0,0),(90,0),(100,-1.19),(108,0)])]:
            lines[i]=curve(lines[i],offsets,.67)
        # The old path runs through a fixed railing at the overlook. Keep
        # the steps and the original geometry, avoid crossing the balustrade.
        lines[35]=LineString([*list(axis(35).coords)[:-2],(-572.96,-91.82),(-574,-92.62),(-578.469,-92.568)])
        lines[60]=LineString([*list(axis(60).coords)[:-1],(-279.93,93.89),(-280.28,95.37),(-281.22,96.52),(-284.01,96.11),(-284.745,100.364)])
    if src and 'R11 · 群英河 · 西岸过街接坡' in read(base/src/'items.json'):
        walk=lines[116]
        a=walk.project(Point(658.792,217.641))
        b=walk.project(Point(651.54,244))
        lines[116]=LineString([*substring(walk,0,a).coords,(658.43,218.81),(657.706,220.21),(656.417,221.98),(655.132,223.52),(654.291,225.10),(653.79,226.66),
                              (653.33,229.14),(651.90,238.76),(651.66,241.16),*substring(walk,b,walk.length).coords])
    if src and 'R11 · 东南角 · 桥下车道与绿带' in read(base/src/'items.json'):
        station=Plan((962.792,-33.844),-12.74349)
        lines[150]=station.apply(LineString([(1.923,0),(108.665,0)]))
        lines[154]=station.apply(LineString([(2.19,-29.45),(1.923,-25.6),(1.923,0)]))
        lines[160]=station.apply(LineString([(4.44,-29.47),(4.137,-20),(4.137,0)]))
    if src and 'R11 · 体育馆环道及科创楼前' in read(base/src/'items.json'):
        circuit=LineString(spec('gym_plan')['axis'][2])
        start,end=[lines[66].project(Point(circuit.coords[j])) for j in (0,-1)]
        lines[66]=LineString([*list(substring(lines[66],0,start).coords)[:-1],*circuit.coords,
                              *list(substring(lines[66],end,lines[66].length).coords)[1:]])
    return lines
def survey_adjusted(src):
    import network
    curves=axes(src)
    network.survey(src,curves=curves)
if __name__=='__main__':survey_adjusted(sys.argv[1])
