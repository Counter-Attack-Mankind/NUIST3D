"""Blender side of Central audit. Ground projections include all components sharing source_id."""
import sys,os,hashlib,struct
sys.path.insert(0,os.path.dirname(__file__))
from geometry import *
from scene import stats
D=R/'data/central'
def fingerprint(o):
    h=hashlib.sha256()
    matrix=o.matrix_world.copy()
    if o.get('grade_z'):
        assert abs(o['grade_z']-read(D/'relief.json')['east'])<.0001
        matrix.translation.z-=o['grade_z']
        if abs(matrix.translation.z)<1e-6:matrix.translation.z=0.
    h.update(str(tuple(tuple(round(x,5) for x in r)for r in matrix)).encode())
    h.update(str([m.name for m in o.data.materials]).encode())
    for v in o.data.vertices:h.update(struct.pack('<3f',*v.co))
    for f in o.data.polygons:h.update(struct.pack('<'+'i'*(len(f.vertices)+1),*f.vertices,f.material_index))
    return h.hexdigest()
def extract(which):
    bases={};protected={};ids={b['id'] for b in read(R/'data/campus/buildings.json') if b['zone']=='Central' and b['active']}
    if which=='central-after':
        ids.update(x['id']for x in read(D/'south.json')['buildings'])
        ids.remove('W862959362');ids.update(h['id']for h in read(D/'lakeside.json')['halls'])
    for o in S.objects:
        if o.type!='MESH' or o.hide_render:continue
        key=o.get('id') or o.get('source_id')
        if o.get('academic_id'):
            # Roof additions affect the highest point but do not redefine the footprint.
            continue
        if key not in ids:
            if any(c.name.startswith(('Buildings_West','Buildings_East','05','04 · 雕塑')) for c in o.users_collection) or o.get('detail_id') or o.get('species_variant'):
                protected[o.name]=fingerprint(o)
            continue
        row=bases.setdefault(key,dict(parts=[],ground=[],roof=[],sloped=0,entrance=False,z=-1))
        row['parts'].append(o.name)
        vs=[o.matrix_world@v.co for v in o.data.vertices]
        row['z']=max(row['z'],max(v.z for v in vs))
        if o.get('id'):
            row.update(name=o.get('name'),h=o.get('height_m'),levels=o.get('levels_est'))
            row['finish']=o.get('facade_type','')
        if any(t in o.name for t in ('入口','柱廊','台阶','雨棚')):row['entrance']=True
        for f in o.data.polygons:
            if .3<f.normal.z<.998 and f.center.z>3:row['sloped']+=f.area
            if .1<f.center.z<1.2 and f.normal.z>.9 and f.area>2:row['entrance']=True
            pts=[vs[i] for i in f.vertices];z=pts[0].z
            if max(abs(p.z-z)for p in pts)>.001:continue
            if -.3<=z<=.01:row['ground'].append([list(p.xy) for p in pts])
            if z>=3 and f.area>1:row['roof'].append([list(p.xy) for p in pts])
    for o in S.objects:
        if o.get('academic_id') in bases:
            row=bases[o['academic_id']]
            row['z']=max(row['z'],max((o.matrix_world@v.co).z for v in o.data.vertices))
            row['sloped']+=sum(f.area for f in o.data.polygons if .3<f.normal.z<.998)
            row['entrance']=True;row['parts'].append(o.name)
    assert set(bases)==ids
    save(L/(which+'.json'),dict(buildings=bases,protected=protected,stats=stats(),tree_conflicts=S.get('central_tree_conflicts',''),gate=list(S.objects['中苑南门'].location.xy)))
