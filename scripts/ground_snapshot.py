"""Blender background: capture world triangles, without changing the scene."""
import bpy, hashlib, json, numpy as np
from pathlib import Path
from collections import Counter

folder=Path(__file__).resolve().parents[1]/'.work/ground'
folder.mkdir(parents=True,exist_ok=True)
hashes={}
parts={}
manifest=[]
for o in bpy.context.scene.objects:
    if o.type!='MESH' or o.hide_render:continue
    group=o.users_collection[0].name
    m=o.data
    if m.name.startswith(('Kiln','Tevy','花坛原型','秋色','银杏')):continue
    if not (group.startswith(('Buildings_', 'Roads','Water','Terrain','Greenery','14 ·','04 · 道路','052 · W5','053 · 人行','中苑 · 场地','中苑 · 盘城','05 · W5','04 · 场地','052 · G')) or o.name.startswith(('WEN-01','East ·','West avenues','KERB','交通 ·','R','Stripe','ENV1','Campus','PATH','WY-WALK'))):continue
    v=np.empty(len(m.vertices)*3,np.float32)
    m.vertices.foreach_get('co',v)
    mat=np.array(o.matrix_world)
    v=v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
    faces=m.loop_triangles
    idx=np.empty(len(faces)*3,np.int32)
    faces.foreach_get('vertices',idx)
    mi=np.empty(len(faces),np.int32)
    faces.foreach_get('material_index',mi)
    hashes[o.name]=hashlib.sha256(v.astype('f').tobytes()+idx.tobytes()+mi.tobytes()+str([m.name for m in o.data.materials]).encode()).hexdigest()
    for j in np.unique(mi):
        xyz=v[idx.reshape(-1,3)[mi==j]]
        if group.startswith('Buildings_'):
            xyz=xyz[xyz[:,:,2].min(axis=1)<.5]
        if not len(xyz):continue
        key=[o.name,group,m.materials[j].name]
        if key in manifest:
            slot=str(manifest.index(key))
            parts[slot]=np.vstack([parts[slot],xyz.astype('f')])
        else:
            parts[str(len(manifest))]=xyz.astype('f')
            manifest.append(key)
(folder/'hashes.json').write_text(json.dumps(hashes,ensure_ascii=False),encoding='utf8')
np.savez(folder/'blend.npz',**parts)
(folder/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False),encoding='utf8')
print(Counter(m for n,g,m in manifest if not g.startswith('Buildings_')).most_common(36))
