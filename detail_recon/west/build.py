"""Blender west delta. Read-only master, separate candidate."""
from pathlib import Path
from math import *
import sys,bpy,bmesh,json,hashlib
from mathutils import Vector
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
root=D.parents[1]
sys.path[:0]=[str(root/'scripts'),str(root/'pilot'),str(D.parent),str(D)]
from blender_detail import make_feature,validate_features
from model import C,M,S
from parts import Detail,rect
from signature import signature
def read(p):return json.loads(p.read_bytes())
data=read(D/'data/features.json')
ev=read(D/'evidence.json')
refs={s['id']for s in ev['sources']+read(D.parent/'sources.json')['sources']}
features=list(validate_features(data['features'],refs))
bld={b['id']:b for b in read(root/'v03/data/buildings.json')}
buildings={o['id']:o for o in S.objects if 'id'in o}
assert S['notice'].startswith('V0.4') and len(buildings)==140
assert all(any(o.get('detail_id')==k for o in S.objects)for k in ev['preserve'])
assert all(bld[f['building_id']]['zone']=='West' for f in features if 'building_id'in f)
out=D.parent/'local/west';out.mkdir(exist_ok=True,parents=True)
changed={buildings[f['building_id']].name for f in features if f['type']=='entrance'}|{'西苑南门','西苑北门'}
# Only procedural placeholders from scripts/model.py can be hidden.
# Keep them editable, log exact conflicts and never touch manual planting.
def inside(x,y,ring):
 return sum((b>y)!=(d>y) and x<a+(y-b)*(c-a)/(d-b)
            for (a,b),(c,d) in zip(ring,ring[1:]+ring[:1]))%2
hidden={}
for o in S.objects:
 if not o.name.startswith(('Tree 0','Tree 1')):continue
 x,y,z=o.location
 if not (-1042<x<-590 and -599<y<330):continue
 for f in features:
    if not f['id'].startswith(('COURT','GATE-S','OLD-S')) and not f['id'].endswith('-A'):continue
    if any(inside(x,y,g['ring']) and not any(inside(x,y,h)for h in g['holes']) for g in f['parts']):
        hidden[o.name]=dict(x=x,y=y,conflict=f['id'])
        o.hide_render=o.hide_viewport=True
        break
(D/'data/planting.json').write_text(json.dumps(hidden,indent=1))
changed.update(hidden)
def checkmap():
 return {o.name:signature(o) for o in S.objects if o.name not in changed}
baseline=checkmap()
(out/'protected.json').write_text(json.dumps(baseline,ensure_ascii=False),encoding='utf8')
for g in ev['groups']:
 k=g['id'];col=C[k]=bpy.data.collections.new('05 · '+k+' · '+g['name']);S.collection.children.link(col)
M.update({m.name:m for m in bpy.data.materials})
for n,color in [('Glass',(.18,.28,.34)),('Masonry',(.65,.62,.55)),('Plaza',(.59,.57,.53)),('Concrete',(.43,.45,.46)),('Panel',(.79,.8,.78)),('Outline',(.92,.895,.81))]:
 mat=M[n]=M['White'].copy();mat.name='W · '+n
 mat.diffuse_color=(*color,1)
 mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=mat.diffuse_color
class Kit(Detail):
 def beam(self,a,b,w,m='Rail',d=None):
    u=Vector(a);v=Vector(b)-u;start=len(self.v)
    self.box(0,0,0,w,d or w,v.length,m)
    rot=Vector((0,0,1)).rotation_difference(v)
    for i in range(start,len(self.v)):self.v[i]=tuple(u+rot@Vector(self.v[i]))
 def screen(self,x,y,z,w,h,n):
    self.box(x,y,z,w,.13,h,'Glass')
    for i in range(n+1):self.box(x+w*(i/n-.5),y-.095,z,.092,.12,h,'Outline')
    self.box(x,y-.1,z+.77*h,w,.13,.11,'Panel')
 def guard(self,u,v,h=1.08,spacing=1.8,rows=2):
    a,b=Vector(u),Vector(v);n=max(1,ceil((b-a).length/spacing))
    for j in range(n+1):
        x,y,z=a.lerp(b,j/n);self.round(x,y,z,.046,h,'Rail',n=6)
    for j in range(1,rows+1):
        up=Vector((0,0,j*h/rows));self.beam(a+up,b+up,.064 if j==rows else .032)
 def wheels(self,x,y,z,w):
    for i in (-1,1):
        self.round(x+i*w,y,z,.22,.1,'Stone')
        self.round(x+i*w,y,z+.1,.21,.32,'Stone',.16)
