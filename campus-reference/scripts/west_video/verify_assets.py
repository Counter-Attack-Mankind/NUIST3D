"""Independent audit of the exported meshes, texture channels and broad-phase bounds.
Run from project root with python -X utf8 scripts/west_video/verify_assets.py.
"""
import hashlib,io,json,mmap,struct
from collections import Counter
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image

web=Path('web/public')
idx=json.loads((web/'campus.json').read_bytes())
current=json.loads(Path('data/verification-current.json').read_bytes())
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert current['sha256']==idx['source']==sha(Path('NUIST.blend'))
for name,stat in current['assets'].items():
    f=web/name
    assert f.stat().st_size==stat['bytes'] and sha(f)==stat['sha256'],name
def load(p):
    with p.open('rb')as f:g=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    magic,ver,n,size,k=struct.unpack_from('<4s3I4s',g,0)
    assert magic==b'glTF' and ver==2 and n==len(g) and k==b'JSON'
    doc=json.loads(g[20:20+size])
    offset=28+size
    assert struct.unpack_from('<I4s',g,offset-8)==(len(g)-offset,b'BIN\0')
    return doc,g,offset
doc,glb,base=load(web/'campus.glb')
small,opt,other=load(web/'campus.meshopt.glb')
def blob(g,offset,d,i):
    v=d['bufferViews'][i]
    k=offset+v.get('byteOffset',0)
    return g[k:k+v['byteLength']]
assert 'EXT_meshopt_compression' in small['extensionsRequired']
for key in ['images','materials','meshes','nodes','accessors','textures']:assert small[key]==doc[key],key
for im in doc['images']:
    k=im['bufferView']
    assert blob(glb,base,doc,k)==blob(opt,other,small,k),im
wanted={'Paint','Tarmac','Apron','Stone','BlueStone','Boundary','Walk','Repair','Block','Porcelain'}
checked=set()
for m in doc['materials']:
    name=m['name']
    if not name.startswith('NUIST_') or 'occlusionTexture' not in m:continue
    p=m['pbrMetallicRoughness']
    key=name.removeprefix('NUIST_')
    custom=key.startswith('V')
    if custom:key=key[1:]
    refs=p['baseColorTexture'],m['normalTexture'],m['occlusionTexture']
    assert p['metallicRoughnessTexture']==refs[2]
    for tex,suffix in zip(refs,('color','normal','orm')):
        im=doc['images'][doc['textures'][tex['index']]['source']]
        assert im['name']==key+'_'+suffix,im
        if not custom:continue
        with Image.open(io.BytesIO(blob(glb,base,doc,im['bufferView'])))as pic:
            pixels=np.asarray(pic.convert('RGB'))
        assert pixels.shape==(768 if key=='Tarmac' else 512,)*2+(3,)
        if suffix=='normal':
            assert pixels[:,:,2].mean()>209 and pixels[:,:,0].std()>.15,key
        elif suffix=='orm':
            assert pixels[:,:,0].mean()>119 and pixels[:,:,1].mean()>87 and pixels[:,:,2].max()==0,key
        else:assert pixels.std()>1
    checked.add(key)
assert wanted.issubset(checked) and len(checked)>=25
print('PBR',len(checked),'sets, including',len(wanted),'V9 sets. Matched embedded images:',len(doc['images']))

def array(i):
    a=doc['accessors'][i]
    v=doc['bufferViews'][a['bufferView']]
    dtype=np.dtype({5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']])
    width={'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    k=base+v.get('byteOffset',0)+a.get('byteOffset',0)
    return np.ndarray((a['count'],width),dtype,glb,k,(v.get('byteStride',width*dtype.itemsize),dtype.itemsize))
tinted=set()
counts=Counter()
for j,m in enumerate(doc['meshes']):
    for p in m['primitives']:
        att=p['attributes']
        if 'COLOR_0' in att:
            q=att['COLOR_0'];a=doc['accessors'][q]
            assert a['componentType']==5123 and a['normalized']
            c=array(q)
            assert (c[:,0]==c[:,1]).all() and (c[:,1]==c[:,2]).all()
            assert c[:,3].min()==65535
            counts['colors']+=len(c)
            tinted.add(j)
        if 'material' in p and 'baseColorTexture'in doc['materials'][p['material']].get('pbrMetallicRoughness',{}):
            assert 'TEXCOORD_0'in att
            uv=array(att['TEXCOORD_0'])
            assert np.isfinite(uv).all()
            counts['uv']+=1
assert len(tinted)==360, 'unexpected number of meshes with baked visibility'
nodes=doc['nodes']
parent={i:j for j,n in enumerate(nodes)for i in n.get('children',[])}
@lru_cache(None)
def transform(j):
    n=nodes[j]
    x,y,z,w=n.get('rotation',(0,0,0,1))
    r=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    matrix=np.eye(4)
    matrix[:3,:3]=r*np.asarray(n.get('scale',[1,1,1]))
    matrix[:3,3]=n.get('translation',[0,0,0])
    return transform(parent[j])@matrix if j in parent else matrix
boxes=np.fromfile(web/'campus.bin',dtype='<f4').reshape(-1,6)
ids={n for _,n,_ in idx['nodes']}
assert len(boxes)==len(idx['nodes'])==len(ids)
for n in nodes:
    name=n['name']
    if name.startswith(('W6.M ','W6.F ','V9.M ','V9.F ')):assert name not in ids
    if name.startswith('V9.B '):assert name in ids
assert all('V9 '+s in ids for s in ['road','terrace','walk','apron','high path','slope','verge','pit','LIN apron','bridge approach','parking','edge'])
errors=[]
for (j,name,_),box in zip(idx['nodes'],boxes):
    node=nodes[j]
    assert node['name']==name and np.isfinite(box).all()
    matrix=transform(j)
    for p in doc['meshes'][node['mesh']]['primitives']:
        xyz=array(p['attributes']['POSITION'])
        a=xyz@matrix[:3,:3].T+matrix[:3,3]
        counts['vertices']+=len(a)
        assert np.isfinite(a).all()
        err=max((box[:3]-a.min(0)).max(),(a.max(0)-box[3:]).max())
        if err>.001:errors.append((name,round(float(err),5)))
print('Mesh visibility',len(tinted),counts,'collision rows',len(ids),'out of bounds (>1 mm)',len(errors),errors[:8])
assert not errors

