"""Inspect facade distances and heights on individual short runs.
Output local-only metric plans/slices showing original footprint and video constraints.
"""
from registration import *
from PIL import Image,ImageDraw
from shapely import MultiPoint,Polygon
def read(key):
    return Segment(work/'sfm'/(key+'.npz'),np.array([q['pose']for q in prior]))
def anchor(s,a,b):
    n=(s.t>=a)&(s.t<=b)
    x=s.track3[n,:2]
    y=path(s.t[n])
    cx=x.mean(axis=0);cy=y.mean(axis=0)
    A=x-cx;B=y-cy
    u,_,vt=np.linalg.svd(A.T@B)
    R=u@vt
    if np.linalg.det(R)<0:
        u[:,1]*=-1
        R=u@vt
    k=(A@R*B).sum()/(A*A).sum()
    s.xyz[:,:2]=((s.xyz[:,:2]-cx)@R)*k+cy
    s.track3[:,:2]=((s.track3[:,:2]-cx)@R)*k+cy
    s.xyz[:,2]=(s.xyz[:,2]-np.median(s.height[n]))*k
    s.track3[:,2]=(s.track3[:,2]-np.median(s.height[n]))*k
    s.fwd[:,:2]=s.fwd[:,:2]@R
    s.scale*=k
    # Estimate height above the nearest large low plane.
    h=[]
    for t in np.arange(a,b,.6):
        sample=s.elevation(t)
        if sample:h.append(sample[0])
    hh=np.median(h) if len(h) else 1.075
    s.xyz[:,2]+=hh+.046;s.track3[:,2]+=hh+.046
    print(s.file.parent.name,a,b,'eye',round(float(hh),2),'votes',len(h),'k',round(k,3),
          'median xy',round(np.median(np.linalg.norm(s.track3[n,:2]-y,axis=1)),2))
    return s
def section(s,centre,angle):
    co,si=np.cos(radians(angle)),np.sin(radians(angle))
    u=np.array([[co,-si,0],[si,co,0],[0,0,1]])
    def f(x):
        return (np.array(x)-np.r_[centre,0])@u
    return f
def cloud(key,a,b,centre,angle,box,name,scale=9):
    seg=anchor(read(key),a,b)
    f=section(seg,centre,angle)
    left,right,low,high=box
    w=round((right-left)*scale)
    h=round((high-low)*scale)
    img=Image.new('RGB',(w,h),(18,29,36))
    draw=ImageDraw.Draw(img)
    def px(x,y,*z):return round((x-left)*scale),round((high-y)*scale)
    for k,p in outlines:
        pts=[px(*f((*pt,0))) for pt in p]
        draw.polygon(pts,outline='#555f69',fill='#283644')
    for k,l in lines.items():
        draw.line([px(*f((*p,0))) for p in l.coords],fill='#424a4e')
    for x in range(left,right,5):
        for y in range(low,high,5):
            u,v=px(x,y)
            draw.line([(u-2,v),(u+2,v)],'#57656c')
            draw.line([(u,v-2),(u,v+2)],'#57656c')
        draw.text(px(x,high),str(x),fill='#608ca9',font_size=10)
    for y in range(low,high,5):draw.text(px(left,y),str(y),fill='#608ca9',font_size=10)
    pt=f(seg.xyz)
    for lo,hi,c in [(-1,.44,'#387577'),(.44,1.7,'#71b397'),(1.7,4.32,'#f3bd79'),(4.32,24,'#efefec')]:
        q=pt[(pt[:,2]>=lo)&(pt[:,2]<hi)]
        draw.point([px(*p)for p in q],fill=c)
    t=np.arange(a,b,.1)
    xy=path(t)
    draw.line([px(*f((*q,0)))for q in xy],fill='#f0594e')
    cams=f(seg.track3)
    draw.line([px(*q) for q in cams],fill='#68aaff')
    for i,t in enumerate(seg.t):
        if t%2:continue
        u,v=px(*cams[i])
        draw.text((u+3,v),str(int(t)),fill='#9eccee',font_size=11,stroke_width=1,stroke_fill='#121c24')
    img.save(work/(name+'.png'))
    np.savez(work/(name+'.npz'),xyz=pt,centres=cams,t=seg.t,track=seg.track)
if __name__=='__main__':
    from plans import outlines as baseline
    outlines=[(k,list(q.exterior.coords))for k,q in baseline if q.geom_type=='Polygon']
    for name,key,a,b in [('wyS','fixed/148-175/0',150,174),('wyN','fixed/177-204/0',180,204)]:
        cloud(key,a,b,(-922.8,-116),7.6,(-25,25,-5,125),name,9)
    cloud('sparse/120-163/1',133,150,(-937,0),-5.3,(-40,40,-10,105),'dine',8)
    cloud('sparse/288-346/1',293,327,(-948.8,294.8),86.03,(-20,20,-180,10),'cw',6)
    cloud('fixed/0-27/0',13,24,(-678,-288),29.61,(10,110,-30,40),'linplan',9)
    cloud('fixed/252-302/0',254,291,(-788.14,74.45),-5.77,(-32,32,15,235),'northplan',5)