def coords(f,p):
 a=radians(f['heading_deg']);x,y=Vector(p)-Vector(f['origin_xy'])
 return x*cos(a)+y*sin(a),y*cos(a)-x*sin(a)
def trim(f):
 # V03 appends its portal after the walls. Check vertex layout before removing it.
 k=f['id'];ident=f['building_id'];o=buildings[ident];b=bld[ident]
 n=3 if k=='LIN' else 8
 bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
 tail=n*8+16+64+(56 if k=='LIN' else 0)
 points=list(bm.verts)[-tail:] if k!='BIN' else []
 for j in range(n if points else 0):
    assert abs(max(v.co.z for v in points[j*8:j*8+8])-.16*(j+1))<.002,k
 bmesh.ops.delete(bm,geom=points,context='VERTS')
 if ident in data['cuts']:
    cut=data['cuts'][ident];h=cut['height'];q=Kit()
    # Preserve the upper shell and remove only the obstructing lower wall.
    count=2*sum(len(r) for r in [b['footprint'],*b['holes']])
    verts=list(bm.verts)
    assert all(abs(v.co.z+.08)<.001 for v in verts[:count//2])
    for v in verts[:count//2]:v.co.z=h
    # Remove lower fragments of legacy decorative bands at the opening.
    seen=set(verts[:count]);delete=[]
    for v in verts[count:]:
        if v in seen:continue
        block=[v];seen.add(v)
        for t in block:
            for e in t.link_edges:
                u=e.other_vert(t)
                if u not in seen:block.append(u);seen.add(u)
        pts=[coords(f,(o.matrix_world@u.co).xy)for u in block]
        xs,ys=zip(*pts)
        if min(xs)<cut['half'] and max(xs)>-cut['half'] and min(ys)<cut['depth'] and max(ys)>-1 and min(u.co.z for u in block)<h:
            if max(u.co.z for u in block)<=h+.05:delete.extend(block)
            else:
                for u in block:u.co.z=max(u.co.z,h)
    bmesh.ops.delete(bm,geom=delete,context='VERTS')
    for g in cut['lower']:q.prism(g['ring'],-.08,h+.08,'White',g['holes'],'Stone')
    lay=q.finish(k+' · 柱廊下部',f['group'],b['centre'])
    tag(lay,f)
    lay['role']='lower_shell'
 bm.to_mesh(o.data);bm.free();o.data.update()
 o['west_revision']=k;o['west_evidence']=','.join(f['sources'])
def tag(o,f):
 o['west_id']=f['id'];o['zone_group']=f['group'];o['source_ids']=','.join(f['sources'])
 o['evidence_status']=f['status'];o['label']=f['label'];o['reference_z0_m']=f['z0']
 if 'building_id'in f:o['building_id']=f['building_id']
def entrance(q,f):
 trim(f);k=f['id'];w=f['width'];z=f['rise']+.07;d=f['landing'];r=f['run']
 if k=='YUE':
    q.box(0,8.31,-.08,15.25,16.38,z+.08,'Masonry')
    for x in (-5.3,5.3):
        for y in (-1.4,5,11):
            q.box(x,y,z,1.18,1.18,8.1-z,'Panel')
            for j in range(1,10):q.box(x,y,z+.68*j,1.2,1.2,.038,'Concrete')
    q.box(0,-1.4,8.08,19,3.3,.68,'Stone')
    for x in range(-8,9):q.box(x,-1.4,8.03,.04,3.2,.075,'Concrete')
    q.box(0,24,.01,20,14,.08,'Plaza')
    q.box(0,23,.09,9,5,.52,'Stone');q.box(0,23,.61,8.55,4.55,.44,'Tree')
    for j in range(6):q.box(0,16.665+j*.33,0,13,.33,z-.14*(j+1),'Masonry')
    for s in (-1,1):
        q.box(s*7.4,-1,z,1.2,1.2,.7,'Granite')
        q.round(s*7.4,-1,z+.7,.61,.6,'Tree',.34)
 elif k=='BIN':
    q.box(0,4.16,-.08,18.6,8.08,z+.08,'Masonry')
    q.screen(0,7.9,z,14.5,3.6,9)
    for y,h in [(6.8,5.5),(4.8,10.2)]:
        q.box(0,y,h,18.6,3,.62,'Stone')
        q.box(0,y-1.41,h+.61,18.6,.25,1.12,'Panel')
    q.box(0,-1,15.57,19,2.62,2.17,'Masonry')
    q.box(0,-3,20.65,24,.54,.74,'Panel')
    for j in range(-7,8):q.box(j*1.2,-1.6,20.71,.39,3.25,.49,'Stone')
    for s in (-1,1):
        q.box(s*10.8,-1.45,0,3.25,4.3,23.95,'Panel')
        q.box(s*10.8,-3.59,20.32,2.65,.23,2.17,'Glass')
        q.beam((s*9.26,-d-r,.48),(s*9.26,-d,z+.46),.52,'Stone')
        q.box(s*9.26,-d/2,z,.56,d,.55,'Stone')
        q.beam((s*12,-3,21),(s*53,-10.45,21),.7,'Panel',.52)
        for j in range(24):
            x=13+1.73*j
            q.box(s*x,-1.37-.18*(x-12),20.78,.34,3.4,.48,'Stone')
    for j in range(10):q.box(0,-7-j*1.65,.07,26,.19,.012,'Concrete')
    for j in range(-6,7):q.box(j*1.96,-14.5,.07,.16,16,.014,'Concrete')
 elif k=='LAN':
    q.screen(0,-.29,z,12,3.85,6);q.screen(0,-.32,z+4.2,12.4,5.8,7)
    for s in (-1,1):
        q.box(s*7.1,-.48,0,1.58,1.23,13,'Masonry')
        q.beam((s*6.42,-d-r,.45),(s*6.42,-d,z+.46),.48,'Masonry')
        for j in range(4):
            q.box(s*7.4,-d-r+.66+j*1.2,0,1.72,1.24,.55+j*.49,'Stone')
            q.box(s*7.4,-d-r+.66+j*1.2,.55+j*.49,1.61,1.15,.74,'Tree')
    q.box(0,-1.62,z+4.08,13.9,3.32,.105,'Glass')
    for j in range(-5,6):
        q.box(j*1.35,-1.64,z+3.92,.11,3.38,.17,'Trim')
        q.beam((j*1.35,-3.14,z+4.15),(j*1.35,-.45,z+5.26),.052)
 elif k=='LIN':
    q.screen(0,-.34,.07,9.1,5.4,6)
    q.box(0,-1.47,5.46,10.7,3.35,.39,'Granite')
    for s in (-1,1):
        q.box(s*4.97,-.48,0,.7,1.27,5.6,'Masonry')
        for j in range(10):
            q.box(s*(5.8+1.72*j),-.48,.05,.19,.76,11.92,'Panel')
    q.box(10.7,-1.11,.02,9.8,2.1,.29,'Stone')
    q.guard((5.8,-2.12,.31),(15.6,-2.12,.31))
 elif k=='NEW':
    q.screen(0,-.27,.07,12,4.03,8)
    q.box(0,-2,4.10,13.25,4,.34,'Stone')
    for x in (-10,0,10):q.round(x,-9.6,.065,.35,14.7,'Panel')
    for x in (-15,16.2):q.box(x,-5.4,.065,1.1,10.9,14.65,'Panel')
    for j in range(11):q.box(-15.9+j*.46,-10.8,.065,.22,.65,14.7,'Stone')
    for y in (-10.25,-.5):q.box(.2,y,14.54,33,1.1,.93,'Panel')
    for j in range(12):q.box(-10.9+j*1.87,-5.4,14.69,.81,9.1,.68,'Panel')
    # Circular skylight in the right hand end of the entrance frame.
    hole=[(13.12+2.1*cos(j*pi/16),-5.4+2.1*sin(j*pi/16))for j in range(32)]
    q.prism(rect(13.14,-5.4,5.38,9.1),14.62,.81,'Panel',[hole])
    for j in range(8):q.box(0,-4.4-2.7*j,.07,32,.28,.012,'Concrete')
 elif k=='OLD':
    q.screen(0,-.27,.07,6.35,3.28,4)
    for j in range(5):
        for h in (4.6,8.8):q.screen(-9.4+4.72*j,-.19,h,3.7,2.4,3)
    q.box(0,-1.12,3.35,7.36,2.66,.42,'Masonry')
    for j in range(6):
        q.box(-10+j*4.7,-.22,4,.32,.7,8.7,'Stone')
    q.wheels(0,-4.25,.07,3.5)
def dorm(q,f):
 ring=[Vector(coords(f,p))for p in f['outline']]
 height=f['height']-2.2;n=f['levels'];num=f['number']
 for u,v in zip(ring,ring[1:]+ring[:1]):
    delta=v-u
    if abs(delta.x)<14:continue
    # Follow each real wall, including nonparallel dormitory facades.
    t=delta.normalized();normal=Vector((-t.y,t.x))
    if normal.dot((u+v)/2)<0:normal=-normal
    bays=max(2,round(delta.length/3.56))
    for j in range(bays):
        p=u.lerp(v,(j+.5)/bays)
        w=min(1.08,delta.length/bays*.31)
        for l in range(n):
            z=.85+l*height/n
            q.line(p-w*t,p+w*t,z,.21,1.74,'Glass')
            q.line(p-w*t+normal*.18,p+w*t+normal*.18,z-.13,.46,.14,'Panel')
            q.box(*(p+normal*.11),z,.074,.075,1.76,'Trim')
            if l<2:
                bar=p+normal*.13
                q.line(bar-w*t,bar+w*t,z+1.29,.066,.058,'Panel')
                for sign in (-1,1):
                    q.box(*(bar+sign*w*t),z,.085,.085,1.76,'Panel')
            if not l:
                # P475 shows a barred lower window band. The spacing is estimated.
                for j in (-3,-2,-1,1,2,3):
                    q.box(*(p+normal*.17+w*t*j/4),z,.033,.033,1.74,'Rail')
        if num in (5,6,7,8,9,10,11,12,13,14,15,16,18) and normal.y<0:
            q.line(p-w*t,p+w*t,.17,.42,.35,'Stone')
    q.line(u,v,height-.22,.8,.26,'Trim')
 if num in (5,6,7,8,9,10,11,12,13,14,15,16,18):
    x=(max(p.x for p in ring)-3.7 if f['side']==1 else min(p.x for p in ring)+3.7)
    q.box(x,0,height-.6,6.4,8,3.3,'Panel')
    for s in (-1,1):
        for t in (-1,1):q.box(x+s*2.72,t*3.55,height+2.7,.37,.37,1.65,'Stone')
    q.box(x,0,height+4.35,6.64,8.42,.37,'Stone')
def sports(q,f):
 s=f['site'];v=[Vector(coords(f,x))for x in s['ring']]
 if s['track']:
    for sign in (-1,1):
        t=sign*50
        def pos(x,y,z):return (x,y,z)
        for x in (-3.66,3.66):
            q.beam(pos(x,t,.02),pos(x,t,2.51),.12,'Trim')
            q.beam(pos(x,t,2.51),pos(x,t+sign*1.75,.02),.09,'Trim')
        q.beam(pos(-3.66,t,2.51),pos(3.66,t,2.51),.12,'Trim')
        for j in range(-10,11):q.beam(pos(j*.34,t,2.5),pos(j*.34,t+sign*1.75,.02),.022,'Stone')
    return
 nx,ny=s['grid']
 def interp(x,y):return v[0].lerp(v[1],x/nx).lerp(v[3].lerp(v[2],x/nx),y/ny)
 if s['id']=='1057165400':
    for i in range(nx):
        for j in range(ny):
            for side in (-1,1):
                p=interp(i+.5,j+.5+.442*side);a=interp(i+.5,j+.5+.36*side)
                q.box(*p,.02,.18,.18,3.32,'Rail')
                q.beam((*p,2.55),(*a,3.23),.145)
                t=(a-p).normalized();n=Vector((-t.y,t.x))
                q.line(a-.9*n,a+.9*n,2.95,.11,1.04,'Trim')
                center=a+t*.26
                for k in range(12):
                    def at(u):return (*center+Vector((cos(u*pi/6),sin(u*pi/6)))*.235,3.05)
                    q.beam(at(k),at(k+1),.034,'Brick')
 else:
    for i in range(nx):
        for j in range(ny):
            u,r=interp(i+.5,j+.07),interp(i+.5,j+.93)
            z=2.3 if nx==1 else 1.01
            for p in (u,r):q.round(*p,.02,.058,z+.12,'Rail',n=8)
            q.line(u,r,z-.87,.036,.88,'Inset');q.line(u,r,z,.059,.065,'Trim')
def gate(q,f):
 south=f['id']=='SOUTH'
 name='西苑南门' if south else '西苑北门'
 bpy.data.objects.remove(S.objects[name],do_unlink=True)
 if south:
    for sign in (-1,1):
        x=sign*10.4
        q.box(x,0,-.08,5.8,4.8,3.37,'Stone')
        q.box(x,-2.42,1,3.6,.13,1.65,'Glass')
        q.box(x-sign*2.92,0,1,.12,3.75,1.65,'Glass')
        q.box(x,0,3.29,7.45,6.5,.45,'Concrete')
        q.guard((sign*6.65,-9,.1),(sign*6.65,6,.1),.72,1.6)
        for j in range(7):q.box(sign*3.6,-9+2.5*j,.1,.14,1.5,.01,'Trim')
    q.box(0,0,.1,.135,20,.017,'Masonry')
 else:
    q.box(6.8,0,0,3.2,4.2,3.12,'Masonry')
    q.box(6.8,-2.11,1,2.88,.14,1.72,'Glass')
    q.box(5.62,0,3.12,6.45,5.5,.35,'Concrete')
    for x in (3.1,8.12):q.box(x,-2.37,0,.36,.36,3.17,'Stone')
    for side in (-1,1):
        x=3*side
        q.box(x,0,-.06,.3,.28,2.44,'Granite')
        for z in (.3,1.08,2.1):q.box(x,1.69,z,.1,3.38,.12,'Rail')
        for i in range(15):q.box(x,.22*i,.2,.052,.06,2.1,'Rail')
    for x in (-4.3,-7.5):q.box(x,-9,-.06,.13,.13,2.6,'Rail')
    q.box(-5.9,-9,.84,3.3,.18,1.45,'Inset')
def build(f):
 k=f['id'];group=f['group'];typ=f['type']
 if typ in ('stairs','platform','ramp'):
    objs=make_feature(f,C[group],M['Masonry' if typ=='stairs' else 'Plaza'])
    for o in objs:tag(o,f)
    return
 q=Kit()
 if typ=='patch':
    for g in f['parts']:
        local=lambda r:[coords(f,p)for p in r]
        q.prism(local(g['ring']),f['z0'],f['z1']-f['z0'],'Concrete' if k.startswith('KERB') else 'Plaza',[local(h) for h in g['holes']])
 elif typ=='entrance':entrance(q,f)
 elif typ=='dorm':dorm(q,f)
 elif typ=='sports':sports(q,f)
 elif typ=='gate':gate(q,f)
 elif typ=='cover':
    for s in (-1,1):
        q.beam((s*1.47,0,2.86),(s*1.47,7.44,6.844),.16,'Tree')
        q.guard((s*1.24,0,.23),(s*1.24,7.44,4.21),.93,1)
        for i in range(5):q.box(s*1.45,i*1.86,.07,.108,.14,2.79+.996*i,'Rail')
    q.beam((0,0,2.86),(0,7.44,6.844),3.1,'Tree',.14)
    q.box(-.7,8.54,.07,4.4,2.2,3.984,'Stone')
    q.guard((1.36,7.44,4.054),(1.36,9.64,4.054))
    q.guard((1.36,9.64,4.054),(-2.8,9.64,4.054))
 elif typ=='service':
    for j in range(7):q.screen((j-3)*5.36,-.44,.48,4.8,2.72,4)
 elif typ=='garden':
    for u,v in [((-19,-38),(-8,-28)),((-8,-28),(-1,-15)),((-1,-15),(4,-6)),((4,-6),(13,3)),((13,3),(19,7)),((19,7),(26,9))]:
        d=(Vector(v)-Vector(u)).normalized();n=Vector((d.y,-d.x))
        q.line(Vector(u)+1.18*n,Vector(v)+1.18*n,.008,.085,.038,'Masonry')
 else:raise ValueError(typ)
 o=q.finish(k+' · '+f['label'],group)
 o.location=(*f['origin_xy'],0);o.rotation_euler.z=radians(f['heading_deg'])
 tag(o,f)
for f in features:build(f)
bpy.context.view_layer.update()
assert all(signature(S.objects[k])==v for k,v in baseline.items())
S['notice']='V0.5.1 West | 西苑局部估算，2024–2025 | © OpenStreetMap contributors ODbL'
S['west_base']='V0.4 / 82b40b0'
S.render.filepath='//renders/West.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)



