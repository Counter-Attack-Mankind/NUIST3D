"""Restore the two observed gaps: approach to 18 and opposite gallery entries.
Use the initial project tree assets for the northern canopy and the graded bank.
"""
from model import *
from north_block import f
from landscape import planted,hazel,beech
from street import station,ball
for key,x,t,h in [
    ('西苑 · 行道.115',12.93,59.51,8.44),('西苑 · 行道.116',13.75,69.3,8.95),
    ('西苑 · 行道.204',11.84,75.84,10.62),('西苑 · 行道.117',11.35,84.36,10.14),
    ('T0700',-11.53,77.83,12.39),('T0728',-15.18,81.41,10.04),
    ('西苑 · 行道.126',13.05,214.86,11.15),('西苑 · 行道.127',12.46,223.42,11.94),
    ('西苑 · 行道.128',-14.61,215.84,11.59),('T1011',17.79,215.66,10.33),
    ('T1004',15.6,220.27,10.48),('T1083',-23.53,215.35,10.28),
    ('西苑 · 行道.123',20.67,213.77,12.99),('T0322',-12.36,225.13,10.44)]:
    o=O[key]
    o.location=f.point(x,t,-.12)
    w=h*(.349 if o.data.name.startswith('Kiln') else 1.28)
    o.scale=(w,w,h)
    o['V9']='04:10–04:51 bank and gate canopy'
# Full crowns near 04:21 and the start of the lower path to 20 and 21.
for x,t,h,w in [(-10.61,83.85,12.33,7.71),(-10.83,89.55,12.49,7.14),
        (-15.33,116.86,9.09,5.74),(-13.67,121.21,8.82,6.96),(-9.71,128.1,9.16,6.73),
        ]: # At 135.75 the existing T0802 already supplies the crown.
    planted(beech,*f.point(x,t,-.088),w,h,t*.47,'north elm form')
for x,t in [(-7.87,117.5),(-8.48,118.9),(-10.85,116.1),(-10.21,122.21),(-8.51,120.51)]:
    planted(hazel,*f.point(x,t,-.055),3.94,2.756,t,'north understory')
# Sidewalk cycle parking, bollards and the low dark traffic cones at 04:42.
for t,d in [(159.4,4.25),(164.5,4.17),(173.82,-4.13),(146.7,-4.09),(161.34,-4.29)]:
    g=station('north',t,d)
    g.box('V seal',0,0,.151,.356,.336,.061)
    for j in range(6):
        lathe(g,'V ink' if j%2==0 else 'V yellow',0,0,[(.205+.078*j,.144-.021*j),(.283+.078*j,.128-.021*j)],8)
    save(g,'north cone')
for t,d in [(116.6,3.45),(204,3.45),(204.29,2.54),(205.06,-3.34)]:
    g=station('north',t,d)
    ball(g,0,0,.046,.246)
    save(g,'north bollard')

