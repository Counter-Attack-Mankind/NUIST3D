import sys,os
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from west053 import *
from mathutils import geometry
plan=read(A/'ground.json')
for o in list(S.objects):
 k=o.get('detail052')or o.get('west_id')or ''
 if k=='WY-WALK' or k in plan['trim']:bpy.data.objects.remove(o,do_unlink=True)
 elif k in plan['hide']+plan['beds']:o.hide_render=o.hide_viewport=True
# Shrub-tips is a single mesh. Remove only clusters belonging to displaced planting beds.
shrubs=next(o for o in S.objects if o.get('detail052')=='Shrub-tips')
beds=[b for b in read(D/'data/052/vegetation.json')['beds']if b['id']in plan['beds']and b['kind']=='hedge']
bm=bmesh.new();bm.from_mesh(shrubs.data)
removed=[];seen=set()
for v in bm.verts:
 if v in seen:continue
 component=[v];seen.add(v)
 for u in component:
    for edge in u.link_edges:
        z=edge.other_vert(u)
        if z not in seen:seen.add(z);component.append(z)
 pt=shrubs.matrix_world@(sum((u.co for u in component),Vector())/len(component))
 for bed in beds:
    ring=bed['shape'][0]['ring']
    if min((geometry.intersect_point_line(pt.xy,Vector(a),Vector(b))[0]-pt.xy).length for a,b in zip(ring,ring[1:]+ring[:1]))<.27:
        if min(p[0] for p in ring)-1<pt.x<max(p[0]for p in ring)+1 and min(p[1]for p in ring)-1<pt.y<max(p[1]for p in ring)+1:
            removed.extend(component);break
if removed:
 bmesh.ops.delete(bm,geom=removed,context='VERTS')
 bm.to_mesh(shrubs.data);shrubs.data.update()
 tag(shrubs,'Shrub-tips','P475 MAP')
bm.free()
def pave(k,parts,z,top,mat):
 q=pavement_mesh(parts,z,top,mat)
 if not q.v:return
 group='人行道与铺地';col(group)
 return tag(q.finish(k,group,q.v[0][:2]),k,'U053 MAP')
pave('WY-WALK',plan['walk'],-.115,.062,'Walk52')
pave('South-entry',plan['apron'],-.12,.098,'Walk52')
for k,parts in plan['trim'].items():
 f=F[k];pave(k,parts,f['z0'],f['z1'],'Stone' if k.startswith('KERB') else 'Walk52')
# Retain legacy road object, centreline ID and original surface height, replacing the encroaching edge.
o=next(o for o in S.objects if o.name.startswith('R1114843841_1 '))
height=max((o.matrix_world@v.co).z for v in o.data.vertices)
q=pavement_mesh(plan['lane'],-.1,height,'Road')
mesh=bpy.data.meshes.new('20栋 · 内侧路缘修剪')
mesh.from_pydata([o.matrix_world.inverted()@Vector(p)for p in q.v],[],q.f)
mesh.materials.append(M['Road']);mesh.update();o.data=mesh
tag(o,'ROAD20','U053 MAP')
for i,line in enumerate(plan['wall']):
 q=Kit()
 for u,v in zip(line,line[1:]):
    a,b=Vector(u),Vector(v);d=(b-a).length
    t=(b-a).normalized()
    q.line(a,b,-.27,.38,.69,'Stone')
    count=max(1,round(d/4.65))
    for j in range(count):
        p=a.lerp(b,j/count)
        q.box(*p,-.23,.52,.52,2.46,'Stone')
        q.box(*p,2.23,.64,.64,.13,'Ivory')
    for h in (.51,1.66,1.95):q.line(a,b,h,.085,.072,'Frame')
    for j in range(ceil(d/.32)):
        p=a+t*(j*.32)
        q.box(*p,.4,.041,.041,1.7,'Frame')
 q.box(*line[-1],-.24,.57,.57,2.58,'Stone')
 group='校园外缘';col(group)
 tag(q.finish('西苑围墙 %02d'%i,group,line[0]),'WALL-'+str(i),'MAP P461 U053')
# Tie the north gate posts to the perimeter without bridging the vehicle lane.
for i,(x,y)in enumerate([(-775.51,307.09),(-759.71,306.92)]):
 q=Kit();a=Vector((x,y));b=Vector((-770.55 if i==0 else -760.7,312.85))
 q.line(a,b,-.14,.35,.58,'Stone')
 q.guard((*a,.44),(*b,.44),1.63,.32,3)
 tag(q.finish('北门侧栏'+str(i),'校园外缘',a),'WALL-G'+str(i),'P461')
bpy.context.view_layer.update()
base=read(L/'baseline.json')
changed=[k for k in base if k not in S.objects or signature(S.objects[k])!=base[k]]
save(A/'changes.json',changed)
print(len(changed),'changed',flush=True)
S.render.filepath='//renders/053/'
store('candidate.blend')
