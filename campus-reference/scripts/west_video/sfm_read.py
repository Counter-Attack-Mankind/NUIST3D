"""Read the unscaled components into a compact local QA cache. No publication or texture data."""
from pathlib import Path
import sys,os,json
os.environ['OPENBLAS_NUM_THREADS']='1'
sys.path[:0]=['.work/vref/colmap','.work/vref/fit']
import pycolmap as pc,numpy as np
base=Path('.work/vref/sfm')
def extract(path):
    if path.with_suffix('.npz').is_file():return
    model=pc.Reconstruction(path)
    images=sorted(model.images.values(),key=lambda a:a.name)
    times=np.array([int(Path(o.name).stem)/30 for o in images])
    poses=np.stack([o.projection_center() for o in images])
    matrices=np.stack([o.cam_from_world().rotation.matrix() for o in images])
    lens=next(iter(model.cameras.values())).params
    idx={o.image_id:i for i,o in enumerate(images)}
    pts=model.points3D.values()
    xyz=[];colors=[];time=[];length=[];error=[];obs=[]
    for pt in pts:
        if pt.error>1.8:continue
        ids=[idx[e.image_id] for e in pt.track.elements if e.image_id in idx]
        if len(ids)<3:continue
        ids.sort()
        j=len(xyz)
        xyz.append(pt.xyz)
        colors.append(pt.color)
        time.append((times[ids[0]],times[ids[len(ids)//2]],times[ids[-1]]))
        length.append(len(ids));error.append(pt.error)
        obs.extend((k,j)for k in ids)
    dest=path.with_suffix('.npz')
    np.savez(dest,t=times,centres=poses,R=matrices,lens=lens,xyz=np.array(xyz),
             color=np.array(colors),track=np.array(time),length=np.array(length),error=np.array(error),
             obs=np.array(obs,dtype='i'))
    print(dest,len(times),len(xyz),lens.round(4))
if __name__=='__main__':
    for src in sorted((base/(sys.argv[1]if len(sys.argv)>1 else 'sparse')).glob('*/summary.json')):
        for row in json.loads(src.read_bytes()):
            if row['count']>=14:extract(src.parent/str(row['i']))

