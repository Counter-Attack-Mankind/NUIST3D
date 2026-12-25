"""Local details for the four photographed sites, dimensions in metres."""
from geometry import *
D=read(R/'data/central/lakeside.json')
B={b['id']:b for b in read(R/'data/campus/buildings.json')}
def add(m,name,p,a):
    o=m.finish(name,'lake')
    o.location=(*p,0);o.rotation_euler.z=radians(a)
    o['reference']=D['source'];o['estimated']=True
    return o
def material(n,col):
    mat=bpy.data.materials.new(n);mat.diffuse_color=(*col,1)
    M[n]=mat
def exchange(o,m):
    temp=add(m,'temporary',(0,0),0)
    o.data=temp.data
    bpy.data.objects.remove(temp,do_unlink=True)
    o.data.name=o.name
    o['reference']=D['source'];o['estimated']=True
def civic():
    b=B['W862959375'];p=b['centre'];a=b['angle_deg']
    # The legacy grid was fused to the portico. Remove only those 23 narrow bars.
    import bmesh
    portico=S.objects['BIN · 滨江楼入口构件']
    bm=bmesh.new();bm.from_mesh(portico.data)
    grid=[v for v in bm.verts if .069<v.co.z<.085 and v.co.y<-6]
    assert len(grid)==184
    bmesh.ops.delete(bm,geom=grid,context='VERTS')
    bm.to_mesh(portico.data);bm.free()
    q=Kit()
    for y0,y1,width,nx,ny in [(-43,-28.57,20,10,7),(-56.7,-43,46,23,7)]:
        for i in range(nx+1):
            q.box(-width/2+width*i/nx,(y0+y1)/2,.001,.069,y1-y0,.008,'Steel')
        for j in range(ny):
            q.box(0,y0+(y1-y0)*j/ny,.001,width,.065,.006,'Steel')
    o=S.objects['BIN-A · 滨江楼入口铺地']
    q.v=[(x,y,z+.07) for x,y,z in q.v]
    exchange(o,q);o.location=(*p,0);o.rotation_euler.z=radians(a)
    y=D['flag_y'];q=Kit()
    for i in range(3):q.box(0,y,.15*i,3.9-.42*i,3.9-.42*i,.15,'Stone')
    q.round(0,y,.45,.43,.64,'Granite')
    q.round(0,y,1.09,.112,16.5,'Steel',r2=.069)
    q.round(0,y,17.59,.112,.16,'Star')
    q.box(2.35,y,14.25,4.5,.044,3,'Flag')
    # Star centres on the 30 by 20 construction grid. Small stars point to large star.
    for u,v,r in [(5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)]:
        t=pi/2 if r==3 else atan2(v-5,5-u)
        star=[(.1+.15*(u+r*(1 if i%2==0 else .382)*cos(t+i*pi/5)),
               17.25-.15*(v-r*(1 if i%2==0 else .382)*sin(t+i*pi/5)))for i in range(10)]
        for side in [-1,1]:
            start=len(q.v);q.prism(star,0,.006,'Star')
            for j in range(start,len(q.v)):
                x,h,z=q.v[j];q.v[j]=x,y+side*.023-z,h
    add(q,'滨江楼南 · 国旗与三级旗台',p,a)
def bridge():
    a,b=map(Vector,D['bridge']);v=b-a;l=v.length;w=D['width']
    q=Kit()
    profile=[(0,.024),(9,.55),(l-9,.55),(l,.024)]
    for (x,z),(u,t) in seg(profile):
        i=len(q.v)
        for dx,h in [(x,z),(u,t)]:
            q.v.extend([(dx,-w/2,h-.31),(dx,w/2,h-.31),(dx,w/2,h),(dx,-w/2,h)])
        for n in range(4):
            q.face(tuple(i+j for j in (n,(n+1)%4,4+(n+1)%4,4+n)),'Bridge' if n==2 else 'Stone')
        if x==0:q.face((3,2,1,0),'Stone')
        if u==l:q.face(tuple(i+j for j in [4,5,6,7]),'Stone')
        for s in [-1,1]:
            y=s*(w/2-.12)
            q.beam((x,y,z+.06),(u,y,t+.06),.16,'White')
            for h in [.45,.78,1.16]:q.beam((x,y,z+h),(u,y,t+h),.074,'White')
            n=ceil((u-x)/1.6)
            for j in range(n+int(u==l)):q.box(x+(u-x)*j/n,y,z+(t-z)*j/n,.115,.115,1.17,'White')
    for x in [9,l-9]:q.box(x,0,-.25,.84,w-.2,.49,'Stone')
    o=add(q,'水云方 · 西苑红色步行桥',a,degrees(atan2(v.y,v.x)))
    o['length_m']=l;o['width_m']=w
