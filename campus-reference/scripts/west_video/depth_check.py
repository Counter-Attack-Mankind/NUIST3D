"""Sanity check depth ordering in the real view against two Blender models, at identical poses.
Excludes most ground and caption areas. This is not a metric estimate or a site accuracy score.
Reads only the local inverse-depth cache and coarse masks. Writes no photograph.
"""
from pathlib import Path
import sys,os,json,csv
os.environ['OPENBLAS_NUM_THREADS']='1'
sys.path.insert(0,'.work/vref/fit')
import numpy as np
from math import cos,sin,tan,radians,degrees
from scipy.stats import rankdata
from PIL import Image
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

b=Path('.work/vref')
src=Path('data/reconstruction/west_video')
rows=json.loads((src/'track.json').read_bytes())
yy,xx=np.mgrid[:120,:160]
focal=60/tan(radians(42))
def hits(model):
    world=np.load(b/('reference-'+model+'.npz'))
    s=EmbreeScene()
    mesh=TriangleMesh(s,world['vertices'],world['indices'])
    result=[]
    for v in rows:
        x,z,yn,a,p,r=v['pose']
        u=np.array([cos(a),sin(a),0])
        h=np.array([sin(a)*sin(p),-cos(a)*sin(p),cos(p)])
        d=np.array([-sin(a)*cos(p),cos(a)*cos(p),sin(p)])
        rays=d+((xx-79.5)/focal)[...,None]*(u*cos(r)+h*sin(r))+((59.5-yy)/focal)[...,None]*(h*cos(r)-u*sin(r))
        origin=np.tile(np.float32([x,-yn,z]),(xx.size,1))
        t=s.run(origin,rays.astype('f').reshape(-1,3),output=1)['tfar']
        result.append(np.minimum(t,250.).reshape(xx.shape))
    result=np.array(result,dtype='f')
    assert np.isfinite(result).all() and np.min(result)>=0
    print(model,np.percentile(result,[1,10,50,90]))
    np.save(b/('tfar-'+model+'.npy'),result)
def compare():
    old,new=(np.load(b/('tfar-'+m+'.npy')) for m in ['old','new'])
    lines=[]
    for i,row in enumerate(rows):
        real=np.load(b/'depth-real'/f'{i}.npy')
        with Image.open(b/'sfm/masks'/f'{i*30:05d}.png.png')as m:
            valid=np.asarray(m.resize((160,120),Image.Resampling.BOX))==255
        valid&=(yy>=28)&(yy<92)&(xx>=5)&(xx<155)
        assert valid.sum()>900
        def correlation(depth):
            return np.corrcoef(rankdata(real[valid]),rankdata(-depth[valid]))[0,1]
        a,beta=correlation(old[i]),correlation(new[i])
        x,z,y,angle,p,r=row['pose']
        tm,label=row['name'].split(' ',1)
        lines.append([i,tm,label,*row['marker'],x,-y,z,round(-degrees(angle)%360,2),
                      round(degrees(p),2),round(degrees(r),2),int(valid.sum()),round(a,4),round(beta,4)])
    with (src/'comparison.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['秒','时间','路段','上图图标x_px','上图图标y_px','模板相关','模型东_m','模型北_m','相机高程_m','航向_deg','俯仰_deg','横滚_deg','比较像素','旧模型深度秩相关','新模型深度秩相关'])
        w.writerows(lines)
    bounds=[0,21,45,64,96,124,147,204,225,249,292,310,332,345,381,392]
    for start,end in [(0,392),*zip(bounds,bounds[1:])]:
        vals=np.array([v[-2:]for v in lines[start:end]])
        assert np.isfinite(vals).all()
        print((start,end-1),np.round(np.median(vals,axis=0),3),'up',sum(vals[:,0]<vals[:,1]),'n',len(vals))
if __name__=='__main__':
    for name in ('old','new'):
        if name in sys.argv:hits(name)
    if 'compare' in sys.argv:compare()

