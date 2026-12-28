"""A7–21. Preserve the east V5 balcony geometry, replace the repeated end-window grid and roof."""
from kit import *
from pool_detail import place
def clear_end(s,ring,h,n):
    o=OLD[s.key]
    # Count the original extrusion groups, with independent checks on coordinates before cutting.
    bm=bmesh.new();bm.from_mesh(o.data)
    bm.verts.ensure_lookup_table()
    assert len(ring) in [4,5] and not o.data.color_attributes
    cut=[]
    index=len(ring)*4
    for u,v in seg(ring,True):
        length=dist(u,v)
        if length<2:continue
        count=8*n
        if v[0]-u[0]<=20:count+=24*n*max(1,round(length/3.65))
        if min(u[0],v[0])>22 and abs(u[1]-v[1])>12:
            assert v[1]>u[1]
            face=(u,v)
            for i in range(index,index+count):
                p=bm.verts[i];assert p.co.x>19 and abs(p.co.y)<12
                cut.append(p)
        index+=count
    assert len(cut)>400
    for i in range(len(bm.verts)-16,len(bm.verts)):
        p=bm.verts[i];assert p.co.z>=h-.001
        cut.append(p)
    bmesh.ops.delete(bm,geom=cut,context='VERTS')
    bm.to_mesh(o.data);bm.free();o.data.update()
    assert not o.data.validate()
    mark(o,s.key,s.ref)
    return face
def end(q,d,a,b,h,n,offset):
    theta=degrees(atan2(b[1]-a[1],b[0]-a[0]))
    w=dist(a,b);x,y=(np.array(a)+b)*.5
    u=Parts();v=Parts()
    u.box(0,-.053,.068,w,.129,h-.068,'pearl')
    u.box(0,-.11,.056,w,.084,4.126,'socle')
    for i in range(n):
        z=(i+.27)*h/n+.06
        width=2.529 if i else 3.31
        u.box(0,-.2,z,width,.198,1.696,'slate' if i==0 else 'pane')
        for j in range(5):
            v.box((j-2)*width*.25,-.339,z,.064,.095,1.71,'frame')
        v.box(0,-.323,z+1.261,width,.087,.052,'frame')
        v.box(0,-.338,z+1.645,width+.126,.102,.094,'ivory')
        u.box(0,-.442,z-.16,4.218,.761,.168,'dressed')
        v.box(0,-.826,z-.127,4.219,.031,.134,'chalk')
        if i and (i+offset)%3==0:
            v.panel([(-.567,-.357,z+.071),(-.033,-.357,z+.071),(-.033,-.641,z+1.18),(-.567,-.641,z+1.18)],(0,.029,0),'aqua')
    u.box(0,-.231,.046,3.633,.343,2.482,'shade')
    for j in [-1,0,1]:v.box(j*1.615,-.427,.05,.074,.082,2.55,'frame')
    u.box(0,-1.102,2.759,4.163,2.326,.228,'pearl')
    for j in [-1,1]:u.box(j*1.786,-1.786,.047,.266,.271,2.715,'socle')
    q.join(u,x,y,0,theta);d.join(v,x,y,0,theta)
def solar(q,d,x,y,z,k):
    # An elevated tank, sloping absorber and two triangular mounts.
    Y=y+1.083;U=y-1.256
    tilt=1.243
    w=1.819
    for side in [-1,1]:
        X=x+side*w*.419
        d.beam((X,Y,z-1.13),(X,Y,z+.673),.049,'rail')
        d.beam((X,U,z-.628),(X,Y,z+.583),.061,'satin')
    q.panel([(x-w/2,U,z-.586),(x+w/2,U,z-.586),(x+w/2,Y,z-.586+tilt),(x-w/2,Y,z-.586+tilt)],(0,.06,-.114),'collector' if k%4 else 'lin teal')
    q.line((x-w/2-.07,Y,z+.822),(x+w/2+.07,Y,z+.822),.207,'silver',10)
    for i in range(5):
        dx=x+(i-2)*w*.241
        d.line((dx,U,z-.578),(dx,Y,z+.666),.017 if i in (0,4) else .011,'rail',5)
def cap(q,d,ring,h,idx):
    xs,ys=zip(*ring)
    a,b=min(xs)-.697,max(xs)+.711
    l,r=min(ys)-.554,max(ys)+.516
    mid=(l+r)*.5
    rise=3.513 if idx<4 else 3.113
    span=(r-l)*.5
    def height(y):return h+rise*(1-abs(y-mid)/span)+.201
    q.box((a+b)*.5,mid,h,b-a,r-l,.201,'soffit')
    roof='tile plum' if idx in (0,1,5,7) else 'tile slate'
    for side in [-1,1]:
        L=mid+side*span
        q.panel([(a,mid,height(mid)),(b,mid,height(mid)),(b,L,height(L)),(a,L,height(L))],(0,0,-.14),roof)
        q.box((a+b)*.5,L,h-.181,b-a,.173,.397,'soffit')
        for end in [a,b]:
            q.beam((end,mid,height(mid)+.04),(end,L,height(L)+.04),.224,'soffit')
        for x in np.linspace(a+.421,b-.421,max(6,round((b-a)/.871))):
            d.beam((x,mid,height(mid)),(x,L,height(L)),.032,'roof seam')
    for x in [a,b]:
        q.panel([(x,l,h+.156),(x,r,h+.156),(x,mid,height(mid)-.022)],(.149 if x==a else -.149,0,0),roof)
        for j in range(1,15):
            half=span*(1-j/15)
            d.box(x,mid,h+.172+rise*j/15,.046,2*half,.043,'roof seam')
    q.box((a+b)/2,mid,height(mid)-.03,b-a+.144,.249,.211,'soffit')
    # A12–16 resolves two full rows on 硕6 and two shorter groups along 硕1.
    if idx in [0,1]:
        if idx==0:rows=[(np.arange(35)-17,2.179),(np.arange(34)-16.5,-1.384)]
        else:rows=[(np.r_[np.arange(17)-12.8,np.arange(4)+7.71],.121)]
        for u,y in rows:
            for j,x in enumerate(u):solar(q,d,x*2.213,mid+y,h+rise-.287*abs(y)+(1.111 if y>0 else .637),j)
    elif idx in (4,5):
        for j,x in enumerate(np.linspace(a+9,b-8,4)):
            y=mid-4.622
            q.box(x,y,height(y)-.652,1.274,1.249,1.099,'dressed')
            q.box(x,y,height(y)+.447,1.54,1.47,.112,'soffit')
    if idx<4:
        for x in [a+7.022,b-6.822]:
            q.box(x,mid,height(mid)-.341,.75,1.342,.916,'coated')
            q.box(x,mid,height(mid)+.575,.926,1.456,.081,'frame')
    for x in [a+.451,b-.511]:
        d.round(x,l+.369,.084,.068,h+.074,'rail',n=6)
