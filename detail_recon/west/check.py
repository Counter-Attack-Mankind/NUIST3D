"""Reopen candidate; read actual mesh surfaces, verify protected objects and render."""
import sys,json,bpy,bmesh,time
from pathlib import Path
from mathutils import Vector
from math import *
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from signature import signature
L=D.parent/'local/west';S=bpy.context.scene
read=lambda p:json.loads(p.read_bytes())
features={f['id']:f for f in read(D/'data/features.json')['features']}
dest=D/'renders';dest.mkdir(exist_ok=True)
before='before' in sys.argv
protect=read(L/'protected.json')
def audit():
 bad=[k for k,v in protect.items() if k not in S.objects or signature(S.objects[k])!=v]
 print('protected',len(protect),'mismatches',len(bad),bad[:5])
 assert not bad
 for name in read(D/'data/planting.json'):
    assert S.objects[name].hide_render and S.objects[name].hide_viewport
 # Probe headroom at the walking line and both shoulders, on the actual geometry.
 deps=bpy.context.evaluated_depsgraph_get()
 probes=[];failures=[]
 for e in read(D/'data/levels.json')['entries']:
    k=e['id'];f=features[k];a=radians(f['heading_deg'])
    def point(x,y):
        u,v=e['door'];return Vector((u+x*cos(a)-y*sin(a),v+x*sin(a)+y*cos(a)))
    def probe(p,z):
        hit,loc,_,_,obj,_=S.ray_cast(deps,Vector((*p,z+1.94)),Vector((0,0,-1)),distance=2.2)
        if not hit or abs(loc.z-z)>.081:failures.append([k,list(p),z,obj.name if hit else None,loc.z if hit else None])
        probes.append(k)
    for x in (-.48,0,.48):
        for j in range(1,len(e['levels'])):
            probe(point(x,-f['landing']-e['run']+(j-.5)*features[k+'-S']['tread_m']),e['levels'][j])
        for j in range(1,6):probe(point(x,-f['landing']*j/6),e['top'])
        if k in ('BIN','YUE'):
            for j in range(1,15 if k=='BIN' else 33):probe(point(x,j*.5),e['top'])
        u=Vector(e['junction']);v=Vector(e['foot'])
        offset=Vector((-(v-u).y,(v-u).x)).normalized()*x
        if k=='NEW':offset+=Vector((1.6,0))
        n=ceil((u-v).length/.25)
        for j in range(n):probe(u.lerp(v,j/n)+offset*sin(pi*j/n),.07)
 print('probes',len(probes),'issues',len(failures),failures[:2])
 (L/'probes.json').write_text(json.dumps(dict(total=len(probes),failures=failures),ensure_ascii=False),encoding='utf8')
 assert len([o for o in S.objects if 'id' in o])==140
 assert all(any(o.get('detail_id')==k for o in S.objects)for k in read(D/'evidence.json')['preserve'])
 assert not next(o for o in S.objects if o.get('detail_id')=='1316148870')['basketball']
 info={};errors=[];floor={};seen=set()
 for o in S.objects:
    k=o.get('west_id') or o.get('west_revision')
    if not k:continue
    seen.add(k)
    bm=bmesh.new();bm.from_mesh(o.data);bm.transform(o.matrix_world)
    edges=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
    zero=sum(f.calc_area()<1e-8 for f in bm.faces)
    if edges or zero:errors.append((o.name,edges,zero))
    zs=[v.co.z for v in bm.verts]
    info[o.name]=dict(id=k,faces=len(bm.faces),min_z=min(zs),max_z=max(zs))
    if k in features:
        for f in bm.faces:
            if abs(f.normal.z)<.98:continue
            z=max(v.co.z for v in f.verts)
            if z<.205 or features[k]['type'] in ('platform','stairs','ramp'):
                floor.setdefault(k,[]).append([round(z,5),[[round(v.co.x,5),round(v.co.y,5)] for v in f.verts]])
    bm.free()
 lanes={}
 for r in read(L/'audit.json')['roads']:
    ob=next(o for o in S.objects if o.name.startswith(r['id']+' '))
    pts=[ob.matrix_world@v.co for v in ob.data.vertices]
    lanes[r['id']]=[[list(pts[i])for i in p.vertices]for p in ob.data.polygons]
 (L/'lanes.json').write_text(json.dumps(lanes))
 print('invalid',len(errors),errors[:12],flush=True)
 assert seen==set(features) and not errors
 (L/'floor.json').write_text(json.dumps(floor))
 report=dict(protected=len(protect),objects=len(S.objects),size=Path(bpy.data.filepath).stat().st_size,features=len(seen),faces=sum(len(o.data.polygons)for o in S.objects if o.type=='MESH'),invalid=errors,details=info)
 (D/'data/mesh.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
if not before:audit()
if 'check' in sys.argv:sys.exit(0)
s=S.render;s.engine='BLENDER_EEVEE';s.resolution_x=1400;s.resolution_y=875;s.resolution_percentage=100
if hasattr(S,'eevee'):S.eevee.taa_render_samples=16
s.image_settings.file_format='PNG'
cam=S.camera
def view(n,p,a,x,y,tx,ty,tz,lens=30,z=1.66,scale=None):
 if before and n not in ('LAN','YUE','NEW','BIN','LIN','OLD'):return
 def at(x,y,z):
    c,s=cos(radians(a)),sin(radians(a))
    return Vector((p[0]+x*c-y*s,p[1]+x*s+y*c,z))
 cam.location=at(x,y,z);cam.data.clip_start=.04;cam.data.clip_end=5000
 cam.rotation_euler=(at(tx,ty,tz)-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.type='PERSP' if scale is None else 'ORTHO'
 if scale:cam.data.ortho_scale=scale
 cam.data.lens=lens
 s.filepath=str((L if before else dest)/(n+('_old' if before else '')+'.png'))
 bpy.ops.render.render(write_still=True)
def shot(k,*v):
 f=features[k];view(k,f['origin_xy'],f['heading_deg'],*v)
for k,x,y,h,lens in [('LAN',-3,-16,4.8,25),('BIN',1,-28,8.6,24),('YUE',-4,-14,3.7,24),('LIN',7,-12,4,23),('NEW',-5,-26,7,22),('OLD',-25,-12,4,23)]:
 f=features[k]
 if k=='OLD':shot(k,-22,-13,-13,5,3.7,26)
 else:shot(k,x,y,0,1,h,lens)
if not before:
 view('SERVICE',[-893.02,93.46],-3.53,12,-14,1,0,3.3,23)
 shot('SPORT-1245982405',-2,-9,4,2,1.9,24)
 shot('WY06',-30,-16,0,-8,4,28)
 shot('WY15',29,-17,0,-10,6,30)
 shot('SPORT-1057165400',-9,4,1,8,2.6,24)
 shot('SPORT-682188471',-4,-35,0,-51,1.6,31)
 shot('SPORT-1245982406',-20,4,5,10,2,32)
 shot('GARDEN',-15,-31,5,7,2,30)
 shot('SOUTH',0,-14,1,3,1.65,21)
 shot('NORTH',-2,-13,1,1,1.4,25)
 view('Xiangzhang',[-847,-57],0,0,0,9,-28,2,28)
 view('Zhengqi',[-918,84],0,0,0,-31,2,2,28)
 s.resolution_x=1250;s.resolution_y=1580
 view('West',[-813,-137],0,55,-680,0,0,2,z=1100,scale=1040)
