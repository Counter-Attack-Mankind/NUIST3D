"""Extract lamp heads directly from the rendered inventory. Scene lighting uses these fixed positions."""
from survey import *
from scipy.spatial import cKDTree
def build(tag):
    sc=Scene(tag)
    lights=[]
    def head(k,material,kind,diameter=1.07,lo=-30,hi=45):
        v,t,m=sc.tri(k)
        points=v[np.unique(t[np.isin(m,[j for j,mat in enumerate(sc.db[k]['mats']) if mat==material])])]
        points=points[(points[:,2]>=lo)&(points[:,2]<=hi)]
        if not len(points):return
        pts=np.unique(np.round(points,4),axis=0)
        tree=cKDTree(pts[:,:2])
        used=set()
        for i,a in enumerate(pts):
            if i in used:continue
            ii=tree.query_ball_point(a[:2],diameter)
            used.update(ii)
            q=pts[ii];p=(q.min(0)+q.max(0))/2
            if len(q)<3 or np.ptp(q[:,2])>2.:continue
            if kind==0 and p[2]%10<1.7:continue # low markers, not lamp heads
            lights.append([*np.round(p,3).tolist(),kind])
    for k,o in sc.db.items():
        if k.startswith(('V9.B ','V9.M '))and any(x in k for x in [' light','bridge lamp'])and 'V white'in o['mats']:
            head(k,'V white',0 if o['bounds'][5]<7 else 1)
        if k.startswith('R11.M ') and '路灯与灯箱' in k:head(k,'D10 chalk',1)
        if '滨江楼北 · 栏片' in k:head(k,'D10 ivory',3,1.6,3.18,3.28)
        if '滨江楼 · 灯罩和斜板' in k:head(k,'D10 ivory',0)
        if '长望楼畔 · 灯架' in k:head(k,'D10 ivory',0,1.07,6.)
        if '沿湖石桥 · 灯臂' in k or '白栅、指路牌和灯头' in k:head(k,'D10 rail',1,1.07,6.)
        if '群英河步道灯' in k:head(k,'Trim',0,1.07,-4.)
        if '服务楼路灯与方向牌' in k:head(k,'Trim',0,1.07,6.)
        if '临江楼 · 竖条园灯' in k:head(k,'D10 ivory',2)
        if any(x in k for x in ['南广场庭灯和石球','阶前花带及双头灯罩','友谊林 · 三脚支撑与灯头','体育馆 · 灯头']):head(k,'D10 ivory',0)
        if '文畅 · 题字与双排灯具' in k:head(k,'R11 tunnel lamp',3)
        if '学科楼 · 沿路庭灯' in k:head(k,'D10 shell',0)
        if '藕舫园东路 · 路灯细部' in k:head(k,'D10 chalk',0)
    # Recessed entrance and underpass light positions, relative to the new geometry.
    for k in ['WY9-10-stairs','WY9-10 · 西门与三级台阶','V9.B WY16-17 north','WY16-17-stairs']:
        o=sc.db[k]
        x,y,z=np.array(o['bounds']).reshape(2,3).mean(0)
        lights.append([round(x,3),round(y,3),3.737 if '9-10' in k else 3.191,3])
    # Architectural illumination fitted to the soffit. Estimates, separate from measured geometry.
    for x,y in [(326.31,194.932),(331.35,195.52),(331.58,182.72),(336.56,183.21)]:
        lights.append([x,y,-5.913,3])
    print(Counter(p[3]for p in lights), Counter(round(p[2],1)for p in lights))
    print([p for p in lights if -590<p[0]<-525 and -330<p[1]<-288])
    Path('web/src/explore').mkdir(exist_ok=True)
    Path('web/src/explore/lamps.json').write_text(json.dumps(lights,separators=(',',':'))+'\n',encoding='utf8')
if __name__=='__main__':build(sys.argv[1])
