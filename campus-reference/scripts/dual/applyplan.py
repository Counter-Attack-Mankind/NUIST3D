"""Preserve outside faces, original UVs, object properties, and material slots."""
from kit import *
def splice(o,ids,add):
    m=o.data
    assert m.users==1 and len(m.uv_layers)<=1 and not m.color_attributes,o.name
    bm=bmesh.new();bm.from_mesh(m)
    bm.faces.ensure_lookup_table()
    uv=bm.loops.layers.uv.active
    bmesh.ops.delete(bm,geom=[bm.faces[i]for i in ids],context='FACES')
    for mat,pts,tex in add:
        f=bm.faces.new([bm.verts.new(p)for p in pts])
        f.material_index=mat
        if uv:
            for l,t in zip(f.loops,tex):l[uv].uv=t
    bm.to_mesh(m);bm.free();m.update()
    assert not m.validate(),o.name
    assert min(p.area for p in m.polygons)>1e-10,o.name
pending={}
def apply_all():
    for name,(ids,add) in pending.items():
        splice(S.objects[name],ids,add)
    pending.clear()
def insert(site,file,scale=None,replace=None):
    data=read(ROOT/(file+'.json'))
    for name,(ids,add) in data['patches'].items():
        obj=S.objects[name]
        assert obj.matrix_world==Matrix.Identity(4)
        old,fresh=pending.setdefault(name,([],[]))
        assert not set(old).intersection(ids),(name,set(old).intersection(ids))
        old.extend(ids);fresh.extend(add)
        obj['dualCut']=site.ref
        effects.append([site.key,name,site.ref,'cut'])
    loc=Site(site.key,site.ref,data['origin'],site.angle)
    for label,faces in data['faces'].items():
        q=Parts()
        for mat,points in faces:q.plate(points,mat)
        q.create(loc,label,scale=(scale or {}).get(label,3.6),replace=(replace or {}).get(label))
    return loc

