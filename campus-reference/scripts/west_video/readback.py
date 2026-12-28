"""Gate prior to replacing main. Read-only. See also scripts/check_scene.py."""
import bpy,json,math,hashlib
from collections import Counter
from pathlib import Path
s=bpy.context.scene
assert s.get('westVideo')=='V9.1' and s.get('westAmbient')=='V9.2'
assert s.get('personal')=='P8-v1' and s.get('west6')
obs=[o for o in s.objects if o.type=='MESH' and not o.hide_render]
meshes=set(o.data for o in obs)
assert all(math.isfinite(z) for m in meshes for v in m.vertices for z in v.co)
assert len([o for o in obs if o.name.startswith('V9.B cycle-')])==218
assert len([o for o in obs if o.get('P8')=='row C'])==57
assert all(o.data==s.objects['T0056'].data for o in obs if o.get('P8')=='row C')
assert s.objects['WY9-10-stairs'].data==s.objects['WY9-10 · 西门与三级台阶'].data
for name,width,height,base in [('西苑 · 行道.008',3.14,1.64,.018),('西苑 · 行道.010',4.76,4.29,-.035),
        ('T0829',4.02,2.58,-.028),('V9 track hedge crown',4.16,4.53,-.042),('T0961',2.43,1.29,-.038)]:
    o=s.objects[name]
    assert o.get('plant_proxy')==o.data.name and o.get('species_variant') is None
    assert abs(o.dimensions.x-width)<.001 and abs(o.dimensions.z-height)<.001, name
    assert abs(o.location.z+o.scale.z*o.bound_box[0][2]-base)<.001, name
for o in obs:
    if o.name.startswith(('V9.M ','V9.F ')):assert not o.get('collision',True), o.name
    if o.name.startswith('V9.B cycle-'):assert o['collision']
for key in ['Block','Paint','Tarmac','Apron','Walk','Boundary','Stone','Repair','Porcelain','BlueStone']:
    m=bpy.data.materials['NUIST_V'+key]
    tex=[n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
    assert len(tex)==3 and all(i.packed_file for i in tex)
vis=[m for m in meshes if 'WestVisibility' in m.color_attributes]
assert len(vis)>300
assert all(m.color_attributes.active_color.name=='WestVisibility' for m in vis)
assert not json.loads(Path('.work/vref/clearance.json').read_bytes())
assert not json.loads(Path('.work/vref/parking.json').read_bytes())
ro=json.loads(Path('.work/vref/road_qa.json').read_bytes())
assert not ro['trees'] and all('bollard' in k or 'portable ramp' in k for k in ro['issues'])
counts=Counter([o.name.split(' ')[0] for o in obs if o.name.startswith('V9')])
print('VIDEO PASS',counts,len(obs),len(meshes),len(vis),sum(len(m.loops)for m in vis),hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest())

