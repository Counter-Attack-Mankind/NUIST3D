"""Read copies of the selected frames only. Independent short baselines for inspection."""
from sfm import *
import sqlite3
def subset(k,tag,start,end,overlap=5,stride=1):
    j=Job(k)
    out=j.dir/(tag+'.db')
    if not out.exists():
        d=sqlite3.connect(f"file:{j.db.as_posix()}?mode=ro",uri=True,timeout=60)
        dst=sqlite3.connect(out)
        tables={t:sql for t,sql in d.execute("select name,sql from sqlite_master where type='table'") if t!='sqlite_sequence'}
        for sql in tables.values():dst.execute(sql)
        for name in ('rigs','rig_sensors','cameras'):
            for row in d.execute('select * from '+name):dst.execute('insert into '+name+' values('+','.join('?'*len(row))+')',row)
        rows=sorted(d.execute('select image_id,name from images'),key=lambda x:x[1])
        inds=[i for i,n in rows if start<=int(n[:5])/30<=end][::stride]
        assert len(inds)>=(end-start)*30/j.stride/stride-1
        for n,c in [('frames','frame_id'),('frame_data','data_id'),('images','image_id'),('keypoints','image_id'),('descriptors','image_id')]:
            rows=d.execute(f'select * from {n} where {c} in ('+','.join('?'*len(inds))+')',inds)
            dst.executemany('insert into '+n+' values('+','.join('?'*len(rows.description))+')',rows)
        dst.commit()
        d.close();dst.close()
    j.db=out
    opt=pc.FeatureMatchingOptions(num_threads=7)
    opt.sift.max_ratio=.82
    pair=pc.SequentialPairingOptions(overlap=overlap,quadratic_overlap=False,num_threads=7)
    pc.match_sequential(j.db,matching_options=opt,pairing_options=pair,device=pc.Device.cpu)
    j.recover(start,end,'subset-'+tag)
if __name__=='__main__':
    for a in sys.argv[1:]:
        k,name,first,last,overlap,stride=a.split(',')
        subset(k,name,float(first),float(last),int(overlap),int(stride))

