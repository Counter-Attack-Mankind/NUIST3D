from paving_plan import *
def inspect(sc,i,ts,w=9):
    a=roadpos(i)
    bounds=a.patch(min(ts)-.04,max(ts)+.04,-w,w)
    groups=defaultdict(list)
    for k,g in sc.project(bounds.buffer(.5),maxz=.65).items():
        if k in (L,Y,D,C,W) or g.area<.15:continue
        geo,m=sc.tops(k)
        idx=((geo[:,:,:2].max(1)>bounds.bounds[:2])&(geo[:,:,:2].min(1)<bounds.bounds[2:])).all(1)&(geo[:,:,2].max(1)<.65)
        geo,m=geo[idx],m[idx]
        for num in set(m):
            mat=sc.db[k]['mats'][num]
            if mat in ('NUIST_Road_Marking','V yellow','中苑 · chalk','Yellow11') or 'asphalt' in mat.lower() or 'Tarmac' in mat:label='A'
            elif mat=='NUIST_Kerbstone':label='K'
            elif mat in ('NUIST_Soil','NUIST_Grass'):continue
            else:label='S'
            name={AV:'main',SW:'main',SL:'west'}.get(k,k.split(' · ')[0][:8]) if not k.startswith('R') else next((str(idx)for idx,key in enumerate(roads)if key==k.split()[0]),{AV:'av',SW:'av',SL:'sl'}.get(k,'R11'))
            groups[name+label].append(sh.union_all(sh.polygons(geo[m==num,:,:2])))
    groups={n:safe(merge(v))for n,v in groups.items()}
    print('road',i)
    for t in ts:
        p,n=a.frame(t)
        sec=LineString([a.point(t,-w),a.point(t,w)])
        parts=[]
        for name,g in groups.items():
            for h in sh.get_parts(g.intersection(sec)):
                if h.length<.07:continue
                d=(np.array(h.coords)-p)@n/np.dot(n,n)
                parts.append((d.min(),d.max(),name))
        print(round(t,1),' '.join('%s %.2f/%.2f'%(name,l,r)for l,r,name in sorted(parts)))
