"""West road geometry, street trees, covers and fixed furnishings."""
from model import *
from collections import defaultdict
cuts,out,positions,lids,grates=json.loads((work/'profile.json').read_bytes())
lines=json.loads((work/'lines.json').read_bytes())
for name in sorted(set(cuts)|set(out)):
    make(name,out.get(name,[]),O.get(name),set(cuts.get(name,[])))
# Keep the WC itself. The earlier three-riser guess is replaced by a longitudinal stair at the west turn.
g=Front(-948.8,294.8,-96.77,1)
keep(O['P8 WC'],lambda p:local(g,*p.center.xy)[0]<32.7)
# Lamps and old approach were positioned for a narrower road. Keep their original mesh.
find('WY-04').location.y+=3.07
find('WY-06').location.y+=3.37
def station(name,t,offset=0):
    path=lines[name][0]
    for a,b in zip(path,path[1:]):
        g,L=edge(a,b)
        if t<=L or b is path[-1]:break
        t-=L
    x,y,_=g.point(t,-offset,0)
    return Front(x,y,degrees(atan2(g.s,g.c)))
def nearest(name,p):
    def distance(a,b):
        g,L=edge(a,b)
        x,d=local(g,*p[:2])
        return hypot(d,x-max(0,min(x,L)))
    path,r=lines[name]
    return min(distance(a,b) for a,b in zip(path,path[1:]))-r
def street_trees():
    # Snap the original generated row to the new pits first. No random distribution.
    for t in range(7,157,11):
        f=station('rim',t,4.46)
        positions.append([f.x,f.y,-.024,10.8])
    pool=[o for o in O if o.type=='MESH' and not o.hide_render and
          o.name.startswith(('T0','T1','西苑 · 行道.')) and 'plane' in o.data.name.lower()
          and -1045<o.location.x<-665 and -123<o.location.y<299]
    priority=[]
    for o in pool:
        p=o.location
        if min(nearest(k,p) for k in lines)<1.28:
            priority.append(o)
    links=[]
    todo=positions.copy()
    for o in sorted(priority,key=lambda o:min(nearest(k,o.location) for k in lines)):
        dst=min(todo,key=lambda p:dist(o.location.xy,p[:2]))
        todo.remove(dst);pool.remove(o);links.append((o,dst))
    for p in todo:
        o=min(pool,key=lambda t:dist(t.location.xy,p[:2]))
        if dist(o.location.xy,p[:2])<6.35:pool.remove(o)
        else:
            o=bpy.data.objects.new('V9 tree',O['西苑 · 行道.009'].data)
            coll.objects.link(o)
            o['collision']=False
        links.append((o,p))
    for i,(o,(x,y,z,h)) in enumerate(links):
        if o.data.name.startswith('Kiln'):o.data=O['T0056'].data
        lo,hi=min(p[2] for p in o.bound_box),max(p[2] for p in o.bound_box)
        factor=h*(1+.072*sin(i*4.38))/(hi-lo)
        wide=factor*(1.18 if o.data.name.startswith('Tevy') else .293)
        o.scale=(wide,wide,factor)
        o.location=(x,y,z-lo*factor-.11)
        o.rotation_euler.z=i*2.32
        o['V9']='row derived from street video'
    print('Trees',len(links),'priority',len(priority))
street_trees()

def ball(g,x,d,base=.046,r=.283):
    profile=[(base,.243),(base+.045,.243),(base+.093,.175)]
    for j in range(10):
        a=radians(-55+145*j/9)
        profile.append((base+.096+r*(sin(a)+.82),r*cos(a)))
    lathe(g,'Granite_Pavement',x,d,profile,20)
