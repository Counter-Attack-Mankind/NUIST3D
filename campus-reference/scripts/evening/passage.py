"""The original Wenda sides ended at plaster caps on both levels. Open the full width."""
from core import *
from wdprofile import profile,coord
from north_tunnel import barr
site=Site('E12-WD','资料3-14、B117–133、M65–75。沿用文达原纵断面；侧道和高程按影像相对拟合。',origin,0)
def strip(q,points,s,m):
    q.plate(points if s==1 else points[::-1],m)
def west(q,detail,s):
    # The old lower flight starts 1.61 m below the lawn. Retain its 4.15 m clear section.
    z0=.026
    z1=profile[1,2]+.15
    def pt(t,d,z):
        f=max(0,(t-.38)/.62)
        return coord(0,t,s*(3.2+t*1.8+d*(3.2+.95*f)),z)
    def lip(t):return .0287+(-1.76-.0287)*t
    times=[0,.38,.60]+[.6+.40*i/11 for i in range(1,12)]
    levels=[z0,z0]+[z0+(z1-z0)*i/11 for i in range(1,12)]
    for j,(a,b) in enumerate(seg(times)):
        h=levels[j]
        if j:
            strip(q,[pt(a,0,h),pt(b,0,h),pt(b,1,h),pt(a,1,h)],s,'paving' if j%2 else 'tile')
            # Earth retaining face outside the stairs.
            strip(q,[pt(a,1,h-.21),pt(b,1,h-.21),pt(b,1,.06),pt(a,1,.06)],s,'stone')
        if j>1:
            strip(q,[pt(a,0,h),pt(a,1,h),pt(a,1,levels[j-1]),pt(a,0,levels[j-1])],s,'stone')
        strip(q,[pt(a,0,lip(a)-.16),pt(b,0,lip(b)-.16),pt(b,0,h+.014),pt(a,0,h+.014)],-s,'stone')
        strip(q,[pt(a,0,lip(a)+.007),pt(b,0,lip(b)+.007),coord(0,b,s*(3.2+b*1.8-.112),lip(b)+.007),coord(0,a,s*(3.2+a*1.8-.112),lip(a)+.007)],-s,'中苑 · chalk')
    for a,b,h,k in [(0,.6,z0,z0),(.6,1,z0,z1)]:
        barr(detail,pt(a,.025,h+.01),pt(b,.025,k+.01),foot=True)
    barr(detail,pt(.50,.988,.062),pt(1,.988,.062),.26)
def under(q,detail,s):
    # Match bridge skew, the first lower landing and the fall of the east-side branch.
    for i,start,end,outer0,outer1 in [(5,0,1,4.15,3.42),(6,0,1,3.42,3.05),
            (7,0,1 if s<0 else .61,3.05,2.66 if s<0 else 2.83),(8,0,.4,2.66,2.12)]:
        if i==8 and s==1:continue
        def at(t,d=0,h=None):
            w=profile[i,3]+t*(profile[i+1,3]-profile[i,3])
            xyz=coord(i,t,s*(w+d*(outer0+(outer1-outer0)*t/end)))
            rise=.15
            if s>0 and i==7:rise+=(-.045-.15)*max((t-.36)/.25,0)
            if s<0 and i==8:rise+=.029*t/.4
            return (*xyz[:2],xyz[2]+rise if h is None else h)
        def cornice(t):
            if s<0:
                return np.interp(i+t,[5,7.04,7.103,7.154,7.24,7.63,8,8.4],
                           [.072,.072,-4.91,-9.43,-9.8,-9.988,-10.06,-10.06])
            return np.interp(i+t,[5,6.538,6.605,6.69,6.824,7.63],
                             [.072,.072,-2.98,-6.962,-10.024,-10.18])
        def pt(t,d,h):return at(t,d,at(t,d)[2]+h)
        N=int(ceil((coord(i,1,0)[0]-coord(i,0,0)[0])*end/1.22))
        breaks=[7.04,7.103,7.154,7.24] if s<0 else [6.538,6.605,6.69,6.824]
        ts=sorted(np.linspace(start,end,N+1).tolist()+[t-i for t in breaks if start<t-i<end])
        for a,b in seg(ts):
            # A flush contrast strip at the edge of the carriageway.
            for l,r,m in [(0,.062,'curb'),(.062,.993,'paving'),(.993,1,'stone')]:
                strip(q,[at(a,l),at(b,l),at(b,r),at(a,r)],s,m)
            strip(q,[pt(a,0,-.436),pt(b,0,-.436),at(b),at(a)],-s,'curb')
            if i+a<7.64:
                strip(q,[pt(a,1,-.27),pt(b,1,-.27),at(b,1,cornice(b)),at(a,1,cornice(a))],s,'stone')
            else:
                strip(q,[pt(a,1,-.27),pt(b,1,-.27),at(b,1,max(cornice(b),at(b,1)[2])),at(a,1,max(cornice(a),at(a,1)[2]))],s,'curb')
            if i<6 or (i==6 and b<(.65 if s==1 else .99)):
                # Dark foot course and horizontal expansion joint in the bridge wall.
                for h,r in ((.414,.024),(1.323,.015)):
                    detail.line(pt(a,.997,h),pt(b,.997,h),r,'joint',6)
            if i<7 or (i==7 and b<.38):
                barr(detail,pt(a,.029,.01),pt(b,.029,.01),.255,foot=True)
        if i==8:
            strip(q,[pt(end,0,-.37),pt(end,1,-.37),at(end,1),at(end)],s,'curb')
def run():
    patch(site.key,site.ref,'passage12')
    main=S.objects['文达地下通道 · 纵坡与挡墙']
    # Use source face IDs from the SHA-pinned scene. Remove the two caps and only
    # the return walls, retaining the four flights, speed bars and carriageway.
    assert len(main.data.polygons)==628
    cut=[*range(2,24),92,156,459,495,*range(498,530),*range(532,568),*range(570,596),*range(598,604)]
    assert all(main.data.polygons[i].material_index in (2,3,7)for i in cut)
    refresh(main)
    applyplan.splice(main,cut,[])
    record(main,site,'open passages')
    main.data.materials[0]=M['NUIST_VTarmac']
    for f in main.data.polygons:
        if f.material_index!=0:continue
        for ix in f.loop_indices:
            m=main.data
            m.uv_layers.active.data[ix].uv=m.vertices[m.loops[ix].vertex_index].co.xy/4.31
    steps=E();detail=E();walk=E()
    for s in (-1,1):
        west(steps,detail,s)
        under(walk,detail,s)
    steps.add(site,'文达 · 西侧双阶十一蹬',True,3.1,True)
    walk.add(site,'文达 · 桥下人行侧道与桥台',True,3.15,True)
    detail.add(site,'文达 · 续接护栏与墙脚',True,2.4)
