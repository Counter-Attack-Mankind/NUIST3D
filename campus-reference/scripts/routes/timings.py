"""Aggregate captured frame intervals. FPS is reciprocal mean time, not mean instantaneous FPS."""
import math
from statistics import mean
from report import cache,load,save,root
groups={'D10':['initial','initial2'],'R11':['release1','release2'],'低':['releaseLow'],'高':['releaseHigh'],
        '同模原渲染':['wetOld'],'同模优化后':['warm2']}
areas={'swan':'天鹅湖低空','canal':'群英河','lake':'天鹅湖桥区','pond':'人才公寓池塘','pool':'藕舫园',
       'stream':'支流','tower':'临江楼','bird':'湖区俯瞰','road':'中苑道路'}
allrows=[]
def collect(label,tags):
    files=[load(cache/tag/'routes.json') for tag in tags]
    for f in files:
        assert not f['errors'] and f['info']['gpu']==files[0]['info']['gpu']
        assert set(areas)==set(f['rows'])
        if label in ('R11','低','高'):assert f['info']['bytes']==load(root/'web/public/campus.json')['meshoptBytes']
    rows=[]
    for id,name in areas.items():
        q=[f['rows'][id]for f in files]
        assert all(len(r['data'])==135 and r['locked']and not r['blocked'] for r in q)
        times=sorted(t for r in q for t in r['data'])
        p95=times[math.ceil(len(times)*.95)-1]
        stat=dict(group=label,route=id,name=name,quality=files[0]['quality'],
            frame_size='x'.join(str(x)for x in files[0]['info']['size']),frames=len(times),
            fps=round(1000/mean(times),1),mean_ms=round(mean(times),2),p95_ms=round(p95,2),
            max_ms=round(times[-1],2),over_50_1_ms=sum(x>50.1 for x in times),
            calls=round(mean(r['calls']for r in q)),triangles=round(mean(r['tris']for r in q)),
            js_MiB=round(mean(r['heap']for r in q)/1048576),meshopt_bytes=files[0]['info']['bytes'])
        allrows.append(stat);rows.append(stat)
    full=[x for f in files for r in f['rows'].values()for x in r['data']]
    print(label,len(full),round(1000/mean(full),1),'fps',round(mean(full),2),'ms',
          sum(x>50.1 for x in full),'long',round(max(full),2),'max',min(r['js_MiB']for r in rows),max(r['js_MiB']for r in rows),'MiB')
    return rows
def main():
    r={k:collect(k,v)for k,v in groups.items()}
    save('timings.csv',allrows)
    print('route / D10 fps / R11 fps / R11 mean, p95 / calls / triangles / JS MiB / low / high')
    for a,b,c,d in zip(r['D10'],r['R11'],r['低'],r['高']):
        print('',a['name'],a['fps'],b['fps'],b['mean_ms'],b['p95_ms'],b['calls'],b['triangles'],b['js_MiB'],c['fps'],d['fps'],sep='|',end='|\n')
if __name__=='__main__':main()
