"""West service lane and final crossing. Visible features 05:37–06:29."""
from model import *
from street import station,streetlight
from landscape import belt,planted,beech,plane,hazel,top
# Replace a clipped hedge endpoint with the curve and the uninterrupted right verge as far as 06:20.
belt('rim',157.7,168.41,-4.61,1.72,3.57,3.21,-.009)
belt('return',.2,14.21,-4.8,1.64,3.6,2.62,-.028)
belt('rim',1.14,26,-4.45,1.9,4.01,4.26,-.023)
for j in range(1,5):
    planted(hazel,-990.65+.77*j,260.71+1.48*j,-.113,3.821,3.597+.27*sin(j),j*2.18,'turn screen')
belt('rim',97.3,136,-4.49,2.2,4.011,4.22,-.046)
belt('turn',4.1,9.73,5.23,1.69,3.157,1.758,-.045)
belt('rim',86,90,13.9,1.29,4.08,3.51,-.015)
belt('rim',78.32,86.9,11.2,2.07,3.91,3.06,-.029)
# 05:49–05:51: red overhead frame inside the metal safety railing.
g=station('rim',16.16,6.03)
metal=color('V gantry red','894639',.55,.18).name
for x in (-2.16,2.16):
    g.box('V slate',x,0,-.18,.54,.488,.446)
    g.box(metal,x,0,.266,.184,.212,2.959)
    for s in [-1,1]:
        rod(g,metal,(x,0,2.082),(x,s*1.101,.095),.048,'B',6)
    rod(g,metal,(x,0,2.318),(x*.626,0,3.21),.071,'B',5)
g.box(metal,0,0,3.207,5.24,.268,.226)
g.box('V slate',0,0,3.433,5.39,.34,.066)
g.box('V ink',.267,0,2.945,.462,.4,.267,'M')
rod(g,'V ink',(.267,0,2.96),(.267,0,2.446),.023,'M')
g.box('VBoundary',0,0,-.16,5.41,2.82,.326)
for side in (-1,1):
    d=side*1.51
    x=side*2.894
    for z in [.311,1.231]:
        rod(g,'V utility',(-2.9,d,z),(2.9,d,z),.042)
        rod(g,'V utility',(x,-1.51,z),(x,1.51,z),.042)
    for j in range(33):
        u=2.894*(j-16)/16
        r=.044 if j%8==0 else .017
        rod(g,'V utility',(u,d,.074 if j%8==0 else .296),(u,d,1.252),r,'M',6)
        if j%2==1:rod(g,'V utility',(x,u*.522,.31),(x,u*.522,1.24),.02,'M',6)
for x in [-2.1,.35,1.77]:
    g.box('V cream',x,1.563,.571,.51,.051,.491,'M')
    g.face('V cone',[(x-.187,1.59,.721),(x+.187,1.59,.721),(x,1.59,1.016)],'M')
    g.box('V maroon',x,1.592,.607,.412,.017,.072,'M')
save(g,'west gantry')
# 06:09–06:14: barred equipment enclosure above the branch path.
g=station('rim',116.25,11.86)
for side in (-1,1):
    g.box('VPorcelain',0,side*.906,.39,20.39,.142,2.586)
    if side==1:
        for i in range(9):
            x=(i-4)*2.184
            g.box('V pane4',x,.991,.923,1.904,.043,1.711)
            for j in [-1,0,1]:
                g.box('V pale',x+j*.706,1.026,.923,.062,.061,1.71,'M')
    g.box('VStone',side*10.24,0,.378,.134,1.954,2.664)
g.box('V slate',0,0,2.971,20.814,2.427,.164)
g.box('VBoundary',0,0,-.136,21.06,3.18,.635)
g.box('VBlock',0,1.66,-.114,22.34,.189,.76)
for i in range(11):
    g.box('V ink',2.208*(i-5),1.661,.64,.086,.103,2.19)
for h in (.818,1.574,2.581):
    g.box('V slate',0,1.66,h,22.165,.071,.07)
for j in range(134):
    g.box('V seal',.164*(j-66.5),1.663,.641,.03,.031,2.175,'M')
rod(g,'V utility',(10.42,1.29,1.148),(14.82,1.29,1.148),.14)
rod(g,'V utility',(14.82,1.29,1.148),(14.82,1.29,.068),.14)
save(g,'west screen')
# Small deciduous tree in the terrace bed, seen at 05:39–05:42.
g=station('turn',17.43,-6.44)
g.box('VStone',0,0,.75,1.46,1.213,.185)
g.box('Soil',0,0,.935,1.19,.986,.053)
save(g,'terrace tree well')
planted(beech,g.x,g.y,.935,2.351,3.423,2.1,'terrace tree')
# Kerbside cabinets, poles and the supported street tree (06:18–06:28).
for t,d in [(27.41,3.72),(54.96,4.04),(99.82,5.66),(125.62,4.55),(154.46,4.34)]:
    g=station('rim',t,d)
    streetlight(g,base=.111,kind=1)
    save(g,'rim light')
g=station('food',5.924,-6.22)
streetlight(g,base=.16,kind=-1)
save(g,'corner light')
g=station('food',21,-6.6)
for i in range(3):
    a=2.094*i+.7
    rod(g,'V bronze',(.268*cos(a),.268*sin(a),2.106),(.961*cos(a),.961*sin(a),.137),.044)
save(g,'tree props')
for lane,t,d,w,h in [
        ('turn',10.45,-7.89,13.18,13.83),('turn',7.32,-10.34,10.67,11.66),
        ('rim',3.36,5.79,11.36,12.74),('rim',9.82,4.48,10.51,12.72),('rim',20.21,5.03,11.31,12.06),
        ('rim',36.64,11.71,8.68,9.22),('rim',68.71,9.53,10.82,11.35),('rim',78.31,10.37,11.21,12.65),
        ('rim',85.24,14.67,9.29,10.06),('rim',98.09,11.11,11.62,13.41),
        ('rim',104.48,4.98,12.62,13.76),('rim',110.67,5.03,10.37,12.11),
        ('rim',121.12,4.19,10.34,13.59),('rim',131.71,4.93,10.51,12.74),
        ('rim',137.64,12.38,9.97,11.06),('rim',150.29,11.46,10.47,11.63),
        ('food',7.24,-10.32,11.31,13.87),('food',12.74,-9.47,10.88,12.65),('food',18.31,-10.11,9.3,11.66),
        ('food',7.42,11.21,8.62,10.02),('food',15.24,10.17,10.64,12.27),('food',22.31,12.97,10.48,12.43),
        ('food',244.39,10.74,11.54,13.31),('food',230.21,9.14,10.44,12.39),
        ('food',242.14,-9.82,11.58,13.2),('food',259.28,-10.11,11.34,12.34),
        ('food',262.37,-8.93,10.22,11.23),('food',216.13,-9.71,11.02,12.34)]:
    f=station(lane,t,d)
    planted(beech,f.x,f.y,-.07,w,h,t*.39,'outer crown')
for i,o in enumerate(list(O)):
    if o.type!='MESH' or o.hide_render or o.get('V9')!='row derived from street video':continue
    x,y,z=o.location
    if (-1021<x<-979 and 82<y<106)or(-812<x<-749 and 63<y<84):
        planted(top,*o.location,10.92,10.83,i*.832,'canteen shade').location.z=z
g=station('food',243.94,-6.316)
streetlight(g,base=.16,kind=-1)
save(g,'bend light')
for t in (244.61,238.22,229.45,219.2):
    f=station('food',t,-9.07)
    planted(hazel,f.x,f.y,-.13,4.24,3.116,t*.583,'food understory')

