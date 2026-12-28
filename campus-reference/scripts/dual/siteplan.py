"""Polygon cutting in the metric building frame. Reuse the source mesh outside each local boundary."""
import sys,math,json
from pathlib import Path
from collections import defaultdict
sys.path[:0]=['.work/six/packages','.work/vref/fit']
import numpy as np,shapely as sh
from shapely import Point,LineString,Polygon,box
from shapely.affinity import rotate,scale,translate
from shapely.geometry.polygon import orient
from math import cos,sin,radians,degrees,dist
root=Path('.work/dual')
def sweep(x,y,r,a,b,n=16):
    return [(x+r*cos(radians(u)),y+r*sin(radians(u))) for u in np.linspace(a,b,n+1)]
def clean(p):
    return sh.set_precision(p if p.is_valid else p.buffer(0),.0005)
def pieces(p):
    for g in sh.get_parts(p):
        if g.geom_type=='Polygon' and g.area>1e-6:yield orient(g)
        elif g.geom_type in ('MultiPolygon','GeometryCollection'):yield from pieces(g)
def triangles(p):
    for q in pieces(p):
        for t in sh.constrained_delaunay_triangles(q).geoms:
            if t.area>1e-7:yield list(orient(t).exterior.coords)[:-1]
def sides(p):
    for q in pieces(p):
        for ring in [q.exterior,*q.interiors]:
            yield from zip(ring.coords,ring.coords[1:])
def disc(x,y,a,b,angle=0):
    return rotate(scale(Point(x,y).buffer(1,quad_segs=16),a,b),angle)
class Plan:
    def __init__(self,origin,angle):
        self.origin=np.array(origin[:2])
        c,s=cos(radians(angle)),sin(radians(angle))
        self.B=np.array([[c,-s],[s,c]])
        self.edits={};self.faces=defaultdict(list)
    def point(self,p):
        return self.origin+self.B@np.array(p)
    def apply(self,p):
        return sh.transform(p,lambda q:q@self.B.T+self.origin)
    def cut(self,src,mask,labels):
        mask=self.apply(mask)
        x0,y0,x1,y1=mask.bounds
        sh.prepare(mask)
        for k in labels:
            ids=[];add=[]
            for index,mat,v,uv in src[k]:
                if max(t[0]for t in v)<x0 or min(t[0]for t in v)>x1 or max(t[1]for t in v)<y0 or min(t[1]for t in v)>y1:continue
                pts=np.array(v)
                lo,hi=pts[:,2].min(),pts[:,2].max()
                coords=pts[:,:2]
                poly=Polygon(coords)
                if not poly.is_valid:poly=poly.buffer(0)
                if hi-lo<.0001 and poly.area>1e-9:
                    if not mask.intersects(poly):continue
                    remain=poly-mask
                    if poly.area-remain.area<1e-8:continue
                    fresh=[[(x,y,float(hi))for x,y in t] for t in triangles(remain)]
                else:
                    a,b=max(((u,w)for u in coords for w in coords),key=lambda t:dist(*t))
                    edge=LineString([a,b])
                    if not mask.intersects(edge):continue
                    assert poly.area<max(1e-6,edge.length*.001),(index,k,v)
                    axis=(b-a)/edge.length
                    u=(coords-a)@axis
                    srcpoly=Polygon(np.c_[u,pts[:,2]])
                    if not srcpoly.is_valid:srcpoly=srcpoly.buffer(0)
                    fresh=[]
                    for part in sh.get_parts(edge-mask):
                        if part.length<.0003:continue
                        p,q=sorted((np.array([part.coords[0],part.coords[-1]])-a)@axis)
                        for t in triangles(srcpoly & box(p,lo-1,q,hi+1)):
                            vs=np.array([[*(a+x*axis),z]for x,z in t])
                            if np.dot(np.cross(vs[1]-vs[0],vs[2]-vs[0]),np.cross(pts[1]-pts[0],pts[2]-pts[0]))<0:vs=vs[::-1]
                            fresh.append(vs.tolist())
                ids.append(index)
                for vs in fresh:
                    xyz=np.array(vs,dtype=np.float32)
                    if np.linalg.norm(np.cross(xyz[1]-xyz[0],xyz[2]-xyz[0]))<1e-7:continue
                    weights=np.linalg.lstsq(np.c_[pts-pts[0],np.ones(len(pts))].T,np.c_[xyz-pts[0],np.ones(len(vs))].T,rcond=1e-6)[0].T
                    add.append((mat,vs,(weights@uv).tolist() if uv else []))
            print('Cut',k,len(ids),'+',len(add))
            if ids:self.edits[k]=[ids,add]
    def surface(self,obj,p,m,z,side=None,edge=None):
        def h(x,y):return z(x,y) if callable(z) else z
        for t in triangles(p):
            self.faces[obj].append([m,[(x,y,h(x,y))for x,y in t]])
        if side is not None:
            for a,b in sides(p):
                if dist(a,b)>.00025:self.faces[obj].append([edge or m,[(*a,side),(*b,side),(*b,h(*b)),(*a,h(*a))]])
    def wall(self,obj,line,mat,lo,hi):
        for a,b in zip(line,line[1:]):
            if dist(a,b)>.0002:self.faces[obj].append([mat,[(*a,lo),(*b,lo),(*b,hi),(*a,hi)]])
    def save(self,name):
        data={'patches':self.edits,'faces':self.faces,'origin':self.origin.tolist()}
        (root/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
        print({k:len(v)for k,v in self.faces.items()})

