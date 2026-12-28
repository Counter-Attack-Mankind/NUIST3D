"""Create the local image review without copying any reference pixels into the app."""
import re, json
from pathlib import Path

root=Path('.work/routes')
read=lambda f: json.loads(f.read_bytes())
titles={
    'front2':'西苑 · 滨江楼与旗坪','promenade':'临江楼与湖岸','shores':'河岸、桥梁与湖面','forest':'文德楼与银杏友谊林',
    'office':'东苑北门与体育馆','outlet':'信息工程大学站','portals':'文达和文畅','busroutes':'公交沿线与中苑','streets':'沿街和坡道',
    'perimeter':'外缘与高差','issues':'道路抽查','fillets':'道路转角复查','ends11':'校门及围栏复查'
}
def prepare():
    views={}
    for p in sorted((root/'before').glob('*.json'),key=lambda p:p.stat().st_mtime_ns):
        shot=read(p)
        assert shot['source'].startswith('00013c3a')
        for k,row in shot['results'].items():
            views[k]=(p.stem,row['pose'])
    assert set(views)=={x.stem for x in (root/'before').glob('*.jpg')}
    corner=read(root/'beforetrim/fillets.json')
    assert corner['source'].startswith('05f248ed')
    for k,row in corner['results'].items():
        views[k]=('fillets',row['pose'])
    ends=read(root/'ends11Test/ends11.json')
    assert ends['source'].startswith('9d3c470b')
    for k,row in ends['results'].items():
        if k in ('wall149','wall149s','wall149n','road88'):
            views[k]=('ends11',row['pose'])
    views=dict(sorted(views.items(),key=lambda t:list(titles).index(t[1][0])))
    (root/'finalshots.json').write_text(json.dumps({k:v[1]for k,v in views.items()}))
    (root/'groups.json').write_text(json.dumps({k:v[0]for k,v in views.items()}))
    return views

def present():
    shots=read(root/'finalshots.json')
    groups=read(root/'groups.json')
    after=read(root/'after/finalshots.json')
    assert after['source']==read(Path('web/public/campus.json'))['source']
    assert shots=={k:v['pose']for k,v in after['results'].items()}
    links={r['shot']:r['id'] for r in read(Path('data/reconstruction/routes/views.json'))}
    lines=[]
    for k,pose in shots.items():
        assert (root/'after'/f'{k}.jpg').stat().st_size>1500
        match=re.fullmatch('([rbm])([0-9]+)[pb]?',k)
        video=match[1]+'/'+str(int(match[2]))+'.jpg' if match else ''
        if video:assert (root/video).exists()
        lines.append([k,titles[groups[k]],video,[round(x,2)for x in pose],links.get(k)])
    page=Path(__file__).with_suffix('.html').read_text(encoding='utf-8-sig')
    dest=root/'compare.html'
    dest.write_text(page.replace('__SHOTS__',json.dumps(lines,ensure_ascii=False)).replace('__HASH__',after['source'][:12]),encoding='utf8')
    print(dest,len(lines),sum(bool(row[2])for row in lines),'video comparisons')
if __name__=='__main__':
    import sys
    if '--prepare' in sys.argv:print('poses',len(prepare()))
    else:present()

