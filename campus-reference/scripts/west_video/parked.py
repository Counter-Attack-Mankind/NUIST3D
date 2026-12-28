"""Street bicycles and scooters. Original metric silhouettes, instanced by model and detail level."""
from model import *
from street import station
from collections import Counter
color('V cycle','2482ae',.36,.29)
color('V moped','3599b7',.27,.24)
color('V rubber','232427',.87)
color('V saddle','3b393b',.63)
color('V rim','bfc4ca',.36,.6)
color('V brake','b52b2b',.34)
def tire(g,x,r,w,a,b):
    def pt(theta,s):
        return x+cos(theta)*s[0],s[1],r+sin(theta)*s[0]
    for j in range(24):
        l,h=tau*j/24,tau*(j+1)/24
        g.face('V rubber',[pt(l,a),pt(l,b),pt(h,b),pt(h,a)])
def wheel(g,x,r,w,motor,front):
    section=[(r-1.6*w,-.75*w),(r-.45*w,-w),(r,0),(r-.45*w,w),(r-1.6*w,.75*w)]
    for a,b in zip(section,section[1:]+section[:1]):tire(g,x,r,w,a,b)
    def spoke(a,rad,d):return x+rad*cos(a),d,r+rad*sin(a)
    h=.119 if motor else .046
    rod(g,'V saddle',(x,-w-.018,r),(x,w+.018,r),h,'M',14,True)
    for j in range(16):
        a=tau*j/16;b=tau*(j+1)/16
        rad=r-1.61*w
        rod(g,'V rim',spoke(a,rad,0),spoke(b,rad,0),.016,'M',5)
        if not motor:
            rod(g,'V rim',spoke(a,rad,0),spoke(a+.074,0,(-1)**j*.029),.0035,'F',3)
        elif j%2==0:
            rod(g,'V slate',spoke(a,rad,0),spoke(a,0,0),.018,'F',4)
    for j in range(11):
        a=.162*pi+.219*j+(.43 if front else -.19)
        l,r1=a,a+.219
        g.face('V rim' if not motor else 'V saddle',
           [spoke(v,r+.028,d*(w+.015)) for v,d in [(l,-1),(l,1),(r1,1),(r1,-1)]],'M')

def shell(g,m,stations,tier='B'):
    rings=[]
    for x,z,y,h in stations:
        rings.append([(x,y*cos(tau*i/10),z+h*sin(tau*i/10)) for i in range(10)])
    for a,b in zip(rings,rings[1:]):
        for j in range(10):g.face(m,[a[j-1],a[j],b[j],b[j-1]],tier)
    g.face(m,rings[0][::-1],tier);g.face(m,rings[-1],tier)
def handlebars(g,u,z,m):
    rod(g,m,(u,0,z-.23),(u,0,z),.035,'M')
    for k in (-1,1):
        rod(g,'V saddle',(u,0,z),(u-.057,.198*k,z+.035),.019)
        rod(g,'V rubber',(u-.057,.198*k,z+.035),(u-.09,.316*k,z+.038),.027,'B',7,True)
        rod(g,'V rim',(u-.017,.185*k,z+.026),(u-.018,.287*k,z-.015),.009,'F',4)
        rod(g,'V rubber',(u-.017,.185*k,z+.026),(u+.093,.058*k,z-.32),.007,'F',4)
def bicycle():
    g=Front(0,0,0,1);m='V cycle'
    for x in [-.534,.534]:wheel(g,x,.339,.028,False,x>0)
    for s in (-1,1):
        for a,b in [((-.534,s*.068,.339),(-.065,s*.027,.339)),((-.534,s*.068,.339),(-.24,s*.017,.794)),
                    ((.534,s*.058,.339),(.439,s*.036,.724))]:rod(g,m,a,b,.021)
        rod(g,'V saddle',(-.06,0,.323),(-.06+s*.166,s*.082,.32),.018,'M')
        g.box('V saddle',-.06+s*.166,s*.131,.306,.078,.099,.021,'M')
    rod(g,m,(-.065,0,.328),(-.237,0,.873),.039)
    rod(g,m,(-.065,0,.332),(.44,0,.748),.054)
    rod(g,m,(.427,0,.71),(.372,0,1.016),.033)
    rod(g,'V rim',(-.225,0,.792),(-.268,0,.937),.026,'M')
    shell(g,'V rubber',[(-.373,.928,.076,.029),(-.29,.924,.094,.043),(-.149,.934,.029,.022)])
    g.box('V saddle',-.301,-.081,.308,.566,.038,.088,'M')
    g.box('V brake',-.793,0,.594,.035,.058,.044,'M')
    handlebars(g,.368,1.043,m)
    # Open wire basket with a solid mounting plate.
    g.box('V saddle',.629,0,.718,.31,.321,.023,'M')
    for s in (-1,1):
        g.box('V saddle',.629,s*.183,.962,.356,.02,.021,'M')
        g.box('V saddle',.629+s*.178,0,.962,.019,.376,.021,'M')
        for k in range(-3,4):
            rod(g,'V saddle',(.63+.05*k,s*.16,.724),(.63+.057*k,s*.18,.97),.007,'F',4)
            rod(g,'V saddle',(.63+s*.149,.05*k,.724),(.63+s*.176,.059*k,.97),.007,'F',4)
    return g
