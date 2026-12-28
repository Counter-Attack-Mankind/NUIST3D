"""Constrain a smooth SfM solution with independently resolved intrinsics. Verify the result visually."""
from sfm import *
def refine(k,path,output,f,radial,iterations=3):
    j=Job(k)
    rec=pc.Reconstruction(j.dir/path)
    cam=next(iter(rec.cameras.values()))
    p=cam.params.copy();t=np.array([f,*p[1:3],radial])
    options=pc.BundleAdjustmentOptions()
    options.refine_focal_length=False
    options.refine_extra_params=False
    options.ceres.loss_function_type=pc.LossFunctionType.SOFT_L1
    options.ceres.solver_options.num_threads=8
    options.ceres.solver_options.max_num_iterations=65
    for i in range(1,iterations+1):
        cam.params=p+(t-p)*i/iterations
        pc.bundle_adjustment(rec,options)
        rec.update_point_3d_errors()
        print(output,i,cam.params.tolist(),rec.compute_mean_reprojection_error(),flush=True)
    out=j.dir/output
    out.mkdir(exist_ok=True,parents=True)
    rec.write(out)
if __name__=='__main__':refine('a','subset-pool/166.2-179/1','refit-pool',1013.74,.027)

