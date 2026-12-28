"""Front flower bands and the curled hedge. Default green season of the film."""
from kit import *
from pool_detail import place
def borders(s):
    # Annuals with overlapping stems and a rim of warm coloured flower heads on the outer arc.
    m=Parts();d=Parts()
    finish_material('marigold','d59732',.847)
    finish_material('ochre','ac612e',.9)
    finish_material('buds','f1c858',.8)
    finish_material('petals','a5334a',.8)
    finish_material('stems','666d2c',.95)
    finish_material('fresh','889239',.95)
    rng=np.random.default_rng(631)
    def florets(x,y,h,red):
        for i in range(11):
            a=rng.uniform(-pi,pi)
            u=x+rng.uniform(-.133,.133);v=y+rng.uniform(-.139,.139)
            z=h+rng.uniform(-.061,.053)
            m.plate([(u-.021,v-.008,.45),(u+.018,v+.011,.45),(u+.035*cos(a),v+.031*sin(a),z)],'stems')
            for j in range(3):
                theta=a+j*2.399
                U,V=cos(theta),sin(theta)
                w=z-.164+.048*j
                m.plate([(u,v,w),(u+.066*U+.034*V,v+.066*V-.034*U,w+.021),
                    (u+.121*U,v+.121*V,w+.048),(u+.066*U-.034*V,v+.066*V+.034*U,w+.021)],'stems' if (i+j)%3 else 'fresh')
            if i%3==2:continue
            r=rng.uniform(.031,.063)
            rim=[(u+cos(a+k*pi/3)*r,v+sin(a+k*pi/3)*r,z+.022*sin(2*k))for k in range(6)]
            for k in range(6):d.plate([rim[k],rim[(k+1)%6],(u,v,z+.043)],'petals' if red else ('buds','marigold','marigold','ochre')[(i+k//3)%4])
    for i in range(4):
        for x,y in arc(0,-1.211,8.392-i*.313,202,338,66-i*2,5.386-i*.317):
            florets(x,y,.713+.019*i,False)
    for x in np.arange(-5.852,5.89,.31):
        for y in [-2.54,-2.86]:florets(x,y,.815,True)
    m.create(s,'D10花带 · 花叶',False)
    o=d.create(s,'东大门 · 花带',False);o.name='D10.M 东大门花序'
    for side in [-1,1]:
        for j in range(5):
            for i in range(6):
                if (j==4 and i in [3,4]):continue
                x=side*(6.159+.851*i);y=-2.183+j*.781
                place(s,'D10 · 铜色叶篱' if j>2 and i<=2 else 'Tevy · hazel-shrub','D10 · 柱间绿篱',x,y,.425,161*i-25*j,[.823,.748,.729+.084*sin(i+j*.5)])
    for i,(x,y)in enumerate(arc(0,-1.41,6.461,203,337,19,2.947)):
        place(s,'Tevy · hazel-shrub','D10 · 花带中层',x,y,.425,i*47,[.938,.723,.346+.052*cos(i)])
def run(s):
    borders(s)
    # Two curls in the central island and the rear diagonal hedge.
    for j in range(2):
        for i,(x,y) in enumerate(arc(-1.22,12.416,6.678-j,15,316,43-6*j,4.972-j)):
            place(s,'Tevy · hazel-shrub','D10 · 门后旋纹',x,y,.133,i*31+j*164,[1.132,1.066,.926+.036*sin(i*1.581)])
    for i in range(14):
        place(s,'Tevy · hazel-shrub','D10 · 门后旋纹',2.96-i*.789,16.153+.635*i,.137,34+i*71,[1.376,1.267,.921+.046*sin(i*2.71)])
    # Pull the old generically scattered trees out of the new lanes and retain their meshes.
    for key,x,y in [('0.030',-31.454,25.455),('0.138',-22.53,-13.07),('0.140',11.882,31.159),
        ('0.141',5.619,38.31),('1.138',20.74,-16.2),('1.140',-28.735,10.812),('1.141',-4.167,43.91)]:
        o=S.objects['Tree '+key]
        o.location=s.point(x,y,-.108)
        mark(o,s.key,s.ref)
    for i,(x,y)in enumerate([(-23.341,6.351),(-26.032,20.781),
        (16.485,19.181),(-.28,36.954)]):
        h=12.31+1.019*cos(i*2.739)
        place(s,'Tevy · plane-tree','D10 · 东门行道',x,y,-.109,i*127.29,[h*.932,h*.932,h],True)

    # Matched avenue on both sides of the central axis in a3–6.
    for j in range(6):
        for side in [-1,1]:
            y=47.61+j*7.16+side*1.62
            if j in (0,4,5):continue
            x=-25.057-.262*(y-41.33)+6.881*side
            if j==1 and side<0 or j==2 and side>0:continue
            h=11.989+1.13*sin(j+side*3.927)
            place(s,'Tevy · plane-tree','D10 · 东门行道',x,y,-.109,j*61+side*53,[h*.873,h*.873,h],True)
    for j,(x,y) in enumerate([(-27.941,28.746),(-31.091,42.043),(-17.917,43.338),(-12.432,37.544),
                                (-7.542,35.621),(-1.746,31.926),(4.141,28.688),(10.231,24.531)]):
        h=12.751+1.471*sin(4.74*j)
        place(s,'Tevy · plane-tree','D10 · 东门行道',x,y,-.112,j*83,[h*.983,h*.983,h],True)
    for j in range(14):
        x,y=-12.241+.744*j,34.411-.483*j
        place(s,'Tevy · hazel-shrub','D10 · 东门道旁',x,y,-.079,j*162,[1.123,1.046,1.237+.269*sin(j)])
    for j in range(8):
        place(s,'D10 · 铜色叶篱','D10 · 东门道旁',-24.256-j*.249,6.211+j*1.783,-.084,j*84,[1.32,1.168,1.622+.137*sin(j*2.31)])
