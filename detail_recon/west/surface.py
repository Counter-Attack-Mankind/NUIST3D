from kit import Kit as BaseKit
from mathutils import Vector
class Kit(BaseKit):
 # Keep signed-area calculations close to zero for thin frames at x ~ -850 m.
 def prism(self,ring,z,t,m,holes=(),top=None):
    x,y=ring[0];start=len(self.v)
    local=lambda r:[(u-x,v-y)for u,v in r]
    super().prism(local(ring),z,t,m,[local(h)for h in holes],top)
    for i in range(start,len(self.v)):
        a,b,c=self.v[i];self.v[i]=(a+x,b+y,c)

def pavement_mesh(parts,z,t,mat):
 q=Kit()
 for g in parts:
    if 'triangles' not in g:
        q.prism(g['ring'],z,t-z,mat,g['holes']);continue
    # Constrained faces avoid sliver triangles on long, perforated pavements.
    rings=[g['ring'],*g['holes']]
    points=[p for ring in rings for p in ring]
    start=len(q.v);n=len(points)
    for h in (z,t):q.v.extend((x,y,h)for x,y in points)
    off=start
    for i,ring in enumerate(rings):
        reverse=(sum(x*v-y*u for (x,y),(u,v)in zip(ring,ring[1:]+ring[:1]))>0)==bool(i)
        for j in range(len(ring)):
            a=off+j;b=off+(j+1)%len(ring)
            if reverse:a,b=b,a
            q.face((a,b,b+n,a+n),mat)
        off+=len(ring)
    for a,b,c in g['triangles']:
        u,v,w=[Vector(points[j])for j in (a,b,c)]
        if (v-u).cross(w-u)<0:b,c=c,b
        q.face(tuple(start+i for i in (c,b,a)),mat)
        q.face(tuple(start+n+i for i in (a,b,c)),mat)
 return q
