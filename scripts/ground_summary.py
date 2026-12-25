from pathlib import Path
import json
root=Path('data/environment')
root.mkdir(exist_ok=True)
folder=Path('.work/ground')
def metric(r,a,b,kind):
 return round(sum(x['area'] for x in r if x['kind']==kind and ((x['a'].startswith(a) and x['b'].startswith(b)) or (x['a'].startswith(b) and x['b'].startswith(a)))),5)
results={}
for k in ['blend','glb']:
 before,after=[json.loads((folder/(tag+'-'+k+'.json')).read_bytes()) for tag in ('before','complete')]
 assert not before['missing'] and not after['missing']
 rows=[]
 for a,b,kind in [('East plaza','MET-02','layer'),('MET-02','MET-02','near'),('R1424946421_0','WEN-02','layer'),('Campus589632384','WEN-02','layer'),('WY-01','WY-01','coplanar'),('WY-01','1316148870','layer'),('R590010702_0','盘城新街 · 路缘','marking'),('R971606029_0','盘城新街 · 路缘','marking'),('R971606030_0','盘城新街 · 路缘','marking')]:
  v=[metric(d['issues'],a,b,kind) for d in [before,after]]
  rows.append(dict(objects=[a,b],kind=kind,before_m2=v[0],after_m2=v[1],sample=next(x['xyz_gap'][:3] for x in before['issues'] if metric([x],a,b,kind)>0)))
  assert v[1]<.005,v
 results[k]=dict(faces=after['triangles'],checks=rows,residual={q:[r for r in after['issues'] if r['kind']==q and not ('地下通道' in r['a'] and r['xyz_gap'][3]>1)][:3] for q in ['coplanar','near','crossing','marking']})
print(results['glb']['checks'])
(root/'ground.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
