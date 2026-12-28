"""00:12.6–00:21, the outboard stair is on LIN's east end, facing the main avenue.
Position from the turn, ramp from the blue flight correspondences in measure.py.
Keep the old object and collision ID. Photos remain offline.
"""
from model import *
from residences import wall_window
from dining import glazing
g=Front(-678,-288,29.61,1)
q=g.box
for k,x,y in [('西苑 · 林带.027',70.48,-11.52),('西苑 · 林下.012',68.96,-14.19),('西苑 · 林带.005',68.67,-2.19)]:
    t=O[k]
    t.location=g.point(x,y,-.079)
    t['V9']='LIN east planting verge'
# Ramp and low front return. The actual vertical step count is obscured at the turn.
blue=['P8 blue',color('V blue mid','156bb4').name,color('V blue edge','2380bf').name,color('V blue riser','165697').name]
begin=-6.24
x0,x1=58.05,65.38
rise=(5.47-.09)/32
run=.287
width=x1-x0
middle=(x0+x1)*.5
def landing(i):return begin-i*run-(.87 if i>16 else 0)
for i in range(32):
    d=landing(i)-(.87 if i==16 else 0)
    z=.09+i*rise
    # Treads and risers form one continuous folded surface over an open soffit.
    g.face(blue[3 if i<16 else 1],[(x0,d,z),(x0,d,z+rise),(x1,d,z+rise),(x1,d,z)])
    g.face(blue[2 if i%5==0 else 0],[(x0,d,z+rise),(x1,d,z+rise),(x1,d-run,z+rise),(x0,d-run,z+rise)])
    q('V enamel',middle,d-.018,z+rise,width-.11,.021,.004,'F')
    if i in (4,8,10,19,22,23,27):
        for j in range(5):
            q(blue[(i+j)%3],x0+.727+1.451*j,d+.002,z+.018,1.422,.005,.012+.026*cos(j+i)**2,'F')
def flight(a,b,za,zb):
    def cheek(x,side):
        g.face('VStone',[(x,a,za-.41),(x,b,zb-.41),(x,b,zb+.24),(x,a,za+.24)][::side])
        g.face('VStone',[(x+.26*side,a,za-.41),(x+.26*side,a,za+.24),(x+.26*side,b,zb+.24),(x+.26*side,b,zb-.41)][::side])
        for h in (-.41,.24):
            g.face('VStone',[(x,a,za+h),(x+.26*side,a,za+h),(x+.26*side,b,zb+h),(x,b,zb+h)])
    for x,side in [(x0,-1),(x1,1)]:
        cheek(x,side)
        u=x+side*.13
        for h in [1.14,.41]:
            rod(g,'Metal_Railing',(u,a,za+h),(u,b,zb+h),.041 if h==1.14 else .019)
        n=max(1,round(abs(a-b)/1.06))
        for i in range(n):
            f=i/n
            d=a+f*(b-a);z=za+f*(zb-za)
            rod(g,'V enamel',(u,d,z+.21),(u,d,z+1.145),.035)
            q('V seal',u,d,z+.236,.127,.127,.055,'M')
    g.face('VStone',[(x0,a,za-.41),(x1,a,za-.41),(x1,b,zb-.41),(x0,b,zb-.41)])
mid=landing(16);rear=landing(32)
flight(begin,mid,.09,2.78)
flight(mid,mid-.87,2.78,2.78)
flight(mid-.87,rear,2.78,5.47)
q(blue[1],middle,mid-.435,2.68,width,.87,.1)
q('VStone',middle,rear-1.57,5.04,width+.52,3.14,.43)
for x in [x0-.125,x1+.125]:
    q('VStone',x,begin-.138,.08,.29,.309,.32)
    q('VStone',x,mid-.46,.09,.31,.51,2.45)
    q('VStone',x,rear-.43,.09,.42,.72,5.07)
    rod(g,'Metal_Railing',(x,rear,5.61),(x,rear,6.61),.035)
for d in [rear-3.07,rear-1.53]:
    rod(g,'Metal_Railing',(x1+.13,d,5.47),(x1+.13,d,6.61),.035)
rod(g,'Metal_Railing',(x1+.13,rear-3.07,6.61),(x1+.13,rear,6.61),.046)
q('VStone',middle,rear-3.07,5.47,width+.44,.146,1.15)
# Recessed pillars, guard wall, lintel above the stair landing and sheltered second storey.
for x in [58.39,62.4,65.12]:
    q('VStone',x,-.565,.09,.78,.83,10.44)
    q('V faded',x,-.565,.09,.86,.95,.48)
    for h in range(1,11):q('V faded',x,-.565,h+.11,.79,.84,.017,'F')
for d in (-5.42,-19.17):
    q('VStone',65.07,d,.09,.79,.64,10.44)
q('VStone',61.64,-10.3,10.1,8.24,20.64,.73)
# The end wall is visible beside the flight at 00:14–00:17. Return it
# behind the pier. A solid box across the full width would seal the rail gate.
# The recess depth and lintel height are estimates, not surveyed dimensions.
q('VStone',61.54,-2.94,4.98,7.83,5.07,.49)
q('VStone',64.174,-3.216,.09,2.41,4.386,4.89)
q('VStone',58.839,-3.216,.09,2.364,4.386,4.89)
q('VStone',61.54,-.48,5.47,7.85,.207,.93)
q('VStone',65.25,-3.01,5.47,.256,5.1,.92)
q('V faded',61.54,-.48,6.4,7.85,.245,.061,'M')
q('V enamel',61.54,-.48,6.46,7.83,.049,.24,'M')
for j in range(9):
    q('Metal_Railing',57.83+.936*j,-.48,6.41,.034,.085,.401,'M')
rod(g,'V seal',(57.73,-.48,6.81),(65.43,-.48,6.81),.035)
# Return wall around the east end. This infill remains within the silhouette of the upper tower.
for d in (-19.68,-.116):
    for i in range(2):
        for j in range(3):
            a=57.54+i*4.08;z=10.83+j*4.39
            wall_window(g,'VStone',a,a+4.08,d,z,z+4.39,a+2.04,1.92,z+.96,2.55,i+j)
g.face('Roof',[(57.53,-.116,24),(57.53,-19.68,24),(65.7,-19.68,24),(65.7,-.116,24)])
h=Front(*g.point(65.7,-19.68,0)[:2],119.61)
for j in range(3):
    for i in range(6):
        z=10.83+j*4.39
        a=i*19.564/6
        wall_window(h,'VStone',a,a+19.564/6,0,z,z+4.39,a+19.564/12,1.67,z+.96,2.55,i+j)
for t,rows in h.rows.items():g.rows[t].extend(rows)
# Two gate leaves and a passage to the riverside at pavement level.
for a,b in [(57.64,60.29),(62.96,66.86)]:
    for x in (a,b):
        q('V seal',x,-.159,.09,.093,.114,1.62)
        q('V enamel',x,-.159,1.71,.141,.161,.046,'M')
    for z in (.28,1.61):q('V seal',(a+b)*.5,-.159,z,b-a,.059,.054)
    for j in range(round((b-a)/.13)):
        q('V seal',a+.075+.13*j,-.159,.24,.022,.027,1.38,'M')
# Preserve the two-storey entrance below the upper block by leaving the outside edge behind the colonnade.
replace(O['P8 LIN stairs'],g.rows.pop('B'))
save(g,'LIN stair metal',False)
