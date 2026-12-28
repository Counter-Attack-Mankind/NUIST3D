"""Staged read-only face cache. Plans match the exact stage they were clipped against."""
from atlas import *
class Scene:
    def __init__(self,stage='roads0'):
        self.name=stage
        self.db=read(base/stage/'items.json')
        self.faces=base/stage/'faces'
        self.road={k.split()[0]:k for k in self.db if k.split()[0] in roads}
    def key(self,i):return self.road[list(roads)[i]]
    def tri(self,k):return mesh(k,self.name,self.db)
    def objects(self,b):return boxes(b,self.db)
    def has(self,k):return (self.faces/f"{self.db[k]['n']}.gz").is_file()
    @lru_cache(64)
    def sources(self,k):
        with gzip.open(self.faces/f"{self.db[k]['n']}.gz",'rt',encoding='utf8')as f:return json.load(f)
    @lru_cache(64)
    def tops(self,k):
        v,t,m=self.tri(k)
        p=v[t];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        ids=np.where(n[:,2]>1e-7)[0]
        return p[ids],m[ids]
    @lru_cache(64)
    def outline(self,k):
        p,_=self.tops(k)
        return sh.union_all(sh.polygons(p[:,:,:2]))
    def project(self,area,fn=None,minz=-14,maxz=1,report=False):
        u,v,w,h=area.bounds
        out={}
        for k,o in self.objects(area.bounds):
            if o['users']>1 or o['bounds'][2]>maxz or o['bounds'][5]<minz:continue
            if fn and not fn(k,o):continue
            p,m=self.tops(k)
            x,y,z=p.transpose(2,0,1)
            keep=(x.max(1)>u)&(x.min(1)<w)&(y.max(1)>v)&(y.min(1)<h)&(z.max(1)>=minz)&(z.min(1)<=maxz)
            if not keep.any():continue
            q=sh.union_all(sh.polygons(p[keep,:,:2]))&area
            if q.area<.00001:continue
            if report:print(k,round(q.area,3),tuple(round(t,2)for t in q.bounds))
            out[k]=q
        return out
    def export(self,plan,name,extra=None):
        save(plan,name,dict(stage=self.name,expected={k:[len(self.sources(k)),self.db[k]['props'].get('routesCut')]for k in plan.edits},**(extra or {})))
def axis(i):return LineString(list(roads.values())[i]['line'])
def paving(k,o):
    return k.startswith(('R','Campus','Ground','交通','Central ·','East ·','W6 ','文畅地下','文达地下','Stripe','盘城','West-lawn','WY-WALK','KERB','PATH','V9 road')) and not k.startswith(('R7','R11.M'))

