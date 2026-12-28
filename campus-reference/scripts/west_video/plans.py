"""Local orthographic checks of the sparse survey against original mesh outlines."""
from resection import *
from PIL import Image,ImageDraw,ImageFont
import math
from shapely import MultiPoint,Polygon
surfaces=json.loads((work/'surfaces.json').read_bytes())
def footprint(k):
    v=surfaces[k]
    z=min(p[2] for i,m,xyz in v for p in xyz)
    return MultiPoint([p[:2] for i,m,xyz in v for p in xyz if p[2]<z+.2 and i<50]).convex_hull
outlines=[(k.split(' ·')[0],footprint(k)) for k,v in surfaces.items() if v and (k.startswith(('W862','W124','CW-N','CW-W','W111','A02')) or '-body' in k)]
roads=json.loads((work/'lines.json').read_bytes())
def plot(seg,scale=5):
    pts=seg.xyz
    cams=seg.track3
    t=seg.t
    lo,hi=cams.min(axis=0)[:2]-23,cams.max(axis=0)[:2]+23
    w,h=np.ceil((hi-lo)*scale).astype(int)
    im=Image.new('RGB',(w,h),(23,34,40))
    draw=ImageDraw.Draw(im,'RGBA')
    def p(x,y,*etc):return round((x-lo[0])*scale),round((hi[1]-y)*scale)
    for k,shape in outlines:
        if shape.geom_type!='Polygon':continue
        draw.polygon([p(*a)for a in shape.exterior.coords],fill='#27383d',outline='#64787c')
    for k,(xy,r) in roads.items():
        draw.line([p(*a)for a in xy],fill='#162022',width=round(2*scale*r))
        draw.line([p(*a)for a in xy],fill='#56676c',width=1)
    valid=(pts[:,0]>lo[0])&(pts[:,1]>lo[1])&(pts[:,0]<hi[0])&(pts[:,1]<hi[1])
    for a,b,c in [(-2,.5,'#526465'),(.5,1.5,'#718489'),(1.5,3.7,'#cdad7a'),(3.7,23,'#eeeeea')]:
        v=pts[valid&(pts[:,2]>=a)&(pts[:,2]<b)]
        draw.point([p(*q)for q in v],c)
    draw.line([p(x,-y)for x,z,y,*r in seg.target],fill='#df5e52',width=2)
    draw.line([p(*q) for q in cams],fill='#60c8f8',width=2)
    for i in range(len(t)):
        if t[i]%4:continue
        x,y=p(*cams[i])
        dx,dy=seg.fwd[i,:2]*17
        draw.line([(x,y),(x+dx,y-dy)],fill='#fff3a0',width=2)
        draw.text((x,y+7),str(int(t[i])),fill='#a5dfff',font_size=12,stroke_width=1,stroke_fill='#000000')
    im.save(seg.file.with_suffix('.png'))
if __name__=='__main__':
    for seg in segments():
        if len(seg.t)>50 and not seg.file.with_suffix('.png').exists():plot(seg)

