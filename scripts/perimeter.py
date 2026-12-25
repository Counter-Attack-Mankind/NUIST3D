"""Perimeter, gate sports court, markings and campus landscape."""
from geometry import *
from courtyards import offset
from campus_detail import fence
from lakeside import material
import collections,random
spec=read(R/'data/perimeter/plan.json')
plan=read(L/'perimeter.json')

def add(q,key,name,p=(0,0),a=0):
    o=q.finish(name,key);o.location=(*p,0);o.rotation_euler.z=radians(a)
    o['reference']='data/perimeter/plan.json';o['estimated']=True
    return o

def walls():
    for region,paths in plan['paths'].items():
        for i,path in enumerate(paths):
            q=Kit()
            def elev(p):
                # Both sides run along the upper rim over the underpasses.
                return 0 if region=='joint' else offset(*p)
            last=None
            for a,b in seg(list(map(Vector,path))):
                count=ceil((b-a).length/3.7)
                for j in range(count):
                    p=a.lerp(b,j/count);r=a.lerp(b,(j+1)/count)
                    z=elev(p);h=elev(r)
                    if last is None:q.box(*p,z-.36,.45,.45,2.58,'stone')
                    q.box(*r,h-.38,.42,.42,2.61,'stone')
                    q.box(*r,h+2.23,.54,.54,.105,'grout')
                    for up,w,d,m in [(.045,.36,.76,'stone'),(.41,.4,.12,'grout'),(.63,.07,.08,'slate'),(1.86,.07,.08,'slate'),(2.05,.084,.08,'slate')]:
                        start=len(q.v)
                        q.box(0,0,-d/2,(r-p).length,w,d,m)
                        along=(r-p).normalized();normal=Vector((-along.y,along.x))
                        center=(p+r)/2
                        q.v[start:]=[(*(center+along*x+normal*y),up+t+(z+h)/2+x*(h-z)/(r-p).length)for x,y,t in q.v[start:]]
                    n=max(2,round((r-p).length/.205))
                    for k in range(1,n):
                        f=k/n
                        q.box(*p.lerp(r,f),z+(h-z)*f+.47,.039,.039,1.65,'slate')
                    last=r
            o=add(q,'boundary',('中西苑联围' if region=='joint' else '东苑围墙')+f' · {i+1:02d}')
            o['wall_zone']=region;o['route']=json.dumps(path)
    # Retain the closed South gate on the East campus.
    q=Kit()
    for i in range(-39,40):
        q.box(i*.49,0,-10.12,.075,.095,1.46,'slate')
    for h in (-9.8,-8.73):q.box(0,0,h,38.25,.12,.1,'slate')
    add(q,'boundary','东苑南门 · 封闭栏杆',(765.212,-8.93),-8)

