"""Approach, LIN lower screen, lake-side white fence. Visibility: first 45 seconds."""
from model import *
from residences import window,wall_window
from dining import glazing
from landscape import planted,beech,plane,hazel
from street import station,streetlight,ball,lines,nearest
path,pits=json.loads((work/'approach.json').read_bytes())
lines['bridge']=(path,5.22)
# Re-site the existing tree line into ground cutouts, preserving species assignments.
trees=[o for o in O if not o.hide_render and o.type=='MESH' and o.data.name.startswith(('Tevy','Kiln'))
       and -557<o.location.x<-416 and nearest('bridge',o.location)<3.5 and o.dimensions.z>4]
for i,(x,y,z) in enumerate(pits):
    if not trees:break
    t=min(trees,key=lambda q:dist(q.location.xy,(x,y)))
    trees.remove(t)
    h=12.63+.78*sin(3.62*i)
    w=h*(1.51 if t.data.name.startswith('Tevy') else .378)
    t.scale=(w,w,h)
    t.location=(x,y,z-.069)
    t['V9']='bridge approach tree pit'
for i,t in enumerate(sorted(trees,key=lambda t:t.location.x)):
    if nearest('bridge',t.location)<1.1:
        f=station('bridge',18.8+i*12.22,(-1)**i*9.37)
        t.location=(f.x,f.y,-.087)
        t['V9']='bridge approach outer edge'
# Existing low-poly spheres next to the lake use mature broadleaf assets at the same anchors.
for k in ['Tree 0.924','Tree 0.948','Tree 0.963','Tree 0.964','Tree 1.200','Tree 1.935','Tree 0.776']:
    o=O[k]
    if o.hide_render:continue
    h=o.dimensions.z
    o.data=beech
    o.scale=(1.52*h,1.52*h,h)
    o.location.z=-.14
    o['V9']='lake crown'
# Carriageway side, banner poles. Use colour fields and the school name alone.
def banner(f,d,z,mat,sign):
    streetlight(f,0,d,z,sign)
    for j in (-1,1):
        u=.325*j
        f.box(mat,u,d,3.63,.562,.037,2.18,'M')
        for h in (3.62,5.788):f.box('V enamel',u,d,h,.67,.073,.042,'M')
        for side in (-1,1):
            for n in range(5):
                f.box('V cream',u,d+side*.023,5.302-.205*n,.085,.016,.135,'F')
    # Banners present their faces along the road.
    a=Vector((f.x,f.y,0));b=Vector(f.point(0,d,0))
    for tier,rows in f.rows.items():
        for i,(m,v) in enumerate(rows):
            if m==mat or (min(p[2]for p in v)>3.57 and max(p[2]for p in v)<5.9 and len(v)==4):
                rows[i]=(m,[(b.x+y-b.y,b.y-x+b.x,h)for x,y,h in v])
for t,sign,mat in [(26,1,'V navy'),(53.16,-1,'V maroon'),(76.23,1,'V navy'),(92,-1,'V maroon'),(116,1,'V navy')]:
    f=station('bridge',t)
    banner(f,-6.18*sign,.165,mat,sign)
    save(f,'bridge banner')
# The approach has two curved mast heads.
for t,d in [(7.5,5.47),(34.39,-5.51)]:
    g=Front(-602.28,-236.2,30.08)
    streetlight(g,t,d,.207,1 if d<0 else -1)
    save(g,'bridge lamp')
# Northbound lane. Left is the lower field, right is the fence at the wooded lake edge.
def lake(t):return Front(-643.2+t*cos(radians(97.87)),-258.4+t*sin(radians(97.87)),97.87)
for a,b in [(42,77),(79.43,120.6),(125.2,163)]:
    n=round((b-a)/2.52)
    w=(b-a)/n
    f=lake(a)
    d=5.824
    for i in range(n+1):
        x=i*w
        f.box('V white',x,d,-.072,.117,.116,1.482)
        f.box('V pale',x,d,1.41,.153,.146,.056,'M')
        f.box('V faded',x,d,1.466,.096,.097,.052,'M')
        if i==n:continue
        for z in [.31,.896]:
            f.box('V enamel',x+w*.5,d,z,w,.066,.063)
        for j in range(10):
            u=x+(j+.5)*w/10
            f.box('V white',u,d-.054,.174,.09,.053,1.055,'M')
            f.face('V white',[(u-.045,d-.081,1.229),(u+.045,d-.081,1.229),(u,d-.081,1.332)],'M')
    save(f,'lake pickets')
