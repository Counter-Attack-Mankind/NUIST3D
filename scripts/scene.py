import sys,os,time,collections
sys.path.insert(0,os.path.dirname(__file__))
from geometry import *
def stats():
    os=[o for o in S.objects if o.type=='MESH' and not o.hide_render]
    meshes=set(o.data for o in os)
    return dict(objects=len(os),unique=len(meshes),instances=len(os)-len(meshes),
                faces=sum(len(o.data.polygons) for o in os),unique_faces=sum(len(m.polygons) for m in meshes))
def snapshot():
    rows=[];trees=[];solid=[];tops=[];library=[]
    oldtrees=[]
    for o in S.objects:
        if o.type!='MESH' or o.hide_render:continue
        key=o.users_collection[0].name
        if key.startswith('052 · T'):
            trees.append([o.name,*o.location.xy,o.scale.x,o.scale.z]);continue
        if o.name.startswith('Tree '):
            oldtrees.append([o.name,*o.location.xy,o.dimensions.z])
            continue
        plane=key in ['Roads','Sports','Terrain','Water','Greenery'] or key.startswith(('053 · 人行','052 · W5')) or o.name.startswith(('West-lawn','turf-','1316148870'))
        if not plane and o.location.x>0:continue
        vs=[tuple(o.matrix_world@v.co) for v in o.data.vertices]
        if not vs: continue
        zmax=max(p[2] for p in vs)
        if (o.get('id') or o.get('source_id'))=='W862952701':
            for face in o.data.polygons:
                if all(abs(vs[i][2])<.001 for i in face.vertices):
                    library.append([vs[i][:2] for i in face.vertices])
        if plane and zmax>.17:continue
        if not plane and not key.startswith(('Buildings_West','053 · 宿舍','053 · 商业','053 · 教学','052 · W3','05 · W1','05 · W3','053 · 校园','052 · G')):continue
        for p in o.data.polygons:
            pts=[vs[i] for i in p.vertices]
            z=pts[0][2]
            if any(abs(v[2]-z)>.0001 for v in pts): continue
            xy=[v[:2] for v in pts]
            if not plane:
                if -.3<=z<=.01:solid.append(xy)
            elif abs(z-zmax)<.0001 or key=='Sports':
                rows.append([o.name,o.data.materials[p.material_index].name,round(z,5),xy])
        if o.get('id')=='W1245445293':
            tops=[v for v in vs if v[2]>=65]
    save(L/'input.json',dict(rows=rows,trees=trees,oldtrees=oldtrees,solid=solid,tops=tops,library=library))
    save(L/'before.json',stats())
def render(name,eye,target,width=0,engine='BLENDER_EEVEE'):
    cam=S.camera;cam.location=eye;cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    c=cam.data;c.type='ORTHO' if width else 'PERSP';c.ortho_scale=width or 50;c.lens=31;c.clip_start=10 if width else .16;c.clip_end=4800 if width else 1100
    S.render.engine=engine;S.render.resolution_percentage=100;S.render.resolution_x=1200;S.render.resolution_y=750
    S.render.image_settings.file_format='PNG';S.render.filepath=str((L/'preview' if '--preview' in sys.argv else R/'renders')/name)+'.png'
    S.render.film_transparent=False;S.render.use_compositing=False
    S.render.image_settings.color_mode="RGB"
    S.eevee.taa_render_samples=6
    if engine=='CYCLES':
        S.cycles.samples=4;S.cycles.max_bounces=3;S.cycles.use_denoising=True
    start=time.perf_counter();bpy.ops.render.render(write_still=True)
    return round(time.perf_counter()-start,2)
aerial=((20,-1660,2200),(20,0,0),2510)
if sys.argv[-1]=='snapshot':
    snapshot()
    save(L/'old-time.json',None if "--central" in sys.argv else render('local/before',*aerial))


def retile():
    from lakeside import material
    for i,tone in enumerate([(.16,.32,.047),(.24,.35,.059),(.38,.41,.085)]):
        material('Crop'+str(i),tone)
    previous,rows,qa=read(L/'surface.json')
    groups=collections.defaultdict(list)
    for name,mat,z,v,f in rows:groups[name].append((mat,z,v,f))
    for name in previous:
        if name not in groups:
            assert name in qa['consumed'] and name.split()[0] in west.cfg['street']['profiles']
            bpy.data.objects.remove(S.objects[name],do_unlink=True)
    for name,parts in groups.items():
        o=S.objects.get(name)
        q=Mesh()
        for m,z,v,f in parts:
            offset=len(q.v);q.v.extend(v)
            for face in f:q.face(tuple(j+offset for j in face),m)
        C['surface']=o.users_collection[0] if o else bpy.data.collections['Roads']
        obj=q.finish('surface','surface')
        # Rounding a kilometre-scale XY into Blender float32 may collapse tiny cut slivers.
        import bmesh
        bm=bmesh.new();bm.from_mesh(obj.data)
        bad=[p for p in bm.faces if p.calc_area()<=1e-9]
        if bad:
            bmesh.ops.delete(bm,geom=bad,context='FACES')
            bm.to_mesh(obj.data)
        bm.free()
        if name=='Avenue beds':west.shrubs(obj)
        if name=='West avenues' or name.startswith(('PATH-','WY-WALK','South-entry','CC terrace')):
            obj.data.materials[0]=M['West asphalt' if name=='West avenues' else 'West pavement']
        elif name.startswith('R') and all(v.co.x< -560 for v in obj.data.vertices):
            for i,m in enumerate(obj.data.materials):
                if m.name in ('Road','Walk'):obj.data.materials[i]=M['West asphalt' if m.name=='Road' else 'West pavement']
        if o:
            for k in o.keys():obj[k]=o[k]
            bpy.data.objects.remove(o,do_unlink=True)
        obj.name=name;obj.data.name=name
        if name=='West avenues':obj['profile_ids']=','.join(west.cfg['street']['profiles'])
        if name.startswith('CC '):obj['source']='P503 estimated'
    assert qa['after_pair_m2']<.01 and qa['through'] and min(qa['wy_access_m'])>4
    assert qa['wy_solid_m2']<.01 and not qa['trunks_on_avenues']
    return qa

