"""Local-only shape from silhouette using separate perspectives from one moving camera.
Measurements remain estimates. No frame, identifiable texture or colour sample is exported."""
from align import *
sys.path.insert(0,str(b/'geoPk'))
from scipy import ndimage as ndi
from skimage.measure import marching_cubes
import fast_simplification as fs
def garden():
    m=Model('subset-garden/154.2-165.8/0')
    z=unit(np.array([-.005,-.916,-.401]))
    x=unit(np.cross(m.cams[m.idx(157),2],z));y=np.cross(z,x)
    m.transform(np.array([x,y,z]),np.zeros(3))
    
    corners=m.hit(157,[[565,201],[841,389],[957,408],[141,289],[300,213],[325,236],[13,270],[310,539],[585,574],[364,241]],2,-16.69)
    
    x=unit(corners[1]-corners[0]);z=np.array([0,0,1])
    m.transform(np.array([x,np.cross(z,x),z]),np.mean(corners[:2],axis=0),27/np.linalg.norm(corners[1]-corners[0]))
    def hh(pts,h=0,t=157):
     return m.hit(t,pts,2,h)
    return m
# x,y = base, dx,dy = search limits, max z, foreground threshold, base z
limits=[
 (4.37,-16.28,1.05,1.11,4.78,89,.50),
 (-3.08,-20.42,1.36,.77,3.25,148,.54),
 (13.13,-14.35,.87,.91,1.81,161,.34),
 (11.94,-12.24,.78,.68,1.99,152,.52),
 (13.18,-10.31,.55,.51,2.23,114,.48),
 (7.13,-9.61,.93,.78,2.12,190,.45),
 (-21.33,-22.56,1.53,1.06,4.19,115,.62),
 (-27.31,-14.11,2.25,1.97,4.49,83,.68),
 (23.08,-13.04,.83,.62,2.54,111,.52)]

def mask(img,threshold):
    im=img.astype(np.float32)
    a,g,r=cv.split(im)
    grey=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
    return ((grey<threshold)&(g<=.95*r+13)&(g<=a*1.13+9)&(a<g*1.4+21)&(r<g*1.31+23)).astype('uint8')
def volume(model,index,step=.028):
    x,y,dx,dy,h,t,base=limits[index]
    axes=(np.arange(x-dx,x+dx,step),np.arange(y-dy,y+dy,step),np.arange(base,h,step))
    X,Y,Z=np.meshgrid(*axes,indexing='ij')
    points=np.c_[X.flat,Y.flat,Z.flat]
    score=np.zeros(len(points),'f');count=score.copy()
    for f in np.arange(154.4,165.81,.4):
        img=model.frame(f)
        m=mask(img,t)
        m=cv.morphologyEx(m,cv.MORPH_CLOSE,np.ones((3,3),np.uint8))
        field=cv.distanceTransform(m,cv.DIST_L2,3)-cv.distanceTransform(1-m,cv.DIST_L2,3)
        uv=model.project(f,points)
        valid=(uv[:,0]>3)&(uv[:,1]>3)&(uv[:,0]<1338)&(uv[:,1]<750)
        dist=ndi.map_coordinates(field,uv.T[::-1],order=1,mode='constant',cval=-8)
        score+=np.clip((dist+1.9)/3.9,0,1)*valid
        count+=valid
    frac=score/np.maximum(count,1)
    frac[count<4]=0
    data=frac.reshape(X.shape)
    np.savez_compressed(b/'carve'/f'{index}.npz',p=np.array([a[0] for a in axes]),step=step,frac=data.astype(np.float16))
def surface(index,quant=.75):
    cache=np.load(b/'carve'/f'{index}.npz')
    fr=cache['frac'].astype('f');origin=cache['p'];step=cache['step']
    p=ndi.gaussian_filter(fr,.72)
    labels,n=ndi.label(p>quant)
    if n==0:return None
    groups=np.bincount(labels.flat)
    target=np.argmax(groups[1:])+1
    inside=labels==target
    inside=ndi.binary_fill_holes(inside)
    volume=ndi.gaussian_filter(np.pad(inside.astype('f'),3),1.03)
    v,f,_,_=marching_cubes(volume,.46,allow_degenerate=False,gradient_direction='ascent')
    v=(v-3)*step+origin
    base=limits[index][-1]
    target=int(min(len(f),4200 if index in (0,1,6,7) else 2280))
    if target<len(f):v,f=fs.simplify(v,f,target_count=target,agg=5)
    # Ensure consistently outward normals, including after simplification.
    a,u,w=v[f].transpose(1,0,2)
    if (a*np.cross(u,w)).sum()<0:f=f[:,::-1]
    print(index,len(f),v.min(0).round(2),v.max(0).round(2),'above',round(float(v[:,2].min()-base),3),flush=True)
    return v,f
def inspect(values):
    # New 3D geometry lit from a fixed direction. Verify depth from front and side.
    frames=[]
    for j,(v,f) in enumerate(values):
        pts=(v-v.min(0));pts[:,:2]-=pts[:,:2].max(0)/2
        k=min(164/pts[:,2].max(),134/np.ptp(pts[:,:2],axis=0).max())
        frames.append([])
        for a in [0,90,44]:
            xyz=pts@R(a).T
            xy=np.round(72+xyz[:,1]*k).astype(int);zy=np.round(179-(xyz[:,2]-.11*xyz[:,0])*k).astype(int)
            I=np.zeros((190,144,3),np.uint8)+222
            tris=xyz[f]
            norm=unit(np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]))
            shades=norm@unit(np.array([.55,-.45,.83]))
            for i in tris[:,:,0].mean(1).argsort():
                intensity=int(40+116*max(0.,shades[i]))
                cv.fillConvexPoly(I,np.stack([xy[f[i]],zy[f[i]]],axis=1),(intensity-8,intensity,intensity+5))
            frames[-1].append(I)
    cv.imwrite(str(b/'carve.jpg'),np.vstack([np.hstack(col) for col in zip(*frames)]))
if __name__=='__main__':
    (b/'carve').mkdir(exist_ok=True)
    model=garden();values=[]
    for i in range(len(limits)):
        if not (b/'carve'/f'{i}.npz').exists() or 'all' in sys.argv:volume(model,i,.032 if i in(0,6,7)else .021)
        result=surface(i)
        if result:
            np.savez(b/'carve'/f'geometry-{i}.npz',v=result[0],f=result[1])
            values.append(result)
    inspect(values)

