"""Run after ground_snapshot.py. Check final scene and uncompressed GLB independently."""
from pathlib import Path
import json,struct,sys
from collections import defaultdict
import numpy as np
import shapely as sh

root=Path(__file__).resolve().parents[1]
import argparse
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('tag',nargs='?',default='check')
parser.add_argument('--input',type=Path,default=root/'.work/ground',help='Folder with snapshot and optional original campus.glb')
args=parser.parse_args()
work=args.input
manifest=json.loads((work/'manifest.json').read_bytes())


def glb_parts():
    raw=((work/'campus.glb') if (work/'campus.glb').exists() else (root/'web/public/campus.glb')).read_bytes()
    size,=struct.unpack_from('<I',raw,12)
    doc=json.loads(raw[20:20+size])
    def read(i):
        a=doc['accessors'][i]
        b=doc['bufferViews'][a['bufferView']]
        dtype={5123:'<u2',5125:'<u4',5126:'<f4',5121:'u1'}[a['componentType']]
        count={'VEC3':3,'SCALAR':1}[a['type']]
        step=np.dtype(dtype).itemsize
        return np.ndarray((a['count'],count),dtype,raw,28+size+b.get('byteOffset',0)+a.get('byteOffset',0),
                          (b.get('byteStride',step*count),step))
    lookup={(name,m):i for i,(name,g,m) in enumerate(manifest)}
    def walk(i,parent):
        n=doc['nodes'][i]
        if 'matrix' in n:
            mat=np.array(n['matrix']).reshape(4,4).T
        else:
            x,y,z,w=n.get('rotation',[0,0,0,1])
            k=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
            mat=np.eye(4)
            mat[:3,:3]=(np.eye(3)+2*(w*k+k@k))*n.get('scale',[1]*3)
            mat[:3,3]=n.get('translation',[0]*3)
        mat=parent@mat
        if 'mesh' in n:
            for p in doc['meshes'][n['mesh']]['primitives']:
                key=n['name'],doc['materials'][p['material']]['name']
                if key not in lookup:continue
                v=read(p['attributes']['POSITION'])@mat[:3,:3].T+mat[:3,3]
                t=(v[:,[0,2,1]]*[1,-1,1])[read(p['indices']).reshape(-1,3)]
                yield lookup[key],t
        for j in n.get('children',[]):yield from walk(j,mat)
    for i in doc['scenes'][doc['scene']]['nodes']:yield from walk(i,np.eye(4))


def category(n,g,m):
    if g.startswith('Buildings_'):return 'building'
    if n.startswith('交通 ·') or (n.startswith('盘城新街 · 路缘') and m=='中苑 · chalk'):return 'paint'
    if n.startswith(('KERB','ENV1')):return 'curb'
    if m in ('Road','West asphalt'):return 'road'
    if m in ('Walk','West pavement','Track','W · Plaza') or n.startswith('Stripe'):return 'walk'
    if m in ('Grass','Lawn','052 Turf','中苑 · 春草'):return 'grass'
    if m=='Water':return 'water'
    if '下穿' in g:return 'tunnel'
    return 'skip'


def inspect(parts):
    faces=[];owners=[];seen=set()
    cats=np.array([category(*r) for r in manifest])
    for i,t in parts:
        seen.add(i)
        if cats[i]=='skip':continue
        normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
        top=normal[:,2]>.65*np.linalg.norm(normal,axis=1)
        if cats[i]=='building':top=(np.abs(normal[:,2])>.85*np.linalg.norm(normal,axis=1))&(t[:,:,2].max(1)<.5)
        faces.append(t[top])
        owners.extend([i]*int(top.sum()))
    missing=[n for i,(n,g,m) in enumerate(manifest) if i not in seen and cats[i]!='skip']
    tri=np.concatenate(faces).astype(float)
    ids=np.array(owners)
    polys=sh.polygons(tri[:,:,:2])
    normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    xy=tri[:,0,:2]
    grad=-normals[:,:2]/normals[:,2,None]
    def height(idx,points):
        return tri[idx,0,2]+np.sum((points-xy[idx])*grad[idx],axis=1)
    tree=sh.STRtree(polys)
    report=defaultdict(lambda:[0,0,0,None])
    for start in range(0,len(tri),2500):
        a,b=tree.query(polys[start:start+2500],predicate='intersects')
        a+=start
        ca,cb=cats[ids[a]],cats[ids[b]]
        use=(a<b)&(np.isin(ca,['paint','road','walk','curb'])|np.isin(cb,['paint','road','walk','curb']))
        a,b=a[use],b[use]
        inter=sh.intersection(polys[a],polys[b])
        area=sh.area(inter)
        ok=area>1e-5
        if not ok.any():continue
        pt=sh.get_coordinates(sh.point_on_surface(inter[ok]))
        a,b=a[ok],b[ok]
        ha,hb=height(a,pt),height(b,pt)
        # For two planes the extrema of the gap occur at polygon vertices.
        corners,ix=sh.get_coordinates(inter[ok],return_index=True)
        delta=height(a[ix],corners)-height(b[ix],corners)
        lo=np.full(len(a),np.inf)
        hi=np.full(len(a),-np.inf)
        np.minimum.at(lo,ix,delta)
        np.maximum.at(hi,ix,delta)
        for i,j,d,s,p,z,low,high in zip(ids[a],ids[b],ha-hb,area[ok],pt,ha,lo,hi):
            c1,c2=cats[i],cats[j]
            if 'building' in (c1,c2):
                if abs(d)>.35:continue
                kind='foundation'
            elif 'paint' in (c1,c2) and c1!=c2:
                hmin,hmax=(low,high) if c1=='paint' else (-high,-low)
                if hmin>.005 and hmax<.025 and 'road' in (c1,c2):continue
                kind='marking'
            elif low>.35 or high<-.35:continue
            elif max(abs(low),abs(high))<.0005:kind='coplanar'
            elif low<-.0005 and high>.0005:kind='crossing'
            elif low<.01 and high>-.01:kind='near'
            else:kind='layer'
            if i>j:i,j=j,i
            r=report[kind,i,j]
            r[0]+=s;r[1]+=1
            if s>r[2]:r[2]=s;r[3]=[round(float(v),4) for v in (*p,z,abs(d))]
    rows=[dict(kind=k,a=manifest[i][0],b=manifest[j][0],materials=[manifest[i][2],manifest[j][2]],area=round(float(v[0]),5),pairs=v[1],xyz_gap=v[3])
          for (k,i,j),v in sorted(report.items(),key=lambda x:-x[1][0])]
    return dict(triangles=len(tri),missing=missing,issues=rows)


if __name__=='__main__':
    a=np.load(work/'blend.npz')
    for tag,parts in [('blend',((int(i),a[i]) for i in a.files)),('glb',glb_parts())]:
        result=inspect(parts)
        out=root/'.work/ground'/(args.tag+'-'+tag+'.json')
        out.write_text(json.dumps(result,ensure_ascii=False,indent=1),encoding='utf8')
        print(tag,result['triangles'],len(result['missing']),len(result['issues']))
        for row in result['issues'][:6]:print(*row.values())
