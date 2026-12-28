import bpy
from mathutils import Vector
for o in bpy.context.scene.objects:
    if o.type!='MESH' or not o.get('dualFilm'):continue
    if o.get('dualAngle') is not None:
        from mathutils import Matrix
        from math import radians
        target=Matrix.Translation(Vector(o['dualOrigin']))@Matrix.Rotation(radians(o['dualAngle']),4,'Z')
        assert max((a-b).length for a,b in zip(o.matrix_world,target))<.002,o.name
    if o.get('dualOrigin') is not None and (Vector(o['dualOrigin'])-o.matrix_world.translation).length>.002:
        print(o.name,'parent',o.parent,'constraints',len(o.constraints),'location',o.location,'world',o.matrix_world.translation,'delta',o.delta_location)
    if "球罩" in o.name:print(o.name,o.matrix_world, min(p.co.z for p in o.data.vertices),max(p.co.z for p in o.data.vertices))

