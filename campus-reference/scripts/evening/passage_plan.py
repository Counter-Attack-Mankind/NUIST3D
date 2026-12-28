"""Trim the actual banks, keeping the crossing street and both parallel levels intact."""
from paving_plan import *
from wdprofile import *
def band(i,sign,start,end,x,y):
    def edge(t,d):
        w=profile[i,3]+t*(profile[i+1,3]-profile[i,3])
        return coord(i,t,sign*(w+d))[:2]
    return clean(Polygon([edge(start,-.008),edge(end,-.008),edge(end,y),edge(start,x)]))
def build():
    sc=Scene('streets')
    p=Grid(sc)
    for s in (-1,1):
        opening=band(0,s,.38,1,3.2,4.15)
        p.cut(opening,[C,'Central · 南气园与藕舫园步道'])
        cap=compact(band(0,s,0,.38,2.6,3.2)&sc.outline(C))
        p.add(C,cap)
        paving(p,'文达 · 西口阶前平台',cap,'walk',.026)
        if s<0:p.relocate('Tree 1.024',coord(0,.63,-10.08)[:2],-.097,'文达南阶上口')
        outer=merge([band(5,s,0,1,4.15,3.42),band(6,s,0,1,3.42,3.05),
                     band(7,s,0,1 if s==-1 else .61,3.05,2.66 if s==-1 else 2.83)])
        # Remove the upper lawn tongue formerly carried by the now-open blind wall.
        p.add(C,band(5,s,0,1,4.15,3.42))
        if s<0:outer=merge([outer,band(8,s,0,.4,2.66,2.12)])
        p.cut(fuse(outer),['R11 · 场地外缘','R11 · 文德楼西 · 盘城新街护坡','Campus589632384'])
    # Northern branch road crosses the walk obliquely. Constrain apron to its kerb.
    # Fill the small remaining strip of bank to form a dropped and level corner.
    stub=band(7,1,.61,1,2.83,2.58)
    path=compact(stub&sc.outline('R11 · 场地外缘'))
    p.add('R11 · 场地外缘',path)
    def north(x,y):
        return -10.464+.02663*(x-354.001)
    paving(p,'文达 · 东北角落坡',path,'walk',north,low=-11.05)
    p.complete('passage12')
if __name__=='__main__':build()
