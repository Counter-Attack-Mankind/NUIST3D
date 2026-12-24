"""Plan the west-only delta in the inherited local east/north frame."""
import math,sys
from pathlib import Path
from shapely import Polygon,LineString,Point,union_all,get_parts,set_precision
from shapely.ops import nearest_points
import audit
from audit import ROOT,HERE,read
sys.path.insert(0,str(HERE.parent))
from pipeline import save_json
V=ROOT/'v03/data'
OUT=HERE/'data'
B=read(V/'buildings.json')
E=read(V/'environment.json')
R=read(V/'roads.json')
evidence=read(HERE/'evidence.json')
def xy(p,a,x,y):
 c,s=math.cos(math.radians(a)),math.sin(math.radians(a))
 return [p[0]+x*c-y*s,p[1]+y*c+x*s]
def patches(g):
 def coords(r):return [list(p) for p in list(r.coords)[:-1]]
 return [dict(ring=coords(p.exterior),holes=[coords(h) for h in p.interiors]) for p in get_parts(g) if p.geom_type=='Polygon' and p.area>.025]
def angle(b):return (b['angle_deg']+45)%90-45
def outline(b):return Polygon(b['footprint'],b['holes'])
def make():
 audit.main()
 inv=read(HERE.parent/'local/west/audit.json')
 ids={b['id'] for g in inv['groups'].values() for b in g}
 assert len(ids)==28 and len(inv['groups']['W2'])==21
 roads={r['id']:LineString(r['line']) for r in R if r['id'] in {i['id'] for i in inv['roads']}}
 widths={r['id']:r['width_m'] for r in R}
 surface=union_all([l.buffer(widths[k]/2,cap_style='flat',join_style='mitre')for k,l in roads.items()])
 blocks=union_all([outline(b) for b in B if b['active']])
 sports=union_all([Polygon(s['ring']) for s in E['sports']])
 feats=[];walks=[];profiles=[];entries=[];cuts={}
 def add(uid,title,group,typ,p,a,ref,z=.035,**kw):
    feats.append(dict(id=uid,label=title,group=group,type=typ,enabled=True,status='estimated',sources=ref.split(),origin_xy=p,heading_deg=a,z0=z,measurement_method='2025 OSM 平面与全景比例估读，非实测',**kw))
 def patch(uid,title,group,g,ref,top=.065,base=-.06,**kw):
    aa=patches(set_precision(g,.005).simplify(.007))
    if aa:add(uid,title,group,'patch',list(g.centroid.coords[0]),0,ref,base,parts=aa,z1=top,**kw)
 # Entrance centre, orientation, width, count, run, rise, landing and approach.
 # X is facade tangent, +Y points inside. Offsets are building-local.
 specs=[
 (75,'YUE','P204 WALK25',26,0,90,17.2,6,.38,.145,2.8,'R682188164_0'),
 (5,'LAN','P460 LAN25',-1,-59,0,12.4,14,.345,.15,2.7,'R682188156_0'),
 (54,'BIN','P203 WALK25',0,-22.45,0,18,9,.42,.145,2.35,'R971602089_0'),
 (82,'LIN','P228 LIN25',8,70.23,180,9.6,0,0,0,2.4,'R971606036_0'),
 (55,'NEW','P207 VISIT25 FOODNEW24',3,-23,0,11,0,0,0,3,'R971606043_0'),
 (81,'OLD','P206 FOODOLD24',31.8,-10,90,6,0,0,0,2.2,'R971602091_0')]
 for i,k,ref,x,y,extra,w,n,d,h,land,road in specs:
    b=B[i];a=angle(b);p=xy(b['centre'],a,x,y);a+=extra;group='W1' if i in (75,5,54,82) else 'W3'
    def at(x,y):return xy(p,a,x,y)
    approach=at(0,-land-n*d)
    dest=list(nearest_points(Point(approach),roads[road])[1].coords[0])
    if k=='BIN':dest=list(roads[road].interpolate(.37,normalized=True).coords[0])
    path=LineString([approach,dest])
    z=.07
    top=z+n*h
    if n:add(k+'-S',b['name']+'台阶',group,'stairs',approach,a,ref,z,width_m=w,count=n,tread_m=d,riser_m=h)
    add(k+'-P',b['name']+'平台',group,'platform',at(0,-land),a,ref,top,width_m=w,depth_m=land+.12,thickness_m=top+.08)
    add(k,b['name']+'入口构件',group,'entrance',p,a,ref,z,building_id=b['id'],landing=land,width=w,run=n*d,rise=n*h)
    if k in ('BIN','YUE'):
        # Open the existing shell over the documented recess only.
        depth=17 if k=='YUE' else 11
        half=7.6 if k=='YUE' else 9.25
        rect=[at(X,Y)for X,Y in [(-half,-1),(half,-1),(half,depth),(-half,depth)]]
        g=outline(b).difference(Polygon(rect))
        cuts[b['id']]=dict(lower=patches(g),height=8.1 if k=='YUE' else 15.6,half=half,depth=depth)
    apron=path.buffer(w/2,cap_style='square').intersection(Polygon([at(-w,-land-n*d),at(w,-land-n*d),at(w,-70),at(-w,-70)]))
    if k=='BIN':
        apron=union_all([apron,Polygon([at(-18,-6.13),at(18,-6.13),at(18,-23),at(-18,-23)])])
    if k=='NEW':apron=Polygon([at(-20,-3),at(20,-3),at(20,-29),at(-20,-29)])
    if k=='OLD':apron=union_all([apron,Polygon([at(-14,-2.2),at(18,-2.2),at(18,-8),at(-14,-8)])])
    apron=apron.difference(blocks).difference(surface.buffer(-.18))
    apron=union_all([v for v in get_parts(apron) if v.distance(Point(approach))<.2])
    patch(k+'-A',b['name']+'入口铺地',group,apron,ref,.07)
    walks.append(apron)
    entries.append(dict(id=k,building_id=b['id'],road=road,door=p,foot=approach,junction=dest,run=n*d,rise=n*h,top=top,levels=[round(z+j*h,4)for j in range(n+1)],status='estimated'))
 # The exterior stair on P206 runs parallel to the south elevation.
 b=B[81];a=angle(b);p=xy(b['centre'],a,14,-26.4)
 add('OLD-EXT','老食堂外楼梯','W3','stairs',p,a+90,'P206',.07,width_m=2.6,count=24,riser_m=.166,tread_m=.31)
 add('OLD-COVER','外梯斜罩棚和栏杆','W3','cover',p,a+90,'P206',.07)
 patch('OLD-S','老食堂楼前硬地','W3',Polygon([xy(b['centre'],a,x,y) for x,y in [(-24,-24),(32,-24),(33,-43),(-24,-43)]]).difference(blocks).difference(surface).difference(walks[-1]), 'P206',.07)
 walks.append(union_all([Polygon(g['ring'],g['holes'])for g in feats[-1]['parts']]))
 add('SERVICE','服务楼门面分格','W3','service',[-893.02,93.46],-3.53,'P209 VISIT25')
 # Dorms retain their original envelopes. Stairs and precise doorways remain unknown.
 bynum={}
 for rec in inv['groups']['W2']:
    b=next(b for b in B if b['id']==rec['id'])
    num=int(b['name'][2:-1]);bynum[num]=b
    side=1 if num in (1,2,3,4,5,6,7,11,12,15,16,17,19) else -1
    add('WY%02d'%num,b['name']+'窗带与端墙', 'W2','dorm',b['centre'],angle(b),'P510 P475 NUIST-2024-GUIDE',-.08,
        building_id=b['id'],outline=b['footprint'],side=side,levels=b['levels_est'],height=b['height_m'],number=num)
 for j,row in enumerate([[1,2],[3,4,19],[5,6,7],[8,9,10],[11],[12,15,16],[13,14,18],[17,20,21]]):
    for num in row:
        b=bynum[num];p=b['centre'];a=angle(b);half=b['length_m']*.46
        y=-(b['width_m']/2+2.4)
        ends=[xy(p,a,s*half,y)for s in (-1,1)]
        # Only extend visible parallel hardstand strips to a nearby lane, no invented doors.
        line=LineString(ends)
        targets=sorted((Point(t).distance(g),k,t)for t in ends for k,g in roads.items())
        for dist,key,t in targets:
            if dist>44:break
            q=nearest_points(Point(t),roads[key])[1]
            link=LineString([t,q])
            if num==20:link=LineString([t,(-984,183),q])
            if not blocks.intersects(link.buffer(1.1)) and not sports.intersects(link.buffer(1.32)):
                line=union_all([line,link])
                break
        g=line.buffer(1.32,cap_style='flat').difference(union_all([surface.buffer(-.1),blocks.buffer(.08),sports]))
        walks.append(g)
        patch('COURT%02d'%num,b['name']+'楼侧铺地','W2',g,'P510 P475 SPORTMAP',.058)
 for s in E['sports']:
    if s['id'] in ('682188471','1245982405','1245982406','1057165400'):
        add('SPORT-'+s['id'],s['name'],'W4','sports',[sum(v)/len(s['ring'])for v in zip(*s['ring'])],0,'P205 SPORTMAP SPORT22',.05,site=s)
 for key,name in [('1316148870','文园园路')]:
    g=Polygon(next(s['ring']for s in E['sports']if s['id']==key))
    add('GARDEN',name+'收边','W4','garden',list(g.centroid.coords[0]),-4.14,'P510 SPORTMAP')
 # Verified route corridors only. Avoid roads beyond the west shore.
 paths={'R682188149_0':'香樟路候选段','R971606043_0':'正气路食堂段','R682188164_0':'揽江楼东路','R971606036_0':'万象桥西引道','R971602090_0':'宿舍北段','R971602091_0':'食堂东路','R971602092_0':'老食堂南路','R682188165_0':'文园南侧路','R1114843843_0':'北门路','R682188144_0':'滨江楼东路','R682188156_0':'南门路','R971602093_0':'西围墙路'}
 from shapely.geometry import box
 keep=box(-1040,-600,-590,327)
 gate=LineString([xy([-622.776,-561.023],29.3,0,-16),(-622.776,-561.023),(-642.11,-533.948)]).buffer(12,cap_style='flat').difference(surface.buffer(-.15)).difference(blocks)
 gate=union_all([g for g in get_parts(gate) if g.distance(Point(-622.776,-561.023))<.1])
 patch('GATE-S','南门入口铺装','W5',gate,'P201 ENTRY25',.1)
 walks.append(gate)
 reserve=union_all([blocks.buffer(.42),sports,Polygon(E['areas']['Lake']),*walks,box(-920,81,-864,98)])
 laid=[]
 for key,label in paths.items():
    line=roads[key].intersection(keep)
    if line.is_empty:continue
    ref='ENTRY25 ROUTE21 P209 P461' if key!='R682188144_0' else 'P228 ENTRY25'
    w=widths[key]/2
    others=union_all([g.buffer(widths[k]/2+1.45)for k,g in roads.items() if k!=key])
    safe=line.buffer(w+1.85,cap_style='flat').difference(surface.buffer(-.055)).difference(others).difference(reserve)
    if laid:safe=safe.difference(union_all(laid))
    laid.append(safe)
    patch('PATH-'+key,label+'侧铺装','W5',safe,ref,.094,road=key)
    curb=line.buffer(w+.165,cap_style='flat').difference(line.buffer(w-.01)).intersection(safe)
    patch('KERB-'+key,label+'路缘','W5',curb,ref,.155,.081,road=key)
    profiles.append(dict(id=key,name=label,width_est_m=widths[key],surface_z=.018+widths[key]*.002+next(i for i,r in enumerate(R) if r['id']==key)*.00014,walk_z=.094,curb_z=.155,units='m'))
 for n,a,p,src in [('南',29.3,[-622.776,-561.023],'P201 ENTRY25'),('北',0,[-767.55,312.85],'P461 ENTRY25')]:
    add('SOUTH' if n=='南' else 'NORTH','西苑'+n+'门','W5','gate',p,a,src,.045)
 # Grounded, low curb transitions on the entrance approaches.
 for key in ('NEW','OLD','LIN'):
    f=next(v for v in feats if v['id']==key)
    end=next(r for r in entries if r['id']==key)
    u,v=end['junction'],end['foot']
    az=math.degrees(math.atan2(u[0]-v[0],v[1]-u[1]))
    z=next(r['surface_z'] for r in profiles if r['id']==end['road'])
    add('DROP-'+key,'入口路面顺接','W5','ramp',xy(u,az,0,2.25),az,f['sources'][0],z+.002,width_m=3.6,length_m=1.05,z1=.071,thickness_m=.09)
    # Cut out the projected slope so the approach does not mask it.
    opening=Polygon([xy(u,az,x,y)for x,y in [(-1.8,2.24),(1.8,2.24),(1.8,3.3),(-1.8,3.3)]])
    f=next(v for v in feats if v['id']==key+'-A')
    f['parts']=patches(union_all([Polygon(g['ring'],g['holes']) for g in f['parts']]).difference(opening))
 for r in entries:
    assert abs(r['levels'][-1]-r['top'])<.0001
 valid={s['id']for s in evidence['sources']+read(HERE.parent/'sources.json')['sources']}
 assert all(set(f['sources'])<=valid for f in feats)
 save_json(OUT/'features.json',dict(features=feats,cuts=cuts))
 save_json(OUT/'levels.json',dict(datum='V0.4 local metres, estimated',entries=entries,roads=profiles))
 print('features',len(feats))
if __name__=='__main__':make()
