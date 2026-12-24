"""From the northern boundary to Linjiang D, keeping V052 as read-only input."""
import sys,os
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from west053 import *
assert S['notice'].startswith('V0.5.2')
project(L/'before.json')
baseline={o.name:signature(o)for o in S.objects}
save(L/'baseline.json',baseline)
for n,color in dict(Brass='c29744',Ink='243645',Red='b0342d',Ceramic='ac623b',Blue='246492',Amber='ce843b',BlueGlass='306797',Bronze='98734f').items():
 mat=M[n]=M['White'].copy();mat.name='053 '+n
 mat.diffuse_color=[(v/255)**2.2 for v in bytes.fromhex(color)]+[1]
 mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=mat.diffuse_color
font=bpy.data.fonts.load('C:/Windows/Fonts/NotoSansSC-VF.ttf')
signs=[]
def sign(k,text,p,a,x,y,z,size,source,color='Brass',vertical=False,spacing=1.12):
 curve=bpy.data.curves.new(k,'FONT');curve.font=font
 curve.body='\n'.join(text) if vertical else text
 curve.align_x='CENTER';curve.align_y='CENTER';curve.space_character=spacing;curve.space_line=1.22
 curve.size=size;curve.resolution_u=3;curve.extrude=.032
 src=bpy.data.objects.new('type',curve);S.collection.objects.link(src)
 deps=bpy.context.evaluated_depsgraph_get()
 mesh=bpy.data.meshes.new_from_object(src.evaluated_get(deps))
 assert len(mesh.polygons)>12,k
 bpy.data.objects.remove(src,do_unlink=True);bpy.data.curves.remove(curve)
 o=bpy.data.objects.new(k+' · '+text,mesh);col('楼名与街区字牌').objects.link(o)
 o.data.materials.append(M[color]);o.location=(*frame(p,a,x,y),z);o.rotation_euler=(pi/2,0,radians(a))
 tag(o,k,source);o['inscription']=text
 signs.append(dict(id=k,text=text,xyz=list(o.location),heading=a,source=source,size=size,estimated=True))
def shop(k,p,a,w,d,h,n,src,two=False):
 q=Kit();q.box(0,d/2,-.12,w,d,h+.12,'Ivory' if two else 'Amber')
 q.box(0,d/2,h,w+.38,d+.35,.26,'Roof52')
 for i in range(n):
    x=(i+.5)*w/n-w/2;b=w/n
    q.screen(x,-.14,.14,b-.42,2.95,3)
    q.box(x,-.4,3.08,b-.12,.68,.18,'Frame')
    q.box(x,-.34,3.27,b-.12,.44,.99,('Red','Ink','Blue','Ceramic')[i%4])
    if two:
        q.screen(x,-.09,4.82,b-.8,2.15,3)
        q.box(x,-.23,4.35,b-.12,.3,.28,'Ceramic')
    else:
        for j in range(4):q.box(x-.34+j*.2,d+.05,-.07,.09,.12,h,'Bronze')
 for j in range(n+1):q.box(-w/2+j*w/n,-.16,-.1,.33,.53,h+.2,'Stone' if two else 'Ink')
 q.box(0,-.42,-.1,w,.85,.24,'Stone')
 return add(q,k,'商业街区',p,a,src)
