import sys,os
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from west053 import *
from probes import probe_entries
baseline=read(L/'baseline.json')
changed=[k for k in baseline if k not in S.objects or signature(S.objects[k])!=baseline[k]]
assert changed==read(A/'changes.json')
g=read(A/'ground.json')
allowed={'Shrub-tips'}|set(g['hide']+g['beds']+[l['id']for l in links]+['WY-WALK','W862959377 · 西苑新食堂','R1114843841_1 service']+list(g['trim']))
assert all(k in allowed or k.split(' · ')[0]in g['trim'] for k in changed),set(changed)-allowed
assert len({o['id']for o in S.objects if 'id'in o})==140
assert not next(o for o in S.objects if o.get('detail_id')=='1316148870')['basketball']
invalid=[];glyphs=[];objects=0
for o in S.objects:
 if 'west053' not in o:continue
 objects+=1
 if 'inscription'in o:
    glyphs.append(o['inscription']);continue
 bm=bmesh.new();bm.from_mesh(o.data)
 edges=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
 zero=sum(f.calc_area()<1e-8 for f in bm.faces);bm.free()
 if edges or zero:invalid.append((o.name,edges,zero))
print('invalid',invalid[:10],'glyphs',glyphs,flush=True)
samples=probe_entries(S,read,D,F)
deps=bpy.context.evaluated_depsgraph_get()
probes={}
for link in links:
 k=link['id'];ob=S.objects[k+'-stairs'];n=ob['steps'];errors=[]
 for x in (-1,0,1):
    for j in range(n+2):
        y=[-.81]+[-1.38-(u+.5)*.355 for u in range(n)]+[-1.38-n*.355-.24]
        z=.062+.145*max(0,n-max(0,j-1))
        p=ob.matrix_world@Vector((x,y[j],z+2.01))
        hit,pt,_,_,obj,_=S.ray_cast(deps,p,Vector((0,0,-1)),distance=2.22)
        if not hit or abs(pt.z-z)>.022:errors.append([x,j,obj.name if hit else None,round(pt.z-z,3)])
 probes[k]=dict(risers=n,samples=(n+2)*3,errors=errors)
print('stair probes',[(k,v)for k,v in probes.items() if v['errors']],flush=True)
project(L/'after.json')
save(A/'mesh.json',dict(stairs=probes,objects=len(S.objects),new_objects=objects,faces=sum(len(o.data.polygons)for o in S.objects if o.type=='MESH'),unchanged=len(baseline)-len(changed),glyphs=glyphs,invalid=invalid,entrances=samples,bytes=Path(bpy.data.filepath).stat().st_size))
if 'render'in sys.argv:
 dest=D/'renders/053';dest.mkdir(exist_ok=True,parents=True)
 s=S.render;s.engine='BLENDER_EEVEE';s.resolution_percentage=100
 S.eevee.taa_render_samples=12
 s.image_settings.file_format='PNG';cam=S.camera
 def view(k,p,a,x,y,u,v,h,z=1.7,lens=29,scale=None):
    s.resolution_x,s.resolution_y=(1450,920) if k!='West'else (1080,1840)
    cam.location=(*frame(p,a,x,y),z)
    cam.rotation_euler=(Vector((*frame(p,a,u,v),h))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO' if scale else 'PERSP'
    cam.data.clip_start=.06;cam.data.clip_end=5000;cam.data.lens=lens
    if scale:cam.data.ortho_scale=scale
    s.filepath=str(dest/(k+'.png'));bpy.ops.render.render(write_still=True)
 view('CW',(-957,301),-4.35,43,-7,48,1,3.2,lens=26)
 view('North',(-899,268),0,43,-94,0,4,0,100,scale=203)
 view('Dining',(-921,100),0,0,0,3,41,4.6,lens=23)
 view('DiningPlan',(-926,121),0,0,-4,0,0,0,120,scale=157)
 view('WY34',(-910,-35),0,11,3,-1,0,1.95,z=2.52,lens=25)
 view('WY1112',(-850,156),0,12,-5,0,2,3.6,lens=24)
 view('CC',(-837,-190),29.3,13,-6,-3,6,2.9,lens=24)
 view('Court',(-837,-190),0,74,-40,-4,5,0,65,scale=122)
 view('GateN',(-767.6,307),0,0,-22,0,4,1.6,lens=22)
 view('GateS',(-622.776,-561.023),29.3,0,-32,0,6,1.8,z=3,lens=24)
 view('WYPlan',(-894,-43),0,0,-20,0,0,0,105,scale=130)
 for k,y,h in [('OLD',-23,9),('NEW',-24,6.9),('BIN',-30,11),('LAN',-22,7.6),('LIN',-17,7)]:
    f=F[k]
    if k=='OLD':view(k,(-972.5182,54.2119),-5.227,33,-45,12,-24,8,4,27)
    else:view(k,f['origin_xy'],f['heading_deg'],8 if k=='NEW'else -1,y,0,0,h,lens=23)
 view('SouthD',B['W1245445293']['centre'],29.872,43,-143,-1,-76,12,54,33)
 view('SouthFront',B['W1245445293']['centre'],29.872,-5,-118,-7,-89,9,2,24)
 view('Wall',(-984,-178),0,12,1,-3,29,1.7,2)
 view('West',(-812,-146),0,20,-340,0,0,0,1050,scale=1022)
