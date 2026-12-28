from kit import *
from letter import words
def move_border(site):
    # Retain the four original planting sectors and the existing foliage.
    # Warp only their inner radii to the perimeter of the newly registered landing.
    def fit(p):
        x,y,z=p
        r=hypot(x,y)
        if r>=14.99 or r<.05:return p
        d=min(6.475/max(.0001,abs(x/r)),(5.81 if y>0 else 8.685)/max(.0001,abs(y/r)))
        inner=max(d,5.95)
        r2=r+(inner-5.95)*min(1,(15-r)/8.99)
        return (x*r2/r,y*r2/r,z)
    for name in ['E-335 · 雕像广场分区花坛','E5 · 前庭 · 内缘侧石','E5 · 前庭 · 花境近景']:
        o=S.objects[name]
        assert o.data.users==1
        inv=o.matrix_world.inverted()
        for v in o.data.vertices:
            a=site.local(o.matrix_world@v.co)
            u,h,z=fit(a)
            if name.startswith('E-335') and z<.006:z=-.022
            v.co=inv@Vector(site.point(u,h,z))
        o.data.update()
        mark(o,site.key,site.ref)
    for o in S.objects:
        if o.hide_render or not o.name.startswith('E5 · 植被 juniper-shrub'):continue
        x,y,z=site.local(o.location)
        if hypot(x,y)>15.6:continue
        o['dualFormerXYZ']=list(o.location)
        o.location=site.point(*fit((x,y,z)))
        mark(o,site.key,site.ref)
def run(s):
    site=Site('E-334','a52–58 / NXD379 · 涂长望先生雕像',(603.594,106.959),s.angle,-10)
    move_border(site)
    q,d=Parts(),Parts()
    finish_material('obsidian','2b2427',.32,.115)
    finish_material('patina','524739',.57,.56)
    finish_material('dark bronze','42372e',.58,.48)
    # Square apron, three risers. The other edges step back into the existing radial walks.
    for i in range(3):
        q.box(0,-1.44,-.142 if i==0 else .149*i,12.86-i*.62,14.37-i*.662,.291 if i==0 else .149,'tile' if i==0 else 'paving')
    q.box(0,0,.447,1.304,1.215,1.178,'obsidian')
    q.box(0,0,1.621,.872,.817,.153,'dark bronze')
    q.create(site,replace='E-334 · 涂长望先生雕像与方座 · 轮廓示意')
    mesh=np.load(R/'data/reconstruction/dual/monument.npz')
    body=Parts()
    body.v=[(x,y,z+1.771)for x,y,z in mesh['v'].tolist()]
    rng=np.random.default_rng(334)
    for f in mesh['f'].tolist():body.face(f,'dark bronze' if rng.uniform()<.154 else 'patina')
    obj=body.create(site,'涂长望先生 · 风衣与书册')
    for p in obj.data.polygons:p.use_smooth=True
    words(d,'涂长望先生',0,-.612,1.207,.185,.201,'gold',font='STXINGKA.TTF')
    d.create(site,solid=False,replace='楼名 · 涂长望')

