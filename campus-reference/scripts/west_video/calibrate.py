"""Independent local SfM runs with shared intrinsics. Retain the original DB and unconstrained estimates."""
import sfm
import sqlite3
import sys
from contextlib import closing

# Rebuild shorter sections around occlusions, hard turns and repeated views.
groups=[(148,175),(177,204),(168,177),(175,188),(206,236),(227,258),(252,302),
        (40,76),(57,102),(89,139),(0,27),(16,50),(333,371),(364,391),
        (114,158),(287,331),(317,355),(185,224)]
def run(intervals):
    src=sfm.db
    dst=sfm.base/'calibrated.db'
    if not dst.exists():
        with closing(sqlite3.connect(f'file:{src.as_posix()}?mode=ro',uri=True)) as source, closing(sqlite3.connect(dst)) as target:
            source.backup(target)
        d=sfm.pc.Database.open(dst)
        for camera in d.read_all_cameras():
            camera.params=[300.,360.,270.,.001]
            camera.has_prior_focal_length=True
            d.update_camera(camera)
        d.close()
    sfm.db=dst
    for a,b in intervals:sfm.recover(a,b,'fixed',True)
if __name__=='__main__':
    run([tuple(map(int,s.split('-')))for s in sys.argv[1:]] or groups)

