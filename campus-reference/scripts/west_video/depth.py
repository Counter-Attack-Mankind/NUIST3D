"""Local-only monocular inverse-depth QA. No image data is served or used as a material."""
import sys,hashlib,time
from pathlib import Path
base=Path('.work/vref')
sys.path[:0]=['.work/six/packages',str(base/'packages')]
import numpy as np, cv2 as cv, onnxruntime as rt
model=base/'depth-small.onnx'
assert hashlib.sha256(model.read_bytes()).hexdigest()=='afb6a5c28f3b6bf1618c6e43f02073ef9dfdc70e937502d51603e57b0a1df10c'
opt=rt.SessionOptions()
opt.intra_op_num_threads=4
opt.inter_op_num_threads=1
session=rt.InferenceSession(str(model),opt,providers=['CPUExecutionProvider'])
def predict(f):
    rgb=cv.resize(f,(672,504),interpolation=cv.INTER_AREA)[:,:,::-1]
    rgb=(rgb.astype(np.float32)/255-[.485,.456,.406])/[.229,.224,.225]
    val=session.run(None,{'pixel_values':np.ascontiguousarray(rgb.transpose(2,0,1)[None],dtype='f')})[0][0]
    assert np.isfinite(val).all()
    return cv.resize(val,(160,120),interpolation=cv.INTER_AREA)
for folder in sys.argv[1:]:
    cache=base/('depth-'+folder)
    cache.mkdir(exist_ok=True)
    start=time.time()
    for t in range(392):
        dst=cache/f'{t}.npy'
        if dst.is_file():continue
        if folder=='real':
            f=cv.imread(str(base/f'{t:03d}.jpg'))[420:]
        else:
            f=cv.imread(str(base/folder/f'{t}.jpg'))
        np.save(dst,predict(f))
        if t%30==0:print(folder,t,round(time.time()-start,1),flush=True)
