"""R971606034 and R971606044 are different bridges from R971606035 (P8)."""
from siteplan import *
g=Plan([0,0],0)
src=json.loads((root/'base/surfaces.json').read_bytes())
def merge(*areas):return clean(sh.union_all(areas))
# Stations at the two exact bridge joints, and at the previous V9 cap.
sections=[(-680.548,70.582,5.532,8.005),(-677.11,70.544,5.68,8.034),(-634.52,70.072,5.68,8.034),
  (-577.5,70.072,5.68,8.034),(-529.41,72.312,5.68,8.034),(-502.261,73.099,5.68,8.034),
  (-468.253,75.605,5.68,8.034),(-457,75.9,4.302,6.115),(-445.2,79.243,2.498,2.498)]
# Existing western approach is skewed. Keep original kerb joints.
def edges(j,side,outer):
    x,y,a,d=sections[j];w=d if outer else a
    if j==0:
        if side<0:return (-680.854,62.558) if outer else (-680.776,65.066)
        return (-680.243,78.556) if outer else (-680.357,76.10)
    if j==8:return (-445.2,79.24+side*2.606)
    return x,y+side*w
def strip(i,j,outer=False):
    return clean(Polygon([edges(k,1,outer)for k in range(i,j+1)]+[edges(k,-1,outer) for k in range(j,i-1,-1)]))
mask=strip(0,8,True)
names=['R586028701_0 service','West-lawn','Central · 草坪','Campus93553391','Garden West','Observatory','R682188163_0 footway','R682188145_0 footway','Footways plaza','J1 桥头连接','交通 · 中心黄线','交通 · 边缘白线','交通 · 斑马线']
from avenue_plan import extend
extend(g,src,mask,names)
# Do not clip the two bodies of water under the open spans.
drive=strip(0,8)
walk=clean(mask-drive)
line=LineString([(x,y) for x,y,a,d in sections])
white=merge(*[LineString([(edges(j,s,False)[0],edges(j,s,False)[1]-s*.999) for j in range(9)]).buffer(.071,cap_style='flat')for s in [-1,1]])
zebra=merge(*[rotate(box(-454.1,y,-450.922,y+.39),15,origin=(-452.51,77.32))for y in np.arange(74.23,80.16,.824)])
white=merge(white-zebra.buffer(.31),zebra)
yellow=clean(line.buffer(.067,cap_style='flat')-zebra.buffer(.487))
road='北路 · 学科楼西侧接坡'
# Gentle cambers along original profile. Restrict change to the deck at each end.
for i,(a,b,k,z) in enumerate([(0,2,'R971606044_0',.073),(2,5,'R971606033_0',.0414),(5,6,'R971606034_0',.0716),(6,8,road,.033)]):
    area=strip(a,b)
    for mat,p in [('asphalt',area-white-yellow),('chalk',area&white),('gold',area&yellow)]:
        g.surface(k,clean(p),mat,z)
    for u,v in sides(area):
        if dist(u,v)>.001:g.wall(k,[u,v],'aggregate',-.195,z)
# Resin-bound brick walks. Restore tree pits at the measured stations between bridges.
trees=[]
for x in [-630.42,-623.58,-616.702,-609.482,-602.387,-595.277,-588.318,-581.513,-574.221,-567.01,-559.967,-552.644,-545.549,-538.37,-531.467,-524.31,-517.153,-510.438,-504.52]:
    y=np.interp(x,*np.array(sections).T[:2])
    for j in [1,-1]:
        if j<0 and (abs(x+531)<1.87 or abs(x+510)<1.49):continue
        trees.append([x,y+j*6.516,j])
for x in [-465.461,-459.249]:
    y=np.interp(x,*np.array(sections).T[:2])
    for j in [1,-1]:trees.append([x,y+j*(6.134 if x<-464 else 5.381),j])
(root/'north-trees.json').write_text(json.dumps(trees))
soil=merge(*[box(x-.694,y-.661,x+.694,y+.661)for x,y,j in trees])
g.surface('北路 · 沿湖步道',clean(walk-soil),'rose',.16)
g.surface('北路 · 沿湖步道',clean(walk&soil),'soil',.16)
for u,v in sides(walk):
    if dist(u,v)>.001:g.wall('北路 · 沿湖步道',[u,v],'curb',-.175,.16)
# Guard against two separate edits to one coarse triangle.
for file in root.glob('*.json'):
    if file.name=='north.json' or file.stat().st_size>16000000:continue
    if 'patches' not in file.read_text(encoding='utf8')[:100]:continue
    for k,(ids,_)in json.loads(file.read_bytes())['patches'].items():
        if k in g.edits and set(ids)&set(g.edits[k][0]):print('overlap',file.name,k,len(set(ids)&set(g.edits[k][0])))
g.save('north')
