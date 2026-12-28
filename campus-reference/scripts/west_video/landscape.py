"""Only the hedges, canopies and understory visible in the recording.
Shared project assets (Tevy, Kiln). These are growth-form proxies, not a species survey.
"""
from model import *
from street import station,nearest

def planted(mesh,x,y,z,width,h,angle,label):
    o=bpy.data.objects.new('V9 '+label,mesh)
    coll.objects.link(o)
    lo,hi=o.bound_box[0],o.bound_box[6]
    sx=width/(hi[0]-lo[0])
    o.scale=(sx,sx,h/(hi[2]-lo[2]))
    o.rotation_euler.z=angle
    o.location=(x,y,z-o.scale.z*lo[2])
    o['V9']='recorded verge · form proxy'
    o['collision']=False
    return o
hazel=bpy.data.meshes['Tevy · hazel-shrub']
shrub=bpy.data.meshes['Tevy · juniper-shrub']
beech=bpy.data.meshes['Tevy · european-beech']
plane=bpy.data.meshes['Tevy · plane-tree']
def belt(name,a,b,d,spacing,width,h,z=-.042,mesh=hazel):
    count=max(1,round((b-a)/spacing))
    for j in range(count):
        t=a+(b-a)*(j+.5)/count
        g=station(name,t,d+.082*sin(7.42*t))
        planted(mesh,g.x,g.y,z,width*(1+.045*cos(t*13)),h*(1+.054*cos(t*1.36)),t*2.399,'belt '+name)
# Dense hedge hides the campus wall on the right for nearly the entire ride south.
belt('rim',.38,161.5,-4.31,1.685,3.55,3.22,.012)
belt('rim',8,68,-3.84,2.03,2.13,1.92,.016)
belt('rim',87,149,-3.76,1.85,1.94,1.65,.016)
belt('turn',.52,6.95,6.31,1.47,2.79,1.61)
belt('alley',3.88,6.89,-4.45,1.18,2.17,1.62,.064)
# Isolated round hedges on the lawn edge. Retain the breaks for the covered stores and doors.
for a,b,d,width,height in [
    (181,183.1,5.69,2.19,1.21),(175,177.4,6.71,3.4,2.07),(164,167.1,6.29,2.55,1.85),
    (148,152,5.75,3.68,2.59),(131,134,7.32,3.27,2.14),(109,115,5.98,3.55,2.03),
    (173,176,-5.32,2.84,1.72),(158,166,-5.08,2.3,1.32),(144,146,-4.66,2.64,1.77)]:
    belt('field',a,b,d,2.2,width,height)
belt('south',4.1,7.8,5.77,1.21,2.21,1.14)
belt('south',29.2,36.3,-8.25,1.14,2.25,1.24,.34)
belt('south',51,62,-8.21,1.775,2.43,1.35,.31)
belt('south',71,76,-7.86,1.14,1.93,1.18,.33)
belt('south',77.2,85,6.68,1.18,2.28,1.33)
belt('west',181.17,191.38,5.81,1.42,4.02,3.68,.056)
belt('west',148.46,184.8,-6.81,1.275,2.27,.671,-.036)
belt('west',148.46,177.8,-9.874,1.757,3.377,1.317,-.037)
belt('west',142,163,-6.92,1.33,1.95,.98)
belt('west',99,107,-7.83,1.4,2.3,1.55)
belt('west',82,86,7.11,1.83,2.94,1.7)
belt('west',23,27,-6.51,1.34,2.12,.66)
belt('shop',14.9,17.2,-5.16,1.55,2.21,1.67,.111)
belt('shop',38.8,41.2,-5.64,1.51,2.16,1.43,.111)
belt('shop',83.55,85.6,-4.71,1.82,1.48,1.42,.115)
belt('north',103,115,-8.64,1.41,2.53,1.49,.41)
belt('north',55.6,104,-9.47,1.626,3.416,2.39,.642)
belt('north',41,48,-10.49,1.754,2.88,2.07,.186)
belt('north',76.1,80.5,7.6,1.67,2.15,1.69)
belt('north',155.1,161.2,7.32,1.42,2.228,1.464)
belt('north',176.45,179.8,7.04,1.49,2.4,1.37)
# Stands seen behind 05:40 and 05:49.
for name,t,d,h,w in [('turn',2.96,-12.13,14.8,12.8),('turn',.07,-19.48,9.8,9.11),
                     ('rim',64.1,15,10.12,7.67),('rim',107,9.59,15.35,11.74)]:
    g=station(name,t,d)
    planted(beech,g.x,g.y,-.08,w,h,t*.52,'west crown')
# Flowering-plum appearance inferred from dark leaves, 00:48–00:56. A separate shaded-leaf variant.
purple=beech.copy()
purple.name='V9 dark-leaved cultivar'
for i,m in enumerate(list(purple.materials)):
    if 'leaves' in m.name:
        p=m.copy()
        p.name='V9 plum leaves'
        nodes=p.node_tree.nodes
        bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
        base=bs.inputs['Base Color']
        if base.is_linked:
            mod=nodes.new('ShaderNodeMixRGB')
            mod.blend_type='MULTIPLY'
            mod.inputs[0].default_value=1.
            mod.inputs[2].default_value=(1.27,.103,.611,1)
            p.node_tree.links.new(base.links[0].from_socket,mod.inputs[1])
            p.node_tree.links.new(mod.outputs[0],base)
        else:base.default_value=(.185,.034,.087,1)
        purple.materials[i]=p
