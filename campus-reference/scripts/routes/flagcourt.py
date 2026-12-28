"""Binjiang approach: open lawn, roadside trees, solar posts, parking, undercroft."""
from model import *
from binjiang import s
def move_object(k,x,y,z,scale=1):
    o=S.objects[k]
    o['r11FormerXYZ']=list(o.location)
    o.location=s.point(x,y,z)
    o.scale*=scale
    log(o,s,'move')
    return o
def parking():
    for name,x,y,yaw in [
       ('lacquer0',28.73,-71.17,-90),('shell white1',28.74,-78.01,90.5),
       ('pewter0',28.64,-90.77,90),('inkblue0',28.81,-84.16,89.6),
       ('lacquer1',32.96,-43.42,3),('shell white0',33.05,-45.78,-1),
       ('pewter0',33.27,-50.16,.62),('inkblue0',33.11,-52.43,-1)]:
        for solid in [True,False]:
            mesh=bpy.data.meshes['D10 · 停靠轿车'+('' if solid else '细部')+' '+name]
            instance(s,mesh,s.point(x,y,.041),s.angle+yaw,
                     '滨江楼 · 停车'+('' if solid else '细部'),solid=solid)
    # The scooter clusters flank the clear central steps, see R1828/1831.
    for side in [-1,1]:
        for i in range(10):
            u=side*(10.11+.849*i)
            v=-32.64-1.135*(i>5)-.43*cos(i)
            for part in 'BMF':
                mesh=bpy.data.meshes['V9 V9.'+part+' cycle-'+str([1,2,0,1,0][i%5])]
                instance(s,mesh,s.point(u,v,.07),s.angle+87+side*(6*i%19-8),
                         '滨江楼 · 阶旁电车' if part=='B' else '电车细部',solid=part=='B').name='R11.'+part+' 滨江楼阶旁电车'

def fabric():
    # In the original GLB both old colors were exported as (.8, .8, .8).
    o=S.objects['滨江楼南 · 国旗与三级旗台']
    m=o.data
    assert m.users==1
    colors={slot.name:i for i,slot in enumerate(m.materials)}
    cloth=colors['Flag'];star=colors['Star']
    for idx,name,rgb in [(cloth,'旗面','d41b18'),(star,'绣线','ffcf30')]:
        color_mat=bpy.data.materials.new('R11 '+name)
        color_mat.use_nodes=True
        color_mat.diffuse_color=(*color(rgb),1)
        bs=next(n for n in color_mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Base Color'].default_value=color_mat.diffuse_color
        bs.inputs['Roughness'].default_value=.77
        m.materials[idx]=color_mat
    bm=bmesh.new();bm.from_mesh(m)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if f.material_index==cloth])
    edges={e for f in bm.faces if f.material_index in (cloth,star) for e in f.edges}
    bmesh.ops.subdivide_edges(bm,edges=list(edges),cuts=6,use_grid_fill=True)
    for v in {v for f in bm.faces if f.material_index in (cloth,star)for v in f.verts}:
        x,y,z=v.co;u=(x-.10)/4.5
        # Apply the same cloth surface to both embroidered faces.
        wave=.15*sin(3.1*x+.65*z)+.077*sin(5.14*x-.54*z)
        v.co.y+=wave*min(1,u*1.54)+.215*u
        v.co.z+=u*(.083*sin(2.33*x+.21*z)-.59)
        if abs(y+70)>.0225:v.co.y+=copysign(.034,y+70)
    bm.normal_update();bm.to_mesh(m);bm.free()
    m.update()
    assert not m.validate()
    uvmap(m)
    log(o,s,'active flag colours')
