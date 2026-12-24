"""Apply only west edits to a freshly opened V0.5.1 file."""
import bpy,bmesh,sys,json,random
sys.dont_write_bytecode=True
from math import *
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
root=D.parents[1];L=D.parent/'local/052';A=D/'data/052'
sys.path[:0]=[str(root/'scripts'),str(root/'pilot'),str(D)]
from model import S,M,C
from kit import Kit as BaseKit
from surface import Kit,pavement_mesh
from signature import signature
read=lambda p:json.loads(p.read_bytes())
assert S['notice'].startswith('V0.5.1 West')
roads=read(A/'roads.json')
green=read(A/'vegetation.json')
links=read(A/'links.json')
old=links['old']
fs={f['id']:f for f in read(D/'data/features.json')['features']}
def inside(p,ring):
 x,y=p
 return sum((b>y)!=(d>y) and x<a+(y-b)*(c-a)/(d-b)for (a,b),(c,d)in zip(ring,ring[1:]+ring[:1]))%2
def west(p):
 return any(inside(p,g['ring'])and not any(inside(p,h)for h in g['holes'])for g in green['boundary'])
keep={};retired=[]
for o in list(S.objects):
 k=o.get('west_id','')
 if k.startswith('COURT') or k in ('OLD-EXT','OLD-COVER') or k in roads['trim']:
    bpy.data.objects.remove(o,do_unlink=True)
 elif o.name.startswith(('Tree 0','Tree 1')) and west(o.location.xy):
    o.hide_render=o.hide_viewport=True;retired.append(o.name)
 else:keep[o.name]=signature(o)
(L/'protected.json').write_text(json.dumps(keep))
(A/'retired.json').write_text(json.dumps(retired,indent=1))
for k,title in [('W2','宿舍连廊'),('W3','厚贤园外梯'),('W5','步行铺装'),('T','西苑乔木'),('G','绿篱草坪')]:
 c=C[k]=bpy.data.collections.new('052 · '+k+' · '+title);S.collection.children.link(c)
M.update({m.name:m for m in bpy.data.materials})
M['Outline']=M['Panel']=M['Trim']
for n,color in dict(Tile='b86855',Tile2='8e655b',Ivory='e2e0d6',Glass='507482',Roof52='81858a',Frame='56656b',Grass52='88a568',Walk52='bdb8af',Hedge='5f8542',Turf='92ad67',Vine='669435',Branch='706053',Light='b4bf73',Oak='568256',Ash='76a061',Elm='468061',Gold='a5ac5b',Dark='426c4e',Tip='81a453').items():
 mat=M[n]=M['White'].copy();mat.name='052 '+n
 mat.diffuse_color=[(v/255)**2.2 for v in bytes.fromhex(color)]+[1]
 mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=mat.diffuse_color
def finish(q,key,group,ref,origin=None,angle=0):
 if origin is None:origin=q.v[0][:2];o=q.finish(key,group,origin)
 else:
    o=q.finish(key,group);o.location=(*origin,0);o.rotation_euler.z=radians(angle)
 o['detail052']=key;o['source_ids']=ref;o['status']='estimated'
 return o
def pave(key,parts,z,t,mat,group='W5'):
 q=pavement_mesh(parts,z,t,mat)
 if q.v:return finish(q,key,group,'MAP')
lawn=read(A/'lawns.json')
pave('West-lawn',lawn['parts'],-.16,lawn['top'],'Grass52','G')
pave('WY-WALK',roads['polygons'],-.115,roads['z'],'Walk52')
for idx,x in enumerate(roads['crossings']):
 q=Kit()
 for j in range(-4,5):q.box(0,j*.51,x['top']-.009,3.45,.285,.009,'Trim')
 finish(q,'Stripe%02d'%idx,'W5','MAP',x['xy'],x['heading'])['road']=x['road']
for k,g in roads['trim'].items():
 f=fs[k];pave(k,g,f['z0'],f['z1'],'Stone' if k.startswith('KERB')else 'Walk52')
