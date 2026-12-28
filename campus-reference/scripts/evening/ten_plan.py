from paving_plan import *
def build():
    sc=Scene('streets')
    p=Grid(sc)
    for name in ['WY9-10-stairs','WY9-10 · 西门与三级台阶']:
        o=sc.db[name]
        axis=Plan(o['pos'][:2],degrees(o['angles'][2]))
        foot=axis.apply(box(-2.452,-3.61,2.452,-.107))
        p.cut(foot,['WY-WALK',W])
        # Existing holes were made for the shallow three-step stairs; fill any
        # returned strip beside the replacement. Retain the north–south walk.
        mask=axis.apply(box(-2.46,-3.87,2.46,-.214))
        missing=compact(mask-foot-sc.outline('WY-WALK')-sc.outline(W))
        paving(p,'文园九十幢 · 平台收边',missing,'paving',.062)
    # Anchor the existing approach tree. The earlier stored base was 20 cm above ground.
    k='T0306'
    o=sc.db[k];x,y,z=o['pos']
    q,m=sc.tops(W)
    print('base',o['bounds'][2],np.unique(q[sh.intersects_xy(sh.polygons(q[:,:,:2]),x,y),:,2]))
    if sc.outline(W).contains(Point(x,y)):
        p.relocate(k,[x,y],.032,'将行道树根部坐回树池')
    p.complete('ten12')
if __name__=='__main__':build()
