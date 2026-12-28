"""Relative levels for the R11 terrain. Geometry in local metre coordinates.
The 10 m base offset is inherited. Interpolate at known links. Never use
this graph to place interior roads on top of a sunken crossing.
"""
import numpy as np
import json,math
from pathlib import Path
def street_edge():
    meta=json.loads(Path('data/campus/roads.json').read_bytes())
    segs=sorted((i for i in meta if i['name']=='盘城新街'),key=lambda r:r['line'][0][1])
    pts=np.array([segs[0]['line'][0]]+[p for line in segs for p in line['line'][1:]])
    v=np.diff(pts,axis=0)
    norm=v[:,::-1]*[1,-1]/np.linalg.norm(v,axis=1)[:,None]
    offset=np.vstack([norm[0],.5*(norm[1:]+norm[:-1]),norm[-1]])
    return pts+6.5*offset/(offset**2).sum(axis=1)[:,None]
street=street_edge()
def edge(y):return np.interp(y,street[:,1],street[:,0])
def old(x,y):
    return -10*np.clip((x-edge(y))/np.interp(y,[-100,-40,215,255],[32,1,1,22]),0,1)
def smooth(t):
    u=np.clip(t,0,1)
    return u*u*(3-2*u)
def grade(u,length,ease):
    a=np.clip(u,0,length)
    return np.where(a<ease,a*a/(2*ease),np.where(a>length-ease,length-ease-(length-a)**2/(2*ease),a-.5*ease))/(length-ease)
def north(x,y):
    return -10*grade((x-253)*.97+(y-412)*.243,102.,9.5)
def south(x,y):
    return -10*grade((x-419)*.929+(y+92)*.37,104.,9.)
def southdist(x,y):
    return y+76-(x-421)*.402
def northdist(x,y):
    return y-399.50-(x-263.849)*.25683
def verge(x,y):
    # Slight crown against the East retaining strip, falling onto existing eastern courtyards.
    d=x-edge(y)
    return .016*np.clip(25.-d,0,13)*smooth((y-208)/58)*smooth((411-y)/40)
def base_height(x,y):
    orig=old(x,y)
    d=x-edge(y)
    # At the western boundary of Huiyuan the slope used to push 2.3 m
    # across five metres of roadway. Contain the cut outside the fence.
    w=np.interp(y,[215,249,311,376,398],[1.,5.6,8.15,9.5,9.75])
    wall=-10*smooth((d-.18)/w)+verge(x,y)*smooth(d/w)
    z=np.where((y>215)&(y<510),wall,orig)
    # Northern and southern streets transition longitudinally; contain
    # transverse grade at the perimeter instead of across traffic lanes.
    a=smooth((northdist(x,y)-1.7)/10)
    z=np.where((y>377)&(x>204)&(x<421),z*(1-a)+a*north(x,y),z)
    a=smooth((6.45-southdist(x,y))/5.85)*smooth((y+157)/28.)
    return np.where((x>393)&(y<-24)&(x<580),z*(1-a)+a*south(x,y),z)
def road_height(x,y):
    return np.where(y>340,north(x,y),np.where(y<-19,south(x,y),old(x,y)))+.04634
def surface(x,y):
    z=road_height(x,y)
    d=x-edge(y)
    return z+.03366*(1-smooth(np.maximum(0,d)/3))*smooth((x-176)/35)*(1-smooth((d-3)/3))*smooth((d+23)/6)
def plate(x,y):
    z=old(x,y)
    hi=(y>=212)&(y<447)&(x>edge(y)+9.)&(x<400)
    # Move only vertices on the lower side of the preserved wall.
    z=np.where(hi,-10+verge(x,y),z)
    a=smooth((6.45-southdist(x,y))/5.85)*smooth((y+157)/28.)
    return np.where((x>401)&(x<580)&(y<-24),z*(1-a)+a*south(x,y),z)