def duplicates():
    # Remove exact duplicate faces in each independent building mesh.
    count=0
    for o in S.objects:
        if o.type!='MESH' or not any(c.name.startswith('Buildings_') for c in o.users_collection):continue
        seen=set();duplicate=[]
        vs=[tuple(v.co) for v in o.data.vertices]
        for p in o.data.polygons:
            key=tuple(sorted(vs[i]for i in p.vertices))
            if key in seen:duplicate.append(p.index)
            seen.add(key)
        if duplicate:
            import bmesh
            bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table()
            bmesh.ops.delete(bm,geom=[bm.faces[i]for i in duplicate],context='FACES_ONLY')
            bm.to_mesh(o.data);bm.free();count+=len(duplicate)
    return count

def display():
    for c in bpy.data.cameras:c.clip_start=.35;c.clip_end=4900
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                for sp in area.spaces:
                    if sp.type=='VIEW_3D':
                        sp.clip_start=.5;sp.clip_end=4800;sp.shading.color_type='MATERIAL'
                        sp.overlay.show_overlays=False;sp.region_3d.view_perspective="ORTHO"
                        sp.region_3d.view_distance=1440;sp.region_3d.view_location=(0,0,0)
                        sp.region_3d.view_rotation=Vector((0,1,-1.5)).to_track_quat('-Z','Y')
def build():
    import finish,foliage
    finish.lighting()
    west.shops()
    qa=retile();qa['duplicate_faces']=duplicates()
    import central_scene
    central_scene.apply()
    import lakeside
    lakeside.apply(qa['central']['lakeside'])
    import campus_detail
    campus_detail.apply()
    west.statue()
    if '--unbranded' not in sys.argv:west.lin()
    qa['other_entrances_unconfirmed']=west.entrance()
    qa['trees']=foliage.plant(set(qa['avenue_trees']))
    import central_finish
    qa['spring']=central_finish.finish()
    import landmarks
    qa['landmarks']=landmarks.apply()
    import courtyards
    qa['relief']=courtyards.apply()
    import east
    qa['east']=east.apply()
    import perimeter
    qa['perimeter']=perimeter.apply()
    display()
    S['notice']='2024–2025 西苑、中苑与东苑 · 形态与尺寸估算 · © OpenStreetMap contributors ODbL'
    S['branding']='local reference only' if '--unbranded' not in sys.argv else 'omitted'
    S.render.use_persistent_data=False
    bpy.context.view_layer.update()
    timings={}
    def shot(k,*args):
        if "--central" in sys.argv:return
        foliage.lod(args[0] if len(args)==2 or not args[2] else (0,0,2000))
        timings[k]=render(k,*args)
    shot('campus',*aerial)
    shot('West',(-900,-803,1290),(-809,-125,0),1390)
    shot('street',(*frame((-837,-190),29.3,24,-16),2.47),(*frame((-837,-190),29.3,7,-11),3.22))
    shot('square',(*frame((-837,-190),29.3,-1,-11),1.7),(*frame((-837,-190),29.3,-1,7),3.35))
    shot('linjiang',(-698,-217,35),(-653,-274,59))
    shot('linjiang-south',(-598,-356,39),(-641,-294,60))
    shot('courts',(-1019,-484,338),(-872,-224,0),278)
    shot('canopy',(-792,-232,1.78),(-813,-173,5.3))
    shot('wy-east',(-730,29.1,1.74),(-741,28.6,2.65))
    shot('wy-west',(-759,28,1.74),(-747,28.4,2.65))
    road=((-856.7,4,1.86),(-861,43,3.48))
    shot('avenue',*road)
    shot('avenue-cycles',*road,0,'CYCLES')
    foliage.lod()
    S.render.engine='BLENDER_EEVEE';S.render.filepath='//renders/preview.png'
    cam=S.camera;cam.location=aerial[0];cam.rotation_euler=(Vector(aerial[1])-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO';cam.data.ortho_scale=aerial[2];cam.data.clip_start=10;cam.data.clip_end=4800
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.view_layer.update()
    qa.update(before=read(L/'before.json'),after=stats(),seconds=timings,previous_seconds=read(L/'old-time.json'))
    bpy.ops.wm.save_as_mainfile(filepath=str(L/'ready.blend'),compress=True)
    save(L/'result.json',qa)
if __name__=='__main__' and 'build' in sys.argv:
    import west
    build()