# Follow the original pitched shells, adding low ridge strips rather than replacing a building.
for b in read(root/'v03/data/buildings.json'):
 if b['id'] not in {f['building_id'] for f in fs.values() if f['type']=='dorm'}:continue
 ob=next(o for o in S.objects if o.get('id')==b['id'])
 q=Kit();num=int(b['name'][2:-1])
 for f in ob.data.polygons:
    if f.normal.z<.4 or f.normal.z>.999 or f.area<15:continue
    coords=[ob.matrix_world@ob.data.vertices[i].co for i in f.vertices]
    if min(p.z for p in coords)<17:continue
    i=len(q.v);n=len(coords)
    for dz in (-.012,.052):q.v.extend((p.x,p.y,p.z+dz)for p in coords)
    q.face(tuple(range(i+n-1,i-1,-1)),'Roof52')
    q.face(tuple(range(i+n,i+2*n)),'Tile2' if num in (8,9,10,12,15,16,19)else 'Tile')
    for j in range(n):
        a=i+j;c=i+(j+1)%n
        q.face((a,c,c+n,a+n),'Ivory')
 if q.v:finish(q,'Ridge-%02d'%num,'W2','P510 MAP')['building_id']=b['id']
for l in links['links']:
 q=Kit();z=l['deck_z'];h=l['roof_z'];w=l['width']
 for g in l['shape']:
    q.prism(g['ring'],z-.28,.28,'Stone')
    q.prism(g['ring'],z,h-z-.32,'Ivory')
    q.prism(g['ring'],h-.32,.32,'Roof52')
 for g in l['shape']:
    ring=list(map(Vector,g['ring']))
    for a,b in zip(ring,ring[1:]+ring[:1]):q.line(a,b,h,.17,.23,'Ivory')
 points=list(map(Vector,l['axis']))
 for i,(a,b) in enumerate(zip(points,points[1:])):
    t=(b-a).normalized();n=Vector((t.y,-t.x))
    for sign in [-1,1]:
        d=n*sign*w/2
        bays=max(1,round((b-a).length/3))
        for j in range(bays):
            p=a.lerp(b,(j+.5)/bays)+d
            r=t*min(.97,(b-a).length/bays*.37)
            q.line(p-r,p+r,z+.86,.15,1.82,'Glass')
            q.box(*p,z+.86,.17,.17,1.82,'Trim')
 # End supports meet the walls. The throat over the mapped alley stays clear.
 for a,b in ((points[0],points[1]),(points[-1],points[-2])):
    t=(b-a).normalized();n=Vector((t.y,-t.x))
    for side in [-1,1]:
        p=a+n*side*(w/2-.36)
        q.line(p,p+t*3.55,-.11,.54,z-.23,'Ivory')
 if l['id']=='WY11-12':
    q.box(-845.25,160,3.16,3.4,9,.13,'Glass')
    # Recessed side bay and transoms beneath the aerial's short glazed awning.
    q.box(-846.89,160,-.11,.17,7.85,3.41,'Glass')
    for j in range(7):q.box(-846.75,156.05+j*1.31,-.11,.13,.12,3.2,'Ivory')
    q.box(-846.74,160,2.42,.12,8,.14,'Ivory')
    for j in range(7):q.box(-845.25,155.65+1.45*j,3.03,3.4,.1,.14,'Frame')
    for y in (156,164):q.box(-846.85,y,-.11,.49,.65,8,'Ivory')
 ob=finish(q,l['id'],'W2',l['evidence']);ob['connected_ids']=','.join(l['buildings'])
# P206. Open steel stair with a third-storey return, twin stringers, ribbed glazing and planted screen.
z=old['z'];w=old['width'];n=old['count'];r=old['rise'];d=old['tread'];run=n*d;rise=n*r
def stairpart(q,key):return finish(q,key,'W3',old['source'],old['origin'],old['heading'])
q=Kit()
for j in range(n):
 q.box(0,(j+.5)*d,z+(j+1)*r-.12,w,d+.012,.12,'Stone')
 q.box(0,j*d+.034,z+j*r,.066+w,.068,r,'Frame')