def gate():
    p=spec['sport_origin'];angle=spec['angle']
    q=Kit()
    q.box(-4.65,-34,-.18,3.48,3.69,.43,'stone')
    q.box(-4.65,-34,.25,3.14,3.36,1.03,'midnight')
    q.box(-4.65,-34,1.28,3.04,3.23,1.54,'pane')
    for x in [-6.19,-4.65,-3.11]:
        for y in [-35.64,-32.36]:q.box(x,y,1.26,.12,.12,1.61,'slate')
    q.box(-4.65,-34,2.82,3.65,3.85,.26,'midnight')
    q.box(-4.65,-34,3.08,3.16,3.39,.08,'grout')
    q.box(-3.047,-34,.25,.09,1.17,2.36,'slate')
    q.box(-2.984,-34,1.23,.045,.98,1.2,'pane')
    for s in (-1,1):
        x=.18+s*2.93
        q.box(x,-35,.041,.38,.4,1.25,'orange')
        for i in range(8):q.box(x-s*(i+.5)*.35,-35,1.04,.35,.079,.105,'chalk' if i%2 else 'brick')
    for y in [-33,-36]:
        for x in [4,5]:q.round(x,y,.02,.094,.82,'slate',n=8)
    add(q,'guard','气象谷 · 保安亭与双向道闸',p,angle)
    for title,x,y,w,d in spec['courts']:
        obj=S.objects[title]
        obj.data.materials[0]=M['Rink11' if x<0 else 'Green11']
        q=Kit();u=x-w/2;v=x+w/2;a=y-d/2;b=y+d/2
        inner,outer=(v,u) if x<0 else (u,v)
        fence(q,[(inner,y+1.25),(inner,b),(outer,b),(outer,a),(inner,a),(inner,y-1.25)],3.35)
        for t in [-1,1]:
            q.box(x,y+t*d/2,.067,w,.16,.23,'Fence6')
            q.box(inner,y+t*1.25,.067,.19,.19,3.38,'Fence6')
        o=add(q,'guard',title+' · 绿色围网及入口',p,angle);o.location.z=.065
    for i in range(3):
        q=Kit();x=14+i*9;y=-17
        for s in [-1,1]:
            q.box(x,y+s*4.4,.067,6.1,4.61,.009,'CourtBlue11')
            q.box(x,y+s*1.065,.067,6.1,2.13,.01,'clay' if i==1 else 'Sky11')
            q.box(x+s*3.05,y,.078,.064,13.47,.007,'chalk')
            for v in [2.13,6.7]:q.box(x,y+s*v,.078,6.1,.065,.007,'chalk')
            q.box(x,y+s*4.4,.078,.06,4.54,.007,'chalk')
            q.round(x+s*3.34,y,.067,.046,.95,'midnight',n=8)
            q.beam((x+s*3.34,y,.988),(x,y,.93),.043,'chalk')
        q.v.extend([(x-3.34,y,.128),(x+3.34,y,.128),(x+3.34,y,.98),(x-3.34,y,.98)])
        q.face(tuple(range(len(q.v)-4,len(q.v))),'Wire6')
        add(q,'guard',f'匹克球 · {i+1}号场',p,angle)
    q=Kit()
    for j in range(12):
        t=j*pi/6
        q.round(227+4*cos(t),7+4*sin(t),-.11,.43,.46,'olive',.36,8)
    q.round(227,7,-.12,1.6,.45,'stone')
    q.round(227,7,.33,1.22,.54,'grout')
    for j in range(3):
        t=j*2*pi/3
        q.beam((227+.8*cos(t),7+.8*sin(t),.87),(227+.92*cos(t+2),7+.92*sin(t+2),3.18),.36,'titanium')
    add(q,'guard','老校门西 · 圆形绿岛与景观小品示意')

def stripes():
    for label,(vs,fs,area) in plan['paint'].items():
        q=Kit()
        # Surface tessellation also returns skirt vertices. Only reuse the top triangles.
        idx={}
        for f in fs:
            a,b,c=[Vector(vs[i])for i in f]
            if (b-a).cross(c-a).length<1e-6:continue
            for i in f:
                if i not in idx:idx[i]=len(q.v);q.v.append(vs[i])
            q.face([idx[i]for i in f],'Yellow11' if label=='中心黄线' else 'chalk')
        o=add(q,'stripe','交通 · '+label);o['area_m2']=area


def tint(me,title,tone):
    me=me.copy();me.name=title
    for i,src in enumerate(me.materials):
        if 'leaves' not in src.name:continue
        m=src.copy();m.name=title+' · 叶片';me.materials[i]=m
        m.diffuse_color=(*tone,1)
        tree=m.node_tree
        bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
        tex=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
        mix=tree.nodes.new('ShaderNodeMixRGB');mix.inputs[0].default_value=.86
        mix.inputs[2].default_value=(*tone,1);tree.links.new(tex.outputs[0],mix.inputs[1])
        for name in ['Base Color','Emission Color']:tree.links.new(mix.outputs[0],bs.inputs[name])
        if '银杏' in title:bs.inputs['Emission Strength'].default_value=.48
    return me

def bed(i):
    q=Kit();rng=random.Random(i+567)
    q.round(0,0,-.13,1,.31,'stone',n=20)
    q.round(0,0,.18,.934,.066,'coffee',n=20)
    for j in range(64):
        t=j*2.4;r=.87*sqrt((j+.5)/64)
        x=r*cos(t);y=r*sin(t);h=.33+.18*(1-r)+rng.uniform(-.04,.035)
        q.round(x,y,.24,.154,h-.24,'Leaf11' if j%3 else 'olive',.081,6)
        col=['Rose11','Yellow11','chalk','Violet11'][(i+int(r>.62))%4]
        for k in range(5):
            a=k*2*pi/5
            q.round(x+.032*cos(a),y+.032*sin(a),h-.008,.026,.023,col,.034,5)
        q.round(x,y,h,.023,.026,'Letter',n=6)
    o=q.finish('花坛原型','flora');me=o.data;bpy.data.objects.remove(o,do_unlink=True)
    return me

