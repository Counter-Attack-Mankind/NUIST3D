"""Survey model road cross sections, outside the browser. Metres, XY +Z up.
The inverse problem matters: measure paving at and on either side of the
recorded axes, do not assume that the axes survived later photo registration.
Classifications ignore paint, canopy, parked vehicles and unrelated roofs.
"""
from atlas import *
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
import csv
from scipy.ndimage import label
def probe_height(i,p):
    """Cast on the travelled storey. For a lateral strip, all samples use
    the station on its own road, including where another deck passes above."""
    x,y=p[...,0],p[...,1]
    if i in (1,141,156,112,113,114):return -7.03 if i==141 else -5.82
    if i==4:return np.where(x>953,-6.5,3.)
    if i in (10,28,32,134):return np.where((x>940)&(y<28),-6.5,3.)
    if i==5:return np.where((x>307)&(x<349),-.35,3.)
    return 3.
def category(k,o,m):
    if k=='R1424977471_0 steps' and m=='D10 graphite':return 2
    if k.startswith('R11 · 信息工程大学站 · 站房') and m=='NUIST_Granite_Pavement':return 2
    if k=='P8 road' and m=='NUIST_Granite_Grey':return 2
    if k.startswith('桥栏 '):return 0
    if '地下通道 · 纵坡' in k:return int(m.endswith('basalt') or m in ('D10 graphite','West asphalt','中苑 · chalk','Yellow11','V yellow','NUIST_Asphalt_Aged','NUIST_Road_Marking'))
    if m in ('West asphalt','NUIST_Asphalt','NUIST_Asphalt_Aged','NUIST_VTarmac','NUIST_VRepair','Road','P8 aggregate'):return 1
    if (k.startswith('Stripe') and m=='Trim') or (k.startswith('盘城新街 · 路缘') and m=='中苑 · chalk'):return 1
    if k.split()[0] in roads and m=='中苑 · chalk':return 1
    if 'NUIST_VTarmac' in o['mats'] and m in ('Yellow11','中苑 · chalk','V yellow','V ink','V white'):return 1
    if m=='Trim' and k.split()[0]in roads:return int(k.startswith(('R422681312_0','R588006881_0'))) # original dashed strips only
    if m in ('NUIST_Road_Marking','V yellow','V ink','D10 gold','D10 chalk','Yellow11','中苑 · chalk','D10 lane ochre') and (
            k.startswith(('V9 road','V9 bridge approach','P8 road')) or any('Asphalt'in x or 'asphalt'in x for x in o['mats'])):return 1
    if m in ('Walk','West pavement','NUIST_VWalk','NUIST_Concrete_Path','E5 · 红色慢行道','E5 · 桥面细石','NUIST_Paving_Block',
             'NUIST_Granite_Pavement','LIB-SOUTH · 04 斑点灰花岗岩','E5 · 前庭拼砖','E5 · 芝麻灰','NUIST_VApron','D10 rose',
             'D10 guide','D10 grate','D10 black sand','D10 dressed','D10 parking'):return 2
    if k.startswith('R11') and ('路面' in k or '车道' in k):return 1 if '路缘' not in m else 0
    if m in ('Base','Grass','Lawn','052 Grass52','E5 · 地被','中苑 · 春草','NUIST_Grass','NUIST_Soil','052 Turf'):return 3
    if k=='天鹅湖音乐台' and m in ('NUIST_Kerbstone','D10 quartz'):return 2
    if m=='Water':return 4
    if 'Kerbstone'in m or k.startswith('KERB-'):return 5
    if o['coll'][0]=='Roads' and k.split()[0] in roads and any(t in m for t in ['Stone','stone','Grey']):return 2
    return 0

