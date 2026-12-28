"""Short field edge and junction control. Model units, 00:42–01:32.
Prioritize the two south elevations seen on approach. Leave the WY9/10
link and its linked stairs and hardware where the personal pass placed them.
"""
from model import *
f=Front(-759.962,-63.185,5.8,1)
def deform(o,fn):
    if o.data.users>1:o.data=o.data.copy()
    inv=o.matrix_world.inverted()
    for v in o.data.vertices:
        x,y,z=o.matrix_world@v.co
        v.co=inv@Vector(f.point(*fn(*local(f,x,y)),z))
    o.data.update()
    o['V9']='00:42–01:32 dorm lane and track-side elevation'
    uv(o)
def prepare(buildings):
    # The 2 solves give 8–12 m south-wall offsets. The control at the north end
    # of the perpendicular lane is weaker. Blend out into the original survey.
    for num,near,far,target in [(5,-19.64,-66.45,-8.705),(6,-18.33,-67.68,-10.11),
          (7,-19.08,-69.61,-11.44),(8,16.95,65.62,11.82),(9,18.52,66.33,12.78),(10,19.7,65.38,13.84)]:
        def go(x,y):
            u=max(0,min(1,(x-near)/(far-near)))
            a=x+(target-near)*(1-u)
            if num==5:return a,y-3.16*(1-u)
            if num!=8:return a,y
            v=max(0,min(1,(y-17.42-3.72*u)/(16.71-4.4*u)))
            shift=6.31+4.66*u
            return a+6.064*u,y-shift+(shift-5.41+.48*u)*v
        for o in [find(buildings[num]),find('WY%02d'%num),O['Ridge-%02d'%num]]:deform(o,go)
    # Extend the south throat into the shifted northern wall, retain door and stair landings.
    for o in [O['WY8-9'],O['WY8-9-body-0-0']]:
        deform(o,lambda x,y:(x,y-5.41*max(0,min(1,(40-y)/9.47))))

