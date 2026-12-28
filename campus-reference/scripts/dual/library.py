"""Library, A136–142 and the older campus photograph film40.
Preserve the ding, plaque, named entrances, promenade and all existing materials."""
from kit import *
from pool_detail import place
from letter import words
from lib_roof import roof
from lib_stone import facade,hall
def base(s):
    # Child meshes carried the user-set 1.44 m a second time.
    for name in ['W862952701 东翼0','W862952701 中央阅览厅0','W862952701 西翼0 · 分层',
                 'W862952701 东翼0 · 分层','W862952701 中央阅览厅0 · 分层']:
        o=S.objects[name]
        assert abs(o.matrix_world.translation.z-2.88)<.002
        o['dualFormerXYZ']=list(o.location)
        mat=o.matrix_world.copy()
        mat.translation.z=1.44
        mat[2][2]=min(1.0,26.623/max(v.co.z for v in o.data.vertices))
        o.matrix_world=mat
        o['dualOriginalZ']=2.88
        mark(o,s.key,s.ref)
        if '中央阅览厅0 · 分层' in name:
            # The old continuous strips would show through the new divided glass wall.
            bm=bmesh.new();bm.from_mesh(o.data)
            remove=[f for f in bm.faces if f.calc_center_median().y<-19.822]
            bmesh.ops.delete(bm,geom=remove,context='FACES')
            bm.to_mesh(o.data);bm.free()
    bpy.context.view_layer.update()
    assert all(abs(S.objects[k].matrix_world.translation.z-1.44)<.002 for k in ['W862952701 东翼0','W862952701 中央阅览厅0'])
    # Stop the inherited plaza bands exactly at the first riser.
    o=S.objects['LIB-01 · 南广场嵌带铺装']
    bm=bmesh.new();bm.from_mesh(o.data)
    side=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=(0,-35.86,0),plane_no=(0,1,0),clear_outer=True,dist=.000001)
    bm.to_mesh(o.data);bm.free()
    mark(o,s.key,s.ref)
    base=S.objects['图书馆 · 高台基座']
    mesh=base.data
    mesh.materials.append(M['dressed'])
    for f in mesh.polygons:
        if f.normal.z>.99 and f.center.y<-20.05 and abs(f.center.x)<16.002:
            f.material_index=len(mesh.materials)-1
    uvmap(mesh)
    mark(base,s.key,s.ref)
def sides(s):
    q=Parts()
    for sign,front in [(-1,-35.189),(1,-35.609)]:
        edge=front-.889
        pts=[(edge-2.88,-.092)]
        for i in range(9):
            y=edge-2.88+.32*i
            if i:pts.append((y,i*.16))
            pts.append((y,(i+1)*.16))
        pts.extend([(front-.338,1.44),(front-.338,-.092)])
        q.panel([(sign*24.175,y,z)for y,z in pts],(sign*7.25,0,0),'dressed')
        # The narrower inner shoulder meets the side of the return wall.
        q.prism([(sign*x,y)for x,y in [(24.175,front-.338),(25.62,front-.338),(25.62,-27.006),(24.175,-27.328)]],-.115,1.555,'dressed')
    q.create(s,replace='R7 · 图书馆两翼梯级')
def porch(s):
    q,d=Parts(),Parts()
    # Nine separate risers and two uninterrupted routes around the urn bases.
    path=[(-35.86,-.105)]
    for j in range(9):
        y=-35.86+.356*j
        h=.16*(j+1)
        if j:path.append((y,h-.16))
        path.append((y,h))
        d.box(0,y-.004,h-.036,31.979,.011,.017,'seam')
        for k in range(-12,13):
            d.box(k*1.21,y+.177,h,.009,.352,.002,'warm')
    path.extend([(-26,1.44),(-26,-.104)])
    q.panel([(-16,y,z)for y,z in path],(32,0,0),'dressed')
    for sign in [-1,1]:
        q.prism([(sign*x,y)for x,y in [(16,-32.656),(20.819,-28.229),(25.55,-26.958),(25.55,-20.296),(16,-20.296)]],-.121,1.561,'dressed')
        q.panel([(sign*16,y,z)for y,z in [(-35.861,-.12),(-35.861,.23),(-32.661,1.526),(-26.193,1.526),(-26.193,-.124)]],(.216*sign,0,0),'pearl')
        q.box(7.381*sign,-33.91,.124,1.749,2.439,1.391,'dressed')
        q.box(7.381*sign,-33.91,1.504,1.805,2.463,.136,'pearl')
        q.box(7.381*sign,-33.82,1.637,1.656,1.592,.147,'tile')
    q.create(s,replace='图书馆 · 南入口平台与台阶')
    d.create(s,'图书馆 · 南入口踏面切缝',False)