q.box(-1.68,run+1.73,z+rise-.32,6.82,3.46,.32,'Stone')
q.box(-3.84,run+1.7,z+rise,.14,2.9,2.7,'Glass')
for dy in (.27,1.7,3.13):q.box(-3.72,run+dy,z+rise,.13,.12,2.7,'Ivory')
for s in (-1,1):
 q.beam((s*1.43,0,z),(s*1.43,run,z+rise-.15),.26,'Frame',.38)
 q.guard((s*1.61,0,z+r),(s*1.61,run,z+rise+r),1,1.1,3)
 for y in (run,run+3.2):
    q.box(s*1.49,y,-.11,.26,.26,11.49,'Frame')
 for j in range(1,6):q.beam((s*1.49,run,j*1.37),(s*1.49,run+3.2,j*1.37),.16,'Frame')
 for j in (1,2):
    y=run*j/3
    q.box(s*1.43,y,-.08,.2,.2,z+rise*j/3,'Frame')
 q.beam((s*1.46,run,1),(s*1.46,run+3.2,z+rise),.135,'Frame')
for y in (run,run+3.2):
 q.box(-1.7,y,z+rise-.56,6.86,.26,.28,'Frame')
 q.box(-3.98,y,-.08,.26,.26,z+rise,'Frame')
stairpart(q,'OLD-EXT')
q=Kit();rng=random.Random(206)
for i in range(12):
 y=i*run/12
 for j in range(4):
    x=(j-1.5)*.96
    q.beam((x,y,z+3.08+rise*i/12),(x,y+run/12,z+3.08+rise*(i+1)/12),.96,'Glass' if j==3 and i<7 else 'Vine',.095)
 q.box(0,y,z+2.94+rise*i/12,3.94,.105,.16,'Frame')
 if not i%2:
    for s in (-1,1):q.box(s*1.73,y,z+rise*i/12,.099,.1,3,'Frame')
for s in (-1,1):
 q.beam((s*1.87,0,z+2.96),(s*1.87,run,z+rise+2.96),.18,'Frame')
 for j in range(45):
    y=run*(j+.5)/45;top=z+3+rise*y/run
    q.box(s*1.82,y,top-1.98,.042,.029,1.98,'Frame')
    h=rng.uniform(.82,2.21)
    q.round(s*1.88,y,top-h,.076,h,rng.choice(['Hedge','Tip','Vine','Gold']),.177,n=5)
# Screen around the foot and the landing return visible in the corner panorama.
q.box(1.92,1.48,z,.18,3.1,2.88,'Ivory')
q.box(2.04,1.48,z+2,.12,3.1,.87,'Frame')
q.box(2.05,1.48,z+1.77,.22,3.1,.12,'Stone')
q.box(-1.62,run+1.7,z+rise+3,7,3.54,.18,'Roof52')
stairpart(q,'OLD-COVER')
# P206 south bays, long parapet, corner shop and the outer stair's rectangular steel trusses.
q=Kit()
for i in range(11):
 x=-29.15+5.81*i
 q.box(x,-23.94,-.11,.46,.92,15.86,'Ivory')
 if i==10:continue
 for h in (.76,4.99,9.06,13.04):
    if h<4 and x>24:continue
    q.screen(x+2.91,-23.95,h,4.75,2.32 if h<12 else 1.72,4)
q.box(0,-24,15,63.54,.96,1.39,'Ivory')
q.box(0,-24.28,14.93,63.6,.29,.14,'Stone')
q.box(29.3,-24.13,-.11,4.94,1,4.06,'Gold')
q.box(29.3,-24.57,3.45,5.2,.88,1.07,'Frame')
finish(q,'OLD-FACADE','W3','P206',(-972.5182,54.2119),-5.227)['building_id']='W1114843839'
for b in green['beds']:
 pave(b['id'],b['shape'],.01 if b['kind']=='hedge' else -.11,b['height'],'Hedge' if b['kind']=='hedge'else 'Turf','G')