def run():
    finish_material('socle','706970',.82)
    finish_material('soffit','40393e',.76)
    finish_material('tile plum','51414b',.58)
    finish_material('tile slate','49424a',.533)
    finish_material('collector','22384b',.221,.359)
    finish_material('roof seam','6b5c5c',.633)
    for i,key in enumerate(['W1114843834','W860503919','W860503920','W860503921','W862952677','W862952676','W862952675','W862952674']):
        s=Site(key,'a7–21 · 群英河西岸、东苑球场两侧宿舍',z=-10)
        ring=[s.local(p)for p in BUILD[key]['footprint']]
        h=OLD[key]['height_m'];n=OLD[key]['levels_est']
        a,b=clear_end(s,ring,h,n)
        q=Parts();d=Parts()
        end(q,d,a,b,h,n,i)
        cap(q,d,ring,h,i)
        q.create(s,BUILD[key]['name']+' · 山墙与屋面')
        trim=d.create(s,BUILD[key]['name']+' · 压边与屋面支架',False)
        trim.name='D10.M '+BUILD[key]['name']+' 屋面支架'

    avenue()

def avenue():
    # Narrow passing lane remains free. East river bridge, side streets, building steps excluded.
    s=Site('E-AVE','a7–21 · 气象楼东、北侧林荫行道',(823,202),-82.8,-10)
    controls=[[-440,-50.91],[-390,-53.87],[-320,-52.83],[-275,-50.46],[-236,-50.88],[-170,-52.85],[-135,-53.14],[-32,-49.7],[53,-48.16]]
    rows=[]
    for o in list(S.objects):
        if o.hide_render or not o.name.startswith(('Tree ','东苑 · 行道','东苑 · 林带')) or o.parent:continue
        x,y,z=s.local(o.location)
        if not -398<y<50:continue
        dx=x-np.interp(y,*np.array(controls).T)
        if abs(dx)>8:continue
        rows.append((x,y))
        if abs(dx)<4.6 or -172<y<-131:continue
        h=13.16+1.323*sin(.471*y+x)
        if o.dimensions.z<h:
            size=min(1.69,h/o.dimensions.z)
            o.scale.x*=.94*size;o.scale.y*=.94*size;o.scale.z*=size
            mark(o,s.key,s.ref)
    for y in [40,30,18,5,-7,-17,-26,-41,-55,-68,-83,-98,-111,-122,
              -181,-195,-209,-223,-237,-247,-260,-290,-297,-314,-328,-343,-357,-370,-379]:
        for j in [-1,1]:
            x=np.interp(y,*np.array(controls).T)+j*6.291
            if any(dist((x,y),p)<4.81 for p in rows):continue
            if j==1 and (y in [-41,-181,-195] or -27<y<31):continue
            h=14.366+1.056*sin(y*1.663)
            place(s,'Tevy · plane-tree','D10 · 东苑主路悬铃木',x,y,-.111,17*y+j*50,[.9*h,.9*h,h],True)
    # Tree lines beside the court and in the gaps of 晖园; avoid existing pedestrian and service drives.
    groups=[(-104.844,-403.241,-101.019,-456.114,7),(-113.764,-414.164,-110.047,-455.142,6),
       (-142.997,-410.123,-140.654,-462.907,8),(-156.122,-411.763,-152.773,-461.674,7),
       (-185.693,-412.927,-182.925,-464.221,7),(-195.271,-426.53,-192.665,-470.782,7),
       (-75.327,-383.252,-194.207,-387.337,15),(-87.73,-285.282,-146.849,-287.952,9)]
    for o in list(S.objects):
        if o.hide_render or o.type!='MESH' or o.parent or not o.data.name.startswith(('Tevy','银杏')):continue
        x,y,z=s.local(o.location)
        if -480<y<-275 and -210<x<-70:rows.append((x,y))
    for x0,y0,x1,y1,count in groups:
        for j,(x,y) in enumerate(np.linspace([x0,y0],[x1,y1],count)):
            if any(dist((x,y),p)<4.35 for p in rows):continue
            h=9.65+.96*cos(x+1.53*y)
            place(s,'Tevy · european-beech','D10 · 晖园楼间阔叶代理',x,y,-.123,53*j,[.979*h,1.07*h,h],True)

