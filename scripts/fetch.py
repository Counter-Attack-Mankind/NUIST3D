from urllib.request import urlopen,Request
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
folder=Path(tempfile.gettempdir())/'nuist02'
folder.mkdir(exist_ok=True)
date='2025-12-31T15:59:59Z'
bbox='118.699,32.198,118.724,32.211'
query=f'[out:json][timeout:90][date:"{date}"];nwr(32.198,118.699,32.211,118.724);out meta geom;'
urls={host:'https://'+host+'/api/interpreter?'+urlencode(dict(data=query)) for host in ['overpass-api.de','overpass.kumi.systems','overpass.private.coffee','overpass.osm.ch','overpass.osm.jp']}
urls.update(ohsome='https://api.ohsome.org/v1/elements/geometry?'+urlencode(dict(bboxes=bbox,time=date,properties='tags,metadata')),osm='https://api.openstreetmap.org/api/0.6/map?bbox='+bbox,map='https://map.nuist.edu.cn/',guide='https://hqzgs.nuist.edu.cn/_upload/article/images/74/23/b8c3885d483c8a94b4da190d419c/93a2e464-5f20-445d-9b60-6377b73819bc.jpg',pdf='https://xxgk.nuist.edu.cn/_upload/article/files/53/3a/92fb0a114edbb998d34c60630597/287037cd-efd0-4230-a6d8-deabcbf83e52.pdf',campus='https://www.nuist.edu.cn/xxgk/xydt.htm')
def fetch(item):
    key,url=item
    try:
        with urlopen(Request(url,headers={'User-Agent':'NUIST3D/0.2 (https://github.com/Counter-Attack-Mankind/NUIST3D)'}),timeout=110) as resp:
            data=resp.read()
            print(key,len(data),resp.status,flush=True)
            (folder/key).write_bytes(data)
    except Exception as e:print(key,str(e),flush=True)
if __name__=='__main__':
    with ThreadPoolExecutor(8) as pool:list(pool.map(fetch,urls.items()))