def landscape():
    base={o['plant_asset']:o.data for o in S.objects if o.get('plant_asset')}
    beech=base['european-beech']
    yellow=tint(beech,'银杏 · 秋色阔叶代理',(1,.72,.008))
    rust=tint(beech,'秋色 · 橙红',(.72,.105,.026))
    beds=[bed(i)for i in range(4)]
    rng=random.Random(spec['planting_seed']);counts=collections.Counter()
    spots=collections.defaultdict(list)
    def cell(x,y):return floor(x/10),floor(y/10)
    for o in S.objects:
        if o.hide_render:continue
        if o.get('plant_asset') or o.get('east_tree') or o.get('species_variant') or o.name.startswith('Tree '):
            x,y=o.location.xy
            spots[cell(x,y)].append((x,y,2.3 if o.dimensions.z>3 else .8))
    plants=plan['plants']
    # Reserve flower beds and the continuous yellow row before the scattered groups.
    for x,y,z,kind,h in sorted(plants,key=lambda p:['银杏','花坛','灌木','行道','林带','林下'].index(p[3])):
        a,b=cell(x,y)
        radius=h+.27 if kind=='花坛' else 1.06 if kind in ('灌木','林下') else 2.98
        if kind!='银杏' and any(hypot(x-u,y-v)<radius+d for i in range(a-1,a+2) for j in range(b-1,b+2) for u,v,d in spots[i,j]):continue
        elev=offset(x,y)
        if -9.99<elev<-.01:continue
        if kind!='银杏' and any(315<x<467 and -55<y<28 and hypot(x-u,y-v)<22 for u,v in [(420,0),(440,-26)]):continue
        if kind=='银杏':me=yellow
        elif kind=='行道':me=base['plane-tree']
        elif kind=='林带':me=rng.choice([beech,beech,rust,yellow,base['pruned-garden-pine']])
        elif kind=='花坛':me=rng.choice(beds)
        else:me=rng.choice([base['juniper-shrub'],base['hazel-shrub']])
        title=('西苑' if x< -570 else '东苑' if elev< -5 else '中苑')+' · '+kind
        o=bpy.data.objects.new(title,me);C['flora'].objects.link(o)
        o.location=(x,y,z+elev-(0 if kind=='花坛' else .045));o.rotation_euler.z=rng.random()*tau
        w=h*(.68 if kind=='银杏' else 1.08 if kind=='林带' else .86)
        o.scale=(h,h*.75,1.32) if kind=='花坛' else (w,w,h)
        o['plant11']=kind;o['estimated']=True;o['reference']='data/perimeter/plan.json'
        spots[a,b].append((x,y,radius));counts[title]+=1
    return dict(counts)

def apply():
    for k,n in [('boundary','12 · 校园围墙'),('guard','13 · 气象谷门岗及球场'),('stripe','14 · 道路标线'),('flora','15 · 林带与花坛')]:
        C[k]=bpy.data.collections.new(n);S.collection.children.link(C[k])
    for k,c in dict(Green11=(.035,.32,.155),Rink11=(.04,.185,.38),Sky11=(.086,.55,.81),
                    CourtBlue11=(.046,.149,.31),Yellow11=(.96,.625,.045),Leaf11=(.08,.25,.034),
                    Rose11=(.93,.043,.158),Violet11=(.62,.155,.86)).items():
        material(k,c)
        m=M[k];m.use_nodes=True
        bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Base Color'].default_value=(*c,1)
        bs.inputs['Roughness'].default_value=.78
    walls();gate();stripes()
    return dict(routes=plan['qa'],planting=landscape(),mark_m2={k:r[2]for k,r in plan['paint'].items()},
                crossings=plan['crossings'],outside='气象谷1–6号楼')
