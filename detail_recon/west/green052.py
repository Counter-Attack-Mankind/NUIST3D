"""Offline candidate extraction from public plan screenshots. Local use only."""
from trace052 import *
import json
from PIL import Image,ImageFilter
from shapely import prepare as index,contains_xy
def warp(anchors):
 a,b=zip(*anchors)
 m=np.linalg.lstsq(np.c_[a,np.ones(len(a))],b,rcond=None)[0]
 return dict(matrix=m.tolist(),anchors=anchors,rms_m=float(np.linalg.norm(np.c_[a,np.ones(len(a))]@m-b)/len(a)**.5))
sport=warp([((704,598),fs['SPORT-1057165400']['origin_xy']),((804,884),fs['SPORT-1245982406']['origin_xy']),((1173,569),fs['SPORT-682188471']['origin_xy']),((512,419),dorm[1]['centre']),((1201,211),dorm[8]['centre']),((1250,1194),B[54]['centre'])])
academic=warp([((612,435),B[75]['centre']),((767,719),B[5]['centre']),((893,337),B[54]['centre']),((1159,843),fs['SOUTH']['origin_xy']),((1144,249),B[82]['centre']),((438,350),[-868.566,-383.071])])
def extract():
 hits=[]
 for name,rect,transform in [('dorm',(460,44,2160,1370),None),('sport',(275,328,1470,1110),sport),('academic',(310,50,1370,1110),academic)]:
    rgb=np.array(Image.open(L/(name+'.png')).convert('RGB'),dtype='float32')
    r,g,b=rgb.transpose(2,0,1)
    mask=(g-r>6)&(g-b>20)&(g>53)&(g<167)&(r>29)
    # Rank crown-sized windows by local contrast and green coverage. Exclude flat tints.
    def blur(v,n):return np.asarray(Image.fromarray(np.uint8(v)).filter(ImageFilter.BoxBlur(n)),float)
    score=blur(mask*245,8)*np.minimum(1,blur(abs(g-blur(g,3)),9)/9)
    x0,y0,x1,y1=rect
    for y in range(y0,y1,14):
        for x in range(x0,x1,14):
            tile=score[y:y+14,x:x+14]
            j,i=np.unravel_index(np.argmax(tile),tile.shape);v=tile[j,i]
            if v<86:continue
            pt=(int(x+i),int(y+j))
            p=world((pt[0]-610,pt[1]-85)) if name=='dorm' else world(pt,transform)
            if name=='dorm' and p[1]<-116 or name=='sport'and not -317<=p[1]<-116 or name=='academic' and p[1]>=-317:continue
            hits.append([round(v,1),name,pt,p])
 # Store a compact list of observations, no image pixels.
 (D/'crowns.json').write_text(json.dumps(dict(source='MAP max plan',sport=sport,academic=academic,dorm_offset=[610,85],hits=sorted(hits,reverse=True)),separators=(',',':')),encoding='utf8')