def stands(q):
    # One ground slab, open cross passages and half-steps between the seating blocks.
    n=D['tiers'];rise=4.6/n
    g,h=D['stand_gates']
    for a,b in [(-71.84,g-2),(g+2,-10),(-10,10),(10,h-2),(h+2,71.84)]:
        for i in range(n):
            x=4.9-.89*(i+.5)
            q.box(x,(a+b)/2,.055,.89,b-a,(i+1)*rise,'White' if a!=-10 else 'Stone')
        q.guard((-4.76,a,4.655),(-4.76,b,4.655),.98)
    for y in [g,h]:
        for side in [-1,1]:
            for i in range(n*2):
                q.box(4.9-.445*(i+.5),y+side*1.52,.055,.445,.96,(i+1)*rise/2,'Stone')
            q.beam((4.86,y+side*1.06,1.1),(-4.75,y+side*1.06,5.6),.055)
            for j in range(6):q.round(4.68-j*1.78,y+side*1.06,.25+j*rise*2,.042,1.0,'Rail')
    # Narrow central dais and curved fascia, open to the track.
    for y in [-9,-3,3,9]:
        q.box(-4.25,y,4.65,.22,.22,3.6,'Steel')
        q.beam((-4.25,y,7.85),(2.5,y,8.5),.19,'Steel')
    q.beam((-4.42,0,8.02),(2.68,0,8.7),.23,'White',20.5)

def halls(q,h):
    # Sweep faceted curved roof profiles across each of the four offset volumes.
    def hall(x,y,length,width,eave,rise,turn=False):
        start=len(q.v)
        q.box(0,0,.055,length,width,eave-.055,'Facade')
        for s in [-1,1]:
            for i in range(1,int(length/2)):
                q.box(-length/2+i*length/int(length/2),s*(width/2+.06),.12,.14,.21,eave-.12,'Steel')
        for end in [-1,1]:
            for i in range(1,int(width/2)):
                q.box(end*(length/2+.06),-width/2+i*width/int(width/2),.12,.21,.14,eave-.12,'Steel')
        q.box(0,0,.06,length+.23,width+.23,.38,'Stone')
        section=[(-width/2-.32,eave-.08),(width/2+.32,eave-.08)]
        section.extend(((width/2+.32)*(1-i/5),eave+.12+rise*(1-(1-i/5)**2))for i in range(11))
        k=len(q.v)
        q.prism(section,-length/2-.28,length+.56,'Slate')
        for i in range(k,len(q.v)):
            u,h,v=q.v[i];q.v[i]=v,u,h
        for i in range(start,len(q.v)):
            u,v,h=q.v[i];q.v[i]=(x-v,y+u,h) if turn else (x+u,y+v,h)
    w,l=h['size']
    hall(0,0,max(w,l),min(w,l),h['eave'],h['rise'],l>w)

def studio():
    site=B['W862959362'];a=site['angle_deg']-90
    old=next(o for o in S.objects if o.get('id')==site['id'])
    C['studio']=old.users_collection[0]
    bpy.data.objects.remove(old,do_unlink=True)
    for h in D['halls']:
        q=Kit();w,l=h['size']
        q.box(0,0,-.08,w,l,.135,'Stone')
        halls(q,h)
        o=q.finish(h['id']+' · '+h['name'],'studio')
        o.location=(*frame(site['centre'],a,*h['xy']),0)
        o.rotation_euler.z=radians(a)
        for key in ['id','name']:o[key]=h[key]
        o['site_id']=site['id'];o['zone']='Central';o['source']=D['studio']
        o['height_m']=h['eave']+h['rise']+.12
        o['length_m']=max(w,l);o['width_m']=min(w,l);o['footprint_m2']=w*l
        o['estimated']=True;o['central_review']=h['id']
        o['levels_est']=site['levels_est'];o['level_basis']='沿用组团原估值，单栋层数待核'
    S['studio_split']=True