for t in [33.67,72.4,105.1,134,166.5]:
    f=lake(t)
    streetlight(f,0,4.156,.19,-1)
    save(f,'lake light')
for t,base in [(12.74,.493),(15.63,.427),(18.31,.365)]:
    f=lake(t)
    ball(f,0,3.956,base)
    save(f,'lake limit')
for t in (21,69.6,109,143,157):
    f=lake(t)
    for i in range(4):
        x,y,z=f.point(i*1.62,6.97,-.109)
        planted(hazel,x,y,z,2.51,.91+.081*sin(i),t+i*1.59,'lake undergrowth')
for t,mat,d in [(-24.85,'V navy',-8.39),(-23.87,'V maroon',2.02),(-37.87,'V navy',-8.49),
                (-58.92,'V maroon',2.05),(-72.4,'V navy',-8.53)]:
    origin=Front(-602.28,-236.2,28.2)
    x,y,z=origin.point(t,0,0)
    f=Front(x,y,28.2)
    # Local street axis moves by 3.35 m north of the bridge at the western ramp.
    delta=3.35*max(0,min(1,(t+98)/13,-t/29))
    ds=5.06-delta if d>0 else -5.13-delta
    base=.207+.32*min(1,max(0,(-t-4)/18))
    if t==-23.87:ds=5.71;base=-.024
    banner(f,ds,.482 if t==-72.4 else base,mat,-1 if d>0 else 1)
    save(f,'LIN light')
# Material and reveal upgrade of LIN. Preserve logos, P8 stairs, entrance canopy and original height.
o=find('W1245445293')
frames={i:frame(o,i)for i in [14,15]}
def belongs(p):
    if p.index in frames:return True
    if p.index<22:return False
    v=o.matrix_world@p.center
    if v.z>23.59:return False
    for g,L in frames.values():
        x,d=local(g,v.x,v.y)
        if .281<x<L-.281 and abs(d)<.55:return True
    return False
remove={p.index for p in o.data.polygons if belongs(p)}
new=[]
for idx,(g,L) in frames.items():
    q=g.box
    count=5 if idx==14 else 13
    pitch=L/count
    for j in range(count):
        x=(j+.5)*pitch
        a=x-.5*pitch;b=x+.5*pitch
        # Existing south-facing door block is retained in front of its masonry backing.
        if idx==15 and (j<5 or j in (5,6)):
            panel(g,'VStone',a,b,0,-.08,5.51)
            if j<5:
                glazing(g,x,.051,.08,pitch-.58,4.21,4,False,'V slate')
                q('V faded',x,.086,1.73,pitch-.57,.129,.265,'M')
        else:
            panel(g,'VStone',a,b,0,-.08,.42)
            panel(g,'VStone',a,b,0,4.56,.87)
            gap=.697
            for side in (-1,1):
                panel(g,'VStone',x+side*(pitch*.5-gap*.5)-gap*.5,x+side*(pitch*.5-gap*.5)+gap*.5,0,.34,4.22)
            glazing(g,x,-.211,.34,pitch-2*gap,4.22,4,False,'V slate')
            q('V faded',x,-.143,1.796,pitch-2*gap,.192,.171,'M')
        q('VStone',a+.221,.09,.13,.431,.269,5.323)
        for i in range(4):
            lo=5.43+4.6225*i
            for f in [0,1]:
                u=a+f*pitch*.5
                wall_window(g,'VStone',u,u+pitch*.5,0,lo,lo+4.6225,u+pitch*.25,pitch*.352,lo+1.03,2.671,j+f+i)
            q('V white',x,.038,lo+.075,pitch,.09,.122,'M')
            q('V faded',x,.038,lo+.919,pitch-.62,.139,.051,'M')
    q('VStone',L*.5,.145,5.073,L,.31,.427)
    q('V enamel',L*.5,.336,5.43,L,.204,.109,'M')
    new.extend(g.rows.pop('B'));save(g,'LIN bays',False)
from tower import upgrade
upgrade(o,remove,new)
make(o.name,new,o,remove)
# Reuse the inlaid paint and the P8 road's own elevations. The lower half of the
# recording shows muted, worn line paint on both sides of the bridge.
o=O['P8 road']
for i,m in enumerate(list(o.data.materials)):
    if m.name=='NUIST_Asphalt':o.data.materials[i]=materials['NUIST_VTarmac']
    if m.name=='Yellow11':o.data.materials[i]=materials['V yellow']
uv(o)

