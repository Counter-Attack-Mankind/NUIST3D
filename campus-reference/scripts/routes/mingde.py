"""Mingde south elevation at B134–153. Keep the existing round stair and north wing."""
from model import *
from letter import words
from binjiang import glaze
k='W862952692'
s=Site(k,'B134–153 明德楼南入口、侧扇及站台，保留原屋顶与东楼梯')
def prepare():
    o=OLD[k]
    bm=bmesh.new();bm.from_mesh(o.data)
    # Retire two stacked proxy window rows and the projecting vestibule, not the original building.
    vertices=[v for v in bm.verts if s.local(o.matrix_world@v.co)[1]<-26.266 and .008<v.co.z<7.59]
    pool=set(vertices)
    # Never cut across connected masonry or stair meshes.
    while True:
        keep={v for v in pool if any(e.other_vert(v)not in pool for e in v.link_edges)}
        if not keep:break
        pool-=keep
    print('Replaced south elevation components',len(pool))
    assert 900<len(pool)<1500
    bmesh.ops.delete(bm,geom=list(pool),context='VERTS')
    bm.to_mesh(o.data);bm.free();o.data.update()
    assert not o.data.validate()
    log(o,s,'入口退进，还原浅色墙、拆原南立面重复窗与门厅')
def run():
    prepare()
    p=Shape();d=Shape();f=Shape()
    # East exterior stair is at x=25.62 m. Leave its edge clear.
    l=-25.6;r=23.36;x=-3.82;w=14.98
    for a,b in [(l,x-w/2),(x+w/2,r)]:
        p.box((a+b)/2,-26.768,.043,b-a,1.011,4.19,'plaster')
        n=round((b-a)/3.72);pitch=(b-a)/n
        for j in range(n):
            u=a+(j+.5)*pitch
            glaze(d,f,u,-27.257,1.096,pitch*.629,2.03,3,'frost',.056,.64)
            f.box(u,-27.345,1.029,pitch*.629+.184,.235,.08,'curb')
    p.box((l+r)/2,-26.781,4.231,r-l,1.034,3.404,'plaster')
    for j in range(13):
        u=l+(r-l)*(j+.5)/13.
        glaze(d,f,u,-27.29,4.926,2.54,2.04,3,'frost',.055,.674)
        f.box(u,-27.386,4.84,2.81,.246,.094,'curb')
    for z in [3.53,3.636,3.738,7.621]:d.box((l+r)/2,-27.302,z,r-l,.114,.061,'chalk')
    # Six risers, a shallow landing, a real canopy soffit and five pairs of glazed doors.
    p.box(x,-26.62,.011,w,1.268,.856,'paving')
    for j in range(6):
        y=-27.25-(j+.5)*.303
        p.box(x,y,-.046,w,.304,.079+(6-j)*.139,'paving')
        f.box(x,y-.141,.021+(6-j)*.139,w,.046,.015,'basalt')
    for i in range(5):
        u=x+(i-2)*2.846
        p.box(u,-26.367,.866,2.852,.121,3.368,'pane')
        d.box(u,-26.473,.865,.115,.138,2.67,'coated')
        for sign in [-1,1]:
            d.box(u+1.352*sign,-26.463,.868,.145,.197,3.375,'bronze')
            f.box(u+.161*sign,-26.578,1.581,.037,.041,.774,'silver')
            f.box(u+.161*sign,-26.53,1.581,.034,.089,.041,'rail')
            f.box(u+.161*sign,-26.53,2.307,.034,.089,.041,'rail')
        d.box(u,-26.462,3.292,2.806,.14,.114,'bronze')
        d.box(u,-26.461,.902,2.806,.134,.107,'coated')
        f.round(u,-27.235,4.186,.158,.054,'graphite',n=12)
    p.box(x,-27.379,4.225,w+.44,.356,.548,'warm')
    p.box(x,-27.322,4.158,w+.43,.433,.088,'chalk')
    # Pillars with a tiled lower dado. A single end handrail in B146.
    for sign in [-1,1]:
        u=x+sign*(.5*w-.193)
        p.box(u,-26.877,.841,.398,1.029,3.411,'warm')
        p.box(u,-26.898,.85,.453,1.088,.822,'block')
        for i in range(3):
            y=-27.27-.856*i;z=.795-.385*i
            d.round(u,y,z,.031,.971,'rail',n=8)
        d.line((u,-27.266,1.756),(u,-28.999,.984),.043,'silver')
    words(d,'明德楼',x,-27.58,4.503,.474,1.55,'gold',font='simkai.ttf')
    p.part(s,'明德楼 · 南门与六级踏步')
    d.part(s,'明德楼 · 铭牌、铝框及扶手',False)
    f.part(s,'R11.M 明德楼 · 窗槛与门扇',False)
