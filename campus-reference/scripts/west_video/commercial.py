"""Changwang West Street and the west bend, visible at 05:04–05:43."""
from model import *
from street import station
from dining import glazing

color('V bronze','583e3a',.52,.16)
color('V umber','423331',.51,.08)
color('V telecom','215080')
color('V maroon','972c36')
color('V teal','246868')
color('V utility','ddad46')
color('V cherry','8f5142')
color('V slate','596164')
color('V night','2d393f',.28,.32)
color('V shadow','20262b')
def ducts(g,x,d=0):
    for u in (x,x+.64):
        rod(g,'V utility',(u,d+.14,.12),(u,d+.14,8.27),.06,'M')
        rod(g,'V utility',(u,d+.14,8.27),(u,d-.45,8.27),.06,'M')
        for h in (.59,2.81,4.79,7.48):
            g.box('V faded',u,d+.076,h,.162,.184,.036,'F')
def bench(g,x,d,z=.078):
    for u in (x-.78,x+.78):
        for a in (-.216,.216):
            g.box('V seal',u,d+a,z,.061,.061,.412,'M')
        g.box('V ink',u,d,z+.365,.061,.54,.046,'M')
        rod(g,'V ink',(u,d-.22,z+.4),(u,d-.34,z+.82),.026,'M')
    for j in range(6):
        g.box('V cherry',x,d-.226+j*.09,z+.412,1.96,.076,.044,'M')
    for j in range(3):
        g.box('V cherry',x,d-.236-j*.028,z+.532+j*.098,1.96,.038,.086,'M')

def retail(g,x,w,sign,label,door=True,shut=False,tower=False):
    q=g.box
    q('VStone',x,-.141,-.11,w,.36,.25)
    q('VStone',x,-.105,7.37,w,.48,.49)
    q('VStone',x,.091,7.859,w,.197,.204)
    q('V umber',x,.113,8.063,w,.229,.088,'M')
    for s in (-1,1):
        q('VStone',x+s*(w/2-.245),-.085,.14,.49,.458,7.23)
        q('V bronze',x+s*(w/2-.385),.156,.143,.042,.05,7.207,'M')
        q('V slate',x+s*(w/2-.24),.149,.08,.48,.03,.12,'M')
    width=w-.98
    q('V bronze',x,-.021,6.02,width,.156,1.35)
    glazing(g,x,-.182,4.73,width,1.29,3,frame='V umber')
    q('V bronze',x,-.049,3.5,width,.124,1.23)
    q('V umber',x,.006,2.856,width,.209,.644)
    for z in (4.74,6.004,7.33):
        q('V umber',x,-.026,z,width,.238,.047,'M')
    z=.14 if door else .926
    if not door:q('V bronze',x,-.063,.14,width,.242,.786)
    if tower:
        q('V bronze',x,.049,2.123,width,.183,2.53)
        glazing(g,x,-.182,.926,width,1.197,4,frame='V umber')
        return
    if shut:
        q('V slate',x,-.172,z,width,.044,2.856-z)
        for i in range(33):
            q('V seal',x,-.139,z+.081*i,width,.028,.009,'F')
    else:
        glazing(g,x,-.181,z,width,2.856-z,4,door,'V ink')
        for s in [-1,1]:
            q('V umber',x+s*(width/2-.025),-.069,z,.06,.24,2.856-z,'M')
    q(sign,x,.207,2.89,w-.065,.347,.988)
    q('V umber',x,.516,2.833,w-.062,1.12,.107)
    q(sign,x,1.045,2.89,w-.063,.092,.205,'M')
    if label:letters(g,label,x,.403,3.473,w-.52,.49,'V ink' if sign=='V white' else 'V white')
    for s in (-1,1):
        q('V pale',x+s*.97,.72,2.808,.184,.103,.028,'F')

