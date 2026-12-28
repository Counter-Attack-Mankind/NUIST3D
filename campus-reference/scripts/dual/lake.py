"""Swan Lake a22–26. Retain the bends and the two existing shore levels."""
from kit import *
from pool_detail import place
from applyplan import insert
def crossing(key,parts,rise):
    s=Site(key,'a22–26 / OSM '+key,(-620,-100),0)
    name=key+' footway'
    o=S.objects[name]
    assert o.matrix_world==Matrix.Identity(4)
    v=np.array([s.local(p.co) for p in o.data.vertices if p.co.z>0])
    assert len(v)==parts*2
    # Cross-sections reconstructed from the two rails. Longitudinal order fixed on west→east.
    left,right=v[v[:,0].argsort()].reshape(-1,2,3).transpose(1,0,2)
    for j in range(parts):
        if left[j,1]<right[j,1]:left[j],right[j]=right[j].copy(),left[j].copy()
    assert max(abs(np.linalg.norm(left-right,axis=1)-2.4))<.21
    centre=(left+right)*.5
    cum=np.r_[0,np.cumsum(np.linalg.norm(np.diff(centre,axis=0),axis=1))]
    points=[]
    for j in range(parts-1):
        n=ceil((cum[j+1]-cum[j])/1.822)
        for a in np.arange(n)/n:points.append((j,a))
    points.append((parts-2,1.))
    q=Parts();d=Parts();bars=Parts()
    rings=[]
    for i,(j,a)in enumerate(points):
        t=(cum[j]*(1-a)+cum[j+1]*a)/cum[-1]
        ring=[v[j]*(1-a)+v[j+1]*a+[0,0,rise*4*t*(1-t)]for v in [right,left]]
        rings.append(np.array(ring))
        for side in [0,1]:
            x,y,z=ring[side]*.948+ring[1-side]*.052
            bars.box(x,y,z,.162,.162,1.064,'stone')
            bars.box(x,y,z,.241,.241,.179,'dressed')
            bars.loft(rect(x,y,.197,.197),rect(x,y,.145,.145),z+1.064,.055,'stone')
            d.box(x,y,z+.931,.201,.201,.044,'ivory')
        if i%4==0 and i and i<len(points)-1:
            u,w=ring
            for f in [.183,.817]:
                x,y,z=u*f+w*(1-f)
                q.box(x,y,-1.246,.484,.484,z+1.095,'dressed')
    for i,(U,V) in enumerate(seg(rings)):
        a,b=U;c,e=V
        q.plate([a,c,e,b],'paving')
        shift=np.array([0,0,.263])
        q.plate([a-shift,b-shift,e-shift,c-shift],'dressed')
        for p,r in [(a,c),(e,b)]:
            q.plate([p-shift,r-shift,r,p],'dressed')
        if i==0:q.plate([b-shift,a-shift,a,b],'dressed')
        if i==len(rings)-2:q.plate([c-shift,e-shift,e,c],'dressed')
        for u,v in [(0,1),(1,0)]:
            p=U[u]*.948+U[v]*.052
            r=V[u]*.948+V[v]*.052
            for h,w in [(.131,.152),(.498,.085),(.866,.128)]:
                bars.beam(p+[0,0,h],r+[0,0,h],w,'ivory' if h>.35 else 'stone')
            for f in [.345,.655]:
                x,y,z=p*f+r*(1-f)
                d.box(x,y,z+.193,.062,.062,.306,'frame')
    # The old roadbed filled a matching cut between two bank elevations.
    # Close both edges to the original invert under the curved deck.
    for i,(U,V) in enumerate(seg(rings)):
        a,b=U;c,e=V
        for p,r in [(a,c),(e,b)]:
            q.plate([(*p[:2],-1.156),(*r[:2],-1.156),r-shift,p-shift],'dressed')
        if i==0:q.plate([(*b[:2],-1.156),(*a[:2],-1.156),a-shift,b-shift],'dressed')
        if i==len(rings)-2:q.plate([(*c[:2],-1.156),(*e[:2],-1.156),e-shift,c-shift],'dressed')
    q.create(s,replace=name)
    bars.create(s,replace='桥栏 '+key)
    d.create(s,'天鹅湖 · 抱鼓柱帽及栏间短杆 '+key,False)
    print('BRIDGE',key,len(rings),max(a[0][2]for a in rings))
def run():
    crossing('R971606046_0',8,.431)
    crossing('R971606031_0',2,.157)
    s=Site('SWAN','a22–26 / 天鹅湖岛与西岸',(-620,-100),0)
    insert(s,'lake')
    q=Parts();d=Parts()
    posts,trees=read(ROOT/'lakeshore.json')
    # Low paired white uprights on the grass and yellow frames beyond, function unresolved.
    for j,(x,y) in enumerate(posts):
        q.box(x,y,.016,.901,.728,.117,'curb')
        for u in [-1,1]:q.box(x,y+u*.236,.133,.16,.117,1.045,'ivory')
        q.box(x,y,1.178,.54,.654,.195,'chalk')
        d.box(x-.281,y,.612,.037,.398,.747,'frame')
        if j%2==1:
            x+=2.073
            for a in [-1,1]:q.box(x,y+a*.53,-.045,.117,.117,1.531,'gold')
            q.box(x,y,1.307,.305,1.318,.258,'orange')
    q.create(s,'天鹅湖 · 西岸成列白色设施')
    d.create(s,'天鹅湖 · 白色设施细部',False)
    # Retain green summer foliage even where the aerial footage shows a flowering canopy.
    used=[]
    for o in list(S.objects):
        if o.type!='MESH' or o.hide_render or o.parent or o.dimensions.z<3.1:continue
        X,Y,Z=s.local(o.location)
        if abs(X)<88 and abs(Y)<147:used.append((X,Y))
    for j,(x,y,kind,h) in enumerate(trees):
        if any(dist((x,y),p)<3.113 for p in used):continue
        if kind=='w':
            place(s,'E5 · 西岸 · 垂枝柳','D10 · 曲桥垂柳',x,y,-.056,56*j,[h*.094,h*.094,h*.105],False)
        else:
            mesh='Tevy · plane-tree' if kind=='c' else 'Tevy · european-beech'
            place(s,mesh,'D10 · 天鹅湖林荫',x,y,-.095,j*93,[h*1.156,h*1.088,h],True)
        if kind!='w' and y<97:
            place(s,'Tevy · hazel-shrub','D10 · 天鹅湖低层',x+.17,y+.321,-.056,j*16,[1.826,1.994,1.392])
    for j in range(11):
        x=-29.88+j*.832
        place(s,'Tevy · hazel-shrub','D10 · 曲桥西入口短篱',x,23.061,-.061,12*j,[1.155,1.312,1.53])
    # Four radial bands on the existing music platform. Keep original stone steps and P6 fixtures.
    o=S.objects['天鹅湖音乐台']
    for i,material in enumerate(o.data.materials):o.data.materials[i]=M['quartz' if material.name=='Stone' else 'curb']
    uvmap(o.data)
    mark(o,s.key,s.ref)
