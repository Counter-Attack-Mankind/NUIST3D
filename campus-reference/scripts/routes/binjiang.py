"""Binjiang building. Local x across facade, local -Y towards flag.
Main dimensions and observations are in data/reconstruction/routes.
The open gallery, canopy, stairs and undercroft have independent solid faces.
No image projection or photographic textures are used.
"""
from model import *
key='W862959375'
gate=-23.54
pier=13.8
podium=2.17
span=18
s=Site(key,'R1818–1836 / 校方 2024-04-16 升旗、2023-09-15 临江楼航拍')
outline=[s.local(p) for p in BUILD[key]['footprint']]
def glaze(frame,bars,x,y,z,w,h,n=3,pane='pane',t=.067,head=.75):
    # One plane per opening, with relief at the outer reveal and transom.
    frame.pane(x,y-.023,z,w,h,pane)
    for j in [0,1]:
        frame.box(x,y-.065,z+j*(h-t),w+.006,.106,t,'silver')
        frame.box(x+(w-t)*(j-.5),y-.058,z+t,t,.092,h-2*t,'silver')
    if head:bars.box(x,y-.085,z+h*head-.5*t,w-t*2,.076,t*.86,'silver')
    for j in range(1,n):
        bars.box(x+w*(j/n-.5),y-.075,z+t,t*.86,.073,h-t*2,'silver')