def plant():
    # Clear the whole photographed central lawn including old procedural tree rows.
    # Retain hidden proxies in the .blend so their identity and layout can be audited.
    for i in [430,507,538,606,663,672,769,814,826,838,871,919,948,1005,1028,1044,1068,1069,1070,1071,1072]:
        o=hidden(s,f'T{i:04}','升旗草坪留空')
        assert o.get('species_variant')
        o['r11Dormant']='R1826'
    for k,x,y in [(1097,39,-58),(1120,50,-54),(479,-25.2,-30.6),
                  (837,49.9,-41.4),(650,-32.72,-40.6),(444,-37.8,-48.1),
                  (476,39.5,-42.58),(742,-46.6,-49.55),(822,-35,-34)]:
        move_object(f'T{k:04}',x,y,.19,1.12)
    # Reuse the hand-planted asset group on the two verges, not on the ceremonial grass.
    for i,x,y,h in [(91,-29.8,-63.99,11.4),(92,-30,-83.5,10.7),(93,-30.6,-97.7,10.9),
                      (102,-2,-117.8,10.3),(103,8,-117.6,11.04),(104,18,-117.3,10.4),
                      (107,33.82,-67.87,12.5),(108,33.76,-94.31,11.6),(111,-34.44,-54.35,12.6),
                      (110,-43.53,-54.26,13.2),(112,33.8,-84.12,12.5)]:
        o=move_object(f'西苑 · 行道.{i:03}',x,y,.18 if y>-115 else -.03)
        o.scale=(h*1.18,h*1.18,h)
    move_object('西苑 · 灌木.009',29.61,-33.35,.13,.93)
    move_object('西苑 · 灌木.022',35.93,-70.76,.21)
    move_object('西苑 · 林带.004',-39.09,-43.04,.20,1.38)
    # Do not put the old freestanding planter in the new undercroft approach.
    move_object('西苑 · 花坛.017',-35.53,-53.33,.12)
    # Two clipped hedges behind the flag are independently visible from the steps and R1821.
    shrub=bpy.data.meshes['Tevy · hazel-shrub']
    for row,y,scale in [(0,-108.8,1.08),(1,-112.8,1.27)]:
        for i in range(31):
            x=-16.8+1.15*i
            instance(s,shrub,s.point(x,y,.11),s.angle+82.4*i,'滨江楼 · 旗坪矮篱',(1.68,1.62,scale+.051*sin(i)))
    for i in range(9):
        for side in [-1,1]:
            x=side*(28.82+i*1.06)
            instance(s,shrub,s.point(x,-32.2-i*.08,.14),i*50,'滨江楼 · 外墙绿篱',(2.24,2.16,1.86))
    for x,y,h in [(-38.01,-38.3,12.4),(-47,-33.16,11.48),(33.24,-39.17,14.6),(33.59,-75.4,14.83),(33.47,-56.26,14.71),(41.49,-65.6,13.62),
                  (33.91,-104,13.22),(44.98,-53.05,12.55),(48.93,-47.88,11.9)]:
        instance(s,bpy.data.meshes['Tevy · european-beech'],s.point(x,y,.19),31*x,'滨江楼 · 侧园常绿树形参照',(1.14*h,1.14*h,h))
    # Keep turf under the undercroft clear.
    for k in ('turf-17-0','hedge-17-0'):hidden(s,k,'右侧架空通道')
def lamps():
    q=Shape();d=Shape()
    # Slender white swan-neck streetlight and tilted solar heads visible in the front approach.
    for x,y in [(13.50,-64.477),(-13.50,-64.477)]:
        q.round(x,y,.126,.168,.48,'silver',.137,10)
        q.round(x,y,.49,.095,5.37,'silver',.064,10)
        q.round(x,y,5.81,.10,.11,'chalk',n=10)
        q.box(x,y-.106,2.04,.31,.214,.57,'tile')
        p=[(x+i*.1,y,5.05+.46*sin(i*.134)-.012*i) for i in range(21)]
        for a,b in seg(p):d.line(a,b,.036,'silver',6)
        d.line((x,y,4.57),(x+.58,y,5.23),.041,'silver')
        d.line(p[-1],(x+2,y,4.71),.039,'silver')
        d.round(x+2,y,4.61,.31,.215,'rail',.112,10)
        d.round(x+2,y,4.56,.298,.064,'ivory',n=10)
    for x,y in [(21.33,-65),(21.54,-94.87),(-18.6,-65.7),(-18.6,-94.87)]:
        q.round(x,y,.13,.06,4.87,'graphite',.044,8)
        d.beam((x-.96,y,4.55),(x+.96,y,5.42),.081,'graphite',.57)
        d.beam((x-.94,y,4.61),(x+.945,y,5.47),.022,'shade',.53)
        d.box(x-.53,y,4.53,.26,.22,.074,'ivory')
    q.part(s,'滨江楼 · 草坪灯杆')
    d.part(s,'R11.M 滨江楼 · 灯罩和斜板',False)
def run():
    layout(s,'bin-site',targets={'滨江楼 · 入口分缝花岗岩':'West plaza','滨江楼 · 升旗草坪与侧园':'滨江楼南 · 旗台草坪',
                                 '滨江楼 · 停车框与路侧标线':'BIN-A · 滨江楼入口铺地'},
           scales={'滨江楼 · 入口分缝花岗岩':4.28,'滨江楼 · 环坪沥青车道':5.46,'滨江楼 · 升旗草坪与侧园':4.35},
           decor=('滨江楼 · 停车框与路侧标线',))
    for k in ['滨江楼南 · 国旗与三级旗台','R11 · 滨江楼 · 旗台白石望柱和栏板']:
        o=S.objects[k];o.location=s.point(0,3.2,.20)
        log(o,s,'flag lawn')
    fabric()
    plant()
    parking()
    lamps()

