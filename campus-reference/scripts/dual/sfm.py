"""Photogrammetry cache for the two private inputs. Time in seconds, file stems are zero-based frame numbers."""
import os,sys,time,json,math
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='8'
sys.path[:0]=['.work/vref/colmap','.work/six/packages']
from frames import b,clips,np,cv,Path
import pycolmap as pc
aerial=[(0.3,6.3),(6.9,21.4),(21.65,26.1),(26.7,31.05),(31.7,41),(41.2,51.4),(51.6,78.7),(79,96.2),(96.4,106.1),(106.3,120.3),(120.5,135.2),(135.7,142.9),(143.1,153.8),(154.1,166),(166.2,179.1),(179.3,191.8),(192,203.2),(203.4,210.6)]
class Job:
 def __init__(self,name):
    self.name=name
    self.dir=b/('motion-'+name)
    self.imgs=self.dir/'images'
    self.masks=self.dir/'masks'
    self.db=self.dir/'features.db'
    self.w=1344 if name=='a' else 960
    self.h=self.w*9//16
    self.stride=6 if name=='a' else 10
    self.imgs.mkdir(exist_ok=True,parents=True)
    self.masks.mkdir(exist_ok=True,parents=True)
 def frames(self):
    c=cv.VideoCapture(str(clips[self.name]),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,4])
    ct=0
    for n in range(int(c.get(7))):
        assert c.grab()
        if n%self.stride:continue
        path=self.imgs/f'{n:05d}.jpg'
        m=self.masks/(path.name+'.png')
        if path.is_file() and m.is_file():continue
        ok,f=c.retrieve();assert ok
        w,h=self.w,self.h
        im=cv.resize(f,(w,h),interpolation=cv.INTER_AREA)
        mask=np.full((h,w),255,np.uint8)
        mask[:int(.117*h),int(.64*w):]=0
        mask[:6]=0;mask[-6:]=0
        if self.name=='a':
            mask[int(.68*h):,int(.58*w):]=0
        else:
            mask[int(.83*h):,int(.29*w):int(.74*w)]=0
        assert cv.imwrite(str(path),im,[1,96])
        assert cv.imwrite(str(m),mask,[16,6])
        ct+=1
        if ct%400==0:print('Sample',ct,flush=True)
    print('Frames',ct,flush=True)
 def extract(self):
    w,h=self.w,self.h
    f=w*(.735 if self.name=='a' else .572)
    read=pc.ImageReaderOptions(camera_model='SIMPLE_RADIAL',camera_params=f'{f},{w*.5},{h*.5},0',mask_path=self.masks)
    opt=pc.FeatureExtractionOptions(num_threads=10)
    opt.sift.max_num_features=4900 if self.name=='a' else 3200
    opt.sift.peak_threshold=.005
    pc.extract_features(self.db,self.imgs,camera_mode=pc.CameraMode.SINGLE,reader_options=read,extraction_options=opt,device=pc.Device.cpu)
 def match(self):
    opt=pc.FeatureMatchingOptions(num_threads=10)
    opt.sift.max_ratio=.82
    pair=pc.SequentialPairingOptions(overlap=8 if self.name=='a'else 6,quadratic_overlap=False,num_threads=10)
    pc.match_sequential(self.db,matching_options=opt,pairing_options=pair,device=pc.Device.cpu)
 def recover(self,start,end,key='sparse',fixed=False):
    out=self.dir/key/f'{start:g}-{end:g}'
    out.mkdir(exist_ok=True,parents=True)
    if (out/'summary.json').is_file():return
    opt=pc.IncrementalPipelineOptions()
    opt.image_names={p.name for p in self.imgs.glob('*.jpg')if start<=int(p.stem)/30<=end}
    opt.num_threads=int(os.environ.get('NUIST_SFM_THREADS',9))
    opt.max_runtime_seconds=int(os.environ.get('NUIST_SFM_LIMIT',-1))
    opt.random_seed=1937
    opt.min_model_size=min(16,max(4,len(opt.image_names)//3))
    opt.min_num_matches=16
    opt.init_num_trials=140
    opt.max_num_models=8
    opt.min_focal_length_ratio=.31
    opt.max_focal_length_ratio=1.26
    opt.max_extra_param=.33
    opt.mapper.init_min_num_inliers=64
    opt.mapper.init_max_forward_motion=.9999
    opt.mapper.init_min_tri_angle=3 if self.name=='a' else 6
    opt.mapper.abs_pose_min_num_inliers=24
    opt.mapper.abs_pose_max_error=6
    opt.mapper.filter_max_reproj_error=2.65
    opt.ba_global_frames_ratio=1.3
    opt.ba_global_points_ratio=1.4
    opt.ba_global_max_num_iterations=35
    opt.ba_global_max_refinements=3
    if fixed:
        opt.ba_refine_focal_length=False
        opt.ba_refine_extra_params=False
    print('Recover',out,len(opt.image_names),flush=True)
    recs=pc.incremental_mapping(self.db,self.imgs,out,options=opt)
    report=[]
    for i,rec in recs.items():
        times=sorted(int(Path(f.name).stem)/30 for f in rec.images.values())
        camera=next(iter(rec.cameras.values()))
        item=dict(i=i,start=times[0],end=times[-1],count=len(times),pts=rec.num_points3D(),lens=camera.params.tolist(),err=rec.compute_mean_reprojection_error())
        report.append(item)
        print('Model',out,item,flush=True)
    (out/'summary.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':
    j=Job(sys.argv[1])
    for action in sys.argv[2:]:
        if action in ('frames','extract','match'):getattr(j,action)()
        elif action=='map':
            for s,e in aerial if j.name=='a' else json.loads((j.dir/'intervals.json').read_bytes()):j.recover(s,e)
        else:
            a,c=map(float,action.split('-'))
            j.recover(a,c)
