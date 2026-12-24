"""Read just the two intersecting COG tiles of the pinned Copernicus L2A scene."""
from pathlib import Path
from urllib.request import Request,urlopen
from io import BytesIO
import zlib
import numpy as np
from PIL import Image

url=('https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/'
     '50/S/PA/2025/12/S2A_50SPA_20251228_1_L2A/TCI.tif')

def chunk(offset,size):
    request=Request(url,headers={'Range':f'bytes={offset}-{offset+size-1}'})
    with urlopen(request,timeout=45) as response:
        if response.status!=206:
            raise IOError('Byte range unavailable, skipped full scene download')
        data=response.read(size)
        if len(data)!=size:raise IOError('Incomplete TIFF block')
        return data

def retrieve():
    # Only read the IFD. No full-raster decoding.
    with Image.open(BytesIO(chunk(0,65536))) as im:
        tag=im.tag_v2
        assert (tag[322],tag[323],tag[259],tag[317],tag[277])==(1024,1024,8,2,3)
        assert tag[33922][3:5]==(600000.,3600000.) and tag[33550][:2]==(10.,10.)
        tiles=[]
        for i in (38,39):
            buf=chunk(tag[324][i],tag[325][i])
            diff=np.frombuffer(zlib.decompress(buf),np.uint8).reshape(1024,1024,3)
            tiles.append(diff.cumsum(axis=1,dtype=np.uint8))
    window=np.concatenate(tiles,axis=1)[400:570,878:1138]
    Image.fromarray(window).save(Path(__file__).resolve().parents[1]/'data/raw/S2A_20251228.png')

if __name__=='__main__':retrieve()
