"""Read an existing Copernicus GLO-30 N32 E118 tile. Print indicative surface heights only."""
from pathlib import Path
from PIL import Image
from pyproj import Geod
from math import atan2, degrees, hypot
import statistics

tile=Path(__file__).resolve().parents[1]/'.work/nav/Copernicus_DSM_COG_10_N32_00_E118_00_DEM.tif'
geod=Geod(ellps='WGS84')
with Image.open(tile) as im:
    dx,dy,_=im.tag_v2[33550]
    x0,y0=im.tag_v2[33922][3:5]
    assert im.tag_v2[34735][8:12]==(1025,0,1,2)  # RasterPixelIsPoint
    for label,x,y in [('西苑北门',-768,313),('CW-N',-906,297),('文园17',-903,277),
                      ('文园16',-809,269),('文园14',-732,266),('文园21',-918,236)]:
        lon,lat,_=geod.fwd(118.711,32.205,degrees(atan2(x,y)),hypot(x,y))
        u,v=round((lon-x0)/dx),round((y0-lat)/dy)
        samples=[im.getpixel((u+i,v+j)) for i in (-1,0,1) for j in (-1,0,1)]
        print(label,u,v,'nearest/median/min/max',*(round(n,1) for n in
              [samples[4],statistics.median(samples),min(samples),max(samples)]))
