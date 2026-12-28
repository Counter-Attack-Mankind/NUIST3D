"""Recess-free road lettering: extract the outline and subtract both paint and counters
from the relevant adjacent surface in one plane. Output space uses metres.
"""
from math import sin,cos,radians
import sys
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from shapely import Polygon,union_all
from shapely.affinity import affine_transform
sys.path.insert(0,'.work/six/packages')
import cv2
font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',224)
@lru_cache(None)
def shape(char):
    mask=Image.new('L',(288,288))
    d=ImageDraw.Draw(mask)
    x,y,r,b=d.textbbox((0,0),char,font=font)
    d.text((144-(x+r)/2,144-(y+b)/2),char,fill=255,font=font)
    paths,levels=cv2.findContours(np.uint8(np.asarray(mask)>127),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
    def coords(k):
        p=cv2.approxPolyDP(paths[k],1.64,True).reshape(-1,2).astype(float)
        p-=144
        p[:,:]*=(.884/224,-1.012/224)
        return p
    polys=[]
    for i,(_,_,child,parent) in enumerate(levels[0]):
        if parent>=0:continue
        outer=coords(i)
        holes=[]
        while child>=0:
            h=coords(child)
            if len(h)>2:holes.append(h)
            child=levels[0,child,0]
        if len(outer)>2:polys.append(Polygon(outer,holes).buffer(0))
    return union_all(polys)
def fire_lane(axis,pos,start):
    x,y,angle=pos(axis,start+2.71,0)
    a=radians(angle-90)
    u,v=cos(a),sin(a)
    return union_all([affine_transform(shape(char),[u,-v,v,u,x+u*d-v*t,y+v*d+u*t])
          for d,text in ((-1.36,'消防通道'),(1.36,'禁止占用'))
          for j,char in enumerate(text) for t in [(1.5-j)*1.138]])

