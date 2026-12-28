"""Small equipment in the turnaround. Positions constrained by appearances in both directions."""
from south_block import axis
from model import *
from street import station,streetlight
from landscape import planted,beech,hazel
for k,x,y in [('T1074',-12.1,3.1),('T1104',-17.8,3.06),('T1023',-6.27,44.27)]:
    o=O[k]
    o.location=axis.point(x,y,-.093)
    o['V9']='south turnaround verge'
# Hydrant visible in both directions. The two sightings are the same object.
red=color('V hydrant','ab2a37',.47,.18).name
def hydrant(g,base):
    lathe(g,red,0,0,[(base,.145),(base+.034,.145),(base+.04,.089),(base+.421,.089),
        (base+.441,.129),(base+.483,.129),(base+.49,.091),(base+.659,.091),
        (base+.662,.145),(base+.69,.145),(base+.71,.131),(base+.747,.108),(base+.78,.048),
        (base+.831,.038),(base+.835,0)],14)
    lathe(g,'V navy',0,0,[(base+.225,.091),(base+.32,.091)],16,'M')
    rod(g,red,(-.198,0,base+.564),(.198,0,base+.564),.051)
    rod(g,red,(0,0,base+.571),(0,.168,base+.571),.08)
    for sign in (-1,1):
        rod(g,red,(sign*.149,0,base+.564),(sign*.21,0,base+.564),.067,'M',8,True)
    rod(g,'V navy',(0,.138,base+.571),(0,.184,base+.571),.089,'M',10,True)
    rod(g,'V ink',(0,.184,base+.571),(0,.199,base+.571),.036,'F',6,True)
    for i in range(6):
        t=tau*i/6
        x,y=.12*cos(t),.12*sin(t)
        rod(g,'V faded',(x,y,base+.689),(x,y,base+.707),.012,'F',6,True)
    save(g,'hydrant')
g=Front(*axis.point(4.568,31.14,0)[:2],-82.4)
hydrant(g,.16)
# LED noticeboard. Use only legible headline fragments. No photographs or invented notices.
g=Front(*axis.point(-4.85,31.894,0)[:2],94.6)
q=g.box
for x in (-1.74,1.74):
    q('V seal',x,0,-.03,.134,.159,2.873)
    q('V faded',x,0,2.84,.153,.181,.054,'M')
    q('V seal',x,0,.063,.27,.27,.083,'M')
q('V seal',0,0,.68,3.51,.155,2.071)
q('V ink',0,.081,2.27,3.31,.016,.409,'M')
letters(g,'生命至上',-.26,.097,2.475,2.29,.259,red)
q('V pale',0,.087,.812,3.278,.015,1.388,'M')
q('V canteen',0,.099,1.936,3.251,.013,.244,'M')
letters(g,'平安校园',.56,.113,2.054,1.22,.143,red,'F')
for x,m in [(-1.041,'V canteen'),(0,'V warm'),(1.041,'V pale')]:
    q(m,x,.104,.911,.968,.008,.801,'M')
    q(red,x,.112,1.776,.981,.01,.061,'F')
    for j in range(8):
        q('V faded',x,.111,1.016+.087*j,.829 if j%3 else .67,.012,.01,'F')
save(g,'LED board')
# Yellow removable kerb plates and the landing near the green window.
for s in [15.19,28.53]:
    g=station('west',s)
    width=1.18
    for j in range(5):
        u=-.472+.236*j
        for a,b,h0,h1 in [(2.71,3.37,.052,.176),(3.37,4.07,.176,.176)]:
            w=.117
            g.face('V cone',[(u-w,-a,h0),(u+w,-a,h0),(u+w,-b,h1),(u-w,-b,h1)])
            for sign in (-1,1):
                g.face('V cone',[(u+w*sign,-a,h0),(u+w*sign,-b,h1),(u+w*sign,-b,h1-.031),(u+w*sign,-a,h0-.031)])
            rod(g,'V ochre',(u,-a,h0),(u,-b,h1),.005,'M')
    save(g,'portable ramp')
for t in [29.4,30.4,31.7,32.54]:
    f=station('west',t,6.761)
    planted(hazel,f.x,f.y,.01,1.43,.66,t,'link bed')
# Thin surviving turf band and short bedding plants along the south wall. Keep the turnaround unobstructed.
for s in (9.34,9.91,10.78,16.78):
    f=station('west',s,5.78)
    planted(hazel,f.x,f.y,.06,.873,.572,s,'stair bed')
