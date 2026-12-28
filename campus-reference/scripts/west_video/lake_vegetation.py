"""00:04–00:43 bridge crowns, willow branches, low grilles and equipment box.
Distances for the first 2 trees from screen-space ray intersections at 12/15 and 15/17.
"""
from model import *
from street import station
from landscape import planted, beech, plane, hazel, top
from avenue import lake, banner
bridge=Front(-602.28,-236.2,30.08,1)
lin=Front(-602.28,-236.2,28.2,1)
# Shared willow from the project. Both origins are on the upper dry bank.
for i,(t,d,h,w) in enumerate([(4.69,-7.64,6.43,5.83),(9.16,10.88,9.22,7.46)]):
    x,y,z=bridge.point(t,d,-.134)
    o=planted(O['E5 · 西岸 · 垂枝柳'].data,x,y,z,w,h,.474+i*2.82,'bridge willow')
    o['V9']='00:08/00:10/00:11 · weeping silhouette, species C'
for t,d,w,h in [(1.25,-8.48,10.5,15.21),(3.65,8.193,11.31,15.35),(-5.35,8.18,10.71,14.79)]:
    planted(beech,*bridge.point(t,d,-.151),w,h,t*1.362,'bridge crown')
# Use the existing pit in the P8 road for the lighter foreground crown.
for k,t,d,h,w in [('T0170',-22.31,-10.71,10.60,3.94),('T0171',-27.245,-6.374,6.63,2.01),
 ('T0157',-21.91,8.74,13.34,4.52),('T0156',-32.47,9.34,13.71,4.84)]:
    o=O[k]
    o.location=lin.point(t,d,-.063)
    o.scale=(w,w,h)
    o['V9']='00:12–00:20 bridge exit'
for t,d,w,h in [(-35.52,-5.45,5.23,6.46),(-42.2,-5.37,5.58,6.28),(-48.3,-5.79,5.33,5.83),
                (-54.62,-5.47,5.24,6.55),(-73.74,-5.04,5.48,6.62),(-81.43,-5.18,6.46,7.83),
                (-14.58,8.77,9.75,13.76),(-26.85,11.76,11.83,14.12)]:
    planted(beech,*lin.point(t,d,-.072),w,h,t*.874,'LIN avenue')
# The short metal rail is between the trees and the ground floor windows.
for a,b in [(-55.32,-47.36),(-45.81,-36.96),(-35.13,-30.795)]:
    x,y,z=lin.point(a,-6.53,0)
    f=Front(x,y,28.2,1)
    n=round((b-a)/2.15)
    for j in range(n+1):
        p=(b-a)*j/n
        f.box('V seal',p,0,-.06,.08,.079,1.18)
        f.box('V ink',p,0,1.12,.118,.117,.039,'M')
    for z in (.151,1.056):f.box('V ink',(b-a)*.5,0,z,b-a,.062,.044)
    for j in range(n*15):
        f.box('V seal',(b-a)*(j+.5)/(n*15),0,.195,.023,.026,.861,'M')
    save(f,'LIN screen')
# The roadside electrical cabinet is visible before and during the right turn (00:23–00:25).
g=lake(25.7)
g.box('V bronze',0,5.294,-.042,1.794,1.236,2.346)
g.box('V umber',0,5.294,2.304,1.83,1.322,.108)
for i in range(18):
    g.box('V umber',-.915,5.294,.37+.096*i,.036,.915,.051,'M')
    g.box('V umber',0,4.66,.37+.096*i,1.56,.036,.053,'M')
g.box('V faded',-.941,5.294,1.255,.044,.329,.174,'M')
save(g,'lake cabinet')
# The wooded bank behind the fence is visible between trunks.
for t in [42.1,47.78,54.2,66.4,72.2,82.51,89.65,95.91,106.5,127.8,147.73,156.88,163.52]:
    f=lake(t)
    for j in range(3):
        planted(hazel,*f.point(j*1.76,6.89+.26*sin(t),-.16),2.87,1.92+.33*cos(t+j),t*.59,'lake groundcover')
# Additional crown density on the existing bridge row and along the trunk line, keeping pit positions.
for o in list(O):
    if o.get('V9')=='bridge approach tree pit':
        o.scale.x*=1.145;o.scale.y*=1.145;o.scale.z*=1.118
        planted(top,*o.location,10.89,10.22,o.location.x*.341,'bridge shade').location.z=o.location.z
    if o.get('V9')=='overlap canopy 00:27–00:39':
        o.scale.x*=1.15;o.scale.y*=1.15