def corner():
    # Preserve the P8 stair and the bespoke W6 south row.
    o=O['CW-N']
    g,L=frame(o,0)
    keep(o,lambda p:p.index!=0)
    q=g.box
    q('VStone',1,-.09,-.119,2,.408,8.147)
    ducts(g,1.13,.12)
    rod(g,'V enamel',(.49,.17,.046),(.49,.17,7.6),.068,'M')
    w=(L-2)/2
    for j in [0,1]:
        x=2+w*(j+.5)
        retail(g,x,w,'V telecom','',j==1,tower=j==0)
        if j==1:
            letters(g,'超 市',x,.413,3.43,2.81,.458)
            for j,m in enumerate(['V utility','V maroon']):
                q(m,x-.04,1.098,2.9+j*.074,w-.14,.018,.073,'M')
    # The front's wide tiled pier in the film holds two service boxes.
    x=2+w
    q('VStone',x,.24,.046,1.84,.19,7.471)
    for u in (x-.391,x+.391):
        q('V slate',u,.38,.687,.524,.175,.713,'M')
        q('V faded',u,.476,.739,.457,.021,.62,'M')
        for k in [0,1,2]:
            q('V seal',u,.491,1.22+k*.035,.33,.015,.012,'F')
    q('V utility',x,.439,4.044,3.36,.15,3.19)
    q('V maroon',x,.527,4.065,3.34,.036,1.204,'M')
    # Avoid transcribing phone numbers or guessing the tenants of unreadable shops.
    for k in range(7):
        q('V cream',x,.551,4.162+k*.154,2.954-(k%3)*.201,.01,.03,'F')
    for k in range(2):
        q('V maroon',x,.541,5.768+k*.277,2.54-.407*k,.06,.158,'M')
    for u in [3.38,5.16,6.94,8.72]:
        rod(g,'V slate',(u,-.24,8.11),(u,-.24,9.24),.031,'M')
        rod(g,'V slate',(u,-.97,8.11),(u,-.24,9.09),.032,'M')
    for z in (8.36,8.92):
        q('V slate',6.05,-.212,z,6.71,.049,.035,'M')
    for i,ch in enumerate('长望西街'):
        letters(g,ch,3.38+1.78*i,-.164,8.83,1.09,1.073,'V white','B')
    bench(g,3.9,1.21);bench(g,6.298,1.21)
    save(g,'CW east')
def endshops():
    o=O['CW-W']
    g,L=frame(o,0)
    keep(o,lambda p:0<p.index<16)
    for i,(paint,text) in enumerate([
        ('V maroon',''),('V yellow',''),('V white','长望西街'),('V maroon','西安面馆'),
        ('V maroon','小马面馆  烤鸭'),('V white','长望西街'),('V telecom','中国电信')]):
        w=L/7
        retail(g,w*(i+.5),w,paint,text,door=i in [2,5,6],shut=i==0)
        x=w*(i+.5)
        if i==5:
            g.box('V maroon',x,.073,2.093,w-1.07,.066,.712,'M')
            letters(g,'长望西街',x,.126,2.574,2.22,.28,'V cream')
            letters(g,'入口    美 食 广 场    入口',x,.126,2.247,w-1.19,.19,'V cream')
        if i==4:
            g.box('V yellow',x,.068,2.011,w-1.06,.078,.758,'M')
            letters(g,'烤 鸭',x,.131,2.41,2.013,.27,'V umber')
        if i in (2,5):
            for z in (2.97,3.789):
                g.box('V bronze',x,.395,z,w-.21,.015,.021,'F')
            for t in (-1,1):
                for j in range(9):
                    g.box('V maroon',x+t*(w/2-.135),.403,3.016+.084*j,.055,.01,.036,'F')
        if i in (2,3,5):
            g.box('V telecom',x+w*.428,.291,1.247,.347,.095,.357,'M')
            for j in range(2):
                g.box('V pale',x+w*.428,.347,1.361+j*.064,.235,.012,.019,'F')
    ducts(g,L-1.06,.14)
    for u in [w*3.91,w*4.01]:
        rod(g,'V enamel',(u,.272,.114),(u,.272,7.74),.069,'M')
    save(g,'CW west')