# NW return and two-storey front on the road north of 17.
cw=(-957,301);ca=-4.35
shop('CW-N',frame(cw,ca,51,0),ca,102,11.6,7.85,18,'P505 MAP U053',True)
shop('CW-W',frame(cw,ca,1,-16),ca+90,29.8,5.8,7.85,6,'P505 MAP',True)
q=Kit();q.box(0,-.73,3.02,7.1,1.62,.29,'Ink');q.box(0,-.72,3.4,6.4,.25,1.32,'Red')
add(q,'CW-G','商业街区',frame(cw,ca,48,0),ca,'P505')
sign('SIG-CW','长望西街',cw,ca,48,-.89,4.22,.77,'P505','Ivory')
sign('SIG-CW2','美食广场',cw,ca,48,-.89,3.62,.57,'P505','Brass')
sign('SIG-CW3','联想百应',cw,ca,19.83,-.64,3.77,.91,'P505','Ivory')
sign('SIG-CW4','中国电信',cw,ca,53.83,-.64,3.77,.95,'P505','Ivory')
# Connectors are grounded, with individual stair landings. Do not move the old cross-road.
for l in links:
 k=l['id'];o=next(o for o in S.objects if o.get('detail052')==k)
 bpy.data.objects.remove(o,do_unlink=True)
 pts=l['axis'];w=l['width'];z=l['roof_z'];q=Kit()
 for g in l['shape']:q.prism(g['ring'],z-.26,.26,'Roof52')
 for idx,(u,v) in enumerate(zip(pts,pts[1:])):
    length=dist(u,v);a=orient(u,v);middle=length/2
    spans=[(0,length)] if k!='WY19-3' else [(0,8.3),(16.2,length)]
    if k=='WY11-12' and idx in (1,3):spans=[(-w/2,length+w/2)]
    for start,end in spans:
        r=Kit();m=(start+end)/2
        r.box(m,0,-.12,end-start,w,z-.13,'Ivory')
        for s in (-1,1):
            r.box(m,s*w/2,.12,end-start,.13,.4,'Stone')
            r.box(m,s*w/2,3.31,end-start,.17,.21,'Stone')
            if end-start<8:continue
            n=max(2,round((end-start)/3.5))
            for j in range(n):
                x=start+(j+.5)*(end-start)/n
                r.box(x,s*(w/2+.025),4.36,1.95,.15,1.75,'Glass')
                r.box(x,s*(w/2+.11),4.36,.1,.08,1.75,'Trim')
        add(r,k+'-body-'+str(idx)+'-'+str(int(start)),'宿舍落地连接',u,a,'MAP U053 P510')
    if k!='WY11-12' or idx==2:
        # Door frame follows the actual projecting side of each traced bay.
        side=-1 if k in ('WY13-14','WY15-16','WY16-17','WY5-6','WY6-7') else 1
        if k=='WY19-3':middle=length*.694
        p=frame(u,a,middle,-side*w/2);rot=a if side==1 else a+180
        stairs=2 if k in ('WY3-4','WY11-12','WY13-14','WY1-2')else 3
        width=min(4.9,w-.6);h=.062+stairs*.145
        door=Kit();door.screen(0,-.18,h,3.75,2.73,4)
        door.box(0,-.67,-.11,width,1.42,h+.11,'Stone')
        for j in range(stairs):
            door.box(0,-1.38-(j+.5)*.355,-.11,width,.355,h+.11-.145*j,'Ivory')
            door.box(0,-1.38-(j+1)*.355,h-.145*j-.032,width,.055,.032,'Bronze')
        door.box(0,-1.05,3.35,width+.42,2.27,.19,'Glass')
        for x in (-1.83,0,1.83):door.beam((x,-2.12,3.44),(x,0,4.2),.072)
        obj=add(door,k+'-stairs','宿舍落地连接',p,rot,'U053 P475 MAP')
        obj['steps']=stairs;obj['connected_ids']=','.join(l['buildings'])
 for u,v in zip(l['shape'][0]['ring'],l['shape'][0]['ring'][1:]+l['shape'][0]['ring'][:1]):
    q.line(u,v,z,.16,.25,'Ivory')
 add(q,k,'宿舍落地连接',(0,0),0,'U053 MAP')['connected_ids']=','.join(l['buildings'])
# Pull the oversized dining hall east facade back, leaving the west wall and portal fixed.
new=B['W862959377'];ob=next(o for o in S.objects if o.get('id')==new['id'])
a=-5.579;p=new['centre'];axis=Vector((cos(radians(a)),sin(radians(a)),0))
for v in ob.data.vertices:
 pt=ob.matrix_world@v.co
 x=axis.dot(pt-Vector((*p,0)))
 pt-=axis*max(0,(x+34.85)/69.7)*6.35
 v.co=ob.matrix_world.inverted()@pt
ob.data.update();ob['east_inset_est_m']=6.35;ob['west_recheck']='U053 MAP P207 P209'
p=F['NEW']['origin_xy']
sign('SIG-NEW','恒好餐厅',p,a,0,-4.12,4.94,1.70,'P207','Red')
q=Kit();q.box(0,-3.98,4.34,9,.22,1.3,'Ivory')
add(q,'NAME-NEW','楼名与街区字牌',p,a,'P207')
p=(-972.5182,54.2119);a=-5.227
q=Kit();q.box(15,-24.74,13.42,19,.52,2.68,'Ivory');q.box(15,-25.05,13.3,19,.18,.27,'Blue')
q.box(12,-24.43,7.9,27,.31,2.2,'Ivory')
add(q,'NAME-OLD','楼名与街区字牌',p,a,'P206')
sign('SIG-OLD','军歌餐饮·三楼',p,a,15,-25.08,14.8,1.97,'P206','Red')
sign('SIG-OLD-S','西苑食堂',p,a,12,-24.64,9.03,1.74,'P206',spacing=3.8)
# Container retail faces a small forecourt off Xiangzhang Road.
cc=(-837,-190);a=29.3
shop('CC-N',frame(cc,a,0,7),a,22,5.6,4.42,4,'P503 MAP')
shop('CC-W',frame(cc,a,-9,-3),a+90,18.1,5.2,4.43,4,'P503 MAP')
shop('CC-S',frame(cc,a,-1,-13),a+180,14,5.38,4.39,3,'P503 MAP')
shop('CC-K',frame(cc,a,10,30),a+90,24,5.2,4.42,4,'MAP')
q=Kit();q.box(-1,9.6,4.6,12,5.4,2.15,'Amber')
for x in range(-6,5):q.box(x,6.81,4.65,.055,.14,2,'Bronze')
for x in (-4,4):
 q.box(x,-1,.05,2.3,1.6,.56,'Bronze')
 q.round(x,-1,.61,.71,.7,'Hedge',.43,n=9)
