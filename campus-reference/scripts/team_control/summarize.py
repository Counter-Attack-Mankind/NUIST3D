"""Recompute every metric from main-view intervals. No synthetic or partial rounds."""
from pathlib import Path
from statistics import median
import json,csv,math,sys
import os
out=Path(sys.argv[1])
base_tag=os.environ.get('BASELINE','original')
labels={'route17':'文园起步','route10':'文园同行','yifu':'逸夫楼林荫路','lake':'湖畔反射','windows':'密集楼窗','umbrella':'雨夜持伞','flight':'跨区飞行'}
columns='series scene round averageFPS p50Ms p95Ms p99Ms slowest1PercentFPS worstMs over50 over100 calls mirrorCalls triangles geometries textures startHeap heap readyMs downloads travel air frames durationMs'.split()
release=[]
def read(tag,scene):
    grouped=[]
    for trial in range(1,4):
        path=out/'perf'/tag/f'{scene}-{trial}.json'
        if not path.exists():continue
        row=json.loads(path.read_bytes())
        r=row['report']
        raw=r['rawMs'];n=len(raw);vals=sorted(raw)
        assert not row['errors'] and vals[0]>0 and n==r['frames'] and sum(raw)>=30000
        assert row['size']==[1440,900] and row['dpr']==1
        check=dict(averageFPS=n*1000/sum(raw),slowest1PercentFPS=math.ceil(n/100)*1000/sum(vals[-math.ceil(n/100):]),over50=sum(t>50 for t in raw),over100=sum(t>100 for t in raw))
        for k in [50,95,99]:check['p%dMs'%k]=vals[math.ceil(n*k/100)-1]
        assert all(abs(r[k]-v)<1e-5 for k,v in check.items())
        if scene=='umbrella' and not tag.startswith('original'):assert r['umbrella'] and r['air']>0 and r['jumps']==10
        item=dict(series=tag,scene=scene,round=trial,readyMs=row['readyMs'],**{k:r[k] for k in columns[3:] if k in r})
        grouped.append(item);release.append(item)
    if len(grouped)!=3:return None
    return {k:median(r[k] for r in grouped) for k in columns[3:]}
reference={s:read(base_tag,s) for s in labels}
all_runs={base_tag:reference}
tables=[]
def fmt(x):return f"{x:.2f}"
for item in sys.argv[2:]:
    tag,goal=item.split('=')
    goal=int(goal)
    results={}
    for s in labels:
        m=read(tag,s)
        if not m:continue
        base=reference[s]['p95Ms']
        regression=m['p95Ms']>1.10*base and m['p95Ms']-base>1
        perf=m['averageFPS']>=goal and m['p95Ms']<=1100/goal and m['p99Ms']<=1500/goal
        results[s]={**m,'fpsGoal':goal,'budget':perf,'retest':regression}
        print(tag,s,fmt(m['averageFPS']),fmt(m['p95Ms']),fmt(m['p99Ms']),int(m['over50']),'ok' if perf else 'miss','retest' if regression else '')
    all_runs[tag]=results
    if len(results)!=len(labels):continue
    title=f"{tag}　·　{goal} FPS　·　{sum(v['budget'] for v in results.values())} / 7 条满足三项数值门槛"
    html=f'<h3>{title}</h3><div class="scroll"><table><thead><tr>'
    for t in ['路线','原版 FPS','本版 FPS','原 P95','P95','P99','超过 50 ms','绘制调用','百万三角形','JS 堆 MB','数值门槛']:
        html+=f'<th>{t}</th>'
    html+='</tr></thead><tbody>'
    for s,r in results.items():
        b=reference[s]
        name=labels[s]
        html+='<tr>'
        for v in [name,fmt(b['averageFPS']),fmt(r['averageFPS']),fmt(b['p95Ms']),fmt(r['p95Ms']),fmt(r['p99Ms']),r['over50'],round(r['calls']),fmt(r['triangles']/1e6),round(r['heap']/1e6)]:
            html+=f'<td>{v}</td>'
        style='pass' if r['budget'] else 'miss'
        verdict='满足' if r['budget'] else '未达'
        if r['retest']:verdict+=' · 回退'
        html+=f'<td class="{style}">{verdict}</td></tr>'
    tables.append(html+'</tbody></table></div>')
with (out/'metrics.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=columns)
    w.writeheader()
    for record in release:
        w.writerow({k:round(v,5) if isinstance(v,float) else v for k,v in record.items()})
(out/'medians.json').write_text(json.dumps(all_runs,indent=2))
if (out/'gallery.html').is_file():
    (out/'review.html').write_text((out/'gallery.html').read_text(encoding='utf8').replace('<div id="table"></div>','\n'.join(tables)),encoding='utf8')
