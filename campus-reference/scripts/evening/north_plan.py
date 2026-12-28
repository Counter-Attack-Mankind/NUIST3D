"""Relocate the incorrect walk in front of the blind wing to the measured gallery axis."""
from survey import *
def make():
    sc=Scene('base')
    p=Grid(sc)
    frame=Plan(buildings['W862959375']['centre'],30.537)
    loc=lambda xy:(np.array(xy)-frame.origin)@frame.B
    area=frame.apply(box(-23,27,25,65))
    oldk='WY-WALK'
    lawn='West-lawn'
    path='PATH-R971606036_0'
    kerb='KERB-R971606036_0'
    old=clean(sc.outline(oldk)&area)
    assert 239<old.area<244
    p.add(oldk,area)
    centre=clean(frame.apply(box(-8.65,-12.12,8.65,31.621)))
    # Parking strip and forecourt. Align with the street sidewalk slope.
    new=clean(frame.apply(Polygon([(-16,31.62),(16,31.62),(16,37.21),(8.29,37.21),
        (6.62,38.96),(6.62,51.5),(8.36,53.14),(8.36,58.13),(5.25,58.13),
        (5.25,60.8),(7.98,63.4),(7.98,66.8),(-8,66.8),(-8,63.4),(-5.25,60.8),
        (-5.25,58.13),(-8.36,58.13),(-8.36,53.14),(-6.62,51.5),(-6.62,38.96),
        (-8.29,37.21),(-16,37.21)])))
    g=clean(sc.outline(lawn))
    oldpath=clean(sc.outline(path))
    curbs=clean(sc.outline(kerb))
    whole=compact((old|g|oldpath|curbs)&new)
    p.cut(whole,[path,kerb])
    p.add(lawn,new|centre)
    outer=compact(old-whole)
    sidewalk=compact(outer&frame.apply(box(-24,62.37,26,64.67)))
    add_layer(p.plan,'滨江楼北 · 人行道补齐',sidewalk,'West pavement',.094,-.18)
    add_layer(p.plan,'滨江楼北 · 原支路复绿',outer-sidewalk,'052 Grass52',-.0195,-.18)
    def z(x,y):
        u=(x-frame.origin[0])*frame.B[0,1]+(y-frame.origin[1])*frame.B[1,1]
        return np.interp(u,[31.62,37.21,57,61.82,64.41],[.127,.127,.098,.094,.042])
    track=clean(frame.apply(box(-2.76,31.62,2.76,66.7)))
    strips=clean(frame.apply(box(-3.01,31.62,3.01,66.7)))-track
    pads=clean(frame.apply(box(-20,52.72,20,58.13)))
    zones=whole-track-strips
    for m,shape in [('paving',whole&track),('stone',whole&strips),('walk',zones-pads),('block',zones&pads)]:
        add_layer(p.plan,'滨江楼北 · 自行车场与穿堂引路',shape,m,z,-.18,regions=[(new.envelope,(1.54,1.54))])
    for k,x,y in [('T0163',6.56,60.23),('西苑 · 行道.156',-6.60,60.29),('T0162',-10.58,60.03)]:
        p.relocate(k,frame.point([x,y]),sc.db[k]['pos'][2],'R1716 前庭留出中轴，原树退至路侧')
    print('Old, new, grass',old.area,whole.area,(outer-sidewalk).area)
    p.complete('north12')
if __name__=='__main__':make()
