"""Audit and summarise an installed R11. No Blender writes. Use --save to publish CSV tables locally."""
import hashlib,csv,json,sys
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parents[2]
cache=root/'.work/routes'
output=root/'data/reconstruction/routes'
def load(p):return json.loads(p.read_bytes())
def digest(p):
    with p.open('rb')as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):
    with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def save(file,rows):
    if '--save' not in sys.argv:return
    with (output/file).open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
def assets():
    verification=load(root/'data/verification-current.json')
    path=root/verification['source']
    assert (path.stat().st_size,digest(path))==(verification['bytes'],verification['sha256'])
    assert digest(root/'data/verification.json')=='d8f44893f6b27949d5baa9dd101771a82494fba52f9954da2b0f466ab02be88a'
    index=load(root/'web/public/campus.json')
    assert index['source']==verification['sha256']
    assert len(index['nodes'])==verification['colliders']
    for k,v in verification['assets'].items():
        for place in ['public','dist']:
            f=root/'web'/place/k
            assert (f.stat().st_size,digest(f))==(v['bytes'],v['sha256']),(place,k)
    print('verified source, audit, index, packed and raw assets',verification['sha256'])
def network(src):
    survey=cache/src
    before,after,built=read(cache/'base/roads.csv'),read(survey/'roads.csv'),read(survey/'adjusted-roads.csv')
    assert len(before)==len(after)==len(built)==len(load(root/'data/campus/roads.json'))
    assert len(built)==184
    summary=[]
    for i,(a,b,c) in enumerate(zip(before,after,built)):
        assert a['id']==b['id']==c['id'] and int(c['i'])==i
        assert a['length']==b['length'] and a['n']==b['n']
        item={k:c[k]for k in ['i','id','name','kind','prior']}
        for r,s in zip((a,b,c),('d10','r11','fitted')):
            for k in ('length','n','gap','narrow','jump','stagger','cross','p10','median'):
                item[s+'_'+k]=r[k]
        summary.append(item)
    issues=read(survey/'adjusted-issues.csv')
    for r in issues:
        if r['kind']=='gap':
            assert float(r['length'])<=.51
            assert min(float(r['station']),abs(float(built[int(r['i'])]['length'])-float(r['station'])))<.011
    print('raw before / raw after / fitted')
    for k in ('length','n','gap','narrow','jump','stagger','cross'):
        print(k,*[round(sum(float(r[k])for r in group),2)for group in (before,after,built)])
    save('roads.csv',summary)
    save('sections.csv',issues)
    for name in ['wheels','trees','clearance']:
        rows=read(survey/(name+'.csv'))
        if name=='wheels':
            print('wheel paths',Counter(r['kind']for r in rows),sum(int(r['hits'])for r in rows if r['kind']=='void'))
            assert not any(r['kind']!='jump' and float(r['offset'])==0 for r in rows)
        print(name,len(rows))
        save(name+'.csv',rows)
def chrome():
    evidence=load(cache/'probe-results.json')
    assert evidence['source']==load(root/'web/public/campus.json')['source']
    assert evidence['rows']==sum(x['samples'] for x in evidence['byRoad'].values())
    assert set(evidence['byRoad'])==set(map(str,range(184)))
    gates=('中苑北门','东苑南门','东苑围墙')
    for row in evidence['issues']:
        t=row['type']
        assert not t.endswith('missing') and t!='below',row
        if t.endswith('contact1.7'):assert row['key'].startswith(gates),row
    print('Chrome probes',evidence['rows'],evidence['totals'])
    save('chrome.csv',[{k:round(v,6) if isinstance(v,float) else v for k,v in row.items()} for row in evidence['issues']])
if __name__=='__main__':
    assets()
    if '--chrome' in sys.argv:chrome()
    network(sys.argv[1] if len(sys.argv)>1 and not sys.argv[1].startswith('--') else 'camp11')
