"""Probe the carriageways in the saved mesh. Run this in Blender.
This is independent of the centre-line browser collision test. Look for old
ground intruding through the asphalt, missing cuts and above-grade obstacles.
"""
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
import json,bpy,math
work=Path('.work/vref')
s=bpy.context.scene
assert s.get('westVideo')
lines=json.loads((work/'lines.json').read_bytes())
bridge=json.loads((work/'approach.json').read_bytes())[0]
total=sum(math.dist(a,b) for a,b in zip(bridge,bridge[1:]))
lines['bridge']=[bridge,5.22]
def bridgeaxis(x,d=0,angle=30.08):
    a=math.radians(angle)
    return [-602.28+x*math.cos(a)-d*math.sin(a),-236.2+x*math.sin(a)+d*math.cos(a)]
lines['deck']=[[bridgeaxis(0),bridgeaxis(47)],4.15]
lines['LIN']=[[bridgeaxis(-76,3.35,28.2),bridgeaxis(-29,3.35,28.2),bridgeaxis(0)],3.94]
lines['lakeA']=[[[-643.2,-258.4],[-667.02509,-86.03886]],3.26]
old=[];new=[];other=[]
for o in s.objects:
    if o.type!='MESH' or o.hide_render or not o.get('collision',True):continue
    if o.name.startswith(('V9.F','V9.M','V9.B cycle','V9.B cone','V9.B north cone')):continue
    bounds=[o.matrix_world@Vector(p)for p in o.bound_box]
    lo,hi=[Vector(f(dim)for dim in zip(*bounds)) for f in [min,max]]
    if hi.x<-1051 or hi.y<-310 or lo.x>-397 or lo.y>315 or lo.z>2.5 or hi.z<.018:continue
    if o.name in ('P8 road','V9 road','V9 bridge approach'):new.append(o)
    elif hi.z<.914 and lo.z<.56:old.append(o)
    elif o.name.startswith(('V9.B ', 'WY','W862','W124','P8 ', 'West ', 'W6.', 'W111')):other.append(o)
def mesh(objects):
    vs=[];faces=[];names=[]
    for o in objects:
        n=len(vs)
        vs.extend(o.matrix_world@v.co for v in o.data.vertices)
        for p in o.data.polygons:
            faces.append(tuple(n+i for i in p.vertices))
            names.append(o.name)
    return BVHTree.FromPolygons(vs,faces),names
prior,pn=mesh(old)
base,bn=mesh(new)
test,tn=mesh(other)
down=Vector((0,0,-1))
tree_review=[]
for o in s.objects:
    if o.hide_render or o.type!='MESH' or not o.data.name.startswith(('Tevy','Kiln','V9 dark-leaved')):continue
    if o.dimensions.z<3.32:continue
    p=o.location.copy()
    p.z=1.42
    pt,_,idx,_=base.ray_cast(p,down,1.61)
    if pt and new:
        q=s.objects[bn[idx]]
        name=q.data.materials[q.data.polygons[idx-sum(len(t.data.polygons)for t in new[:new.index(q)])].material_index].name
        if name in ('NUIST_VTarmac','NUIST_VRepair','V yellow','NUIST_Road_Marking'):
            tree_review.append((o.name,tuple(round(i,2)for i in pt),name))
print('Trees in carriageway',len(tree_review),tree_review[:10])
issues=Counter()
examples={}
count=0
for k,(path,r) in lines.items():
    arc=0
    for a,b in zip(path,path[1:]):
        a,b=Vector((*a,0)),Vector((*b,0))
        u=(b-a).normalized()
        v=Vector((-u.y,u.x,0))
        length=(b-a).length
        n=math.ceil(length/.28)
        for i in range(n):
            t=(i+.5)*length/n
            # East approach narrows to the original five-metre road. Test
            # inside the actual right-of-way, including both transition pieces.
            width=r
            if k=='bridge':
                z=t+arc
                width=min(r,4.15+max(0,z-7)*1.07/11,2.5+max(0,total-z)*2.72/21)
            h=math.floor((width-.17)/.26)
            for j in range(-h,h+1):
                p=a+t*u+j*.26*v
                p.z=1.
                count+=1
                def problem(name,dz):
                    key=k+' / '+name
                    issues[key]+=1
                    if key not in examples:examples[key]=[round(x,3) for x in (p.x,p.y,t+arc,j*.26,dz)]
                ground,_,_,_=base.ray_cast(p,down,1.16)
                if ground is None:
                    problem('gap',0)
                    continue
                q,_,idx,_=prior.ray_cast(p,down,1.16)
                if q and q.z>ground.z-.001:problem(pn[idx],q.z-ground.z)
                p.z=ground.z+2.28
                q,_,idx,_=test.ray_cast(p,down,2.166)
                if q:problem(tn[idx],q.z-ground.z)
        arc+=length
out={'samples':count,'issues':dict(issues),'examples':examples,'trees':tree_review}
(work/'road_qa.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf8')
print('Lane grid',count,'groups',len(issues))
for key,n in issues.most_common(22): print(key,n,examples[key])

