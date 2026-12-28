"""Independent calibration check and longer continuous spans for road alignment."""
from sfm import *
import sqlite3
os.environ['NUIST_SFM_LIMIT']='975'
os.environ['NUIST_SFM_THREADS']='9'
w=Job('w')
dst=w.dir/'walk-fit.db'
if not dst.exists():
    d=sqlite3.connect(f"file:{w.db.as_posix()}?mode=ro",uri=True,timeout=60)
    db=sqlite3.connect(dst)
    d.backup(db)
    d.close()
    db.execute('update cameras set params=?',(np.array([405.5,480,270,.006],dtype='<f8').tobytes(),))
    db.commit();db.close()
w.db=dst
for a,b in [(895,929),(918,958),(959,993),(977,1030),(191,365),(330,513),(483,668),(642,818),(785,905),(992,1150),(0,85)]:
    w.recover(a,b,key='stable',fixed=True)
