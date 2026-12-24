import bpy
from mathutils import Vector
from math import *
def probe_entries(S,read,D,features):
 # Probe headroom at the walking line and both shoulders, on the actual geometry.
 deps=bpy.context.evaluated_depsgraph_get()
 probes=[];failures=[]
 for e in read(D/'data/levels.json')['entries']:
    k=e['id'];f=features[k];a=radians(f['heading_deg'])
    def point(x,y):
        u,v=e['door'];return Vector((u+x*cos(a)-y*sin(a),v+x*sin(a)+y*cos(a)))
    def probe(p,z):
        hit,loc,_,_,obj,_=S.ray_cast(deps,Vector((*p,z+1.94)),Vector((0,0,-1)),distance=2.2)
        if not hit or abs(loc.z-z)>.081:failures.append([k,list(p),z,obj.name if hit else None,loc.z if hit else None])
        probes.append(k)
    for x in (-.48,0,.48):
        for j in range(1,len(e['levels'])):
            probe(point(x,-f['landing']-e['run']+(j-.5)*features[k+'-S']['tread_m']),e['levels'][j])
        for j in range(1,6):probe(point(x,-f['landing']*j/6),e['top'])
        if k in ('BIN','YUE'):
            for j in range(1,15 if k=='BIN' else 33):probe(point(x,j*.5),e['top'])
        u=Vector(e['junction']);v=Vector(e['foot'])
        offset=Vector((-(v-u).y,(v-u).x)).normalized()*x
        if k=='NEW':offset+=Vector((1.6,0))
        n=ceil((u-v).length/.25)
        for j in range(n):probe(u.lerp(v,j/n)+offset*sin(pi*j/n),.07)
 print('probes',len(probes),'issues',len(failures),failures[:2])
 return dict(total=len(probes),failures=failures)