def south(sign,p,upper,base,frame,bars,truss):
    # Symmetric detailing in an outward-running frame. West wing reflected after generation.
    cap=Shape();socle=Shape();mid=Shape();fine=Shape();cover=Shape()
    start=(13.73,gate+.40)
    far,back=(((p[10][0],p[10][1]),p[11:15]) if sign==1 else
              ((-p[7][0],p[7][1]),[(-x,y) for x,y in p[6:2:-1]]))
    run=dist(start,far)
    a=degrees(atan2(far[1]-start[1],far[0]-start[0]))
    rear=[frame2(start,-a,x,y)for x,y in back]
    garage=6.75
    x0=5.35;pitch=2.23;x1=x0+12*pitch
    mouth=x0+1.04
    # Ground floor is actually set back under the teaching rooms.
    foot=[(0,.08),(x0-.03,.08),(x0,.9),(mouth,.9),(mouth,10.9),(mouth+garage,10.9),
          (mouth+garage,.9),(x1,.9),(x1+.03,.08),(run,.08),*rear,(0,17.8)]
    socle.prism(foot,-.18,2.42,'plaster')
    socle.box(mouth+garage/2,10.87,.03,garage-.06,.14,2.19,'dark')
    socle.box(mouth+garage/2,5.9,2.20,garage,.15,.04,'graphite')
    for j in [2.6,6.5,9.6]:
        socle.box(mouth+garage/2,j,2.115,garage,.19,.115,'joint')
    for i in range(6):
        x=mouth+garage+1.57+i*3.02
        glaze(mid,fine,x,.899,.64,2.38,.95,3,'shade',head=None)
    # Recessed grey spandrels and twelve bays in three groups of four.
    cap.prism([(0,0),(x0,0),(x0,1.01),(x1,1.01),(x1,0),(run,0),*rear,(0,17.8)],2.24,10.02,'chalk panels')
    cap.box((x0+x1)/2,.305,2.24,x1-x0,1.54,.91,'pearl')
    cap.prism([(0,-.03),(run,-.03),*rear,(0,17.8)],12.26,5.75,'pearl',top='slate')
    for j in range(13):
        cap.box(x0+j*pitch,.31,3.15,.34 if j%4==0 else .297,1.48,9.11,'pearl')
    for j in [1,2]:cap.box((x0+x1)/2,.35,3.15+j*3.04-.13,x1-x0,1.45,.25,'chalk')
    for i in range(12):
        x=x0+(i+.5)*pitch
        for j in range(3):
            z=3.15+3.04*j
            w=1.84 if j!=2 else 1.76
            glaze(mid,fine,x,1.009,z+.12 if j==0 else z+.67,w,2.29 if j==0 else 1.71,
                  3,'shade' if (i+2*j)%5==0 else 'pane',.066,.71 if j!=2 else 0)
            mid.box(x,.924,z+(.05 if j==0 else .57),w+.09,.33,.08,'tile')
            if j>0:mid.pane(x,.989,z+.125,w,.46,'warm')
    # Paired stair-core openings and continuous header glazing.
    for j in range(4):
        z=2.12+j*3.4
        for offset in (-.62,.62):
            glaze(mid,fine,2.25+offset,-.036 if j==3 else 0,z,1.04,1.88,2,
                  'pane' if j%2==0 else 'frost',.064)
            if j<3:
                for dx in [-.31,.31]:
                    fine.box(2.25+offset+dx,-.155,z-.37,.04,.245,.26,'coated')
    for i in range(3):
        x=x0+(i*4+2)*pitch
        glaze(mid,fine,x,-.036,13.35,8.20,1.91,12,'frost' if i!=1 else 'pane')
        for u in [-2.77,0,2.77]:
            mid.box(x+u,-.165,13.35,.109,.155,1.91,'chalk')
    for j in range(4):
        for i in range(2):
            glaze(mid,fine,x1+2.9+2.57*i,-.036 if j==3 else 0,2.18+3.55*j,1.45,1.8,2,'pane')
    for j in [3.2,6.25,9.26,12.27,16.24]:
        for x,w in ([(x0*.5,x0),(x1+(run-x1)*.5,run-x1)] if j<12 else [(run/2,run)]):
            fine.box(x,-.069,j,w,.1,.048,'seam')
    # The upper screen is open to the sky. A projecting lintel shades the wall.
    cap.box(run*.5,.043,18.01,run,.22,.62,'chalk')
    cover.box(run*.5-.08,-1.26,20.49,run+1.05,.57,.41,'joint')
    cover.box(run*.5-.08,-1.25,20.9,run+1.25,.77,.126,'tile')
    cover.box(run*.5,3.95,20.41,run,.39,.45,'warm')
    for r in range(27):
        cover.box(.35+(run-.72)*r/26,1.4,20.45,.154,5.01,.38,'coated')
    for x in [x0-.25,x0+4*pitch,x0+8*pitch,x1+.22,run-.78]:
        cover.box(x,.31,18,.38,.54,2.48,'warm')
        cover.box(x,3.94,18,.32,.41,2.45,'warm')
        cover.box(x,1.46,20.14,.32,5.43,.32,'tile')
        fine.box(x,-.19,12.58,.138,.153,7.79,'silver')
        fine.segment((x,-.19),(x,.4),.18,12.5,.11,'rail')
    # Roof service joint lines, coping and set-back service strip. No invented rooftop floors.
    for t in range(1,8):
        fine.box(2.6+t*4.5,10.2,18.012,.038,16,.022,'seam')
    for q,dest in [(cap,upper),(socle,base),(mid,frame),(fine,bars),(cover,truss)]:
        q.rotate(0,a,*start)
        if sign<0:
            q.v=[(-x,y,z)for x,y,z in q.v]
            q.f=[tuple(reversed(f)) for f in q.f]
        dest.join(q)
def frame2(p,a,x,y):return frame((0,0),a,x-p[0],y-p[1])


def rear(p,upper,frame,bars):
    # North bar, rear notch and the two low courtyard volumes in the oblique aerial.
    # One hole in the centre of the old footprint opens the gallery to daylight.
    north=p[14:]+p[:4]+[(-13.07,-6.0),(-9,-6.0),(-9,10.1),(9,10.1),(9,-6.0),(13.24,-6.0)]
    upper.prism(north,-.16,18.16,'chalk panels',top='slate')
    upper.box(0,1.89,.04,18,16.45,.18,'paving')
    for a,b in seg(north,True):
        upper.segment(a,b,.20,18.,.64,'chalk')
        frame.segment(a,b,.28,18.64,.09,'tile')
    def curtain(q,r,levels,z=1.07):
        L=dist(q,r)
        if L<3.55:return
        count=max(1,round((L-1.2)/3.36));pitch=(L-.88)/count
        theta=degrees(atan2(r[1]-q[1],r[0]-q[0]))
        m=Shape();f=Shape()
        for j in range(levels):
            h=z+3.45*j
            for i in range(count):
                u=.44+pitch*(i+.5);w=min(pitch-.44,2.55)
                glaze(m,f,u,0,h,w,1.79,3,['pane','pane','shade','frost'][(i+3*j)%4],.074)
                m.box(u,-.108,h-.096,w+.18,.255,.105,'tile')
            m.box(L/2,-.046,h+2.46,L,.129,.093,'seam')
        frame.join(m,*q,a=theta)
        bars.join(f,*q,a=theta)
    for a,b in list(seg(north))[:-1]:
        if dist(a,b)>5:curtain(a,b,5)
    # The rear and end walls of the two projecting wings follow the registered vertices.
    for i in [5,6,10,11]:
        a,b=p[i],p[i+1]
        curtain(a,b,5)
        upper.segment(a,b,.19,18.01,.59,'chalk')
        frame.segment(a,b,.27,18.60,.09,'tile')
    # Raised stair heads visible at both ends of the north range.
    for x in [-40,42]:
        upper.box(x,24.8,18,8.1,6.27,2.8,'pearl')
        upper.box(x,24.8,20.8,8.4,6.62,.24,'tile')
        for t in range(4):glaze(frame,bars,x-2.58+t*1.72,21.655,18.8,1.37,1.31,2)