def pots(s):
    q,d=Parts(),Parts()
    for sign in [-1,1]:
        x=7.381*sign;y=-33.732
        q.round(x,y,1.783,.703,.136,'pearl',.621,24)
        q.round(x,y,1.919,.621,.191,'travertine',.529,24)
        q.round(x,y,2.104,.547,.304,'dressed',1.093,32)
        q.round(x,y,2.404,1.079,.482,'travertine',1.373,32)
        for u in np.arange(32)*pi/16:
            a=cos(u);b=sin(u)
            q.line((x+a*.611,y+b*.611,2.192),(x+a*1.082,y+b*1.082,2.47),.058,'ivory',5,.108)
            q.line((x+a*1.082,y+b*1.082,2.454),(x+a*1.362,y+b*1.362,2.923),.107,'shell',6,.079)
        q.round(x,y,2.889,1.481,.134,'pearl',1.432,32)
        q.round(x,y,3.021,1.332,.038,'soil',n=24)
        for j in range(3):
            place(s,'Tevy · hazel-shrub','D10 · 图书馆门前钵植',x+.468*cos(j*2.094),y+.468*sin(j*2.094),3.046,60*j,[1.167,1.351,1.39+.154*sin(j)])
        place(s,'Tevy · hazel-shrub','D10 · 图书馆门前钵植',x,y,3.02,95,[1.46,1.41,2.056])
    q.create(s,replace='LIB-02 · 门阶两侧带肋花钵')
def front(s):
    # Small flower strips on both sides of the stair, distinct from the tree ring beyond the square.
    q,d=Parts(),Parts()
    for k in [-1,1]:
        poly=[(k*x,y) for x,y in [(16.286,-33.212),(16.286,-38.093),(22.997,-38.093),(19.551,-35.537)]]
        q.prism(poly,-.073,.338,'curb')
        q.prism([(k*x,y) for x,y in [(16.453,-33.544),(16.453,-37.936),(22.547,-37.936),(19.314,-35.541)]],.266,.056,'soil')
        for j,y in enumerate([-37.466,-36.86,-36.277]):
            for i in range(9-2*j):
                m=['marigold','purple bed','redcloth'][j]
                x=k*(16.911+i*.524)
                for a in range(9):
                    u=x+.22*cos(a*2.398);v=y+.237*sin(a*2.398)
                    z=.473+.043*k*sin(i*1.48+a)
                    d.line((u,v,.307),(u,v,z),.018,'reed',4)
                    for r in [-1,1]:
                        d.plate([(u,v,.408),(u+r*.097,v-.052,.436),(u+r*.207,v,.493),(u+r*.065,v+.05,.443)][::r],'banana')
                    d.round(u,v,z,.05,.07,m,.118,7)
        x=k*18.251
        for n,(u,v)in enumerate([(0,-36.021),(.482,-35.829),(-.439,-35.519),(.747,-36.103)]):
            place(s,'Tevy · hazel-shrub','D10 · 图书馆阶侧植栽',x+u,v,.279,39*n,[1.271,1.312,1.484+.577*cos(n)])
        for i in range(5):
            place(s,'Tevy · hazel-shrub','D10 · 图书馆门廊侧植栽',k*(19.108+i*.804),-30.517+.342*i,-.01,i*41,[1.684,1.889,2.641+.363*cos(i)])
        for u,v,h in [(22.51,-29.88,6.573),(22.989,-31.441,5.118),(18.513,-40.451,4.773),(21.478,-43.536,4.398)]:
            place(s,'Tevy · european-beech','D10 · 图书馆门前侧树',k*u,v,.008,47*u,[3.548,3.759,h])
        x=k*18.29
        q.round(x,-39.179,0,.079,3.009,'coated',.052,8)
        for j in [-1,1]:
            d.beam((x,-39.179,2.844),(x+.611*j,-39.179,3.027),.059,'coated')
            d.round(x+.611*j,-39.179,3.029,.181,.281,'ivory',.266,10)
            d.round(x+.611*j,-39.179,3.308,.302,.127,'graphite',.052,10)
    q.create(s,replace='LIB-04 · 入口绿池及双头庭灯')
    d.create(s,'图书馆 · 阶前花带及双头灯罩',False)
def title(s):
    # Preserve the named object and use the new ledge height when centring the three characters.
    q=Parts()
    for i,c in enumerate('图书馆'):
        words(q,c,(i-1)*3.492,0,0,2.211,3.392,'gold',font='STXINGKA.TTF')
        for j in [-1,1]:
            q.box((i-1)*3.492+j*.483,.181,-1.186,.083,.094,1.781,'coated')
    sign=Site(s.key,s.ref,s.point(0,-22.687)[:2],s.angle,17.728)
    label=q.create(sign,solid=False,replace='楼名 · 图书馆')
    label['dualFormerZ']=19.5
def run():
    s=Site('W862952701','a135.7–142.9 / 校方 film40 / 全景 nxd394')
    for n,t in [('lib slate','39454f'),('lib dark','252e37'),('lib curtains','515958'),('lib attic','577281')]:
        finish_material(n,t,.242,.234)
    finish_material('marigold','c8923a')
    finish_material('purple bed','925367')
    base(s)
    roof(s)
    facade(s)
    hall(s)
    title(s)
    porch(s)
    sides(s)
    pots(s)
    front(s)

