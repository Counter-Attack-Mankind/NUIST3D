"""Physical contact and overlap checks for the wheeled assets. Run on the read-back blend."""
import bpy,json
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from pathlib import Path
from collections import Counter
s=bpy.context.scene
trees=[];bikes=[];surfaces=[]
for o in s.objects:
    if o.hide_render or o.type!='MESH':continue
    if o.name.startswith('V9.B cycle-'):bikes.append(o)
    elif o.data.name.startswith(('Tevy','Kiln')) and o.dimensions.z>3:trees.append(o)
    elif o.name.startswith(('V9 road','V9 verge','V9 pit','V9 edge','V9 walk','V9 apron','V9 parking','P8 dorm','West-lawn','V9 slope','PATH-R','WY-WALK')):
        surfaces.append(o)
verts=[];faces=[]
for o in surfaces:
    n=len(verts)
    verts.extend(o.matrix_world@v.co for v in o.data.vertices)
    faces.extend([n+i for i in p.vertices] for p in o.data.polygons)
test=BVHTree.FromPolygons(verts,faces)
def ground(p):
    pt,_,_,_=test.ray_cast(Vector((p.x,p.y,.83)),Vector((0,0,-1)),1.28)
    return round(pt.z-p.z,3) if pt else None
errors=[]
stats=Counter()
for j,o in enumerate(bikes):
    matrix=o.matrix_world
    p=matrix.translation
    def problem(group,info):
        errors.append((group,o.name,tuple(round(x,2)for x in p),info))
        stats[group]+=1
    r=.534 if o.name.startswith('V9.B cycle-0') else .548
    for d in [-r,r]:
        dz=ground(matrix@Vector((d,0,0)))
        if dz is None or abs(dz)>.012:problem('wheel',dz)
    for tree in trees:
        if (p-tree.location).length>2:continue
        v=matrix.inverted()@tree.location
        if abs(v.x)<1.094 and abs(v.y)<.409:problem('tree',tree.name)
    for other in bikes[j+1:]:
        if (p-other.location).length>2.1:continue
        m=matrix.inverted()@other.matrix_world
        if any(abs(v.x)<.811 and abs(v.y)<.478 for v in [m@Vector((k*.19,0,0))for k in range(-4,5)]):problem('overlap',other.name)
print('Parking audit',len(bikes),stats)
print(*errors[:6],sep='\n')
Path('.work/vref/parking.json').write_text(json.dumps(errors))

