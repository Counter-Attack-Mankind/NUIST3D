"""Summarize Chrome replay runs by video second without dropping slow frames."""
from pathlib import Path
from math import ceil
import csv,json,statistics
b=Path('.work/vref')
doc=Path('data/reconstruction/west_video')
track=json.loads((doc/'track.json').read_bytes())
source=json.loads(Path('web/public/campus.json').read_bytes())['source']
quality=['low','medium']
reports=[json.loads((b/('live-'+name+'.json')).read_bytes()) for name in quality]
def q95(times):return sorted(times)[ceil(len(times)*.95)-1]
def metrics(rows):
    times=[r[1] for r in rows if r[1] is not None]
    assert times
    return [len(times),round(1000/statistics.mean(times),2),round(q95(times),2),round(max(times),2),
            round(statistics.mean(r[2]for r in rows)),round(statistics.mean(r[3]for r in rows)),
            round(max(r[4] for r in rows)/2**20,1)]
result=[[i,v['name']] for i,v in enumerate(track)]
head=['秒','时间和路段']
for data,name in zip(reports,quality):
    info=data['summary']
    assert info['count']==392 and info['source']==source and not info['errors'] and info['quality']==name
    assert info['frames']==len(data['samples'])
    assert sorted(set(r[0]for r in data['samples']))==list(range(392))
    head.extend(name+'_'+v for v in ['间隔数','FPS','P95_ms','最慢_ms','平均调用','平均三角形','峰值JS堆_MiB'])
    for i,row in enumerate(result):
        row.extend(metrics([s for s in data['samples'] if s[0]==i]))
    print(name,metrics(data['samples']))
with (doc/'performance.csv').open('w',encoding='utf-8-sig',newline='')as file:
    w=csv.writer(file,lineterminator='\n')
    w.writerow(head)
    w.writerows(result)
# Fixed viewpoints and replay statistics in the engineering report.
lines=['## Chrome 实机测试','',
    '使用本机 Chrome 和 Playwright，ANGLE 显示 AMD Radeon 610M，Direct3D 11。视口 1,920 × 1,080，设备像素比 1。低档实际绘制 1,382 × 777，中、高档 1,920 × 1,080。下列结果包含 HUD 及 LOD。测试时另有 Blender 在独显运行，系统负载有变化。各档只测一次，不能据此推断高档必然比中档快或慢。内存列为 JS 堆，不含显存、浏览器全部开销或系统内存。','',
    '### 按 V 从头走完','',
    '|画质|用时 s|帧数|FPS|均值 ms|P95 ms|最慢 ms|调用/帧|三角形/帧|峰值堆 MiB|',
    '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for label,data in zip(['低','标准'],reports):
    a=data['summary']
    lines.append(f"|{label}|{a['elapsed']/1000:.2f}|{a['frames']:,}|{a['fps']:.2f}|{a['ms']:.2f}|{a['p95']:.1f}|{a['maxMs']:.1f}|{a['calls']:,}|{a['triangles']:,}|{a['peakHeap']/2**20:.1f}|")
lines+=['','[按秒整理的帧时间、调用与三角形](../reconstruction/west_video/performance.csv) 由实际播放帧统计。按到达帧的整秒分组，最后一秒只有到达末站的短样本。表格不删慢帧。回放进度单次最多前进 0.25 s，所以卡顿会延长总时长。两档都依次到达全部 392 个时间标签，检查每帧碰撞、指针锁、WebGL 和终点，未出现控制台错误。','',
    '### 固定机位','',
    '每次移动后等待约 1.1 秒，再连续记录 120 帧。另取从 01:04 附近开始的 240 帧运动窗口。后者在各画质覆盖的实际时长不同。下表最后五列均为标准档。','',
    '|位置 / 离地|低 FPS|标准 FPS|高 FPS|均值 ms|P95 ms|调用/帧|三角形/帧|堆 MiB|',
    '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
sets=[json.loads((b/f/'report.json').read_bytes())for f in ['low','bench','high']]
for key,label in [('street','正气路 1.7 m'),('canopy','同点 4 m'),('roof','同点 15 m'),('aerial','同点 85 m'),
                  ('bridge','桥侧 1.7 m'),('canteen','食堂 1.7 m'),('shop','长望西街 1.7 m'),('steps','北侧台阶 1.7 m'),('play','运动窗口')]:
    l,m,h=[s['rows'][key]for s in sets]
    lines.append(f"|{label}|{l['fps']:.1f}|{m['fps']:.1f}|{h['fps']:.1f}|{m['ms']:.2f}|{m['p95']:.1f}|{m['calls']:,}|{m['triangles']:,}|{m['heap']/2**20:.1f}|")
(b/'perf.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
