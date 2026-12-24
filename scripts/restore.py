from fetch import *
import xml.etree.ElementTree as ET
import json
def restore():
    d=ET.parse(folder/'osm')
    for kind in ['relation','way','node']:
        items={n.get('id'):n for n in d.findall(kind) if kind!='relation' or n.get('id')=='13070911'}
        for i in range(12):
            ids=[k+'v'+str(int(n.get('version'))-1) for k,n in items.items() if n.get('timestamp')>date and n.get('version')!='1']
            if not ids:break
            for j in range(0,len(ids),60):
                key=f'{kind}{i}_{j}'
                if not (folder/key).exists():fetch((key,'https://api.openstreetmap.org/api/0.6/'+kind+'s?'+kind+'s='+','.join(ids[j:j+60])))
                for n in ET.parse(folder/key).findall(kind):items[n.get('id')]=n
        result={k:dict(version=n.get('version'),timestamp=n.get('timestamp'),tags={t.get('k'):t.get('v') for t in n.findall('tag')},**(dict(xy=[float(n.get('lon')),float(n.get('lat'))]) if kind=='node' else dict(refs=[t.get('ref') for t in n.findall('nd' if kind=='way' else 'member')]))) for k,n in items.items() if n.get('timestamp')<=date}
        (folder/(kind+'.json')).write_text(json.dumps(result,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':restore()
def complete():
    ways,nodes,relations=[json.loads((folder/(i+'.json')).read_bytes()) for i in ['way','node','relation']]
    for k in sorted({i for w in ways.values() for i in w['refs']}-nodes.keys()):
        file=folder/('history'+k)
        if not file.exists():fetch((file.name,'https://api.openstreetmap.org/api/0.6/node/'+k+'/history'))
        n=max((n for n in ET.parse(file).findall('node') if n.get('timestamp')<=date),key=lambda n:int(n.get('version')))
        nodes[k]=dict(version=n.get('version'),timestamp=n.get('timestamp'),tags={},xy=[float(n.get('lon')),float(n.get('lat'))])
    target=folder/'partial.json'
    target.write_text(json.dumps(dict(date=date,bbox=bbox,ways=ways,nodes=nodes,relations=relations),ensure_ascii=False),encoding='utf8')
if __name__=='__main__':complete()
