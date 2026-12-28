"""W415–480. Parked vehicles use shared original, unbranded body shells and detachable details."""
from kit import *
from pool_detail import place
def parked(style,paint):
    suv=style==1
    q,d=Parts(),Parts()
    # Front along local +X. Contoured body with separate deck, shoulder and window belt.
    path=[(-2.239,.672,.777),(-2.163,.741,.893),(-1.902,.827,.94),(-1.426,.855,1.017),
        (-.77,.86,1.031),(.138,.851,.942),(.974,.86,.932),(1.713,.833,.864),(2.157,.763,.748),(2.242,.652,.626)]
    rings=[]
    for x,w,h in path:
        h+=.113*suv
        ring=[(x,-w*.846,.226),(x,-w,.385),(x,-w,h-.163),(x,-w*.878,h-.037),(x,-.495*w,h),(x,.495*w,h),
             (x,w*.878,h-.037),(x,w,h-.163),(x,w,.385),(x,w*.846,.226)]
        rings.append(ring)
    def bridge(left,right,m):
        for i,p in enumerate(left):
            j=(i+1)%len(left);q.plate([p,right[i],right[j],left[j]],m)
    for a,b in seg(rings):bridge(a,b,paint)
    q.plate(rings[0],paint)
    q.plate(rings[-1][::-1],paint)
    def ring(z,front,rear,w,c):
        return [(x,y,z)for x,y in move(clipped(front-rear,2*w,c),(front+rear)/2,0)]
    z=.964+.094*suv
    a=ring(z,1.086,-1.94 if suv else -1.661,.77,.184)
    b=ring(1.392+.239*suv,.292,-1.654 if suv else -.899,.642,.114)
    c=ring(1.476+.244*suv,.225,-1.592 if suv else -.841,.599,.117)
    for top,bottom,mat in [(b,a,'pane'),(c,b,paint)]:
        for i in range(8):
            j=(i+1)%8
            q.plate([bottom[i],bottom[j],top[j],top[i]],mat)
    q.plate(c,paint)
    for j in [-1,1]:
        for x in [-1.439,1.414]:
            q.line((x,j*.649,.333),(x,j*.902,.333),.334,'rubber',16)
            d.line((x,j*.886,.333),(x,j*.911,.333),.216,'graphite',14)
            d.line((x,j*.915,.333),(x,j*.931,.333),.089,'silver',12)
            for i in range(6):
                ang=pi*i/3
                d.beam((x,j*.919,.333),(x+.202*cos(ang),j*.921,.333+.202*sin(ang)),.047,'satin')
        for dx in [-1 if not suv else -1.365,-.206,.302]:
            d.beam((dx,j*.785,z-.01),(dx*.901,j*.646,1.414+.227*suv),.059,paint)
        for x in [-.87,.061]:d.box(x,j*.864,.735+.082*suv,.192,.023,.035,'silver')
        d.box(.614,j*.927,1.023+.137*suv,.177,.281,.103,paint)
        d.box(.512,j*.934,1.043+.137*suv,.031,.202,.065,'graphite')
        d.beam((2.041,j*.774,.628+.126*suv),(2.227,j*.396,.604+.086*suv),.121,'silver')
        d.beam((-2.177,j*.716,.667+.107*suv),(-2.257,j*.378,.611+.102*suv),.156,'rear lamp')
        d.beam((-1.138,j*.821,.278),(1.105,j*.821,.278),.084,'graphite')
        if suv:d.beam((-1.492,j*.503,1.731),(.117,j*.503,1.731),.043,'rail')
    d.box(2.236,0,.308,.065,.911,.298,'ink')
    for z in [.347,.412,.477,.542]:d.box(2.271,0,z,.029,.886,.014,'rail')
    for j in [-1,1]:d.box(2.268*j,0,.416+.048*suv,.052,.441,.138,'azur')
    return q,d

def run(s):
    slots=read(ROOT/'avenue.json')
    keys=['Tree '+str(j)+'.'+str(n).zfill(3)for j in [0,1]for n in [*range(86,105),824,825]]
    keys+=['Tree 1.359','Tree 0.685','Tree 1.685','中苑 · 行道.075']
    keys+=['中苑 · 行道.'+str(i).zfill(3)for i in [*range(39,46),*range(47,53)]]
    for name in keys:
        o=S.objects[name];x0,y0,z0=o.location
        j=min(range(len(slots)),key=lambda i:dist((x0,y0),slots[i][:2]))
        x,y,side=slots.pop(j)
        if dist((x0,y0),(x,y))>14:print('tree move',name,x0,y0,x,y)
        o['dualFormerXYZ']=list(o.location)
        o.location=(x,y,.124)
        h=14.69+1.74*sin(x*1.262) if x<-169 else 10.98+.818*cos(x)
        width=1.083*h
        o.scale=(width,width,h)
        mark(o,s.key,s.ref,True)
    o=S.objects['中苑 · 花坛.011']
    o.location.y+=1.269
    mark(o,s.key,s.ref)
    for i,(x,y,side) in enumerate(slots):
        h=14.896+1.244*cos(x) if x<-169 else 11.61
        place(s,'Tevy · plane-tree','D10 · 中苑北路悬铃木',x,y,.126,78*i,[1.054*h,1.054*h,h],True)
    finish_material('rubber','212026',.87)
    finish_material('rear lamp','b22422',.313,.15)
    for key,color in [('pewter','797f85'),('inkblue','243040'),('shell white','e3e0df'),('lacquer','302f32')]:
        finish_material(key,color,.257,.41)
    templates={}
    for i,(x,y,angle) in enumerate(read(ROOT/'parked.json')):
        style,mat=[(0,'shell white'),(1,'lacquer'),(1,'shell white'),(0,'inkblue'),(0,'pewter'),(0,'shell white'),(0,'lacquer')][(i*5+i//6)%7]
        key=style,mat
        if key not in templates:
            a,b=parked(*key)
            car=Site(s.key,s.ref,(x,y),angle,.032)
            body=a.create(car,'停靠轿车 '+mat+str(style))
            trim=b.create(car,'停靠轿车细部 '+mat+str(style),False)
            templates[key]=(body.data.name,trim.data.name)
            body.name='D10.B 北路停靠车辆'
            trim.name='D10.F 北路停靠车辆'
        else:
            for mesh,tier in zip(templates[key],'BF'):
                z=1+.016*sin(i)
                place(s,mesh,'D10.'+tier+' 北路停靠车辆',x,y,.032,angle+.612*cos(i),[1+.057*sin(i),z,z],tier=='B')