def portal(struct,frame,bars,truss):
    lintel=15.74
    dy=gate+8.36
    for side in [-1,1]:
        x=side*11.4
        struct.box(x,gate+11.7,-.1,4.8,23.4,18.75,'pearl')
        struct.box(x,gate+4.09,18.65,4.8,8.18,5.65,'pearl')
        struct.box(x,gate+4.09,24.30,4.91,8.29,.18,'tile')
        glaze(frame,bars,x,gate,20.95,3.60,2.73,3,'frost',.11,.5)
        for z in [3.13,6.31,9.32,12.37,16.21,20.76]:
            bars.box(x,gate-.025,z,4.8,.076,.041,'seam')
        for z in [21.84,22.73]:frame.box(x,gate-.169,z,3.6,.09,.08,'rail')
        # Paired glazing on the two inside faces. Side walls are real collision surfaces.
        for k in range(4):
            q=Shape();r=Shape()
            glaze(q,r,0,0,[2.72,5.71,9.12,12.59][k],1.6,[.81,1.37,1.43,1.43][k],2,'pane',head=None)
            frame.join(q,9*side,gate+1.3,a=-90*side)
            bars.join(r,9*side,gate+1.3,a=-90*side)
        for k in range(4):
            y=gate+1.45+1.81*k
            bars.line((9*side,y,4.25),(8.89*side,y,4.25),.149,'graphite',8)
            bars.line((8.87*side,y,4.25),(8.85*side,y,4.25),.124,'tile',8)
        # Streaks below the cap and panel joints.
        for z in [5.12,8.51,12.04]:
            bars.box(8.996*side,gate+4.24,z,.02,8.44,.033,'seam')
    for x in [10.55,12.8]:
        struct.box(x,gate+2.74,24.48,.87,.86,1.88,'chalk')
        frame.box(x,gate+2.74,26.36,.95,.93,.12,'ivory')
        for i in range(5):bars.box(x,gate+2.28,25.29+i*.174,.72,.121,.08,'seam')
    struct.box(0,gate+4.16,lintel,18,8.32,2.99,'pearl')
    for x in [-6,-2,2,6]:frame.box(x,gate+4.16,lintel-.17,.28,8.32,.18,'shell')
    for z in [16.23,16.34]:bars.box(0,gate-.024,z,18,.09,.033,'seam')
    for j in range(13):truss.box(-8.52+j*1.42,gate+1.21,20.41,.178,5.92,.38,'coated')
    truss.box(0,gate-1.55,20.43,18.27,.54,.46,'joint')
    truss.box(0,gate-1.55,20.89,18.42,.74,.12,'tile')
    truss.box(0,gate+4.,20.34,18,.55,.47,'warm')
    # Three independent gallery decks with real rails, openings and a visible stair switchback.
    for i in range(3):
        z=4.79+3.75*i
        struct.box(0,dy+1.50,z,18,3,1.07,'chalk panels')
        struct.box(0,dy+1.50,z+1.07,18,3,.09,'tile')
        frame.box(0,dy+.15,z-.052,18,.28,.06,'seam')
        for y in [dy+.083,dy+2.91]:
            for j in range(5):
                frame.box(0,y,z+1.37+.201*j,18,.047,.043 if j<4 else .081,'silver')
            for j in range(1,12):
                frame.box(-9+j*1.5,y,z+1.16,.048,.058,1.05,'rail')
        for j in range(4):
            bars.round(-6.75+4.5*j,dy+1.52,z-.071,.132,.082,'ivory')
        for side in [-1,1]:struct.box(side*8.57,dy+10.5,z,.86,15,1.13,'tile')
    # Double-return stair flights behind the railing, as in R1828. Approximate tread depth.
    for i in range(3):
        z=podium+i*3.75
        for j in range(2):
            a=-1 if j==0 else 1
            x=-1.63
            y=dy+4.21+j*2.07
            dz=1.875/12
            for k in range(12):
                u=x+a*(k-5.5)*.325
                struct.box(u,y,z+dz*k-.129,.325,1.93,.129+dz,'tile')
            for v in [y-.91,y+.91]:
                for h in (.44,1.05):
                    frame.beam((x-1.95*a,v,z+h),(x+1.95*a,v,z+h+1.875),.048,'silver')
                for k in range(5):
                    bars.box(x+a*(k*3-5.5)*.325,v,z+dz*k*3,.048,.038,1.09,'rail')
            struct.box(x+a*2.95,y+(1 if j==0 else -1),z+1.61,2,4.59,.265,'tile')
            z+=1.875
    # Dark entrance in the recessed vestibule, cool green cladding to either side.
    struct.box(0,dy+2.81,podium,18,.37,4.79-podium,'joint')
    frame.box(1.37,dy+1.94,podium,11.02,1.62,4.79-podium,'frost')
    frame.box(.11,dy+1.10,3.13,4.86,.1,1.37,'shade')
    for x in [-6.68,7.95]:
        w=4.34 if x<0 else 1.84
        glaze(frame,bars,x,dy+2.62,podium,w,2.5,4 if x<0 else 2,'shade')
    for j in range(8):bars.box(-3.99+1.51*j,dy+1.115,podium,.022,.036,2.53,'rail')
    # Preserve the old modeled calligraphy. Increase tracking and letter height to match the spans.
    name=S.objects['SIG-BIN · 滨江楼']
    inv=s.matrix().inverted()@name.matrix_world
    v=[inv@p.co for p in name.data.vertices]
    for vert,(x,y,z) in zip(name.data.vertices,v):
        slot=round(x/1.55)
        vert.co=((x-slot*1.735)*1.89+slot*4.79,gate-.09+(y+24.86)*1.86,17.09+(z-16.54)*1.93)
    place(name,s);name.data.update()
    name.data.materials[0]=M['gold']
    log(name,s,'align',False)