def crown(q,x,y,z,rad,height,mat,rng):
 # Faceted, asymmetric, tapered branch clusters with a lighter top.
 start=len(q.v);count=7
 for j,(level,scale) in enumerate([(-.46,.42),(-.18,.94),(.17,1),(.45,.4)]):
    for i in range(count):
        a=2*pi*i/count+.17*j;rr=rad*scale*rng.uniform(.76,1.17)
        q.v.append((x+cos(a)*rr+.11*level,y+sin(a)*rr,z+height*(level+rng.uniform(-.042,.042))))
 q.face(tuple(reversed(range(start,start+count))),mat)
 for j in range(3):
    for i in range(count):
        a=start+j*count+i;b=start+j*count+(i+1)%count
        q.face((a,b,b+count,a+count),mat)
 q.face(tuple(range(start+3*count,start+4*count)),'Tip' if mat!='Gold'else 'Light')
# A second layer of low, irregular mounds softens the clipped hedge outlines.
q=Kit();rng=random.Random(614)
for b in green['beds']:
 if b['kind']!='hedge':continue
 for part in b['shape']:
    vs=part['ring']
    for a,c in zip(vs,vs[1:]+vs[:1]):
        if dist(a,c)<3:continue
        for j in range(ceil(dist(a,c)/1.3)):
            x,y=Vector(a).lerp(Vector(c),j*1.3/dist(a,c))
            crown(q,x,y,b['height']-.06,rng.uniform(.27,.49),rng.uniform(.35,.66),rng.choice(['Oak','Ash','Hedge','Tip']),rng)
finish(q,'Shrub-tips','G','MAP P475')
models={}
for t in green['trees']:
 idx=t['variant'];key=t['id']
 if idx not in models:
    q=Kit();rng=random.Random(325+idx)
    q.round(0,0,-.035,.072,.715,'Branch',.032,7)
    k=[5,4,6,4,5,5][idx]
    for j in range(k):
        a=j*2*pi/k+rng.uniform(-.23,.23)
        x,y=.49*cos(a),.49*sin(a);z=rng.uniform(.59,.77)
        q.beam((0,0,.37),(x,y,z),.04,'Branch')
        crown(q,x,y,z,.53,.365,['Oak','Ash','Elm','Dark','Gold','Oak'][idx],rng)
    crown(q,0,0,.79,.62,.42,['Ash','Tip','Oak','Elm','Light','Ash'][idx],rng)
    obj=finish(q,key,'T','MAP',origin=(0,0));models[idx]=obj
 else:
    obj=models[idx].copy();C['T'].objects.link(obj);obj.name=key;obj['detail052']=key
 obj.location=(*t['xy'],0);obj.scale=(t['r'],t['r'],t['h']);obj.rotation_euler.z=radians(t['yaw'])
S['notice']='V0.5.2 West · 2024–25 · 全景及校图估算 · © OpenStreetMap contributors ODbL'
S['west_base']='V0.5.1-West db9f590'
S.render.filepath='//renders/052/'
for screen in bpy.data.screens:
 for area in screen.areas:
    if area.type!='VIEW_3D':continue
    sp=area.spaces.active
    sp.clip_end=6000;sp.clip_start=.05
    sp.shading.color_type='MATERIAL'
    sp.region_3d.view_perspective='PERSP'
    sp.region_3d.view_location=(-847,126,6)
    sp.region_3d.view_distance=368
    sp.region_3d.view_rotation=Vector((-1,1,-1.2)).to_track_quat('-Z','Y')
bpy.context.view_layer.update()
print('delta',len(keep),len(retired),len(S.objects),flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(L/'candidate.blend'),compress=True)