for i in (82,83,84):
    o=O[f'西苑 · 行道.{i:03d}']
    o.data=purple;o.scale=(8.63,8.63,6.18+.42*(i-83))
    o['V9']='00:48–00:56 purple-leaved tree, species undetermined'

# Preserve original counts and asset links. Recess the north row behind the drying lawn to reveal the sign.
for i in range(34,51,2):
    o=O[f'P8 tree.{i:03d}']
    g=station('drying',14+(i-34)*4,12.6)
    o.location.xy=(g.x,g.y)
    o['V9']='04:54–05:06 northern tree line'
for i,k in enumerate(['西苑 · 行道.200','T1042','T0747','西苑 · 行道.201','西苑 · 行道.202','西苑 · 行道.203','T0856']):
    o=O[k]
    g=station('drying',[16,23,31,40,48,58,70][i],10.17)
    o.location.xy=(g.x,g.y)
    o['V9']='04:54–05:06 northern tree line'
# The first light passes the camera at 05:05. Move only the pole, bracket and head.
f=Front(-948.8,294.8,-3.98,1)
lamp=O['P8 WY lane']
for p in lamp.data.vertices:
    t,d=local(f,*(lamp.matrix_world@p.co)[:2])
    if abs(t-107)<.18 and 1.93<d<3.57:
        p.co+=Vector((f.c*10.61,f.s*10.61,0))
lamp.data.update()

# In the lake avenue the original two planting passes partially coincided. Reuse the second row
# for the crown line by the playing field and for the service road on the eastern end of the bridge.
for i in range(10,23):
    o=O[f'西苑 · 行道.{i:03d}']
    a,d=local(Front(-643.2,-258.4,97.87),*o.location.xy)
    if not (8<a<181 and d<0):continue
    if i in (10,11,12,13,14,15):
        f=station('field',144.5+(15-i)*6.27,-5.54)
        o.location=(f.x,f.y,-.075)
        o.scale=(11.23,11.23,9.63+.52*cos(i))
    else:
        # Light poles and the blue stair need an unobstructed approach.
        f=Front(-602.28,-236.2,28.2,1)
        x,d=[(-31,9.58),(-35.8,9.62),(-52,9.6),(-62,9.59),(-80,9.61),(-63,-2.42),(-82,-6.54)][i-16]
        o.location=f.point(x,d,-.07)
        o.scale=(12.4,12.4,11.12+.42*sin(i))
    o['V9']='tree line spacing'
for k,station_m,d in [('T0322',82.11,9.27),('T0867',42.52,14.63)]:
    o=O[k]
    f=station('drying',station_m,d)
    o.location=(f.x,f.y,-.056)
    o['V9']='04:54–05:06 crown spacing'
# Keep the front of the entrance and bike row open, as seen at 03:42–03:45.
for k,t,d in [('T0040',103.16,-11.18),('T0723',119.8,-12.16),('T0015',116.73,-10.64),('T0016',109.5,-10.91)]:
    o=O[k]
    f=station('food',t,d)
    o.location=(f.x,f.y,-.069)
    o.scale=(3.82,3.82,12.5+.54*cos(t))
    o['V9']='02:07–02:14 trees behind canopy'
o=O['西苑 · 行道.125']
f=station('north',137.41,8.61)
o.location=(f.x,f.y,-.054)
o['V9']='04:36 lawn behind the corner'
# Retain all original Kiln mesh links. Adjust proportions of the two road rows.
for o in O:
    if o.type!='MESH' or o.hide_render:continue
    if not o.data.name.startswith(('Tevy · plane-tree','Kiln · London plane','Tevy · european-beech')):continue
    x,y,z=o.location
    lake=Front(-643.2,-258.4,97.87)
    t,d=local(lake,x,y)
    if 8<t<179 and abs(d)<5.47 and o.data.name.startswith('Kiln'):
        o.scale.xy=(4.25,4.25)
        o.scale.z=11.96+.68*cos(t)
        o['V9']='lake avenue crown'
    elif -560<x<-430 and abs(y+.521*(-x-431)+146)<12:
        if o.data.name.startswith('Tevy'):
            o.scale.xy=(14.58,14.58);o.scale.z=12.62+.65*cos(x)
            o['V9']='bridge approach crown'
    elif o.get('V9')=='row derived from street video':
        o.scale.x*=1.16;o.scale.y*=1.16
        if o.data.name.startswith('Kiln'):
            o.scale.x*=1.13;o.scale.y*=1.13
        if nearest('food',o.location)<1.63:
            o.scale.z*=1.156
# Additional instanced foliage for the uninterrupted upper canopy at 00:27–00:39.
# Reuse Tevy crowns, no duplicate trunks in the soil wells. Local branches are retained above the first fork.
import bmesh
top=plane.copy()
top.name='V9 mature crown'
bm=bmesh.new()
bm.from_mesh(top)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if max(v.co.z for v in f.verts)<.231],context='FACES')
bm.to_mesh(top)
bm.free()
for i in range(2,33):
    o=O[f'P8 tree.{i:03d}']
    x,y,z=o.location
    tree=bpy.data.objects.new('V9 lake canopy',top)
    coll.objects.link(tree)
    tree.location=(x,y,-.08)
    tree.scale=(16.8,15.7,12.91+.72*cos(i))
    tree.rotation_euler.z=i*1.39
    tree['V9']='overlap canopy 00:27–00:39'
    tree['collision']=False

