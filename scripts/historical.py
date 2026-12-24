from fetch import bbox,date,folder,fetch,urlencode,Path
import json
def historical():
    windows=[(32.198,118.699,32.211,118.724)]
    parts=[]
    while windows:
        s,w,n,e=windows.pop()
        key=f'attic-{s}-{w}-{n}-{e}'
        path=folder/key
        q=f'[out:json][timeout:60][date:"{date}"];(way({s},{w},{n},{e});node({s},{w},{n},{e});rel(13070911););(._;>;);out meta;'
        if not path.exists():fetch((key,'https://overpass-api.de/api/interpreter?'+urlencode(dict(data=q))))
        if not path.exists() or 'remark' in json.loads(path.read_bytes()):
            if e-w<.003 and n-s<.003:raise RuntimeError(key)
            if e-w>n-s:
                x=round((e+w)/2,6)
                windows.extend([(s,w,n,x),(s,x,n,e)])
            else:
                y=round((s+n)/2,6)
                windows.extend([(s,w,y,e),(y,w,n,e)])
        else:parts.append(path)
    data=dict(date=date,bbox=bbox,nodes={},ways={},relations={})
    for path in parts:
        for obj in json.loads(path.read_bytes())['elements']:
            assert obj['timestamp']<=date
            kind=obj['type']
            rec=dict(timestamp=obj['timestamp'],version=obj['version'],tags=obj.get('tags',{}))
            if kind=='node':rec['xy']=[obj['lon'],obj['lat']]
            elif kind=='way':rec['refs']=list(map(str,obj['nodes']))
            else:rec['members']=obj['members']
            data[kind+'s'][str(obj['id'])]=rec
    assert all(k in data['nodes'] for way in data['ways'].values() for k in way['refs'])
    assert len(data['ways'])>400 and '13070911' in data['relations']
    print(len(parts),len(data['ways']),len(data['nodes']))
    (Path(__file__).resolve().parents[1]/'data/raw/osm2025.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':historical()
