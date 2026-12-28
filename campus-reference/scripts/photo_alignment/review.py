"""Generate the offline comparison in .work. Only link to local captures."""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[2]
out=R/'.work/six'
cams={x['id']:x for file in ['web/src/west.json','data/reconstruction/west/views.json','web/src/east.json']
      for x in json.loads((R/file).read_bytes()) if 'east.json' not in file or x['id']=='platform'}
records=json.loads((R/'references/review-catalog.json').read_bytes())['sources']
photos={Path(r['file']).stem:r for r in records if r['area'].endswith('06_北门与文园')}
info={
'fit':('505b','门洞四角拟合。店名与电信的相对方向可辨。复核雨棚宽度、门楣高度与室内可见深度。'),
'diagonal':('505','留出斜视方向。服务中心旁可见多种招牌、立牌及独立雨棚，店宽与商户年份待核。'),
'shops':('505b','复核食街入口文字、二层砖色与分格。原图日期未知。'),
'street':('505','商铺沿线的道路标线、树列及停车边界仍需同期实景。'),
'return':('505','返程视角。北侧铺地已接门槛，铺装模数和店铺顺序为估计。'),
'west':('505','西端转角未取得对应照片，图示仅作同街材质参照。'),
'entry':('nxd396','同类文园宿舍群。实际楼号及入口方向未定位，检查连廊门宽、平台和三级踏步。'),
'bay':('nxd396b','同类宿舍夜景。外机、分缝可辨。17 幢外机数量、首层色和间距待确认。'),
'north':('461','取门房和侧栏位置。模型保留开门通行，需核对门外绿化与实际道路距离。'),
'turn':('461b','独立回望。照片中有双联告示栏、井盖、树列。树种与点位未定。'),
'junction':('461b','回望路口参照，非同一朝向。复核转弯半径、人行道宽度及路灯。'),
'road':('461','只有门外局部，缺两幅道路的正射与断面。标高取模型接缝。'),
'overview':('461','仅门外局部实景，不能验证俯视路网。'),
'platform':(None,'性能对照机位，检查近水倒影与远景。')}
rows=[]
for key,(src,note) in info.items():
    row=cams[key].copy()
    assert all((out/f'{folder}/{key}.jpg').exists() for folder in ['baseline','final'])
    row.update(note=note,grade='C 形态 · D 尺寸' if key in ('fit','north','return','diagonal','turn','shops','street') else 'D 估计')
    if src:
        r=photos[src]
        row.update(url=r['url'],image='../../references/校园实景/'+r['file'])
    else:row.update(grade='性能对照',url='../../data/environment/water.md')
    rows.append(row)
html=(Path(__file__).with_name('review.html')).read_text('utf8')
(out/'review.html').write_text(html.replace('__DATA__',json.dumps(rows,ensure_ascii=False)),encoding='utf8')
