"""Cut the old and new GLB collision triangles with vertical planes through the camera.
Output is local to the review. Points are signed right distances and model heights (millimetres).
"""
from pathlib import Path
from functools import lru_cache
import json, math, mmap, struct
import numpy as np

work=Path('.work/vref')
track=json.loads(Path('data/reconstruction/west_video/track.json').read_bytes())
poses=np.array([v['pose'] for v in track])
radius=32.
x,z=poses[:,0],poses[:,2]
cs,sn=np.cos(poses[:,3]),np.sin(poses[:,3])
rx,rz=radius*abs(cs),radius*abs(sn)
def build(folder):
    idx=json.loads((folder/'campus.json').read_bytes())
    boxes=np.fromfile(folder/'campus.bin',dtype='<f4').reshape(-1,6)
    with (folder/'campus.glb').open('rb')as f:g=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    _,_,size,n,_=struct.unpack_from('<4s3I4s',g,0)
    assert size==len(g) and len(boxes)==len(idx['nodes'])
    doc=json.loads(g[20:20+n])
    nodes=doc['nodes']
    parent={j:i for i,obj in enumerate(nodes) for j in obj.get('children',[])}
    @lru_cache(None)
    def matrix(i):
        obj=nodes[i]
        assert 'matrix' not in obj
        a,b,c,d=obj.get('rotation',(0,0,0,1))
        m=np.eye(4)
        m[:3,:3]=np.array([[1-2*(b*b+c*c),2*(a*b-c*d),2*(a*c+b*d)],
            [2*(a*b+c*d),1-2*(a*a+c*c),2*(b*c-a*d)],
            [2*(a*c-b*d),2*(b*c+a*d),1-2*(a*a+b*b)]])*obj.get('scale',(1,1,1))
        m[:3,3]=obj.get('translation',(0,0,0))
        return matrix(parent[i])@m if i in parent else m
    def arr(i):
        a=doc['accessors'][i]
        v=doc['bufferViews'][a['bufferView']]
        w={'SCALAR':1,'VEC3':3}[a['type']]
        dt=np.dtype({5121:'u1',5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']])
        at=28+n+v.get('byteOffset',0)+a.get('byteOffset',0)
        return np.ndarray((a['count'],w),dt,g,at,(v.get('byteStride',w*dt.itemsize),dt.itemsize))
    cuts=[[] for _ in track]
    for (j,name,_),box in zip(idx['nodes'],boxes):
        ts=np.where((box[0]<=x+rx)&(box[3]>=x-rx)&(box[2]<=z+rz)&(box[5]>=z-rz))[0]
        if not len(ts):continue
        obj=nodes[j];assert obj['name']==name
        mat=matrix(j)
        for p in doc['meshes'][obj['mesh']]['primitives']:
            assert p.get('mode',4)==4
            v=arr(p['attributes']['POSITION'])@mat[:3,:3].T+mat[:3,3]
            ids=arr(p['indices']).reshape(-1,3)
            for t in ts:
                c,s=cs[t],sn[t]
                dx=v[:,0]-x[t];dz=v[:,2]-z[t]
                d=dx*s+dz*c
                a,b,h=(d[k]<0 for k in ids.T)
                hit=ids[(a!=b)|(b!=h)]
                if not len(hit):continue
                u=dx*c-dz*s
                hit=hit[(np.amin(u[hit],axis=1)<radius)&(np.amax(u[hit],axis=1)>-radius)]
                if not len(hit):continue
                other=hit[:,[1,2,0]]
                edge=(d[hit]<0)!=(d[other]<0)
                start,end=hit[edge],other[edge]
                f=d[start]/(d[start]-d[end])
                def lerp(buf):return buf[start]+f*(buf[end]-buf[start])
                pair=np.stack((lerp(u),lerp(v[:,1])),axis=1).reshape(-1,4)
                cuts[t].append(pair)
    rows=[]
    for chunks in cuts:
        pairs=np.concatenate(chunks)
        swap=pairs[:,0]>pairs[:,2]
        pairs[swap]=pairs[swap][:,[2,3,0,1]]
        pairs=np.rint(pairs*1000).astype(np.int32)
        pairs=pairs[np.any(pairs[:,:2]!=pairs[:,2:],axis=1)]
        rows.append(np.unique(pairs,axis=0).ravel().tolist())
    print(folder,'total segments',sum(map(len,rows))//4)
    return rows
def below(row):
    pts=np.asarray(row).reshape(-1,4)
    k=pts[(pts[:,0]<=0)&(pts[:,2]>=0)&(pts[:,0]!=pts[:,2])]
    vals=k[:,1]-k[:,0]*(k[:,3]-k[:,1])/(k[:,2]-k[:,0])
    return max(vals[vals<3250])/1000
if __name__=='__main__':
    data=[]
    for loc,ref in [(work,'previous'),(Path('web/public'),'after')]:
        panels=build(loc)
        heights=[below(row)for row in panels]
        expected=[h for _,h in json.loads((work/ref/'report.json').read_bytes())['ground']]
        errors=np.abs(np.array(heights)-expected)
        print(ref,'bounds',min(heights),max(heights),'max deviation',errors.max(),'over 5mm',np.where(errors>.005)[0][:20])
        data.append(panels)
    (work/'sections.js').write_text('const cuts='+json.dumps(data,separators=(',',':'))+';\n',encoding='utf8')
