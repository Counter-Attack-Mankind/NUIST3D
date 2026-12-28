"""Second reconstruction on copies using an independently constrained focal length."""
from sfm import *
import sqlite3
def recover(k,name,start,end,f,radial):
    j=Job(k)
    d=sqlite3.connect(f"file:{(j.dir/(name+'.db')).as_posix()}?mode=ro",uri=True)
    j.db=j.dir/f'{name}-{round(f)}.db'
    dst=sqlite3.connect(j.db)
    d.backup(dst);d.close()
    dst.execute('update cameras set params=?',(np.array([f,j.w*.5,j.h*.5,radial],dtype='<f8').tobytes(),))
    dst.commit();dst.close()
    j.recover(start,end,f'fixed-{name}-{round(f)}',True)
if __name__=='__main__':
    for a in sys.argv[1:]:
        k,name,*params=a.split(',')
        recover(k,name,*map(float,params))
