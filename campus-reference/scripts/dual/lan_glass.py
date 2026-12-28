"""Lanjiang, the two double-skin end bays and the projecting north hall."""
from kit import *
from letter import words
def windows(q,d,L,count,levels=5,heavy=False,x0=0,seed=1,h0=.941):
    dx=L/count
    q.box(x0+L/2,-.15,.001,L,.334,levels*4.01+.785,'lin stone')
    for j in range(count):
        x=x0+(j+.5)*dx
        q.box(x,-.239,.384,dx-.023,.404,levels*4.095,'lan wall')
        if j==0:d.box(x0,-.472,.35,.126,.337,levels*4.096,'pearl')
        q.box(x+dx*.5,-.451,.49,.141,.395,levels*4.062,'pearl')
        for k in range(levels):
            z=4.084*k+h0;w=dx*.723
            m=['lin grey','lin slate','lan green','ac tint','lib curtains','ac teal'][(k*5+j//2+seed)%6]
            q.box(x,-.487,z,w,.189,2.456,m)
            for t in [-1,0,1]:
                d.box(x+t*(w/2-.032),-.641,z,.083,.136,2.479,'chalk')
            for h in [0,1.731,2.387]:d.box(x,-.643,z+h,w+.104,.151,.079,'frame')
            q.box(x,-.526,z-.14,w+.322,.472,.186,'pearl')
            if (j+k*3+seed)%11==2:
                d.box(x-.221*w,-.59,z+.189,w*.381,.046,1.455,'lin sky')
            if heavy and k>=1:
                q.box(x,-1.426,z-.782,dx+.111,2.913,.227,'pearl')
                q.box(x+dx*.5,-1.429,z-.753,.214,2.901,4.144,'pearl')
    if heavy:q.box(x0,-1.429,4.117,.212,2.913,16.694,'pearl')
    q.box(x0+L/2,-(.574 if not heavy else 1.42),levels*4.074+.41,L+.141,1.181 if not heavy else 3.041,.439,'pearl')
def top(q,d,L,n,h=21.11):
    q.box(L/2,.114,h,L,.373,3.141,'lan wall')
    dx=L/n
    for i in range(n):
        x=(i+.5)*dx
        mat=['lin slate','lin grey','ac tint','lib curtains'][(i*3+i//4)%4]
        q.box(x,-.139,h+.793,dx-.232,.255,1.966,mat)
        for j in [-1,0,1]:d.box(x+j*(dx-.307)/2,-.303,h+.746,.078,.119,2.073,'frame')
        d.box(x,-.294,h+2.242,dx-.141,.094,.059,'silver')
        if not i%4:
            q.box(x+.197*dx,-.331,h+.106,.374*dx,.213,2.892,'rail')
            for k in range(11):d.box(x+.197*dx,-.463,h+.231+k*.242,.382*dx,.074,.038,'frame')
    q.box(L/2,-.142,h+2.927,L+.141,.934,.432,'graphite')
def tinted(q,d,x,z,w,h,n,rows,face=-.613):
    q.box(x,face+.516,z,w,1.088,h,'lan screen')
    for i in range(n+1):
        u=x+w*(i/n-.5)
        d.box(u,face-.086,z,.067,.158,h,'satin')
        if i<n and i%4==0:
            q.box(u+.5*w/n,face-.059,z,w/n-.051,.046,h,'lan stripe')
    for j in range(rows+1):
        d.box(x,face-.107,z+j*h/rows,w+.129,.174,.074,'satin')
    for j in [-1,1]:
        q.box(x+j*w*.5,face+.417,z,.173,1.266,h,'graphite')
        for k in range(rows):
            d.box(x+j*w*.5,face+.449,z+k*h/rows,.242,1.272,.053,'frame')
    for i,k in [(2,3),(5,6)]:
        if i>=n or k>=rows:continue
        u=x+w*(i/n-.5);v=z+h*k/rows
        d.panel([(u,face-.413,v),(u+w/n,face-.413,v),(u+w/n,face-.133,v+h/rows),(u,face-.133,v+h/rows)],(0,-.039,0),'lin sky')
def wall(q,d,a,b,style):
    l=dist(a,b)
    u,v=Parts(),Parts()
    if style=='end':
        # Looking from Yuejiang. Recess behind the sign and stair.
        windows(u,v,l*.344,7,5,x0=3.277)
        windows(u,v,l*.312,7,5,x0=l*.62,seed=3)
        top(u,v,l,16)
        c=l*.541
        u.box(c,-.118,0,12.981,.316,20.885,'pearl')
        tinted(u,v,c,4.785,8.849,15.474,4,7,-1.532)
        u.box(c-5.638,-1.047,.59,2.761,2.494,20.418,'pearl')
        u.box(c+5.174,-.807,.571,1.285,1.836,20.688,'pearl')
        for j,char in enumerate('揽江楼'):
            words(v,char,c-5.637,-2.315,18.973-j*2.588,1.965,1.967,'gold',font='STXINGKA.TTF')
        # Projecting translucent glass canopy, three suspension rods.
        u.box(c,-2.283,8.312,10.514,5.28,.215,'lin sky')
        for i in range(6):
            x=c+(i-2.5)*1.957
            v.box(x,-2.731,8.534,.073,4.553,.107,'rail')
            if i%2:v.line((x,-.975,10.379),(x,-4.876,8.526),.042,'rail',7)
        for i in range(7):
            v.box(c+(i-3)*1.265,-1.814,4.695,.111,.173,3.654,'silver')
        for side in [0,l]:
            u.box(side,-.194,.052,.545,1.19,24.544,'pearl')
            u.box(side+.368,-.337,.048,.144,1.601,24.519,'graphite')
    elif style=='street':
        top(u,v,l,36)
        # Outer glass screens separated by two bays with deep vertical sunscreens.
        for x,w in [(12.908,19.322),(l-13.684,19.233)]:
            tinted(u,v,x,3.354,w,13.298,9,8,-1.689)
            u.box(x,-.811,3.06,w+.154,2.129,.322,'chalk')
            u.box(x,-.87,16.659,w+.241,2.105,.28,'pearl')
            u.box(x,-.731,20.438,w+.532,2.122,.674,'pearl')
            for j in [-1,1]:u.box(x+w*.493*j,-.743,0,.897,2.189,3.116,'pearl')
            for j in [-1,0,1]:u.box(x+w*.402*j,-.734,16.93,.593,2.132,3.559,'pearl')
        windows(u,v,25.757,9,5,True,23.483)
        windows(u,v,25.981,9,5,True,l-49.612,4)
        c=l*.502
        u.box(c,-.242,0,17.122,.662,21.096,'pearl')
        tinted(u,v,c,4.191,12.682,15.635,6,8,-1.014)
        u.box(c-8.12,-.431,3.88,2.971,1.535,17.192,'pearl')
        for j,char in enumerate('揽江楼'):
            words(v,char,c-8.1,-1.226,18.782-j*2.094,1.374,1.672,'gold',font='STXINGKA.TTF')
        u.box(c,-2.669,8.475,13.351,5.714,.285,'lin sky')
        for k in [-2,-1,0,1,2]:v.box(c+2.609*k,-2.893,8.729,.129,5.559,.094,'frame')
        for x in [1.456,l-1.531]:
            u.box(x,-.691,0,2.962,1.463,24.503,'pearl')
            u.box(x,-1.446,0,.443,.235,24.618,'graphite')
    else:
        top(u,v,l,max(4,round(l/3.392)))
        if style=='south':
            windows(u,v,l*.346,6,5,x0=0)
            windows(u,v,l*.341,6,5,x0=l*.659)
            tinted(u,v,l*.495,11.578,l*.282,8.872,5,4,-.567)
        else:windows(u,v,l,max(4,round(l/3.17)),seed=2)
    a0=degrees(atan2(b[1]-a[1],b[0]-a[0]))
    q.join(u,*a,0,a0);d.join(v,*a,0,a0)
