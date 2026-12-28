"""Orthographic campus locator in physical metres. Classify actual GLB horizontal surfaces by material."""
from pathlib import Path
import sys,struct,json,os,re
os.environ['OPENBLAS_NUM_THREADS']='1'
sys.path[:0]=['.work/six/packages','.work/vref/fit']
import numpy as np,cv2 as cv
from scipy.spatial.transform import Rotation
from functools import lru_cache
b=Path('.work/dual')
with Path('web/public/campus.glb').open('rb')as f:
    f.seek(12)
    n=struct.unpack('<I',f.read(4))[0];f.read(4)
    d=json.loads(f.read(n))
    f.read(8);buf=f.read()
@lru_cache(maxsize=None)
def array(i):
    a=d['accessors'][i];v=d['bufferViews'][a['bufferView']]
    assert not v.get('byteStride')
    k={'SCALAR':1,'VEC3':3}[a['type']]
    return np.frombuffer(buf,{5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
basis=np.eye(4)
rgba=['#e9efe8','#c9debf','#79b5c6','#fffcf3','#ebe4ce','#d89d8a','#8fbd91','#94a9b6','#718c9e','#4a6a79']
rgb=np.array([list(bytes.fromhex(p[1:]))[::-1]for p in rgba],np.uint8)
def classify(name,material,h):
    if material=='Water':return 2
    if re.search(r'leaves|Bark|Leaf|leaves|bark|leav|needle|flower|petal|叶|枝|twig|blossom|冠',material):return 0
    if re.search(r'Grass|Lawn|草',material):return 1
    if re.search(r'[Aa]sphalt|[tT]armac|Road',material):return 3
    if re.search('田径场|运动场|球场|网球|风云赛场|跑道|篮球',name):
        return 5 if re.search('Track|cinder|rust|red|runup|跑道|红',material)else 6
    return 4
def prepare(index,parent):
    o=d['nodes'][index];m=np.eye(4)
    m[:3,:3]=Rotation.from_quat(o.get('rotation',[0,0,0,1])).as_matrix()*np.array(o.get('scale',[1,1,1]))
    m[:3,3]=o.get('translation',[0,0,0]);m=parent@m
    for c in o.get('children',[]):prepare(c,m)
    if 'mesh'not in o:return
    name=o['name']
    if re.match(r'^(V9|D10|W6)\.[FM]|共享|[Tt]evy',name):return
    for p in d['meshes'][o['mesh']]['primitives']:
        mat=d['materials'][p['material']]['name'] if 'material'in p else ''
        cls=classify(name,mat,0)
        if not cls:continue
        pts=array(p['attributes']['POSITION'])@m[:3,:3].T+m[:3,3]
        if np.any(np.ptp(pts[:,[0,2]],axis=0)<.72):continue
        vs=pts[array(p['indices'])]
        v=vs[:,1]-vs[:,0];u=vs[:,2]-vs[:,0]
        use=np.abs(v[:,0]*u[:,2]-v[:,2]*u[:,0])>.95
        if not np.any(use):continue
        vs=vs[use]
        centre=vs.mean(axis=1)
        z=centre[:,1];height=z+np.where((centre[:,0]>340)&(centre[:,2]<10),10.,0.)
        kinds=np.full(len(vs),cls,np.int32)
        if cls==4:kinds=np.where(height>4,7+(height>18).astype(int)+(height>37).astype(int),4)
        faces.append(vs[:,:,[0,2]])
        tags.append(kinds)
        depth.append(z)
faces=[];tags=[];depth=[]
for i in d['scenes'][d['scene']]['nodes']:prepare(i,basis)
xy=np.concatenate(faces);idx=np.concatenate(tags);z=np.concatenate(depth)
print(len(xy),np.bincount(idx))
im=np.zeros((3600,7200),np.uint8)
uv=np.rint((xy+[1200,600])*3*16).astype(np.int32)
for i in np.argsort(z):cv.fillConvexPoly(im,uv[i],int(idx[i]),shift=4)
# Remove small triangulation edges between high canopy and roof pieces.
img=rgb[im]
border=cv.morphologyEx((im>6).astype('uint8'),cv.MORPH_GRADIENT,np.ones((3,3),'uint8'))
img[border!=0]=[132,118,95]
img=cv.resize(img,(4800,2400),interpolation=cv.INTER_AREA)
cv.imwrite(str(b/'plan.png'),img,[cv.IMWRITE_PNG_COMPRESSION,7])
cv.imwrite(str(b/'locator.jpg'),cv.resize(img,(900,450),interpolation=cv.INTER_AREA))

