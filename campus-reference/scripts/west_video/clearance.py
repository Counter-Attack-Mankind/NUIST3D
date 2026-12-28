"""Local fit checks. Sweep tree centre lines for architectural conflicts, then
check ground support at modified lamp bases and bollards. Run on the saved model.
"""
import bpy,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
from math import dist
from collections import Counter
s=bpy.context.scene
assert s.get('westVideo')
trees=[];posts=[];walls=[];ground=[]
for o in s.objects:
    if o.type!='MESH' or o.hide_render:continue
    verts=[o.matrix_world@Vector(p)for p in o.bound_box]
    lo,hi=[Vector([f(dim)for dim in zip(*verts)])for f in [min,max]]
    if hi.x<-1062 or lo.x>-421 or lo.y>330 or hi.y<-314:continue
    if o.data.name.startswith(('Tevy','Kiln','V9 dark-leaved')) or o.name.startswith('V9 bridge willow'):
        if o.dimensions.z>3.5:trees.append(o)
    elif o.name.startswith('V9.B ') and any(n in o.name for n in ('light','bollard','east plaza','bridge lamp','bridge banner','limit')):
        bottom=min(v.z for v in verts)
        pts=[o.matrix_world@v.co for v in o.data.vertices]
        bases=[v for v in pts if v.z<bottom+.001]
        groups=[]
        for v in bases:
            for a in groups:
                if (v-a[0]).length<.62:
                    a.append(v)
                    break
            else:groups.append([v])
        posts.extend((o,sum(a,Vector())/len(a))for a in groups)
    elif o.name.startswith(('W862','W111','A02','CW-','W1245','LIN','WY16-17','V9.B CW','NEW ·','OLD ·','SERVICE','V9.B west terrace','V9.B WY17 bins','V9.B west screen','V9.B west gantry','P8 LIN stairs','V9.B lake cabinet','V9.B lattice')):
        if hi.z>2.2:walls.append(o)
    elif hi.z<.93 and lo.z<.5 and o.get('collision',True):ground.append(o)

def mesh(objects):
    vs=[];faces=[];names=[]
    for o in objects:
        n=len(vs)
        vs.extend(o.matrix_world@v.co for v in o.data.vertices)
        faces.extend([n+i for i in p.vertices]for p in o.data.polygons)
        names.extend([o.name]*len(o.data.polygons))
    return BVHTree.FromPolygons(vs,faces),names
arch,names=mesh(walls)
base,labels=mesh(ground)
report=[]
for i,o in enumerate(trees):
    p=o.location
    if not (o.get('V9') or (p.x<-657 and -127<p.y<307)):continue
    v,_,j,_=arch.ray_cast(Vector((p.x,p.y,.82)),Vector((0,0,1)),max(o.dimensions.z-.82,22.8))
    if v:
        report.append(('tree',o.name,tuple(round(k,2)for k in v),names[j]))
    for t in trees[i+1:]:
        if (p-t.location).length<.68:
            report.append(('near',o.name,tuple(round(k,2)for k in p),t.name))
for o,p in posts:
    for tree in trees:
        if (tree.location.xy-p.xy).length<.51:
            report.append(('pole tree',o.name,tuple(round(k,3)for k in p),tree.name))
    hit,_,j,_=base.ray_cast(Vector((p.x,p.y,.813)),Vector((0,0,-1)),1.21)
    if not hit or abs(p.z-hit.z)>.039:
        report.append(('post',o.name,tuple(round(k,3)for k in p),[labels[j],round(hit.z,3)] if hit else None))
if s.objects.get('V9.B conductors 0'):
    # Test all eight strands against the actual roof surfaces at half-metre or shorter steps.
    span=json.loads(Path('.work/vref/conductors.json').read_bytes())
    assert len(span)==512
    samples=[]
    for strand in range(8):
        pts=[Vector(span[cell*64+strand*8+k]) for cell in range(8) for k in range(8)]
        for a,b in zip(pts,pts[1:]):
            for i in range(12):
                p=a.lerp(b,i/12)
                hit,_,j,_=arch.ray_cast(p,Vector((0,0,-1)),50)
                if hit and not names[j].startswith('V9.B lattice'):
                    samples.append((p.z-hit.z,names[j],tuple(round(k,3)for k in p)))
    print('Span',len(samples),'roof returns',min(samples) if samples else 'no roof below',
          'minimum z',round(min(p[2]for p in span),3))
    if samples and min(samples)[0]<.05:report.append(('conductor',*min(samples)))
out=Path('.work/vref/clearance.json')
out.write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
print('Tree pool',len(trees),'posts',len(posts),'review',Counter(p[0]for p in report))
for row in report[:8]:print(*row)
