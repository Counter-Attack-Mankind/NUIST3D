"""Separate paved surfaces from the West lawn exactly once in the frame of Yuejiang."""
from siteplan import *
def make():
    plan=Plan([-813.48592744,-405.26658395],120.001)
    src=json.loads((root/'base/surfaces.json').read_bytes())
    yue=box(-9.15,-36.883,38.732,-25.667)
    lin=Polygon([(-69.89,-18.742),(-47.73,-18.742),(-47.73,-27.252),(2.184,-27.252),(2.184,-29.419),
           (25.198,-29.419),(49.694,-45.645),(49.694,-38.445),(48.726,-38.018),(48.726,8.234),
           (23.435,8.234),(23.435,-23.544),(1.266,-23.544),(1.266,6.825),(-23.282,6.825),(-23.282,-23.272),
           (-47.479,-23.272),(-47.479,.183),(-69.89,.183)])
    lin=translate(rotate(lin,-.129,origin=(0,0)),-36.59813761,-195.07826602)
    lan=sh.union_all([box(-57.99,-29.447,-41.862,26.49),box(-179.11,-29.767,-56.973,-22.213),
                      box(-126.097,-32.139,-112.039,-29.231),box(-126.097,-33.044,-112.039,-30.14)])
    # Preserve the original walk towards the other side of the lane.
    land=[]
    for _,_,v,_ in src['West-lawn']:
        q=np.array(v)
        if abs(q[:,2].min()+.024)>.0001:continue
        p=Polygon((q[:,:2]-plan.origin)@plan.B)
        if p.intersects(box(-180,-248,42,28)):land.append(p)
    avail=clean(sh.union_all(land))
    mask=clean((yue|lin|lan)&avail)
    plan.cut(src,mask,['West-lawn'])
    for label,area,h,mat in [('临江楼 · 架空层铺地',lin,.062,'walk'),('阅江楼 · 台基前铺地',yue,.07,'dressed'),('揽江楼 · 北广场与停车带',lan,.062,'paving')]:
        plan.surface(label,clean(mask&area),mat,h,-.103,'curb')
    plan.save('west')
if __name__=='__main__':make()
