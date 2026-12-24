"""Read back road ribbon quads in world space, including the mitered bends."""
import sys,bpy,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit import B,R,contacts,sports,out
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
    groups=[{n} for n in roads]
    for i,n in enumerate(roads):
        for m in list(roads)[:i]:
            if any(contacts(p,q) for p in roads[n] for q in roads[m]):
                a,b=[next(g for g in groups if k in g) for k in (n,m)]
                if a!=b:groups.remove(b);a.update(b)
    result=dict(contacts=hits,road_components=[sorted(g) for g in groups])
    print('Road mesh:',hits,[len(g) for g in groups], [g for g in groups if len(g)<12])
    (out/'mesh_audit.json').write_text(json.dumps(result,indent=2))
    if hits or len(groups)!=1 or len(roads)!=len(R):raise RuntimeError('Road mesh check failed')
if __name__=='__main__':road_check()
