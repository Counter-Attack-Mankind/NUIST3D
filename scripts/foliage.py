"""Shared forked trees. Radius is XY unit, total height is Z unit."""
from geometry import *
import random
def crown(species,near):
    rng=random.Random(2034+species)
    q=Kit();tau=2*pi
    def stem(a,b,r,t,n=5):
        v=Vector(b)-Vector(a)
        rot=Vector((0,0,1)).rotation_difference(v)
        start=len(q.v)
        for p,w in [(a,r),(b,t)]:
            for j in range(n):
                q.v.append(tuple(Vector(p)+rot@Vector((w*cos(j*tau/n),w*sin(j*tau/n),0))))
        for j in range(n):
            u=start+j;w=start+(j+1)%n
            q.face((u,w,w+n,u+n),'Bark')
    stem((0,0,-.015),(.03,.04,.46),.067,.038,7)
    for i in range(11):
        a=i*2.4+rng.random()*.67
        r=(.56 if i<7 else .32)*rng.uniform(.76,1.14)
        z=.52+i*.034+rng.random()*.061
        x,y=r*cos(a),r*sin(a)
        mid=(x*.55,y*.55,z-.16)
        stem((.015,.02,.29+.014*i),mid,.032,.017)
        stem(mid,(x,y,z),.018,.006,4)
        m='Bud'+str(species%3)+str(rng.choice([0,1,int(i>5)]))
        # Stagger the lobes horizontally. Individual leaflet sprays only in the near mesh.
        base=len(q.v);n=7 if near else 5
        q.v.append((x,y,z-.13))
        for j in range(n):
            t=j*tau/n+a;w=rng.uniform(.18,.295) if near else rng.uniform(.29,.52)
            q.v.append((x+w*cos(t),y+w*sin(t),z+rng.uniform(-.052,.066)))
        q.v.append((x*.92,y*.92,z+.141))
        for j in range(n):
            u=base+1+j;v=base+1+(j+1)%n
            q.face((base,v,u),m);q.face((base+n+1,u,v),m)
        if near:
            for j in range(23):
                t=j*2.4+a
                w=rng.uniform(.17,.43)
                p=Vector((x+w*cos(t),y+w*sin(t),z+rng.uniform(-.078,.108)))
                if j<8:stem(mid,p,.009,.003,3)
                for h in range(12):
                    t+=2.4
                    d=Vector((.138*cos(t),.138*sin(t),rng.uniform(-.052,.076)))
                    l=Vector((-.041*sin(t),.041*cos(t),.017))
                    k=len(q.v)
                    q.v.extend([tuple(v)for v in (p,p+d*.57-l,p+d,p+d*.57+l)])
                    q.face((k,k+1,k+2,k+3),'Bud'+str(species%3)+str(h%2))
    me=bpy.data.meshes.new('Canopy %d %s'%(species,'near' if near else 'far'))
    me.from_pydata(q.v,[],q.f)
    mats=list(dict.fromkeys(q.m))
    for m in mats:me.materials.append(M[m])
    me.polygons.foreach_set('material_index',[mats.index(m) for m in q.m])
    for p in me.polygons:p.use_smooth=True
    me.update()
    return me
def plant():
    global trees,meshes
    meshes={(i,d):crown(i,d)for i in range(6) for d in (False,True)}
    trees=[]
    for o in S.objects:
        if not o.users_collection or not o.users_collection[0].name.startswith('052 · T') or o.hide_render:continue
        i=int(o.name[1:5])%6
        o['species_variant']=i;trees.append((o,i))
    lod()
    return len(trees)
def lod(eye=None):
    for o,i in trees:
        near=dist(o.location,eye)<47 if eye else min(dist(o.location.xy,p) for p in [(-837,-190),(-745,28),(-853,7)])<26
        o.data=meshes[i,near]