def northshops():
    g=Front(-957,301,-4.35)
    pitch=102/18
    q=g.box
    for i,m in enumerate(['V telecom','V ink','V cream','V teal','V umber','V maroon','V faded','V cherry',
                         'V maroon','V telecom','V teal','V cream','V ink','V umber','V seal','V umber','V bronze','V maroon']):
        x=pitch*(i+.5)
        for s in [-1,1]:
            q('V umber',x+s*(pitch/2-.49),.333,.091,.041,.035,7.461,'M')
        q('V bronze',x,.361,6.275,pitch-1.14,.112,1.11,'M')
        q('V bronze',x,.356,4.422,pitch-1.146,.096,.365,'M')
        if not (14<=i<=16):
            q(m,x,.581,3.561,pitch-.124,.052,.786,'M')
            q('V umber',x,.78,3.117,pitch-.11,1.346,.122,'M')
            q(m,x,1.42,3.231,pitch-.11,.103,.179,'M')
            for j in range(2):
                q('V pale',x-1.35+j*2.71,.972,3.091,.283,.112,.037,'F')
        if i in (2,4,5,10,11,13):
            q(m,x,.241,2.052,pitch-1.49,.041,.493,'M')
        if i in (4,5,10,13):
            for s in [-1,1]:
                q('V bronze',x+s*1.528,.242,.15,1.28,.033,.72,'M')
        if i in (2,3,5,8,10,11,12,14):
            # 05:11–05:21. Typeset legible text only, without logos or contact details.
            text,paint,ink={
                2:('中国电信','V telecom','V white'),3:('长望西街','V white','V ink'),
                5:('长望西街','V maroon','V white'),8:('长望西街','V maroon','V cream'),
                10:('瑞 幸 咖 啡','V ink','V white'),11:('芒果卡','V white','V ink'),
                12:('700W','V pale','V ink'),14:('dicos','V seal','V white')}[i]
            if i!=8:
                q(paint,x,.403,2.346,pitch-1.07,.125,.764,'M')
                letters(g,text,x,.486,2.69,pitch-1.53,.342,ink)
                if i==10:
                    letters(g,'luckin coffee',x,.485,2.954,2.119,.172,'V pale')
        if i in (2,4,5,7,10,17):
            for side in [-1,1]:
                q('V umber',x+side*.094,.383,.829,.055,.05,.816,'F')
                for z in (.862,1.615):
                    q('V umber',x+side*.094,.301,z,.061,.219,.045,'F')
    for u in (21.91,57.01):
        rod(g,'V utility',(u,.497,.15),(u,.497,8.14),.05,'M')
    save(g,'CW shop trim',False)
corner()
endshops()
northshops()
# 05:30 brown enclosure and rust-coloured WC. Keep the existing plan.
g=Front(-948.8,294.8,-96.77,1)
for u in (11.56,16,20.44,24.76):
    g.box('V umber',u,4.282,-.018,.153,.202,2.342)
for i in range(19):
    g.box('V bronze',18.16,4.301,-.018+.126*i,13.2,.135,.115)
g.box('V umber',18.16,4.286,2.347,13.32,.202,.067)
for i in range(25):
    g.box('V cherry',24.892+.249*i,4.57,.092,.235,.054,3.13,'M')
for i in (26.6,29.5):
    # Static wayfinding pictograms
    rod(g,'V white',(i-1.12,4.451,1.91),(i-1.12,4.403,1.91),.082,'M',12,True)
    for j in [-1,1]:
        rod(g,'V white',(i-1.12,4.423,1.75),(i-1.12+j*.147,4.423,1.534),.027,'M')
        rod(g,'V white',(i-1.12,4.423,1.489),(i-1.12+j*.067,4.423,1.263),.028,'M')
    g.box('V white',i-1.12,4.423,1.477,.133,.034,.291,'M')
save(g,'WC screen')
# 05:39 west terrace, flat-headed lamps and exercise rails.
g=station('turn',0)
for x in (12.5,27.32):
    g.box('V slate',x,3.64,-.081,.226,.191,3.865)
    g.box('V slate',x,3.242,3.756,.22,1.04,.128)
    g.box('V white',x,3.083,3.728,.13,.598,.031,'M')
for x,n in ((14.43,4),(21.86,2)):
    for j in range(n+1):
        z=2.61+j*.135
        rod(g,'V maroon',(x+1.638*j,7.32,.757),(x+1.638*j,7.32,z),.052)
        if j:rod(g,'V utility',(x+1.638*(j-1),7.32,z-.168),(x+1.638*j,7.32,z-.168),.027)
save(g,'west terrace')

