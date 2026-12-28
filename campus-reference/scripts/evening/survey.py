"""Read-only station and pavement analysis in Blender world metres."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'routes'))
import atlas
atlas.base=Path('.work/evening')
atlas.inv=atlas.read(atlas.base/'base/items.json')
from corridors import *
from network import category
def index(scene,coords,r=10,z=2.4):
    for i,(x,y) in enumerate(coords):
        rows=scene.project(Point(x,y).buffer(r),maxz=z)
        print(i,(round(x,1),round(y,1)),', '.join(str(next((idx for idx,key in enumerate(roads) if key==k.split()[0]),k))+' '+str(round(p.area,1))for k,p in sorted(rows.items(),key=lambda item:-item[1].area)[:11] if p.area>.65))
def goals():
    for name,(x,y,z,theta,tilt,*_) in read(base/'marks.json').items():
        t=(z+.01)/max(.05,math.tan(-radians(tilt)))
        yield x+t*sin(radians(theta)),y+t*cos(radians(theta))
def plan(scene,bounds,scale,tag):
    image(bounds,scale=scale,db=scene.db,src=scene.name,saveas=tag)
def close(scene,x,y,r=8,z1=3,show=False):
    regs=scene.project(Point(x,y).buffer(r),minz=-13,maxz=z1)
    for k,g in sorted(regs.items(),key=lambda x:-x[1].area):
        if g.area<.001:continue
        o=scene.db[k]
        print(k,round(g.area,2),[round(t,2)for t in g.bounds],*o['mats'][:5])
if __name__=='__main__':
    sc=Scene('base')
    index(sc,list(goals()))
