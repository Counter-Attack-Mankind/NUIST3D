"""Finish surface contacts on the new road. All station pairs are in campus metres."""
from core import *
def run():
    s=Site('E12-STITCH','资料3-0，R11 东南支路切口实取 Z 值；资料3-16 接点两侧。',origin,0)
    axis=Vector((13.652,-23.065)).normalized()
    left=Vector((-axis.y,axis.x))
    def far(d):
        return np.interp(d,[-2.50,-2.195,-1.375,-.554,-.236,.272,1.097,1.922,2.5],
                        [.056,.063,.079,.096,.102,.113,.13,.15,.165])
    for k in ['渐变车道与斑马线','人行道与切坡路缘']:
        o=S.objects['E12 · 滨江楼北路 · '+k]
        for v in o.data.vertices:
            if v.co.z<0:continue
            delta=v.co.xy-Vector((-687.205,-281.595))
            t,d=delta.dot(axis),delta.dot(left)
            if t<2.15 or abs(d)>3.58:continue
            end=np.interp(d,[-2.5,-1.375,-.554,2.5],[6.12,6.062,6.007,5.352])
            w=np.clip((t-2.15)/(end-2.19),0,1)*np.clip((3.58-abs(d))/1.04,0,1)
            v.co.z+=(far(d)-v.co.z)*w*w*(3.-2.*w)
        record(o,s,'bridge return crossfall')
    for k,loc in [('Tree 0.021',(187.704,174.218,-.067)),('中苑 · 行道.011',(179.954,175.992,-.107))]:
        o=S.objects[k]
        o.location=loc
        record(o,s,'avenue planting pocket')
    patch('E12-WD-STEP','资料3-14、B117–133、文达实模北侧逐步复核。','wdexit12')
    o=S.objects['Central · 南气园与藕舫园步道']
    # Coincident boundary of a cut less than one millimetre wide.
    assert o.data.users==1
    bm=bmesh.new()
    bm.from_mesh(o.data)
    rem=[f for f in bm.faces if all(267.94<v.co.x<268.5 and 187.1<v.co.y<191.27 for v in f.verts)]
    assert 2<=len(rem)<=5,len(rem)
    bmesh.ops.delete(bm,geom=rem,context='FACES')
    bm.to_mesh(o.data);bm.free()
    o.data.update()
    record(o,s,'remove residual stair sliver')
    o=S.objects['R11 · 场地外缘']
    assert o.data.users==1
    bm=bmesh.new()
    bm.from_mesh(o.data)
    path=[Vector(pt) for pt in [(350.165,196.421,-10.18),(342.731,215,-10.18),(349.103,199.075,-10.18)]]
    rem=[f for f in bm.faces if len(f.verts)==3 and all(any((v.co-pt).length<.002 for v in f.verts)for pt in path)]
    assert len(rem)==1 and rem[0].calc_area()<.01
    bmesh.ops.delete(bm,geom=rem,context='FACES')
    bm.to_mesh(o.data);bm.free()
    o.data.update()
    record(o,s,'remove sub-mm orphan under the former kerb')
