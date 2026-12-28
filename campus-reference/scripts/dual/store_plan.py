from siteplan import *
O=[-144.60204506,-49.74810944]
g=Plan(O,-82.198)
src=json.loads((root/'base/surfaces.json').read_bytes())
a='沁园路口 · 行道与转角'
t='沁园路口 · 无障碍铺地'
obj='沁园路口 · 路面'
# Local x points across the avenue toward 1960. Tie to the existing road at both limits.
def L(y):return 3.01-.022*y
def P(y):return L(y)-5.78
def F(y):return L(y)-2.36
def U(y):return 1.505 if y==32.057 else L(y)-.847
def V(y):return P(y)+1.185
left=[(10.31,-6),(L(5),5),(L(73),73),(1.05,74.15),(-.55,75.2),(-4.686,75.2),(-4.686,82.67),(.66,82.67),(1.97,83.28),(2.68,84.53),(3.08,99),(7.328,121)]
right=[(15.34,-6),(16.3,4),(16.3,15.63),(17.18,17.46),(18.65,18.26),(22,18.98),(22,23.28),(18.3,23.95),(16.96,25.06),(16.31,26.62),(16.31,71.58),(17.28,73.06),(19.48,74.22),(39,74.898),(39,79.914),(18.55,85.32),(17.21,86.69),(16.33,88.66),(15.93,102),(12.328,121)]
road=Polygon(left+right[::-1])
walk=Polygon([(P(-6),-6),(P(75.2),75.2),(-4.686,75.2),(-4.686,94),(-.68,96),(-.68,121),(18.9,121),(21,103),(24.69,91.2),(32,87.3),(39,83.44),(39,75),(25,74),(22,72.29),(19,25.5),(22,23.28),(22,18.98),(19.01,17.11),(18.74,-6)])
mask=clean(walk|road)
slabs=clean(sh.union_all([rotate(box(x-.384,y-.576,x+.384,y+.576),phi) for x,y,phi in [(-4.65,61.722,8),(-5.687,61.823,-11),(-6.671,62.065,13),(-7.815,62.244,2),(-8.817,62.298,7),(-9.96,62.076,-9),(-11.08,61.83,13),(-12.218,61.45,-14),(-13.304,61.006,14),(-14.372,60.835,16),(-15.48,60.367,-6),(-16.56,60.261,-8)]]))
g.surface('沁园路口 · 草坪汀步',slabs,'dressed',.006,-.132)
g.cut(src,clean(mask|slabs),['Central · 草坪','Central · 园路','R586028697_0 service','R971602080_0 service','R1316305736_0 service','交通 · 中心黄线','交通 · 边缘白线','交通 · 斑马线'])
def h(x,y):return .0297+max(0,min(1,(x-17)/5))*(.0078 if y<33 else .0189)
def ramp(x,y):
    return .054+.107*min(1,max(0,(75.2-y)/1.83 if x<4 else (y-85.4)/1.22))
g.surface(obj,road,'asphalt',h,-.136)
lines=[]
for x,ys in [(1,[5,16]),(1,[26,70]),(1,[88,103]),(0,[5,70]),(0,[88,105])]:
    def at(y):return 15.94 if x else L(y)+.38 if y<80 else 2.98+.085*(y-88)
    lines.append(LineString([(at(y),y) for y in ys]).buffer(.061,cap_style='flat'))
for y in [73.82,83.85]:
    for i in range(14):lines.append(box(2.07+1.025*i,y-1.55,2.5+1.025*i,y+1.55))
for i in range(10):lines.append(box(17.41,74.75+1.04*i,20.88,75.21+1.04*i))
for i in range(7):lines.append(box(-2.92,75.43+1.04*i,.24,75.89+1.04*i))
g.surface('沁园路口 · 白线',clean(sh.union_all(lines)&road),'chalk',lambda x,y:h(x,y)+.012)
g.surface('沁园路口 · 黄线',LineString([(12.83,-6),(9.58,5),(8.85,70)]).buffer(.063,cap_style='flat'),'gold',.042)
# Tactile strip, specimen trees, grass pockets and transverse expansion courses.
def band(fn,w,n=-6,m=74.6):return Polygon([(fn(n)-w,n),(fn(n)+w,n),(fn(m)+w,m),(fn(m)-w,m)])
paving=clean(mask-road)
grates=[];pockets=[];trees=[];patches=[]
for y in [4.9,12.6,20.3,28.48,35.27,42.6,49.9,57,64.6,72.24]:
    x=V(y);trees.append([x,y,0])
    grates.append(box(x-.923,y-.935,x+.923,y+.935))
    patches.append(box(x-.399,y-.403,x+.399,y+.403))
for y in [5.28,12.96,20.107,32.057,38.49,46.28,53,61.8,70.45]:
    x=U(y);trees.append([x,y,1]);pockets.append(box(x-.651,y-(.766 if y==32.057 else 1.83),x+.651,y+(.766 if y==32.057 else 1.83)))
for y in [7,14,28,35.4,42.9,49.64,56.9,64.2,71.34]:
    trees.append([17.82,y,2]);pockets.append(box(17.18,y-.814,18.49,y+.814))
(root/'avenue-tree.json').write_text(json.dumps(trees))
for mat,area in [('soil',sh.union_all(patches)),('grate',sh.union_all(grates)),('grass',sh.union_all(pockets)),('guide',band(F,.228)),('basalt',sh.union_all([box(-5,y,3,y+.42)for y in np.arange(2.216,74,6.55)]))]:
    piece=clean(area&paving)
    g.surface(t,piece,mat,.161)
    paving=clean(paving-piece)
# Lower the kerbs at the crossings.
lo=clean(sh.union_all([box(-4.686,73.37,1.8,75.21),box(16.4,84,20.6,86.62)])&paving)
g.surface(t,lo,'walk',ramp)
g.surface(a,clean(paving-lo),'walk',.161)
for p,q in sides(clean(mask-road)):
    if dist(p,q)>.0003:g.faces[a].append(['curb',[(*p,-.131),(*q,-.131),(*q,ramp(*q) if lo.distance(Point(q))<.001 else .161),(*p,ramp(*p) if lo.distance(Point(p))<.001 else .161)]])
g.save('store')

