"""A179.4–191.8 plus V9 and the user's photo of the blue stairs.
Retain bridge-side geometry, podium height, field front and independent tower signage."""
from tech_facade import *
import tech_platform
def roof(q,d,x,y,w,n):
    q.box(x,y,24.001,w-.716,26.731,.524,'pearl',)
    q.box(x,y,24.516,w-1.214,26.321,.058,'aggregate')
    # Service stair and two rectangular roof lights visible in the oblique.
    q.box(x-1.921,y+6.562,24.57,8.631,4.757,2.693,'lin stone')
    q.box(x-1.921,y+6.562,27.257,8.942,4.956,.176,'pearl')
    q.box(x-1.85,y+4.131,25.108,5.619,.096,1.534,'lin slate')
    for k in range(4):d.box(x-4.23+1.504*k,y+4.028,25.114,.054,.133,1.535,'satin')
    for j in range(n):
        u=x-1.088+1.391*j
        q.box(u,y-6.025,24.517,1.397,4.333,.317,'joint')
        q.box(u,y-6.025,24.834,1.252,4.135,.112,'lin slate')
        for i in range(4):d.box(u,y-7.524+1.013*i,24.936,1.28,.047,.036,'rail')
    d.rail([(*p,24.579)for p in rect(x,y,w-1.37,26.114)+[rect(x,y,w-1.37,26.114)[0]]],.986,1.7,.027,'rail',3)
def wings(s):
    q=Parts();d=Parts()
    f=[s.local((*p,0))[:2]for p in BUILD[s.key]['footprint']]
    for idx in [5,9]:
        place(q,d,f[idx],f[idx+1],wingface,False,True)
        place(q,d,f[idx+1],f[idx+2],wingface)
        place(q,d,f[idx+2],f[idx+3],wingface,False,True)
        place(q,d,f[idx+3],f[idx+4],inner)
    place(q,d,(-69.547,.303),(-47.41,.31),inner)
    # Raised amber infill just above the western terrace.
    q.box(-58.638,-1.142,5.472,19.138,2.963,6.151,'wood deck')
    for j in range(8):
        x=-67.246+2.446*j
        q.box(x,-2.71,6.183,.499,.179,3.842,'ac tint')
        d.box(x,-2.745,8.197,.532,.129,.074,'satin')
    for x in [-65.74,-56.918,-48.15]:q.box(x,-3.672,5.47,1.234,1.131,6.465,'pearl')
    q.box(-58.287,-2.089,11.522,21.014,4.789,12.463,'lin stone')
    for j in range(10):
        x=-67.148+1.947*j
        for i in [0,1]:window(q,d,x,12.091+i*3.686,1.147,2.674,j+i,-4.511)
    curtain(q,d,-58.094,-4.502,19.994,20.423,2.651,14,1)
    roof(q,d,-35.411,-9.175,23.914,4)
    roof(q,d,12.417,-9.396,22.129,4)
    for x in [-10.719,34.373]:
        for j in range(4):
            a=x+(j-1.5)*1.831
            q.box(a,11.751,24.001,1.396,1.962,1.289,'tile')
            d.round(a,11.75,25.28,.594,.051,'graphite',n=12)
            d.round(a,11.75,25.33,.194,.043,'silver',n=8)
    q.create(s,'临江楼 · 双翼石材洞口和坡岸侧玻璃廊')
    d.create(s,'临江楼 · 中庭、天窗与屋面护栏',False)
def trees(s):
    # Trees formerly inside platform. Keep existing mesh, size, instance identifier and preset.
    for name,x,y in [('T0535',-65.621,-22.139),('T0693',-38.765,-30.421),('T0694',7.372,-32.322),
                      ('T0998',45.112,-45.832),('T1093',-20.344,-30.837),('西苑 · 林带.002',33.051,-39.859)]:
        o=S.objects[name]
        assert o.parent is None
        o['dualFormerXYZ']=list(o.location)
        o.location=s.point(x,y,-.03)
        mark(o,s.key,s.ref)
def run():
    s=Site('W1245445293','a179.4–191.8 / 个人原片“临江楼通向二楼的台阶” / V9 / P8')
    finish_material('lin stone','d0ccca',.786)
    for n,c in [('lin grey','475867'),('lin teal','38596b'),('lin slate','394856'),('lin blue','3d5266')]:
        finish_material(n,c,.235,.327)
    strip_old(s)
    tower(s)
    wings(s)
    tech_platform.deck(s)
    trees(s)
