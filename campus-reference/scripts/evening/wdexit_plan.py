"""Fit the two returns to surveyed R11 road elevations at the northern east ramp."""
from paving_plan import *
def build():
    sc=Scene('lanes2')
    p=Grid(sc)
    ground='Campus589632384'
    edge='R11 · 文达 · 东口支路渐变侧石'
    for side,mask in enumerate([box(348,196.394,350.71,199.174),box(354.321,196.85,360.81,199.724)]):
        p.cut(mask,[ground,edge])
        lane=sc.outline('R1316175155_0 service')
        zone=compact(fuse(mask&(sc.outline(ground)|sc.outline(edge)))-lane)
        def rise(x,y):
            if not side:return np.interp(y,[196.462,198.6,201.8],[-10.552,-10.53,-10.364])+.038
            distance=x-(355.718-(y-196.993)*.41297)
            return np.interp(y,[196.993,198.60,201.8],[-10.405,-10.406,-10.306])*(1-smooth(distance/4.3)) +(-10.08)*smooth(distance/4.3)+.018
        paving(p,'文达 · 北支路缓坡 '+str(side),zone,'walk',rise,low=-10.942,sz=(.55,.49))
    p.complete('wdexit12')
if __name__=='__main__':build()
