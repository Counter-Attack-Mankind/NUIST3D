"""Local-only COLMAP recovery of the recorded street. Never publishes video, feature databases or points.
Example: python -X utf8 scripts/west_video/sfm.py images extract match map
"""
import os,sys,json,time
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='6'
sys.path[:0]=['.work/vref/colmap','.work/six/packages']
import numpy as np, cv2 as cv, pycolmap as pc
from pathlib import Path
base=Path('.work/vref/sfm')
imgs=base/'images'
masks=base/'masks'
db=base/'features.db'
stride=6
cv.setNumThreads(2)
def frames(sections=()):
    imgs.mkdir(exist_ok=True,parents=True)
    masks.mkdir(exist_ok=True,parents=True)
    video=cv.VideoCapture('references/参考视频.mp4')
    for n in range(11752):
        if n%stride or sections and not any(a<=n/30<=b for a,b in sections):
            assert video.grab()
            continue
        ok,f=video.read()
        assert ok
        lower=f[420:960,:720]
        name=f'{n:05d}.png'
        mask=np.full((540,720),255,np.uint8)
        mask[:7]=0;mask[-18:]=0
        mask[410:,553:]=0
        t=n/30
        if 44<t<53 or 64<t<88 or 157<t<173 or 245<t<256 or 265<t<287 or 304<t<330:
            mask[215:360,17:694]=0
        if 126<t<132 or 219<t<232:mask[15:251,136:]=0
        if 205<t<214:mask[134:300,:309]=0
        if 361<t<370:mask[116:390,320:]=0
        if t>388:mask[48:465,132:582]=0
        if t<9:mask[175:381,97:638]=0
        assert cv.imwrite(str(imgs/name),lower)
        assert cv.imwrite(str(masks/(name+'.png')),mask)
    print('Samples',len(list(imgs.iterdir())),flush=True)
def extract(lens='350,360,270,0'):
    read=pc.ImageReaderOptions(camera_model='SIMPLE_RADIAL',camera_params=lens,mask_path=masks)
    opt=pc.FeatureExtractionOptions(num_threads=7)
    opt.sift.max_num_features=3400
    opt.sift.peak_threshold=.005
    pc.extract_features(db,imgs,camera_mode=pc.CameraMode.SINGLE,reader_options=read,extraction_options=opt,device=pc.Device.cpu)
def match():
    opt=pc.FeatureMatchingOptions(num_threads=7)
    opt.sift.max_ratio=.825
    pair=pc.SequentialPairingOptions(overlap=7,quadratic_overlap=False,num_threads=7)
    pc.match_sequential(db,matching_options=opt,pairing_options=pair,device=pc.Device.cpu)
segments=[(288,346),(120,163),(151,201),(191,242),(243,293),(40,99),(89,138),(0,46),(337,391)]
def recover(a,b,tag='sparse',fixed=False,f=350):
    dest=base/tag/f'{a}-{b}'
    dest.mkdir(exist_ok=True,parents=True)
    if (dest/'summary.json').is_file():return
    options=pc.IncrementalPipelineOptions()
    options.image_names={x.name for x in imgs.glob('*.png') if a<=int(x.stem)/30<=b}
    options.num_threads=7
    options.random_seed=709
    options.min_model_size=14
    options.min_num_matches=16
    options.max_num_models=12
    options.init_num_trials=120
    options.min_focal_length_ratio=.295
    options.max_focal_length_ratio=.82
    options.max_extra_param=.44
    options.mapper.init_min_num_inliers=70
    options.mapper.init_max_forward_motion=.9999
    options.mapper.init_min_tri_angle=6.
    options.mapper.abs_pose_min_num_inliers=24
    options.mapper.abs_pose_max_error=6.
    options.mapper.filter_max_reproj_error=2.6
    options.ba_global_frames_ratio=1.26
    options.ba_global_points_ratio=1.33
    options.ba_global_max_num_iterations=38
    options.ba_global_max_refinements=3
    if fixed:
        options.ba_refine_focal_length=False
        options.ba_refine_extra_params=False
    print('Mapping',a,b,len(options.image_names),flush=True)
    result=pc.incremental_mapping(db,imgs,dest,options=options)
    rows=[]
    for i,model in result.items():
        images=sorted([int(Path(o.name).stem)/30 for o in model.images.values()])
        camera=next(iter(model.cameras.values()))
        rows.append(dict(i=i,start=images[0],end=images[-1],count=len(images),points=model.num_points3D(),
                         lens=camera.params.tolist(),error=model.compute_mean_reprojection_error()))
        print('Component',a,b,rows[-1],flush=True)
    (dest/'summary.json').write_text(json.dumps(rows,indent=1))
if __name__=='__main__':
    for arg in sys.argv[1:]:
        if arg=='images':frames()
        elif arg=='extract':extract()
        elif arg=='match':match()
        elif arg=='map':
            for a,b in segments:recover(a,b)
        elif '-' in arg:recover(*map(int,arg.split('-')))
        else:raise ValueError(arg)