def view(which):
    cam=S.camera
    eye=(-145,-1240,1820);target=(-145,-47,0)
    cam.location=eye;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO';cam.data.ortho_scale=1330;cam.data.clip_start=10;cam.data.clip_end=4500
    S.render.engine='BLENDER_WORKBENCH';S.render.resolution_x=1600;S.render.resolution_y=1180
    S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG'
    S.display.shading.color_type='MATERIAL';S.display.shading.light='STUDIO'
    S.display.shading.show_cavity=True;S.display.shading.cavity_type='WORLD'
    S.display.shading.show_shadows=True
    S.display.shading.shadow_intensity=.28
    S.view_settings.exposure=.88
    S.render.filepath=str(L/(which+'.png'))
    bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    extract(sys.argv[-1]);view(sys.argv[-1])

def apply():
    settings=read(D/'review_input.json')
    records={b['id']:b for b in read(R/'data/campus/buildings.json') if b['zone']=='Central' and b['active']}
    changed=[]
    for o in S.objects:
        k=o.get('id')
        if k not in records:continue
        b=records[k]
        o['central_review']=k
        o['dimension_basis']='OSM/校图估算，非竣工实测'
        if k in settings['aliases']:
            o['original_name']=o['name'];o['name']=settings['aliases'][k]
            o.name=k+' · '+o['name']
        if k in settings['depth']:
            p=Vector((*b['centre'],0))
            a=radians(b['angle_deg']);normal=Vector((-sin(a),cos(a),0))
            f=settings['depth'][k]/b['width_m']
            world=o.matrix_world.copy();local=world.inverted()
            if o.data.users>1:o.data=o.data.copy()
            for v in o.data.vertices:
                pt=world@v.co
                v.co=local@(pt+normal*((pt-p).dot(normal)*(f-1)))
            o.data.update()
            o['original_width_m']=b['width_m'];o['width_m']=settings['depth'][k]
            o['dimension_basis']='官方平面屋顶宽度估计，楼间距与 real.png 复核；保持原轴与高度'
            o['central_source']='data/central/review_input.json'
            if 'footprint_m2' in o:o['footprint_m2']=b['footprint_m2']*f
            o['model_ground_m2']=o['footprint_m2']
            changed.append(k)
    assert set(changed)==set(settings['depth'])
    c=bpy.data.collections.new('中苑 · 场地与园路');S.collection.children.link(c)
    for o in list(S.objects):
        if o.name.startswith('Central · '):
            for old in list(o.users_collection):old.objects.unlink(o)
            c.objects.link(o);o['source']='校图平面描线，宽度估算'
        if o.name.endswith(' 1057168413'):
            o.name='风云赛场 · 1057168413';o['osm_way']='1057168413';o['source']='OSM外框、校图和用户航片，内部布局估算'

    from mathutils.geometry import intersect_point_tri_2d
    source=read(D/'south.json')
    gate=S.objects['中苑南门'];gate['previous_xy']=list(gate.location.xy)
    gate.location=(*source['gate']['axis'],0)
    gate.rotation_euler.z=radians(source['gate']['edge_angle_deg']-29.09)
    gate['central_source']=source['gate']['source']
    C['Central']=bpy.data.collections['Buildings_Central']
    removed=[]
    for b in source['buildings']:
        m=Mesh();m.prism(b['footprint'],-.08,b['height_m']+.08,'White',b['holes'],top='Roof')
        xy=tuple(sum(v)/len(v) for v in zip(*b['footprint']))
        obj=m.finish(b['id']+' · '+b['name'],'Central',xy)
        for key in ['id','name','height_m','levels_est','poi']:obj[key]=b[key]
        obj['zone']='Central';obj['source']=source['evidence'];obj['confidence']='低，估算';obj['central_review']=b['id']
        # Old procedural trees whose trunk centres lie inside a newly evidenced wall.
        for t in list(S.objects):
            if not t.name.startswith('Tree ') or t.hide_render or not (-60<t.location.x<40 and -260<t.location.y<-200):continue
            if any(intersect_point_tri_2d(t.location.xy,*[Vector(m.v[i]).xy for i in f])for f in m.f if len(f)==3):
                removed.append(t.name);t.hide_render=True;t.hide_viewport=True
    S['central_tree_conflicts']=','.join(removed)
    S['central_stage']='2024–2025 · 中苑地理复核与白模校正'
