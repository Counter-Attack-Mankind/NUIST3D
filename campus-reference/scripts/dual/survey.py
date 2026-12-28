"""Secondary stable intrinsics tests for aerial cuts, or the 25 independent outdoor traversals."""
import os
os.environ['NUIST_SFM_LIMIT']='158' if __import__('sys').argv[1]=='a' else '282'
os.environ['NUIST_SFM_THREADS']='7'
from sfm import *
import sqlite3
k=sys.argv[1];job=Job(k)
if k=='a':
    # Constrain height-parallax ambiguities, independently of automatic focal-length solutions.
    d=sqlite3.connect(f"file:{job.db.as_posix()}?mode=ro",uri=True,timeout=60)
    job.db=job.dir/'aerial-stable.db'
    dst=sqlite3.connect(job.db)
    d.backup(dst);d.close()
    dst.execute('update cameras set params=?',(np.array([997,672,378,.015],dtype='<f8').tobytes(),))
    dst.commit();dst.close()
    for i in [3,4,6,5,7,0,10,11,12,14,2,8,9,15,16,17,1,13]:
        job.recover(*aerial[i],key='stable',fixed=True)
else:
    intervals=json.loads((job.dir/'intervals.json').read_bytes())
    for s,e in intervals:job.recover(s,e)