q.box(0,-1,.27,6,1.2,.18,'Stone')
add(q,'CC-SQUARE','商业街区',cc,a,'P503')
sign('SIG-CC','信大藕遇  文创街区',cc,a,-1,6.65,5.69,.94,'P503','Ivory')
sign('SIG-CC2','购好超市',cc,a,2.75,6.36,3.78,1.1,'P503','Ivory')
sign('SIG-CC3','秋夫汉堡',cc,a,8.25,6.36,3.78,1.0,'P503','Ivory')
# South end of Linjiang: staggered east return, projecting glazed hall and planted roof.
p=B['W1245445293']['centre'];a=29.872
q=Kit()
q.box(3.4,-78,-.12,7.8,23.6,24.12,'Ivory')
q.box(4.6,-58.1,-.12,9.99,21.4,4.44,'Stone')
q.box(-6,-93,-.12,27,6.8,.47,'Stone')
for j in range(3):q.box(-6,-96.72-.34*j,-.12,25,.34,.47-j*.11,'Stone')
for j in range(11):
 x=-18.05+2.4*j
 q.box(x,-89.94,.36,.42,.76,23.6,'Ivory')
 if j<10:
    for h in (4.45,8.42,12.42,16.42,20.44):
        q.box(x+1.2,-89.94,h,2.09,.28,2.98,'BlueGlass' if 8<h<17 else 'Glass')
        q.box(x+1.2,-90.1,h,.076,.14,3,'Frame')
q.box(-6,-90.32,8.09,25.6,.98,8.56,'BlueGlass')
for j in range(19):q.box(-18+j*1.34,-90.87,8.12,.09,.17,8.51,'Frame')
for z in (8.12,10.24,12.36,14.48,16.6):q.box(-6,-90.87,z,25.6,.17,.086,'Stone')
q.box(-6,-90.2,4.1,24,2.15,.43,'Stone')
q.screen(-6,-90.16,.35,19,3.8,10)
for x in (-16.8,-12,0,4.8):q.box(x,-90.87,.35,.61,.63,3.9,'Amber')
for y,d in [(-81.5,12),(-71.45,6.1)]:
 q.box(-6,y,24,24,d,.29,'Bronze')
 q.box(-6,y,24.29,17,d-2.4,.14,'Hedge')
for j in range(6):
 q.box(7.39,-77.8,4*j+.82,.24,17.5,2.4,'Glass')
 for i in range(8):q.box(7.59,-86+i*2.3,j*4,.25,.23,4,'Ivory')
add(q,'LIN-D','教学楼修正',p,a,'MAP P228 U053')['building_id']='W1245445293'
for k,title,x,y,z,size,src in [('BIN','滨江楼',0,-2.41,16.55,2.25,'P203'),('LAN','揽江楼',-7.1,-1.23,8.6,1.85,'P460'),('LIN','临江楼',0,-.69,8.5,1.94,'P228')]:
 f=F[k];p=f['origin_xy'];a=f['heading_deg']
 if k=='LIN':
    q=Kit();q.box(0,-.34,7.4,10.8,.62,2.28,'Stone')
    add(q,'NAME-LIN','楼名与街区字牌',p,a,src)
 if k=='LAN':
    q=Kit();q.box(0,-.59,5.37,11,.28,.79,'Stone')
    add(q,'NAME-LAN','楼名与街区字牌',p,a,src)
    sign('SIG-LAN2','教师教育学院',p,a,0,-.81,5.76,.67,src,spacing=1.68)
 sign('SIG-'+k,title,p,a,x,y,z,size,src,vertical=k=='LAN',spacing=1.85 if k!='LAN' else 1)
save(A/'signs.json',signs)
# Segment the actual perimeter only. The lake and inter-campus routes remain open.
env=read(R/'v03/data/environment.json')
edge=env['areas']['Campus93553391']
# At the west bend the OSM perimeter cuts the carriageway. Follow its exterior verge.
wall=[[-648.558,305.636],*edge[-3:],*edge[:6],[-1012,-127],[-1001,-159],[-987.5,-182],[-960,-231],*edge[7:12],[-566,-548.4]]
save(L/'wall.json',wall)
S['notice']='V0.5.3 West | 2024–25 · 形态与尺寸估算 | © OpenStreetMap contributors ODbL'
project(L/'structure.json')
store('structure.blend')
