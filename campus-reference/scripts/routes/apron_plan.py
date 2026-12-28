"""North gate. Join driveways 87/88 and paths 177/178 to the south edge of the outer road."""
from corridors import *
def build():
    sc=Scene('finish11')
    p=Grid(sc)
    # Existing pavement edges are fixed. The boundary beyond the wall is
    # inferred from the two 5m entrances and the paired north-side walks.
    funnel=Polygon([(-208.078,355.16),(-202.98,355.16),(-203.244,361.3),(-203.167,363.15),
                    (-202.7,364.56),(-201.77,365.93),(-200.327,366.94),(-199,367.6),
                    (-197.45,367.5),(-195.83,366.73),(-194.463,365.58),(-193.65,364.3),
                    (-193.23,362.83),(-193.11,355.7),(-188.01,355.7),(-187.94,370),
                    (-215.85,370),(-215.81,367.19),(-213.55,366.88),(-211.877,366.12),
                    (-210.33,364.88),(-209.492,363.6),(-208.763,361.368)])
    path=Polygon([(-224.48,355.09),(-221,354.932),(-187.27,354.087),(-187.06,359.26),
                  (-212.85,359.15),(-219.22,359.28),(-220.3,359.62),(-222.92,361.05),(-224.1,361.05)])
    mask=clean(path|funnel)
    hits=sc.project(mask,maxz=.18)
    old=['R11 · 沿路土坡和中央绿带','R11 · 场地外缘']
    available=compact(merge([hits[k] for k in old])-merge([v for k,v in hits.items() if k not in old]))
    for k in old:p.add(k,available)
    lane=compact(available&clean(funnel));walk=compact(available-lane)
    level=lambda x,y:.04032+.00598*smooth((y-357)/10.18)
    add_layer(p.plan,'中苑北门 · 车行连接',lane,'West asphalt',level,-.21,regions=[(mask,(1.26,1.38))])
    add_layer(p.plan,'中苑北门 · 人行连接',walk,'aggregate',.046,-.21)
    print('m2',lane.area,walk.area)
    p.complete('apron_plan')
if __name__=='__main__':build()