def grow():
 rng=random.Random(521)
 walk=union_all([lanes.buffer(2.62),paths.buffer(.42),plazas.buffer(.9)])
 barriers=union_all([poly(l['shape'])for l in links]+[blocks,lake,sports,box(-920,80,-862,120),box(-652,-582,-596,-533),box(-780,296,-753,324),box(-994,10,-947,34)])
 safe=border.buffer(-1).difference(union_all([walk,barriers.buffer(2.65)]))
 walls=union_all([blocks,*[poly(l["shape"])for l in links]])
 index(safe)
 trees=[];beds=[];occupied={}
 def add(p,r,src):
    x,y=p
    if not contains_xy(safe,x,y):return
    if Point(p).distance(walls)<1.28*r+.32:return
    cell=int(x//10),int(y//10)
    for i in (-1,0,1):
        for j in (-1,0,1):
            if any(math.dist(p,t)<.91*(r+d)+.66 for t,d in occupied.get((cell[0]+i,cell[1]+j),[])):return
    occupied.setdefault(cell,[]).append((p,r))
    kind=rng.randrange(6)
    trees.append(dict(id='T%04d'%len(trees),xy=p,r=round(r,2),h=round(r*1.52+rng.uniform(2.8,4),2),variant=kind,yaw=rng.randrange(360),source=src))
 # P209, P475 and the plan show tree rows along these corridors.
 for rid in ('R971606043_0','R682188149_0','R682188164_0','R971606036_0','R682188144_0','R971602093_0','R682188173_0','R1114843843_0'):
    line=next(LineString(r['line'])for r in R if r['id']==rid)
    for sign in (-1,1):
        t=rng.uniform(4,11)
        while t<line.length:
            x,y=line.interpolate(t).coords[0];u,v=line.interpolate(t-1).coords[0]
            off=sign*rng.uniform(5.6,7.4)
            add([round(x+(y-v)*off,2),round(y-(x-u)*off,2)],rng.uniform(1.96,3.46),rid)
            t+=rng.uniform(8,13)
 for score,name,px,p in read(D/'crowns.json')['hits']:
    add([round(x+rng.uniform(-1.25,1.25),2)for x in p],min(4.65,1.63+score/112+rng.uniform(-.57,.82)),[name,px])
 # Linear shrubs and lawn islands, clipped at walkways and building returns.
 free=border.buffer(-1).difference(union_all([barriers.buffer(.7),walk.buffer(.12)]))
 for i,(a,b,w)in enumerate([
 ((-842,17),(-787,25),3),((-836,-27),(-782,-18),3.4),((-766,-12),(-697,-5),3),
 ((-761,30),(-701,36),2.8),((-913,-36),(-876,-32),2.4),((-985,-84),(-942,-79),2.6),
 ((-913,152),(-861,150),3),((-834,211),(-786,207),3.1),((-835,253),(-786,249),2.3),
 ((-760,247),(-698,243),3),((-960,221),(-880,213),2.6),((-972,180),(-881,172),2.9),
 ((-993,102),(-994,162),3.1),((-920,63),(-873,63),7),((-819,-136),(-765,-294),4.6),
 ((-947,-228),(-865,-369),4.8),((-784,-379),(-773,-399),3.6),((-712,-415),(-680,-397),4),
 ((-756,-573),(-714,-547),3.4),((-677,-308),(-641,-377),4),((-754,-540),(-719,-502),3.3),
 ((-760,294),(-707,288),3.4),((-1009,105),(-995,202),3.2),((-935,269),(-870,263),2.5)]):
    spine=LineString([a,b])
    for key,width in [('turf',w),('hedge',min(1.13,w*.36))]:
        g=clean(spine.buffer(width/2,quad_segs=3).intersection(free))
        for j,part in enumerate(get_parts(g)):
            if part.area>2:beds.append(dict(id=f'{key}-{i}-{j}',kind=key,shape=patches(part),height=.023 if key=='turf'else round(rng.uniform(.47,.91),2)))
 # P510 shows crown clusters along the west wall of the garden annex.
 for x,y,r in [(-838,145,2.9),(-837.6,151,3.35),(-835,158,3.4),(-829,161,3),(-821,162,3.3),(-810,160,3.7),(-802,157.7,2.9)]:
    trees.append(dict(id='T%04d'%len(trees),xy=[x,y],r=r,h=round(r*2.87,2),variant=rng.choice([0,1,3,5]),yaw=rng.randrange(360),source='P510'))
 # Expose grass only on land. Leave the existing west square, manual garden and sports surfaces visible.
 terrain=union_all([Polygon(p['outer'],p['holes']) for p in E['terrain']['Campus93553391']])
 substrate=clean(terrain.intersection(border).difference(union_all([sports,Polygon(E['areas']['West plaza']),lake])))
 save_json(D/'lawns.json',dict(source='MAP + V03 campus terrain',top=-.024,status='estimated',parts=pavement(substrate)))
 save_json(D/'vegetation.json',dict(source='MAP P475 P510 P209 P205',status='estimated',boundary=patches(border),trees=trees,beds=beds))
 print('trees',len(trees),'beds',len(beds))
if __name__=='__main__':
 if '--extract'in sys.argv:extract()
 grow()