class Surface:
    def __init__(self,src='base'):
        db=inv if src=='base' else read(base/src/'items.json')
        pts=[];key=[];kind=[];self.keys=[]
        for k,o in db.items():
            if o['users']>1 or o['bounds'][2]>2.3 or max(o['size'])<.6:continue
            types=np.array([category(k,o,m) for m in o['mats']],dtype=np.int8)
            if not types.any():continue
            v,t,m=mesh(k,src,db)
            p=v[t];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            use=(n[:,2]>.000001)&(n[:,2]>.65*np.linalg.norm(n,axis=1))&(p[:,:,2].max(1)<2.65)&(types[m]>0)
            if not use.any():continue
            pts.append(p[use]);kind.append(types[m[use]])
            key.append(np.full(use.sum(),len(self.keys),np.int32))
            self.keys.append(k)
        self.points=np.concatenate(pts).astype('f')
        self.kind=np.r_[np.concatenate(kind),-1]
        self.key=np.r_[np.concatenate(key),-1];self.keys.append('!empty')
        self.scene=EmbreeScene()
        self.obj=TriangleMesh(self.scene,self.points.reshape(-1,3),np.arange(self.points.size//3,dtype=np.int32).reshape(-1,3))
        print('Survey',src,len(self.keys)-1,'objects',len(self.points),'top triangles')
    def cast(self,p,top=3.):
        v=np.empty((*p.shape[:-1],3),'f')
        v[...,:2]=p;v[...,2]=top
        v=v.reshape(-1,3)
        out=self.scene.run(v,np.broadcast_to(np.array([0.,0.,-1.],'f'),v.shape).copy(),output=1)
        shape=p.shape[:-1]
        k=out['primID'].reshape(shape)
        z=(v[:,2]-out['tfar']).reshape(shape)
        z[k<0]=np.nan
        return self.kind[k],z,self.key[k]
    def samples(self,r,ds=.5,dw=.2,idx=None):
        axis=LineString(r['line'])
        w=r['width_m'];n=int(np.ceil((w*.72+2)/dw))
        t=np.linspace(0,axis.length,math.ceil(axis.length/ds)+1)
        interp=lambda t:sh.get_coordinates(sh.line_interpolate_point(axis,np.clip(t,0,axis.length)))
        ctr=interp(t)
        vec=interp(t+.42)-interp(t-.42)
        normal=vec[:,::-1]*np.array([-1,1])/np.maximum(np.linalg.norm(vec,axis=1,keepdims=True),1e-6)
        q=ctr[:,None,:]+normal[:,None,:]*np.arange(-n,n+1)[None,:,None]*dw
        types,z,k=self.cast(q,probe_height(idx,q) if idx is not None else (-5.82 if r['tags'].get('tunnel') else 3.))
        ok=(types==1)|(types==2)
        # Nearest continuous paving section and centreline width at the registered station.
        # For angled service junctions use all flat paving as secondary context.
        def span(mask):
            a=np.cumsum(np.cumprod(mask[:,n+1:],axis=1),axis=1)[:,-1]+.5
            b=np.cumsum(np.cumprod(mask[:,:n][:,::-1],axis=1),axis=1)[:,-1]+.5
            return np.where(mask[:,n],(a+b)*dw,0),np.where(mask[:,n],(a-b)*dw/2,0)
        # Reject drops to lower levels, not a continuous crossfall.
        app=np.ones_like(ok)
        app[:,n+1:]=np.abs(z[:,n+1:]-z[:,n:-1])<.24
        app[:,:n]=np.abs(z[:,1:n+1]-z[:,:n])<.24
        paved,dc=span(ok&app)
        lane,offset=span((types==1)&app)
        grade=np.r_[0,np.abs(np.diff(z[:,n]))]
        vehicle=r['tags']['highway']in ('service','secondary','tertiary','residential','trunk','primary')
        crossfall=np.nan_to_num(np.abs(z[:,n+1]-z[:,n-1])/(2*dw))
        narrow=(paved<(.75*w if not vehicle else min(4.35,.8*w)))&(paved>0)
        return dict(t=t,x=ctr[:,0],y=ctr[:,1],z=z[:,n],cls=types[:,n],key=k[:,n],paved=paved,lane=lane,dc=dc,offset=offset,
                    gap=paved==0,narrow=narrow,jump=grade>.15,stagger=np.abs(dc)>.7*w,cross=(crossfall>.105)&(lane>3.1))
def groups(mask):
    a=np.diff(np.r_[0,mask,0].astype(int))
    return zip(*[np.flatnonzero(a==i)for i in (1,-1)])
def survey(src,curves=None):
    prefix='adjusted-' if curves else ''
    sf=Surface(src)
    records=[];issues=[];arrays=[]
    for idx,(name,r) in enumerate(roads.items()):
        if curves:r=dict(r,line=list(curves[idx].coords))
        s=sf.samples(r,idx=idx if curves else None)
        t=s['t'];ds=t[1]-t[0];w=r['width_m']
        record=dict(i=idx,id=name,name=r['name'],kind=r['tags']['highway'],length=round(t[-1],2),prior=w,n=len(t),
                    p10=round(np.percentile(s['paved'],10),2),median=round(np.median(s['paved']),2),
                    asphalt=round(np.median(s['lane']),2),start=' '.join(map(str,r['line'][0])),end=' '.join(map(str,r['line'][-1])))
        for typ in ('gap','narrow','jump','stagger','cross'):
            record[typ]=round(s[typ].sum()*ds,2)
            for a,b in groups(s[typ]):
                q=(a+b-1)//2
                issues.append(dict(i=idx,kind=typ,station=round(t[a],2),length=round((b-a)*ds,2),x=round(s['x'][q],2),y=round(s['y'][q],2),
                  h=round(float(s['z'][q]),3),width=round(s['paved'][q],2),road=sf.keys[s['key'][q]],id=name))
        record['source']=' / '.join(sf.keys[k] for k,n in Counter(s['key']).most_common(5))
        records.append(record)
        arrays.append(np.column_stack([np.full(len(t),idx),*s.values()]))
    for file,rows in [('roads',records),('issues',issues)]:
        with (base/src/(prefix+file+'.csv')).open('w',newline='',encoding='utf-8-sig')as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    v=np.concatenate(arrays)
    np.savez_compressed(base/src/(prefix+'sections.npz'),data=v.astype('f'),keys=sf.keys,fields=['i',*s.keys()])
    print('Sections',len(v),'segments',len(issues),'totals',np.round([sum(row[k]for row in records) for k in ('length','gap','narrow','jump','stagger','cross')],1))
if __name__=='__main__':survey(sys.argv[1] if len(sys.argv)>1 else 'base')

