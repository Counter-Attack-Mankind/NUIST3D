"""Garden screen from W280–289. Local negative Y faces the road."""
from kit import *
from letter import glyph
def eave(x):return 2.257+.774*(.5+.5*cos(pi*min(abs(x)/2.36,1)))
def banana(q,x,y,seed):
    # Curved midrib and bowed blades. Small tears stop before the midrib.
    rng=np.random.default_rng(seed)
    for stem in range(6):
        theta=stem*pi/3
        a=x+.698*cos(theta);b=y+.215*sin(theta)
        h=.877+.181*sin(theta)
        q.line((a,b,.041),(a+.041,b,h),.063,'reed',7,.037)
        for leaf in range(6):
            n=len(q.v)
            ang=60*leaf+theta*57+21*stem
            slope=1.267-.179*leaf+rng.normal()*.137
            span=rng.uniform(.97,1.373)
            w=.195+rng.uniform(-.037,.066)
            mat=('banana','reed','young','banana','reed','banana')[leaf]
            origin=.124*cos(leaf*1.1)
            start=(.326*cos(slope),origin,.326*sin(slope)+h)
            q.line((0,0,h-.249),start,.021,'reed',5,.014)
            rows=11
            idx=len(q.v)
            for k in range(rows+1):
                t=k/rows
                u=start[0]+span*(t*cos(slope)+.244*t*t)
                z=start[2]+span*(t*sin(slope)-.299*t*t*t)
                r=w*(.024+sin(pi*t)**.579)
                o=origin+.042*sin(t*4.3)
                for j in range(-2,3):
                    s=j*.5
                    d=.434 if abs(j)==2 and k==4+leaf and (leaf+stem)%2==0 else 1.
                    q.v.append((u-.078*r*s*s,o+r*s*d,z+.147*r*abs(s)-(.03+.018*abs(sin(k*1.3)))*s*s*t))
                if k:
                    for j in range(4):
                        m=idx+5*(k-1)+j
                        q.face((m,m+5,m+6,m+1),mat)
            for k in range(0,rows,2):
                q.line(q.v[idx+k*5+2],q.v[idx+min(rows,k+2)*5+2],.008,'young',4,.005)
            q.rotate(n,ang,a,b)
def opening(q,d,x):
    radius=.572;z=1.457
    inner=arc(x,z,radius,22.5,337.5,7)
    outer=arc(x,z,radius+.068,22.5,337.5,7)
    for k in range(8):
        a,b=inner[k-1],inner[k]
        q.panel([(u,-.054,v)for u,v in [a,b,outer[k],outer[k-1]]],(0,.403,0),'slate')
    for i in range(4):
        p=Parts()
        for u,v,U,V in [(-.194,.19,.192,.19),(-.047,.19,-.047,.446),(-.047,.374,.179,.374),(.093,.381,.093,.521),(.187,.191,.187,.314),(.183,.307,.305,.307),(.31,.302,.317,.43)]:
            p.beam((u,.125,v),(U,.125,V),.034,'chalk')
        p.v=[tuple(Matrix.Rotation(i*pi/2,3,'Y')@Vector(t)+Vector((x,0,z)))for t in p.v]
        d.join(p)
    for t in [-1,1]:
        d.box(x+t*.096,.131,z-.094,.04,.049,.191,'chalk')
        d.box(x,.131,z+t*.094,.21,.042,.037,'chalk')
    return outer
def plaque(d):
    def p(a,r):return (sin(a)*r,-.041,.967+cos(a)*r)
    for i in range(-10,10):
        a=i*.044;b=(i+1)*.044
        d.panel([p(a,1.412),p(b,1.412),p(b,1.851),p(a,1.851)],(0,.065,0),'ink')
    for j,c in enumerate('藕舫园'):
        v,f=glyph(c,'simkai.ttf')
        start=len(d.v)
        for u,h in v:
            a=((j-1)*.354+u*.253)/1.612
            x,y,z=p(a,h*.253+1.641)
            d.v.append((x,-.046,z))
        for t in f:d.face(tuple(start+i for i in t),'sage')
def entrance(s):
    for n,c in [('banana','567126'),('reed','3b591e'),('young','788633')]:
        m=finish_material(n,c)
        m.use_backface_culling=False
    finish_material('sage','89aa91')
    gate=Site(s.key,'w280–289 / 藕舫园北口',s.point(100.187,-6.543)[:2],s.angle+180)
    q,d=Parts(),Parts()
    # Extrude rings with the leaf tracery windows genuinely open.
    for sign in [-1,1]:
        outline=opening(q,d,8.346*sign)
        body=Parts()
        a,b=sorted((2.36*sign,10.963*sign))
        body.prism([(a,.647),(b,.647),(b,2.257),(a,2.257)],-.321,.321,'chalk panels',holes=[outline])
        body.v=[(u,-w,v)for u,v,w in body.v]
        q.join(body)
        q.box(sign*6.6615,.161,-.096,8.603,.397,.743,'slate')
    R=1.158;h=.967
    def circle(a,r=R):return r*cos(a),h+r*sin(a)
    a=asin((h-.056)/R)
    for side in [-1,1]:
        inner=[circle(u)for u in np.linspace(-a,pi/2,37)]
        bot=[p for p in inner if p[1]<.647]
        cross=(sqrt(R**2-(.647-h)**2),.647)
        top=[cross,*[p for p in inner if p[1]>.647]]
        bot.append(cross)
        for points,mat,y,w in [([*bot,(2.36,.647),(2.36,-.084),(bot[0][0],-.084)],'slate',-.038,.397),
                     ([*top,*[(x,eave(x))for x in np.linspace(0,2.36,29)],(2.36,.647)],'chalk',0,.321)]:
            q.panel([(side*x,y,v)for x,v in points],(0,w,0),mat)
    for c,e in seg(np.linspace(-a,pi+a,95)):
        d.panel([(x,-.068,z)for x,z in [circle(c),circle(e),circle(e,R+.129),circle(c,R+.129)]],(0,.457,0),'pearl')
    # Ridge follows the rising centre. Double slope, barrel tiles, round end caps.
    for i in range(-72,72):
        x=i*10.967/72;u=(i+1)*10.967/72
        z,v=eave(x),eave(u)
        for b in [-.217,.535]:
            d.panel([(x,b,z),(u,b,v),(u,.159,v+.247),(x,.159,z+.247)],(0,0,.077),'basalt')
            d.line((x,.159,z+.341),(x,b,z+.069),.066,'graphite',7)
            d.line((x,b,z+.069),(x,b+(-.042 if b<0 else .042),z+.057),.063,'tile',9)
        d.beam((x,.159,z+.424),(u,.159,v+.424),.117,'slate')
    plaque(d)
    for side in [-1,1]:
        banana(d,3.411*side,-.782,87+side)
        banana(d,2.674*side,-.475,9+side)
        for i in range(5):
            x=side*(6.74+i*.869)
            q.round(x,-1.581,.051,.034,.902,'satin',n=8)
            d.round(x,-1.581,.914,.044,.055,'graphite',n=7)
            if i:d.box(x-.435*side,-1.581,.834,.871,.026,.076,'redcloth')
    q.create(gate,'藕舫园 · 北口月洞门与两侧花窗')
    d.create(gate,'藕舫园 · 波形瓦脊、窗棂、题额和蕉叶',False)