def staircase(struct,bars):
    # Two runs separated by a landing. Preserve identifiers of the first nine steps.
    z0=.07;dz=(podium-z0)/12
    y=gate-10.46
    x=8.18
    walk=[]
    paver='stone'
    profile=[(y,.76)]
    for i in range(12):
        q=Shape()
        step=.375
        depth=step+(1.63 if i==6 else 0)
        q.box(0,y+depth/2,-.04,2*x,depth,z0+dz*(i+1)+.04,paver)
        target=f'BIN-S_step_{i+1}' if i<9 else None
        o=q.part(s,f'滨江楼 · 上段踏步 {i-6}',target=target)
        o['reference_z0_m']=z0+dz*i
        o['measurement_method']='两段踏步线估算'
        bars.box(0,y+.018,z0+dz*(i+1)-.033,2*x-.04,.047,.035,'tile')
        if i in (3,9):
            for u in [-6,-2,2,6]:
                bars.box(u,y-.013,z0+dz*(i+.25),.21,.045,.099,'ivory')
        y+=step
        if i==6:
            profile.append((y,z0+dz*7+.84));y+=1.63;profile.append((y,z0+dz*7+.84))
    profile.extend([(y,podium+.82),(gate,podium+.82)])
    q=Shape()
    end=gate+11.42
    q.box(0,(y+end)*.5,-.1,18,end-y,podium+.1,'paving')
    o=q.part(s,'滨江楼 · 门厅石台',target='BIN-P')
    o['reference_z0_m']=podium
    for side in [-1,1]:
        for (v,a),(u,b) in seg(profile):
            x0=side*8.18
            pts=[(x0,v,-.07),(x0,u,-.07),(x0,u,b),(x0,v,a)]
            struct.panel(pts,(side*.82,0,0),'stone')
            bars.beam((8.59*side,v,a),(8.59*side,u,b),.085,'tile',.88)
        # Secondary flanking steps and matching retaining cheeks.
        for i in range(11):
            u=gate-5.17+i*.44
            struct.box(side*11.38,u+.22,-.04,4.76,.44,.11+(podium-.07)*(i+1)/11,'stone')
        struct.box(side*11.38,gate-.17,-.06,4.76,.34,podium+.06,'stone')
        # Low separator at each undercroft entrance.
        x0=side*18.82
        a=gate-12.56;b=gate-1.62
        struct.panel([(x0,a,-.11),(x0,b,-.11),(x0,b,.82),(x0,a,.36)],(.45*side,0,0),'stone')
    # Vertical granite seams in the two side walls.
    for side in [-1,1]:
        for j in range(9):
            u=gate-9.96+j*1.09
            h=float(np.interp(u,*zip(*profile)))
            bars.box(9.011*side,u,.14,.025,.014,h-.18,'joint')
