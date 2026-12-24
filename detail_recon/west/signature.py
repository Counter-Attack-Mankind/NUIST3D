"""Stable geometry/material fingerprint for the protected V0.4 objects."""
from hashlib import sha256
from array import array
def signature(obj):
    h=sha256()
    h.update(str((obj.name,obj.type,sorted(c.name for c in obj.users_collection),obj.hide_render,obj.hide_viewport)).encode())
    h.update(array('f',[v for r in obj.matrix_world for v in r]).tobytes())
    if obj.type=='MESH':
        m=obj.data
        for seq,key,fmt,n in [(m.vertices,'co','f',3),(m.loops,'vertex_index','i',1),(m.polygons,'loop_start','i',1),(m.polygons,'material_index','i',1)]:
            v=array(fmt,[0])*(len(seq)*n);seq.foreach_get(key,v);h.update(v.tobytes())
        h.update(str([(mat.name,tuple(mat.diffuse_color))for mat in m.materials]).encode())
    return h.hexdigest()
