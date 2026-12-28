"""Keep the path at the same height at either end of the original crossings."""
from boulevard import *
def run():
    s=Site('R11-J','V9 342–348，B62，R1818，模型横断面与街角贴地核查',(0,0),0)
    applygrid(s,'junctions_plan')

    # Offset of the marked parking row. A car spanned the junction with
    # pedestrian path 60 rather than a bay. Move both parts to the next free bay.
    for t in ['B','F']:
        k='D10.'+t+' 北路停靠车辆.027'
        o=S.objects[k]
        o['r11FormerXYZ']=list(o.location)
        o.location.x+=6.558;o.location.y+=1.126
        log(o,s,'北路人行道出口退让')
    # Keep pole, base, light and arrow together. D10 combines lights from
    # two bridges so only translate the western group in world space.
    for k in ['东侧路灯和指示牌','灯臂和导向箭头']:
        o=S.objects['D10 · 沿湖石桥 · '+k]
        m=o.data
        assert m.users==1
        for v in m.vertices:
            if v.co.x<-619:v.co.x-=1.425
        m.update()
        log(o,s,'灯座调整到接坡带外')