def streetlight(g,x=0,d=0,base=.16,kind=0,stem=5.3):
    h=stem if not kind else 8.65
    mat='V ink' if kind==0 else 'V enamel'
    lathe(g,mat,x,d,[(base,.151),(base+.09,.151),(base+.13,.102),(base+.46,.095),(base+.54,.07),(h,.044)],10)
    if kind==0:
        for theta in (0,tau/3,tau*2/3):
            rod(g,mat,(x,d,h-.16),(x+.42*cos(theta),d+.42*sin(theta),h+.69),.023,'M')
        lathe(g,mat,x,d,[(h+.66,.42),(h+.737,.443),(h+.914,.16),(h+.92,0)],14)
        lathe(g,'V white',x,d,[(h+.55,.12),(h+.66,.4)],14)
    else:
        sign=1 if kind>0 else -1
        pts=[(x,d+sign*2.17*i/10,h-.96+.88*sin(pi*.6*i/10)) for i in range(11)]
        for a,b in zip(pts,pts[1:]):rod(g,mat,a,b,.04,'M')
        g.box(mat,x,d+sign*2.36,h-.27,.36,.88,.139)
        g.box('V white',x,d+sign*2.43,h-.294,.28,.73,.028,'M')

for name,t,ds in [('field',183,[-2.26,0,2.26]),('west',115.4,[-2.21,1.78,2.65]),
                  ('south',131.5,[-2.38,2.38]),('alley',4.29,[-2.33,1.88,2.62]),
                  ('food',91.2,[-6.41]),('food',85,[-6.42,6.38]),('food',79,[6.43]),
                  ('food',73,[6.41]),('food',65.62,[6.39]),('food',60,[6.42])]:
    g=station(name,t)
    for d in ds:
        base=.046
        if name=='food':base=.16 if d>0 else .088
        ball(g,0,d,base)
    save(g,name+' bollard')
for i in range(7):
    g=station('food',103.8+i*1.888,6.15)
    ball(g,0,0,.088)
    save(g,'east plaza')
for name,offset,stations,kind in [
    ('field',-3.36,[101.14,131.15,155,180.37],0),('field',3.36,[110.39,143.28,175.5],0),
    ('west',4.4,[50,99],0),('west',-4.74,[4.2,81,161,183],0),
    ('food',-6.2,[26,58,101,135,172,216,259,285,311],-1),
    ('food',6.24,[16,41,101,134,156,173,217,264,304],1),
    ('north',-5.18,[8,31.93,64,99,144.77,196.7],-1),
    ('north',5.17,[31.93,70.41,114.1,142.7,197.43],1)]:
    for t in stations:
        g=station(name,t,offset)
        base=.16
        if name=='west' and t==81:base=.09
        if name=='food' and ((offset>0 and 60<t<155) or offset<0 and 104<t<126):base=.088
        streetlight(g,base=base,kind=kind)
        save(g,name+' light')
# 01:08–01:32. Multi-view lamp bases are near the curb, not the centre
# of the walk. Keep a full 0.151 m base on paving, clear of tree openings.
# The northward pass shows both sides. Distant ends are less certain.
for t,d in [(22.19,3.933),(51.15,3.958),(85.25,3.914),(99.43,3.912),
            (112.9,3.942),(38.28,-3.836),(65.71,-3.848),(98.3,-3.84),(125.2,-3.84)]:
    g=station('south',t,d)
    streetlight(g,stem=4.18)
    if t==51.15:
        # Back of an illegible plate, visible in frames 75–76.
        g.box('V faded',.06,0,3.143,.046,.274,.599,'M')
    save(g,'south light')
for x,y,a in lids:
    g=Front(x,y,a)
    lathe(g,'Metal_Railing',0,0,[(.046,.339),(.05,.339),(.052,.317),(.046,.305)],32,'F')
    for v in range(-5,6):
        for d in range(-5,6):
            if hypot(v,d)>5:continue
            g.box('Frame_Aluminium',v*.052,d*.052,.046,.031,.013,.005,'F')
    save(g,'cast cover')
for x,y,a in grates:
    g=Front(x,y,a)
    for j in range(13):g.box('Metal_Railing',-.355+j*.059,0,.046,.023,.345,.01,'F')
    for d in [-.17,0,.17]:g.box('Frame_Aluminium',0,d,.046,.76,.018,.01,'F')
    save(g,'drain')
# Dark traffic cones at the shared thresholds, not part of the vehicle carriageway.
for t,d in [(37,3.3),(43,-3.5),(72,-3.6),(83,3.55)]:
    g=station('west',t,d)
    g.box('V seal',0,0,.09,.39,.39,.054)
    for j in range(6):
        lathe(g,'V seal' if j%2==0 else 'V white',0,0,[(.144+.088*j,.154-.021*j),(.232+.088*j,.133-.021*j)],8)
    save(g,'cone')
