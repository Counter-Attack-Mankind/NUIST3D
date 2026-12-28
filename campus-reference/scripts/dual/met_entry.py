"""A60–62: two flights separated by a level landing. Re-use all twenty-eight shrubs."""
from kit import *
from pool_detail import place
Y=-31.72
run=.336
step=.13
rise=16*step
Z=.025
H=Z+2*rise
L=15*run
gap=1.812
T=Y+2*L+gap
W=6.836
def stairs(site):
    q,p,bed,wing=Parts(),Parts(),Parts(),Parts()
    profile=[(Y,-.13),(Y,Z)]
    for j in [0,1]:
        y=Y+j*(L+gap)
        for i in range(16):
            z=Z+(16*j+i+1)*step
            if i+j:profile.append((y+i*run,z-step))
            profile.append((y+i*run,z))
    profile.extend([(-13.909,H),(-13.909,-.123)])
    q.panel([(-1-W,y,z) for y,z in profile],(W*2,0,0),'dressed')
    for j in [0,1]:
        y=Y+j*(L+gap)
        for i in range(16):
            z=Z+(16*j+i+1)*step
            p.box(-1,y+i*run-.016,z-.034,2*W-.02,.041,.032,'tile')
    for j,s in enumerate([-1,1]):
        # One continuous inclined planter on each side. Coping, recess, soil and retaining wall have different levels.
        def at(y):return .456+(y-Y)*.333
        def ribbon(obj,x,dx,lo,hi,m,y=Y,end=T+.08):
            obj.panel([(-1+x*s,y,lo(y)),(-1+x*s,end,lo(end)),(-1+x*s,end,hi(end)),(-1+x*s,y,hi(y))],(dx*s,0,0),m)
        ribbon(wing,W,.298,lambda y:-.122,lambda y:at(y)+.157,'stone')
        ribbon(wing,W+2.15,.269,lambda y:-.123,lambda y:at(y)+.199,'stone')
        ribbon(bed,W+.298,1.852,lambda y:-.116,at,'soil')
        for x in [W+.146,W+2.289]:
            ribbon(bed,x-.18,.36,lambda y:at(y)+.137,lambda y:at(y)+.245,'paving')
        bed.box(-1+s*8.04,Y+.075,-.121,2.44,.22,.804,'stone')
        bed.box(-1+s*8.039,Y+.076,.674,2.45,.29,.085,'paving')
        # Thin tubular rail with a short mid-height return.
        for u in np.linspace(Y+.12,T,10):
            p.round(-1+s*6.957,u,at(u)+.209,.032,.593,'rail',n=8)
        for h in [.496,.794]:
            p.line((-1+s*6.957,Y+.055,at(Y+.055)+h),(-1+s*6.957,T,at(T)+h),.035,'rail')
        for i in range(14):
            o=S.objects['MET · 花池绿植'+(''if i+14*j==0 else f'.{i+14*j:03d}')]
            o['dualFormerXYZ']=list(o.location)
            if i<=7:
                x=8.046+.415*(1 if i%2 else -1);y=Y+.68+.804*(i//2)
                o.scale.x*=1.17;o.scale.y*=1.16
            elif i==8:x=8.046;y=Y+3.53
            else:x=8.046;y=Y+4.14+(i-9)*1.722
            o.location=site.point(-1+s*x,y,at(y)-.121)
            mark(o,site.key,site.ref,False)
    q.create(site,replace='E5 · 南阶 · 栅顶门扇扶手')
    p.create(site,'气象楼 · 南阶踏鼻与扶手',False)
    bed.create(site,replace='MET · 南阶双侧花池')
    wing.create(site,replace='MET · 南阶翼墙填芯')
def portal(site):
    core,shell,d=Parts(),Parts(),Parts()
    # Accessible from either side under the projecting slab. The middle pair of columns stands on the top landing.
    for sign in [-1,1]:
        x=-1+sign*10.04
        core.box(x,-16.96,H-.453,6.43,5.86,.441,'pearl')
        core.box(x,-16.96,H-.012,6.43,5.85,.09,'paving')
        for a in [10.23,11.01,11.92,12.96]:
            d.round(-1+sign*a,-19.865,H+.066,.024,.853,'rail',n=6)
        for h in [.4,.91]:
            d.box(-1+sign*11.295,-19.861,H+h,3.867,.04,.041,'rail')
        d.rail([(-1+sign*13.18,-19.78,H+.067),(-1+sign*13.18,-14.59,H+.067)],.903,1.23,.025,'rail',2)
        core.round(-1+sign*11.965,-19.543,-.071,.327,8.66,'silver',n=20)
        core.round(-1+sign*3.98,-19.543,H,.322,8.59-H,'silver',n=20)
        for x in [3.98,11.965]:
            u=-1+sign*x
            for z in ([.18,1.44,2.82,4.36,5.76,7.16,8.32]if x>10 else [4.36,5.76,7.16,8.32]):
                d.round(u,-19.543,z,.337,.047,'coated',n=20)
            d.round(u,-19.543,8.34,.38,.23,'satin',n=20)
    core.box(-1,-14.45,H,6.94,.46,4.296,'shade')
    d.box(-1,-14.871,H+2.86,7.37,.448,1.06,'ivory')
    for i in range(9):d.box(-4.41+.8525*i,-14.777,H,.065,.212,2.91,'graphite')
    for z in [H+.23,H+2.47]:d.box(-1,-14.784,z,6.876,.207,.06,'rail')
    for x in [-3.43,-1.12,-.88,1.43]:d.round(x,-14.982,H+.96,.028,.736,'satin',n=6)
    shell.box(-1,-17.053,8.782,25.54,6.994,.125,'frost')
    shell.box(-1,-20.545,8.432,25.66,.174,.464,'satin')
    for x in np.linspace(-13.585,11.585,15):shell.box(x,-17.035,8.412,.121,6.99,.374,'frame')
    for y in np.linspace(-20.47,-13.74,5):shell.box(-1,y,8.56,25.32,.141,.217,'rail')
    core.create(site,replace='W478390591 正门 · 台阶与雨棚')
    shell.create(site,replace='MET-01 · 气象楼格栅雨棚、台阶翼墙与球灌木')
    d.create(site,replace='P6 · 气象楼 · 门楣和柱套')
def ball(q,x,y):
    q.round(x,y,.026,.225,.064,'stone',.201,n=14)
    i=len(q.v);n=16
    for a in np.linspace(-pi/2+.339,pi/2-.169,9):
        q.v.extend((x+.243*cos(a)*cos(t),y+.243*cos(a)*sin(t),.316+.243*sin(a))for t in np.arange(n)*2*pi/n)
    for k in range(8):
        for j in range(n):
            a=i+k*n+j;b=i+k*n+(j+1)%n;q.face((a,b,b+n,a+n),'stone')
    q.face(tuple(range(i+8*n,i+9*n)),'stone')
def grounds(site):
    q,d=Parts(),Parts()
    for x in [-8.17,-6.64,-4.39,-2.21,0,2.29,4.21,5.81,7.96]:
        ball(q,x-1,-50.22)
    q.create(site,replace='MET-02 · 门前车道收口与四枚石球').name='MET-02 · 门前收口与九枚石球'
    for j,s in enumerate([-1,1]):
        x=-1+10.24*s
        q=Parts()
        q.round(x,-50.38,-.059,.085,6.592,'graphite',.053,10)
        path=[(x,-50.38,6.48),(x-.25*s,-50.38,7.15),(x-.65*s,-50.38,7.56),(x-1.03*s,-50.38,7.827),(x-1.38*s,-50.38,7.99)]
        for a,c in seg(path):q.line(a,c,.042,'graphite')
        q.beam(path[-1],(x-1.88*s,-50.38,8.222),.151,'graphite')
        q.round(x,-50.38,-.04,.148,.46,'graphite')
        d.join(q)
        for row in range(2):
            for i in range(12):
                x=16.13+i*.983+.29*row
                y=-37.92+3.376*row
                if i+row==9:continue
                for tier in 'BMF':
                    place(site,'V9 V9.'+tier+' cycle-'+str(2 if (i+5*j+row)%12==1 else 0),'D10.'+tier+' 气象楼单车',-1+s*x,y,.025,85+8*sin(i+row),1,tier=='B')
    d.create(site,replace='E5 · 前庭 · 两侧灯杆')
    for k,x,y in [('',-23.76,-49.8),('.001',-32.4,-45.8),('.002',-17.29,-48.96),('.015',22.43,-49.7),('.016',31.6,-48.4),('.017',15.69,-49.25)]:
        o=S.objects['E5 · 植被 european-beech'+k]
        o['dualFormerXYZ']=list(o.location)
        o.location=site.point(x,y,-.049)
        mark(o,site.key,site.ref)

