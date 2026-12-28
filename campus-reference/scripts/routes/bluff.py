"""Lake edge and material pass. Reuse the project's packaged surface maps."""
from lagoon import *

def materials(s):
    counts={}
    for o in list(S.objects):
        if o.type!='MESH' or o.hide_render:continue
        m=o.data
        for j,mat in enumerate(m.materials):
            if mat is None or mat.name not in ['Lawn','Walk']:continue
            old=mat.name
            if old=='Lawn':
                if o.name.startswith(('东苑田径场','风云赛场')):continue
                key='中苑 · 春草'
            elif 'cycleway'in o.name or 'footway' in o.name or o.name.startswith('J'):
                key='aggregate'
            elif 'steps'in o.name or '入口'in o.name or '广场'in o.name:key='paving'
            else:key='walk'
            assert m.users==1
            counts[key]=counts.get(key,0)+1
            if not m.uv_layers.active:uvmap(m,4.17 if key=='中苑 · 春草' else 3.197)
            m.materials[j]=M[key]
            log(o,s,'旧材质 '+old+' → '+M[key].name)
    print('Reused maps',counts)
    # Old dark glass was a flat black strip in the observed reflection.
    obj=S.objects['JS-W · 见山园西侧临水馆']
    for j,mat in enumerate(obj.data.materials):
        key={'P6 · stone':'stone','P6 · rim':'porcelain','P6 · deep':'lin slate','P6 · steel':'graphite'}.get(mat.name)
        if key:obj.data.materials[j]=M[key]
    if not obj.data.uv_layers.active:uvmap(obj.data,3.22)
    log(obj,s,'临湖立面、檐边及窄窗反光')
def rock(q,x,y,z,r,i):
    # Nonparallel split stone beds, chipped granite facets. The bottom ring seats
    # below the target water and the upper edge remains irregular in plan.
    start=len(q.v)
    n=7
    for layer,(h,w) in enumerate([(-.54,.97),(.19,1.074),(.68,.758),(.823,.361)]):
        for j in range(n):
            a=2*pi*j/n+i*.51+.082*layer
            b=r*w*(1+.176*cos(j*17.107+i*.819)+.088*sin(j*2.71+i+layer*2.39))
            q.v.append((x+b*cos(a),y+b*1.276*sin(a),z+r*(h+.137*sin(j*.867+i*2.16+.74*layer))))
    for layer in range(3):
        for j in range(n):
            a=start+layer*n+j;b=start+layer*n+(j+1)%n
            mat='潮痕' if layer==0 else 'dressed' if i%3 else 'stone'
            q.face((a,b,a+n),mat);q.face((a+n,b,b+n),mat)
    q.face(tuple(range(start+3*n,start+4*n)),'dressed')
def verge(s,spec):
    q=Shape()
    for i,(x,y,z,r) in enumerate(spec['rock']):rock(q,x,y,z,r,i)
    q.part(s,'游泳馆与见山园 · 近水毛石',scale=1.157)
    names={'beech':'Tevy · european-beech','hedge':'Tevy · hazel-shrub','plane':'Tevy · plane-tree'}
    for i,(code,x,y,z,h) in enumerate(spec['slopePlants']):
        if code=='willow':
            g=S.objects['R11 · 临江楼 · 岸柳'].data
            scale=(h/9.84,h/10.14,h/9.51)
        else:
            g=bpy.data.meshes[names[code]]
            scale=(1.04,1.18,h) if code=='hedge' else (h*1.15,h*1.026,h)
        instance(s,g,(x,y,z),i*142.68,'泳馆北坡 · '+code,scale)
def run():
    s=Site('R11-PL','R1771、1783、1790 及校方临江楼东岸航拍、见山园 film45',(0,0),0)
    spec=applygrid(s,'bluff_plan')
    smooth_grades(S.objects['R11 · 见山园 · 游泳馆北坡与沿水绿地'])
    verge(s,spec)
    materials(s)

