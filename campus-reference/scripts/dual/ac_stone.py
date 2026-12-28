"""Trapezoid dormers and paired-storey bays in A144–153."""
from kit import *
def dormer(q,d,x,y,z,r):
    # Big tapered stone cheeks with a flat crown and inset two-storey glazing.
    a=r-.397;b=a*.664
    glass=[(x-a,y-.186,z),(x+a,y-.186,z),(x+b,y-.186,z+2.872),(x-b,y-.186,z+2.872)]
    q.panel(glass,(0,2.16,0),'ac tint')
    for k in [-1,1]:
        q.panel([(x+k*u,y-.397,z+h)for u,h in [(a,0),(r,0),(b+.342,3.222),(b,2.879)]],(0,2.463,0),'dressed')
        d.box(x+k*a*.52,y-.243,z,.051,.142,2.863,'frame')
    q.box(x,y+.638,z+2.87,2*b+.693,2.158,.357,'pearl')
    d.box(x,y+.685,z+3.226,2*b+.76,2.29,.066,'tile')
    for level in [.363,1.84]:
        d.box(x,y-.248,z+level,2*(a+(b-a)*level/2.85),.129,.058,'satin')
    d.box(x,y-.236,z,.069,.139,2.873,'frame')
def screen(q,d,x,w,seed,low=True,header=False):
    if low:
        q.box(x,-.158,.991,w-.364,.302,3.057,'ac tint')
        for i in range(5):
            d.box(x+(w-.397)*(i-2)/4,-.353,.986,.053,.104,3.132,'rail')
        d.box(x,-.339,2.048,w-.384,.074,.084,'silver')
        d.box(x,-.339,3.281,w-.379,.076,.057,'frame')
        q.box(x,-.244,.868,w-.184,.519,.122,'dressed')
    z=9.658 if header else 6.143
    h=14.852-z
    q.box(x,-.174,z,w,.238,h,'shade')
    for j in range(4):
        u=x+(j-1.5)*w*.25
        for floor,v in enumerate([z,10.419] if not header else [z]):
            mat=['ac tint','ac teal','ac blue','ac tint','ac mid','ac teal','ac tint'][(seed+j//2+floor*2)%7]
            q.box(u,-.289,v,w*.25-.077,.079,min(4.408,14.85-v),mat)
        d.box(u,-.343,13.363,w*.25-.105,.049,.052,'frame')
        if low:
            d.box(u,-.341,8.628,w*.25-.103,.052,.055,'rail')
            if seed%3==1:
                for k in range(4):
                    d.box(u+.155*(k-1.5),-.414,8.313,.033,.04,.581,'rail')
        if seed%4==3 and j==2:
            d.box(u,-.342,12.489,w*.25-.119,.034,.795,'ac mid')
    for j in range(5):
        d.box(x+(j-2)*w*.25,-.41,z-.135,.081,.209,h+.208,'graphite')
        d.box(x+(j-2)*w*.25,-.514,z-.158,.043,.053,h+.268,'rail')
    if low:q.box(x,-.358,9.546,w,.113,.867,'ac spandrel')
    d.box(x,-.357,11.662,w,.063,.06,'satin')
    q.box(x,-.412,z-.136,w+.22,.837,.183,'tile')
def face(q,d,L,n,seed=0,passage=False,attic=True,blank=(),height=21.045):
    # The long return walls have fewer large openings than the principal street front.
    pitch=L/n
    q.box(L/2,-.004,5.422 if passage else .009,L,.196,(11.201 if passage else 16.602),'chalk panels')
    for j in range(n):
        x=(j+.5)*pitch
        w=min(6.351,pitch*.655)
        over=passage and abs(x-L/2)<5.911
        if j in blank:
            if not passage:
                for i in range(3):
                    z=1.075+4.585*i
                    q.box(x,-.165,z,w*.839,.219,1.956,'lib curtains')
                    d.box(x,-.264,z,w*.848,.303,.079,'pearl')
                    for k in range(3):d.box(x+(k-1)*w*.213,-.294,z,.06,.094,1.927,'frame')
        else:
            screen(q,d,x,w,seed+j,not over,over)
            for k in [-1,1]:
                q.box(x+k*(w+.27)/2,-.263,5.837,.33,.606,9.211,'pearl')
                d.box(x+k*(w+.147)/2,-.528,6.005,.108,.24,8.932,'ac spandrel')
        if attic and j not in blank:dormer(q,d,x,-.006,16.637,min(pitch*.377,2.815))
    for z,dep,h,m in [(4.512,.69,1.297,'dressed'),(5.785,.98,.171,'tile'),
                        (14.887,.936,.273,'shell'),(15.158,1.022,.849,'dressed'),(15.996,1.365,.179,'pearl'),
                        (16.161,.697,.516,'travertine')]:
        if passage and z<5.4:continue
        q.box(L/2,-dep*.44,z,L+.029,dep,h,m)
        d.box(L/2,-dep*.951,z+h-.081,L,.047,.038,'seam')
    if not attic and passage:
        q.panel([(0,y,z)for y,z in [(-.127,16.627),(1.994,20.813),(3.265,20.813),(3.265,16.627)]],(L,0,0),'indigo tile')
def between(q,d,a,b,n=None,seed=1,**k):
    u,v=Parts(),Parts()
    l=dist(a,b)
    if n is None:n=max(1,round(l/8.75))
    face(u,v,l,n,seed,**k)
    t=degrees(atan2(b[1]-a[1],b[0]-a[0]))
    q.join(u,*a,0,t);d.join(v,*a,0,t)
def turret(q,d,x,y,w=10.677,height=25.81):
    start=15.522
    q.box(x,y,start,w,w,height-start,'chalk panels')
    for z,h,g,m in [(start,.236,.783,'warm'),(start+.231,1.225,.546,'dressed'),(start+1.445,.294,.936,'shell'),
                    (height-.812,.761,.387,'pearl'),(height-.069,.235,.967,'frame')]:
        q.box(x,y,z,w+g,w+g,h,m)
    q.loft(rect(x,y,w+.391,w+.391),rect(x,y,w*.527,w*.527),height+.164,5.287,'indigo tile')
    q.box(x,y,height+5.45,w*.529,w*.529,.026,'ac roof')
    for a,b in seg(rect(x,y,w*.542,w*.542),True):
        q.beam((*a,height+5.518),(*b,height+5.518),.158,'tile')
    for a,b in zip(rect(x,y,w+.41,w+.41),rect(x,y,w*.532,w*.532)):
        d.line((*a,height+.18),(*b,height+5.429),.059,'rail',7)
    # Arched blind opening centred on the outward face.
    for j in range(4):
        u=Parts()
        level=height-5.721
        ring=[(-1.152,level-2.611),*arc(0,level,1.152,180,0,15),(1.152,level-2.611)]
        for p,r in seg(ring):u.beam((p[0],-.5*w-.048,p[1]),(r[0],-.5*w-.048,r[1]),.178,'warm')
        d.join(u,x,y,0,90*j)
def units(q,d,x,y,z,n,a):
    u,v=Parts(),Parts()
    for i in range(n):
        c=(i-(n-1)*.5)*1.563
        u.box(c,0,z,1.337,1.076,1.497,'silver')
        v.box(c,-.548,z+.229,1.123,.043,1.162,'ac vent')
        for j in range(4):v.box(c+(j-1.5)*.292,-.568,z+.23,.041,.047,1.141,'rail')
        v.round(c,0,z+1.492,.451,.034,'graphite',n=10)
        v.round(c,0,z+1.517,.123,.041,'rail',n=8)
    q.join(u,x,y,0,a);d.join(v,x,y,0,a)
