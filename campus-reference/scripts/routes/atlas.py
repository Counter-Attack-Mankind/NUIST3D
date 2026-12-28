"""Campus mesh views and registration tools. Run with the project root as CWD."""
from pathlib import Path
import json,sys,gzip,math,re
from functools import lru_cache
from collections import Counter,defaultdict
sys.path[:0]=['.work/six/packages','.work/vref/fit',str(Path(__file__).resolve().parents[1]/'dual')]
from siteplan import *
import cv2 as cv
base=Path('.work/routes')
def read(p):return json.loads(Path(p).read_bytes())
roads={r['id']:r for r in read('data/campus/roads.json')}
buildings={r['id']:r for r in read('data/campus/buildings.json')}
inv=read(base/'base/items.json')

@lru_cache(256)
def local(n,src='base'):
    with np.load(base/src/'geo'/f'{n}.npz')as f:return f['v'],f['t'],f['slot']

def mesh(k,src='base',lookup=inv):
    o=lookup[k]
    a=np.array(o['mat'])
    v,t,m=local(o['n'],src)
    return v@a[:3,:3].T+a[:3,3],t,m

def source(k):
    with gzip.open(base/'base/faces'/f"{inv[k]['n']}.gz",'rt',encoding='utf8')as f:return json.load(f)
def tops(k):
    v,t,m=mesh(k)
    p=v[t];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    ids=np.where(n[:,2]>1e-7)[0]
    return p[ids],m[ids]
def outline(k):
    p,_=tops(k)
    return sh.union_all(sh.polygons(p[:,:,:2]))
def boxes(bounds,db=inv):
    x0,y0,x1,y1=bounds
    for k,o in db.items():
        a,b,c,x,y,z=o['bounds']
        if a<=x1 and x>=x0 and b<=y1 and y>=y0:yield k,o
def save(plan,name,extra=None):
    data={'patches':plan.edits,'faces':plan.faces,'origin':plan.origin.tolist(),**(extra or {})}
    with gzip.open(base/(name+'.json.gz'),'wt',encoding='utf8',compresslevel=5)as f:
        json.dump(data,f,ensure_ascii=False,separators=(',',':'))
    print({k:len(v)for k,v in plan.faces.items()})

def image(bounds,scale=5,origin=(0,0),angle=0,step=10,overlay=True,saveas='atlas',db=inv,src='base',trees=True,labels=False):
    plan=Plan(origin,angle)
    def loc(v):return (v-plan.origin)@plan.B
    l,b,r,t=bounds
    w,h=round(scale*(r-l)),round(scale*(t-b))
    img=np.full((h,w,3),(228,228,228),'uint8')
    def px(v):return np.round((np.asarray(v)-[l,t])*[scale,-scale]).astype('int32')
    batch=[]
    for k,o in boxes(plan.apply(box(*bounds)).bounds,db):
        a,b1,z0,x,y,z1=o['bounds']
        if z0>2.7:continue
        if o['users']>2 and o['size'][2]>1.8:
            if trees:
                p=loc(o['pos'][:2])
                batch.append((17,'tree',px(p),o['size'][2],k))
            continue
        if o['count']>140000:continue
        if z1-z0>6:
            if o.get('props',{}).get('id') in buildings:
                ring=buildings[o['props']['id']]['footprint']
                batch.append((5,'building',px(loc(ring)),(139,154,181),k))
            elif o['size'][0]*o['size'][1]<10:
                batch.append((17,'tree',px(loc(o['pos'][:2])),1,k))
            continue
        if o['users']>1 and max(o['size'])<2:continue
        v,idx,m=mesh(k,src,db)
        v[:,:2]=loc(v[:,:2])
        p=v[idx]
        norm=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        ok=(norm[:,2]>.00001)&(p[:,:,0].max(1)>l)&(p[:,:,0].min(1)<r)&(p[:,:,1].max(1)>b)&(p[:,:,1].min(1)<t)
        for slot in np.unique(m[ok]):
            mat=o['mats'][slot] if len(o['mats'])>slot else ''
            typ=(115,119,123)
            if re.search('Grass|Lawn|grass|草|Soil|Turf|Plant|Leaf|Shrub|leaves|Base',mat):typ=(132,187,151)
            elif mat=='Water':typ=(218,153,80)
            elif re.search('Asphalt|asphalt|Tarmac|Road surface|Pitch|Track',mat):typ=(80,80,79)
            elif re.search('Marking|Yellow|White|yellow|标线',mat+k):typ=(180,228,246)
            elif re.search('Kerb|Granite|Walk|Paving|Path|Concrete|Stone|砌|步道|街边|路侧|过路|铺',mat+k):typ=(182,182,192)
            else:typ=(133,121,176)
            pts=p[ok&(m==slot)]
            for surf in pts:
                batch.append((surf[:,2].mean(),'geo',px(surf[:,:2]),typ,k))
    seen=set()
    for z,kind,p,c,k in sorted(batch,key=lambda v:v[0]):
        if kind=='tree':
            cv.circle(img,p,round(scale*.31),(35,49,52),-1)
            cv.circle(img,p,round(scale*c*.29),(65,128,41),1)
        else:
            cv.fillConvexPoly(img,p,c)
            if kind=='building':cv.polylines(img,[p],True,(72,70,98),1)
        if labels and k not in seen and k.startswith('R') and kind=='geo':
            centre=p.mean(0).astype(int)
            if 0<centre[0]<w and 0<centre[1]<h:
                cv.putText(img,k.split('_')[0][-5:],centre,0,.36,(255,250,30),1);seen.add(k)
    if overlay:
        under=img.copy()
        for a in range(math.ceil(l/step)*step,math.floor(r)+1,step):
            cv.line(under,px([a,b]),px([a,t]),(224,115,55),1)
            cv.putText(img,str(a),px([a,t])+[1,12],0,.42,(35,30,175),1)
        for a in range(math.ceil(b/step)*step,math.floor(t)+1,step):
            cv.line(under,px([l,a]),px([r,a]),(224,115,55),1)
            cv.putText(img,str(a),px([l,a])+[2,0],0,.42,(35,30,175),1)
        img=cv.addWeighted(img,.78,under,.22,0)
    cv.imwrite(str(base/(saveas+'.png')),img)
    return img

