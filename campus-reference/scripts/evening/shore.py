"""Gallery projecting terrace and the low shade structure across the lake (views 20–22)."""
from swan import *
def balcony():
    hall=S.objects['JS-W · 见山园西侧临水馆']
    site=Site('E12-JS',s.ref,hall.location.xy,degrees(hall.rotation_euler.z))
    q=E();detail=E();glass=E()
    # Deep southern end bay with a wider recessed floor-to-head corner window.
    q.box(-6.412,-29.948,.311,8.332,.299,.664,'paving')
    q.box(-6.412,-29.945,5.813,8.332,.287,.245,'porcelain')
    q.box(-9.873,-29.966,.958,1.364,.282,4.871,'porcelain')
    q.box(-2.621,-29.966,.958,.749,.282,4.871,'porcelain')
    q.box(-6.088,-29.97,.953,6.235,.075,4.887,'lin slate')
    for x in np.linspace(-9.205,-2.976,6):detail.box(x,-30.031,.952,.063,.081,4.887,'graphite')
    for h in [.952,3.365,5.762]:detail.box(-6.089,-30.035,h,6.311,.087,.068,'graphite')
    # Terrace extends over the transition from grass to the retained water edge.
    x,y=-12.655,-19.672
    q.box(x,y,1.597,4.363,5.699,.274,'stone')
    q.box(x,y,1.871,4.36,5.697,.067,'paving')
    for v in [-21.752,-17.602]:
        q.box(-13.498,v,-.816,.296,.296,2.415,'graphite')
        q.box(-13.498,v,-.423,.413,.42,.496,'stone')
        q.box(x,v,1.441,4.344,.266,.161,'coated')
    for a,b in seg([(-10.66,-22.422),(-14.741,-22.422),(-14.741,-16.912),(-10.66,-16.912)]):
        rail(detail,glass,[Vector((*pt,1.938))for pt in np.linspace(a,b,round(dist(a,b)/1.39)+1)])
    # Tall, close-set windows, dark mullions and a shallow canopy at the side door.
    q.box(-10.71,-19.72,1.942,.109,3.71,2.778,'lin slate')
    for v in np.linspace(-21.538,-17.89,5):detail.box(-10.802,v,1.947,.092,.073,2.77,'graphite')
    q.box(-11.54,-19.685,4.736,2.125,4.132,.139,'satin')
    for v in [-21.56,-19.685,-17.81]:
        detail.line((-12.495,v,4.88),(-10.53,v,5.629),.014,'rail',6)
    q.add(site,'见山园 · 西向挑台与折角窗',True,3.2)
    detail.add(site,'见山园 · 挑台栏杆与侧门雨棚',False)
    glass.add(site,'见山园 · 挑台玻璃护板',True)
def shade():
    # Fit to the nearest existing landing opposite the steps. Exact berth unknown.
    site=Site('E12-SHADE',s.ref,(-577.3335,-317.48),-70.62068)
    q=E();fine=E()
    for x in (-3.967,0,3.967):
        for y in (-1.641,1.641):
            q.box(x,y,.061,.137,.137,2.689,'bronze')
            q.box(x,y,.062,.205,.205,.219,'graphite')
            fine.beam((x,y,2.139),(x,y*.635,2.691),.073,'bronze')
        q.box(x,0,2.634,.153,3.967,.156,'bronze')
    for y in (-1.751,1.751):q.box(0,y,2.787,9.244,.14,.206,'bronze')
    q.box(0,0,2.956,9.374,4.031,.074,'coated')
    for x in np.arange(-4.47,4.5,.325):fine.box(x,0,2.86,.068,4.141,.094,'bronze')
    for y in [-1.97,1.97]:
        q.box(0,y,2.899,9.438,.075,.141,'graphite')
    q.add(site,'临江楼 · 木台廊架',True)
    fine.add(site,'临江楼 · 廊架桁条',False)
def run():
    balcony();shade()
