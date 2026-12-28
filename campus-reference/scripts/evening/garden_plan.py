"""Second pass around the stepped bank in photos 18 and 22, Blender metres."""
from swan_plan import *
G='E12 · 天鹅湖东岸 · 上层红道与栈道间缓坡'
def build():
    sc=Scene('lit3')
    p=Grid(sc)
    # Raised area in the elbow between the landing and the hall only. Keep the
    # bottom of the original stone bank, the door apron and the red path clear.
    window=box(-541.901,-308.204,-536.682,-298.98)
    footprint=compact(fuse(merge([sc.outline(k)for k in [G,H]])&window))
    capture=heights(sc,[G,H],window.buffer(.32))
    def bank(x,y):
        d=sh.distance(footprint.boundary,sh.points(x,y))
        r=np.clip((x+542.444)/2.884,0,1)
        new=-.067+.934*smooth(r)
        w=smooth(d/1.42)*smooth((-y-299.2)/4.67)
        return w*new+(1-w)*capture(x,y)
    p.cut(footprint,[G,H])
    terrain(p.plan,'见山园 · 阶北缓坡',footprint,'中苑 · 春草',bank,(.293,.259))
    p.relocate('E12 · 天鹅湖 · 临水柳',(-540.14,-305.724),float(bank(-540.14,-305.724))-.083,'阶北柳树贴地')
    p.complete('garden12')
if __name__=='__main__':build()