def apartments():
    data=read(R/'data/central/apartments.json')
    C['apt']=bpy.data.collections.new('中苑 · 人才公寓围栏与出入口')
    S.collection.children.link(C['apt'])
    def place(q,n,p,a):
        o=q.finish(n,'apt')
        o.location=(*p,0);o.rotation_euler.z=a
        o['source']=data['reference'];o['estimated']=True
        return o
    height=data['height']
    for idx,path in enumerate(data['sections']):
        q=Kit();base=Vector(path[0])
        for a,b in seg(path):
            u,v=Vector(a)-base,Vector(b)-base
            length=(v-u).length;count=ceil(length/2.65)
            for z,depth in [(.04,.26),(.34,.056),(height-.23,.046),(height,.08)]:
                q.beam((*u,z),(*v,z),depth,'Stone' if z<.1 else 'Steel')
            for i in range(count):
                p=u.lerp(v,i/count)
                q.box(*p,-.11,.17,.17,height+.23,'Stone')
                for j in range(1,8):
                    pos=u.lerp(v,(i+j/8)/count)
                    q.box(*pos,.17,.034,.034,height-.17,'Steel')
        q.box(*v,-.11,.17,.17,height+.23,'Stone')
        o=place(q,'APT-F'+str(idx+1)+' · 人才公寓护栏',base,0)
        o['height_m']=height;o['section']=idx
    for gate in data['gates']:
        i=gate['between']
        a,b=Vector(data['sections'][i][-1]),Vector(data['sections'][i+1][0])
        w=(b-a).length
        q=Kit()
        for sign in [-1,1]:
            x=w*.5*sign
            q.box(x,0,-.14,.94,1.16,.42,'Stone')
            q.box(x,0,.28,.76,1,2.06,'Granite')
            q.box(x,0,2.34,.92,1.13,.14,'Stone')
            q.box(x,-.509,1.21,.49,.045,.73,'Steel')
            q.box(x,.509,1.21,.49,.045,.73,'Steel')
            # Sliding panels parked inside the site, leaving the road clear.
            u=x+sign*1.74
            for z in [.28,1.37]:q.box(u,.7, z,3.4,.08,.075,'Steel')
            for j in range(15):q.box(u+(j-7)*.23,.7,.22,.048,.07,1.3,'Steel')
        o=place(q,gate['id']+' · '+gate['name'],(a+b)/2,atan2(b.y-a.y,b.x-a.x))
        o['apt_gate']=gate['id'];o['road']=gate['road'];o['clear_width_m']=w-.94

def apply(meta):
    C['lake']=bpy.data.collections.new('滨江楼 · 水云方 · 见山园 · 主田径场')
    S.collection.children.link(C['lake'])
    for name,col in [('Flag',(.8,.009,.015)),('Star',(1,.74,.005)),('Bridge',(.52,.055,.038)),('Slate',(.072,.115,.193)),('Facade',(.06,.18,.32))]:
        material(name,col)
    civic();bridge();studio();apartments()
    b=B['A08'];p=b['centre'];a=b['angle_deg']-90
    o=next(o for o in S.objects if o.get('id')=='A08')
    q=Kit()
    q.prism([frame((0,0),-a,x-p[0],y-p[1])for x,y in b['footprint']],-.08,.135,'Stone')
    stands(q);exchange(o,q);o.location=(*p,0);o.rotation_euler.z=radians(a)
    o['roof_peak_est_m']=max(v[2]for v in q.v)
    for name in meta['clear']+['Tree 1.929','Tree 1.923','Tree 0.433']:
        o=S.objects[name];o.hide_viewport=True;o.hide_render=True
        o['reason']='与新增铺地或桥头冲突'