def moped(m):
    g=Front(0,0,0,1)
    for x in [-.548,.548]:wheel(g,x,.239,.052,True,x>0)
    for s in (-1,1):
        rod(g,'V saddle',(.558,s*.082,.23),(.41,s*.098,.674),.034)
        rod(g,'V rim',(-.558,s*.084,.23),(-.357,s*.098,.532),.043,'M')
        rod(g,'V saddle',(-.283,s*.092,.23),(-.436,s*.181,.019),.016,'M')
    g.box('V rubber',0,0,.179,.907,.37,.092)
    g.box(m,0,0,.191,.894,.379,.039,'M')
    shell(g,m,[(-.811,.555,.081,.064),(-.718,.581,.196,.112),(-.359,.52,.216,.167),(-.122,.415,.168,.233),(-.063,.359,.154,.161)])
    shell(g,'V saddle',[(-.676,.732,.14,.045),(-.551,.726,.185,.071),(-.186,.712,.166,.069),(-.109,.701,.123,.038)])
    shell(g,m,[(.242,.266,.152,.037),(.31,.512,.176,.266),(.412,.594,.21,.263),(.49,.702,.166,.151),(.55,.691,.119,.066)])
    shell(g,m,[(.32,.927,.143,.071),(.408,.923,.192,.085),(.534,.918,.132,.056)])
    rod(g,'V pale',(.519,0,.927),(.558,0,.927),.061,'M',14,True)
    handlebars(g,.382,.963,'V saddle')
    g.box('V brake',-.805,0,.533,.05,.161,.082,'M')
    g.box('V rubber',-.809,0,.274,.042,.153,.253,'M')
    for s in (-1,1):
        rod(g,'V seal',(.327,s*.17,.993),(.388,s*.316,1.196),.01,'F')
        rod(g,'V saddle',(.355,s*.317,1.187),(.388,s*.317,1.187),.058,'F',9,True)
    return g
prototypes={}
counts=Counter()
for i,g in enumerate([bicycle(),moped('V moped'),moped('V ink'),moped('V faded')]):
    prototypes[i]=[make('V9.'+tier+' cycle-'+str(i),rr,collision=tier=='B') for tier,rr in g.rows.items()]

def park(ident,f,angle,z):
    for proto in prototypes[ident]:
        o=proto.copy() if counts[ident] else proto
        if counts[ident]:coll.objects.link(o)
        o.location=f.x,f.y,z
        o.rotation_euler.z=atan2(f.s,f.c)+radians(angle)
    counts[ident]+=1
# Replace the ten coarse P8 bicycles, retaining the individually modelled waste bays, stairs and lamps.
lane=Front(-948.8,294.8,-3.98,1)
keep(O['P8 WY lane'],lambda p:not 75<local(lane,*p.center.xy)[0]<85)
# Fixed runs backed by the recording. Gaps at doors and crossing routes are deliberate.
# Columns: road, station, side, pavement z, bicycle/scooter pattern, mean heading offset, spacing.
rows=[
 ('south',54.6,-2.76,.046,'10211',-89,.87),
 ('south',67,-2.79,.046,'0211',-84,.95),('south',90.7,-2.71,.046,'1231120132012',-107,.953),
 ('south',104,-2.76,.046,'2213230211',-79,1.05),('south',115,-2.82,.046,'01',-83,.96),
 ('west',4.1,2.62,.046,'2121',74,1.06),('west',18.71,2.62,.046,'0021',79,1.072),
 ('west',34.6,3.98,.09,'12001',73,.895),
 ('west',37.4,-3.97,.09,'0211',-91,.89),('west',44.3,-4.02,.09,'121',-82,1.02),
 ('west',51,2.62,.046,'0122112311',75,.892),('west',64.2,2.61,.046,'111111111111',82,.835),
 ('west',76.9,2.61,.046,'0100012100',87,.868),('west',87.2,-2.61,.046,'1111',-82,.82),
 ('west',96.4,2.61,.046,'00001',67,.84),('west',123,-2.58,.046,'1112220',-87,.865),
 ('west',139,2.61,.046,'00101',84,.87),('west',155,2.58,.046,'020',75,.89),
 ('food',86.7,10.39,.088,'01000000000000000',84,.884),
 ('north',134.78,4.48,.16,'11001',87,.834),('north',133.91,-4.46,.16,'020112',-79,.893),
 ('north',151,4.51,.16,'012',75,.87),('north',160,-4.46,.16,'3111',-84,.847),
 ('north',178.27,4.58,.16,'00210',74,1.204),('north',183.96,4.49,.16,'2100',85,.963),
 ('north',177.17,-4.66,.16,'021011',-79,.92),('north',184.22,-4.77,.16,'020',-76,1.59),
 ('shop',12,-1.893,.046,'0000011',-78,.89),
 ('shop',53,-1.89,.046,'01102111',-89,.937),
 ('shop',63,-1.843,.046,'1111111',-89,.88),('shop',72,-1.78,.046,'00001111',-82,.882),
 ('shop',80.3,-1.76,.046,'1011201',-75,.941),
 ('shop',96,-1.728,.046,'0000000000000000',66,.857),('shop',156,-2.14,.046,'00',-65,1.733)]
for road,t,d,z,pattern,angle,spacing in rows:
    for i,ident in enumerate(pattern):
        s=t+i*spacing
        arg=s*1.97+d*.211
        f=station(road,s,d+.075*sin(arg))
        park(int(ident),f,angle+5*sin(arg*1.63),z)
print('Shared vehicles',counts)

