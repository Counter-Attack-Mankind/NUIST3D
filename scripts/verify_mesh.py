"""Read back road ribbon quads in world space, including the mitered bends."""
import sys,bpy,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit import B,R,E,contacts,sports,out,root
def road_check():
    roads={}
    obstacles=[(b['id'],b['footprint']) for b in B]+[('sports'+str(i),p) for i,p in enumerate(sports)]
    hits=[]
    for obj in bpy.data.collections['Roads'].objects:
        if 'width_m' not in obj:continue
        name=obj.name.split()[0]
        data=obj.data
        polys=[]
        for f in data.polygons:
            if data.materials[f.material_index].name=='Trim':continue
            poly=[list((obj.matrix_world@data.vertices[i].co)[:2]) for i in f.vertices]
            polys.append(poly)
            for n,p in obstacles:
                if contacts(p,poly):hits.append([name,n])
        roads[name]=polys
    tunnel=bpy.data.objects['东中苑地下通道 · 25 × 3.7 m']
    axis=E['tunnel']['axis']
    for i,p in enumerate(axis):
        a,b=[tunnel.data.vertices[2*i+j].co for j in (0,1)]
        assert max(abs((a[j]+b[j])/2-p[j]) for j in (0,1))<.001
    assert abs(tunnel.data.vertices[2].co.z+4.1)<.001
    assert abs(tunnel.data.vertices[2*len(axis)+8].co.z+.4)<.001
    groups=[{n} for n in roads]
    for i,n in enumerate(roads):
        for m in list(roads)[:i]:
            if any(contacts(p,q) for p in roads[n] for q in roads[m]):
                a,b=[next(g for g in groups if k in g) for k in (n,m)]
                if a!=b:groups.remove(b);a.update(b)
    result=dict(contacts=hits,road_components=[sorted(g) for g in groups])
    print('Surface mesh contacts',len(hits),'components',[len(g) for g in groups])
    (out/'mesh_audit.json').write_text(json.dumps(result,indent=2))
    expected={r['id'] for r in R if r['tags'].get('tunnel')!='yes'}
    if set(roads)!=expected:raise RuntimeError('Missing road meshes')
    baseline=json.loads((root/'data/raw/review.json').read_text(encoding='utf8'))
    if result!=baseline.get('surface'):raise RuntimeError('Review changed surface contacts')
if __name__=='__main__':road_check()