def flagrail():
    q=Shape()
    # Photo taken from the vestibule, entrance towards the steps. White posts and panel relief.
    for a,b,n in [((-1.73,-68.26),(-.72,-68.26),1),((.72,-68.26),(1.73,-68.26),1),
                   ((-1.73,-71.74),(1.73,-71.74),3),((-1.73,-71.74),(-1.73,-68.26),3),((1.73,-71.74),(1.73,-68.26),3)]:
        d=dist(a,b)/n;angle=degrees(atan2(b[1]-a[1],b[0]-a[0]))
        g=Shape()
        for i in range(n):
            u=d*(i+.5)
            g.box(u,0,.26,d,.22,.135,'pearl')
            g.box(u,0,.395,d,.127,.383,'chalk')
            g.box(u,0,.778,d,.176,.095,'pearl')
            g.box(u,0,.935,d,.125,.082,'chalk')
            for side in [-1,1]:
                g.box(u,side*.069,.448,d-.32,.042,.265,'pearl')
                g.box(u,side*.096,.48,d-.405,.037,.207,'chalk')
        q.join(g,*a,a=angle)
    for x,y in sorted(set([(u,v)for u in [-1.73,1.73]for v in np.linspace(-71.74,-68.26,4)]+[(u,-68.26)for u in [-.72,.72]]+[(u,-71.74)for u in [-.58,.58]])):
        q.box(x,y,.20,.181,.181,.91,'pearl')
        q.box(x,y,1.11,.216,.216,.076,'chalk')
        q.loft(rect(x,y,.17,.17),rect(x,y,.098,.098),1.186,.108,'pearl')
    q.part(s,'滨江楼 · 旗台白石望柱和栏板')
    log(S.objects['滨江楼南 · 国旗与三级旗台'],s,'retain')
def run():
    p=outline
    upper=Shape();base=Shape();gallery=Shape();truss=Shape();frame=Shape();bars=Shape()
    for sign in (-1,1):south(sign,p,upper,base,frame,bars,truss)
    rear(p,upper,frame,bars)
    portal(gallery,frame,bars,truss)
    staircase(gallery,bars)
    flagrail()
    o=upper.part(s,'滨江楼 · 侧翼教学楼与庭院',target='W862959375 · 滨江楼')
    o['height_m']=18.64
    o['r11_top_m']=26.48
    o['r11_lintel_m']=15.74
    o['levels_est']=5
    o['level_basis']='南面低层、三排深窗和上带窗。背面估算'
    o['basis']='影像比例推估，屋架和局部塔顶独立'
    base.part(s,'滨江楼 · 架空口',target='BIN · 柱廊下部')
    gallery.part(s,'滨江楼 · 三层连廊与门楼',target='BIN · 滨江楼入口构件')
    truss.part(s,'滨江楼 · 翼檐格栅')
    frame.part(s,'滨江楼 · 深窗、长窗与连廊栏杆',False)
    bars.part(s,'R11.M 滨江楼 · 窗挺、灯具与压顶',False)

