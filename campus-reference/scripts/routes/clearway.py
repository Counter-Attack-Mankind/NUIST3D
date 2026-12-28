"""Spatial conflict audit. Inspect roots independently of collision flags."""
from alignment import axes
from network import *
from corridors import unit,normal
def foliage(sc,lines):
    records=[]
    pts=[]
    for k,o in sc.db.items():
        if o['users']>1 and re.search('Ginkgo|银杏|秋色|Kiln|悬铃木|Tevy|柳|叶篱|crown|cultivar|plane',o['mesh']):
            x,y,z=o['pos']
            if not (-1110<x<1150 and -710<y<610):continue
            records.append((k,o));pts.append(Point(x,y))
    tree=sh.STRtree(pts)
    out=[]
    for i,g in lines.items():
        row=list(roads.values())[i]
        ped=row['tags']['highway'] in ('footway','path','steps','cycleway','pedestrian') or i==67
        w=min(1.0 if ped else 1.92,row['width_m']*.4)
        for j in tree.query(g,predicate='dwithin',distance=w+2.1):
            k,o=records[j]
            xy=pts[j]
            d=xy.distance(g)
            shrub=any(a in o['mesh']for a in ['shr','叶篱','秋色'])
            margin=min(1.48,min(o['size'][:2])*.41) if shrub else .21
            if d>w+margin:continue
            x,y,z=o['pos']
            t=g.project(xy)
            out.append([i,k,o['mesh'],round(t,2),round(d,2),round(w,2),round(x,3),round(y,3),round(z,3),round(o['size'][2],2)])
    with (base/sc.name/'trees.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(['i','name','mesh','s','distance','clear','x','y','z','height']);w.writerows(out)
    print(len(pts),'root positions;',len(out),'candidates',Counter(row[0]for row in out))
if __name__=='__main__':
    from stage import Scene
    sc=Scene(sys.argv[1])
    foliage(sc,axes(sc.name))

def solids(sc,lines):
    # Two-sided vertical probes through the headroom envelope, from 2.18
    # down to .34 m above grade. Leaves and the root audit stay separate.
    sf=Surface(sc.name)
    pts=[];indices=[];keys=[]
    for k,o in sc.db.items():
        if o['bounds'][2]>4.35 or o['bounds'][5]<-10.68:continue
        if o['users']>1 and re.search('Ginkgo|银杏|秋色|Kiln|悬铃木|Tevy|柳|叶篱|crown|cultivar|plane',o['mesh']):continue
        v,t,m=sc.tri(k)
        if not len(t):continue
        a=v[t]
        keep=(a[:,:,2].min(1)<4.35)&(a[:,:,2].max(1)>-10.68)
        keep&=np.abs(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])[:,2])>.000001
        if not keep.any():continue
        pts.append(a[keep].astype('f'))
        indices.append(np.full(keep.sum(),len(keys),dtype='i'))
        keys.append(k)
    pts=np.concatenate(pts);ids=np.r_[np.concatenate(indices),-1];keys.append('empty')
    print(len(pts),'solid candidates',len(keys))
    scene=EmbreeScene()
    obj=TriangleMesh(scene,pts.reshape(-1,3),np.arange(pts.size//3,dtype='i').reshape(-1,3))
    records=[];total=0
    for i,g in lines.items():
        row=list(roads.values())[i]
        ped=row['tags']['highway'] in ('footway','path','steps','cycleway','pedestrian') or i==67
        width=min(.562 if ped else 1.27,row['width_m']*.33)
        t=np.linspace(.079,g.length-.079,max(2,1+math.ceil(g.length/.184)))
        p=sh.get_coordinates(sh.line_interpolate_point(g,t))
        n=normal(unit(np.gradient(p,axis=0)))
        lateral=np.linspace(-width,width,11)
        xy=p[:,None]+n[:,None]*lateral[None,:,None]
        _,z,_=sf.cast(p,probe_height(i,p))
        z=np.where(np.isfinite(z),z,-10)
        a=np.empty((*xy.shape[:2],3),dtype='f')
        a[:,:,:2]=xy;a[:,:,2]=z[:,None]+2.18
        v=a.reshape(-1,3)
        out=scene.run(v,np.broadcast_to(np.array([0.,0.,-1.],'f'),v.shape).copy(),output=1)
        j=ids[out['primID']].reshape(xy.shape[:2]);dist=out['tfar'].reshape(j.shape)
        hit=(j>=0)&(dist<1.84)
        total+=hit.size
        for u in np.unique(j[hit]):
            match=(j==u)&hit
            for a,b in groups(match.any(1)):
                r,c=np.where(match[a:b])
                q=np.argmin(abs(c-5))
                x,y=xy[r[q]+a,c[q]]
                records.append([i,keys[u],round(t[a],2),round(t[b-1],2),len(r),round(min(abs(lateral[c])),2),round(float(x),3),round(float(y),3),round(float(z[a]),3)])
    print('test rays',total,'conflicts',len(records))
    with (base/sc.name/'clearance.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(['i','mesh','start','end','hits','offset','x','y','ground']);w.writerows(records)
if __name__=='__main__' and '--solids'in sys.argv:solids(sc,axes(sc.name))
