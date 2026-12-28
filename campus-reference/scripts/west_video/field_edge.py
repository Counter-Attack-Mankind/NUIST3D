"""Field and east lane furniture. See 00:45–01:33."""
from model import *
from street import station
from landscape import planted,hazel,beech,purple,belt
# 00:56–01:02 exposed view of the track with a low grass verge, not the inferred 1.25 m screen.
retire(O['P8 stadium hedge 3'])
# Preserve the shallow slope and the original crown assignments of the back row.
for name,t,d,h in [('T0311',97.1,19.4,9.61),('T0698',151.3,7.34,7.26),('T0380',115.4,7.81,7.62),
                   ('T0961',182.08,8.12,9.64),('T1031',135.14,4.789,7.61),('T0842',169.1,8.38,8.73),
                   ('T0466',127.5,6.6,7.41),('T0854',132.4,8.14,7.52),('T0937',139.5,8.2,7.24)]:
    o=O[name]
    p=station('field',t,d)
    o.location=(p.x,p.y,-.047)
    o.scale=(.301*h,.301*h,h)
    o['V9']='00:54–01:02 verge'
for key,t,d in [('T0524',174.21,15.65),('T0600',7.21,10.36),('T0844',89.47,10.44),
          ('T0855',101.54,8.77),('T0936',51.24,11.11),('T1106',119.63,8.05)]:
    p=station('field' if key=='T0524' else 'south',t,d)
    o=O[key]
    o.location=(p.x,p.y,-.012)
    o['V9']='setbacks along dormitory end walls'
for j,(t,d,h,w) in enumerate([(179.86,7.55,5.52,4.14),(174.35,5.66,5.72,4.45),
               (165.74,5.29,5.41,4.25),(146.16,5.76,7.48,6.2),
               (140.92,5.82,7.51,6.61),(136.34,5.49,6.47,4.34),
               (130.31,6.44,5.46,4.55)]):
    p=station('field',t,d)
    planted(purple,p.x,p.y,-.02,w,h,t*1.71,'plum form')
# Dark hedge and one larger crown at the footpath ends. Gaps towards the sports field.
for a,b,d,w,h in [(170.72,183.9,-5.12,3.46,2.17),(156.62,168.33,-5.28,3.01,2.07),
         (139.32,151.61,-5.24,3.17,2.73),(94.52,99.38,-5.48,4.25,2.84),(91,95.84,5.36,2.328,1.43),
         (102.7,110.23,5.86,2.5,1.42),(179.61,182.32,6.29,3.27,3.58)]:
    belt('field',a,b,d,1.54,w,h,.084)
for t,d,w,h in [(183.33,-6.79,7.91,8.93),(163.73,-6.13,8.43,9.47),
                (149.51,-6.67,8.52,9.56),(143.54,-6.43,7.97,9.2),
                (95.9,-6.9,7.56,8.32),(86.5,-5.74,9.83,8.91)]:
    p=station('field',t,d)
    planted(beech,p.x,p.y,-.12,w,h,t*1.84,'track hedge crown')
# Thin dark vertical palisade with blue masonry piers and plinth beside WY5–7.
for a,b in [(27.79,37.55),(43.64,58.17),(68.39,79.19),(86.83,101.94)]:
    g=station('south',(a+b)*.5,8.453)
    n=round((b-a)/3.91)
    w=(b-a)/n
    for j in range(n+1):
        x=j*w-(b-a)*.5
        g.box('VBlock',x,0,-.13,.394,.373,2.284)
        g.box('V slate',x,0,2.154,.449,.431,.056)
        if j==n:break
        g.box('VBlock',x+w*.5,0,-.134,w-.393,.21,.51)
        for z in (.54,1.572,1.743):g.box('V ink',x+.5*w,0,z,w-.393,.052,.052)
        for i in range(24):
            u=x+.191+(i+.5)*(w-.382)/24
            g.box('V seal',u,.017,.379,.036,.034,1.532,'M')
    save(g,'WY5 fence')
for a,b in [(29,34.8),(55.4,57.72),(79.73,81.44),(86.2,88.21),(91.26,94.3)]:
    belt('south',a,b,6.81,1.66,2.42,1.22,.004)
for t in (45.86,50.11):
    f=station('south',t,10.617)
    for tier in ('B','M','F'):
        source=O.get('V9.'+tier+' service fans')
        if source:
            o=source.copy()
            coll.objects.link(o)
            o.name='V9.'+tier+' WY6 palm'
            o.scale=(1.15,1.15,1.17)
            o.location=(f.x,f.y,-.08)
            o.rotation_euler.z=t
# Portable black/white cones and light chain on the service pad (01:14).
g=station('south',40.02,-5.413)
for d in [-.904,1.917]:
    g.box('V ink',0,d,.09,.363,.354,.072)
    for j in range(5):
        lathe(g,'V ink' if j%2==0 else 'V pale',0,d,[(.162+.083*j,.169-.026*j),(.245+.083*j,.143-.026*j)],8)
def chain(k):
    u=k/16
    return (0,-.904+u*2.821,.544-.824*u*(1-u))
for j in range(16):rod(g,'V faded',chain(j),chain(j+1),.015,'M',5)
save(g,'WY8 chain')
# Reinforce the existing aligned trees. Upper layer only, retain openings at the gates.
for o in O:
    if o.type!='MESH' or o.hide_render or o.get('V9')!='row derived from street video':continue
    g=Front(-759.962,-63.185,5.8,1)
    x,y=local(g,*o.location.xy)
    if abs(x)<6.71 and 3<y<130:
        o.scale.x*=1.187;o.scale.y*=1.187;o.scale.z*=1.189
for t,d,w,h in [(6.17,-6.44,6.37,8.79),(15.77,-6.15,6.13,9.66),(39.27,6.91,7.3,10.23),
                (51.77,-7.75,8.27,11.8),(68.91,-7.63,7.85,11.53),
                (82.36,-6.782,7.31,9.71),(100.24,-9.04,6.91,9.62),
                (119.37,-5.38,9.11,11.8),(122.71,8.61,10.56,11.45),
                (126.98,-7.35,9.64,12.36),(131.8,7.57,10.26,12.65)]:
    p=station('south',t,d)
    planted(beech,p.x,p.y,-.062,w,h,t*.731,'south verge crown')

