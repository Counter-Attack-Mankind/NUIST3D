"""Two reference timelines. Store camera estimates, never images, faces, sound or pixel data."""
from pathlib import Path
import json,csv
import numpy as np
b=Path('.work/dual')
dest=Path('data/reconstruction/dual')
def read(name):return json.loads((b/(name+'.json')).read_bytes())
def byframe(name):return {int(k)/30:np.array(v)for k,v in read(name).items()}
def keyed(name):return {int(k[1:]):np.array(v)for k,v in read(name).items()if k[0]=='a'and k[1:].isdigit()}
def wrap(x):return (x+180)%360-180
def sample(d,t):
    times=np.array(sorted(d))
    j=np.searchsorted(times,t)
    if j==0:return d[times[0]].copy()
    if j==len(times):return d[times[-1]].copy()
    a,c=times[j-1:j+1];p=d[a];delta=d[c]-p
    delta[3:6]=wrap(delta[3:6])
    return p+delta*((t-a)/(c-a))
def montage(t):
    return next((name for last,name in [(1154,'湖岸倒影'),(1158,'红色球场'),(1160,'长望塔远景'),(1164,'林荫大道'),(1166,'藕舫园东路'),(1170,'球场'),(1176,'夜间队列'),(1179,'学科楼夜景'),(1186,'篮球场'),(1188,'迎新横幅'),(1192,'路边近景'),(1196,'逸夫楼与田径场'),(1201,'临江楼夕照'),(1204,'墙面藤蔓'),(1207,'球场夕照'),(1210,'树列与长椅')]if t<=last),'竖幅照片')
aerial=[(6,'gt','东大门'),(21,'pan','东苑宿舍和三苑全景'),(26,'lake','天鹅湖'),(31,'gym','体育馆正门'),(41,'gym','体育馆上空'),(51,'reading','雷丁学院'),(78,'met','气象楼'),(96,'wen','文德楼'),(106,'sx','尚贤楼'),(120,'of','藕舫楼'),(135,'cw','长望塔'),(142,'lib','图书馆'),(153,'ac','学科楼'),(166,'js','见山园'),(179,'pool','水雲方'),(191,'tech','临江楼'),(203,'yue','阅江楼'),(210,'lan','揽江楼')]
walk=[(52,'沁园北侧人行道'),(62,'汀步和路牌'),(89,'有町与锦和美食广场'),(190,'便利店内'),(219,'藕舫园东路'),(272,'北辰楼侧门'),(289,'藕舫园北门'),(313,'长望楼北路'),(350,'长望楼至教工餐厅'),(409,'风云赛场北侧及人才公寓'),(472,'图书馆与学科楼北路'),(488,'学科楼西侧桥'),(516,'气象观测基地'),(526,'天鹅湖北桥'),(565,'文园北路'),(603,'文园食堂与服务楼'),(661,'文园宿舍区'),(689,'文园南路'),(747,'西苑商业街与运动场'),(779,'阅江楼前路'),(807,'湖滨南桥'),(844,'天鹅湖南岸'),(884,'中苑看台背面'),(918,'水雲方前庭'),(958,'游泳馆玻璃幕墙'),(983,'实验楼'),(1048,'中苑田径场西路'),(1090,'逸夫楼南路'),(1117,'沁园西路'),(1150,'中苑田径场')]
sources={n:byframe(n+'-keyframes') for _,n,_ in aerial if n not in ('pool','js')}
sources.update(js={k:v for k,v in keyed('jsviews').items()if 154<=k<=166},pool={k:v for k,v in keyed('court-views').items()if 167<=k<=179})
# Do not blend across the gym cut.
sources['front']={k:v for k,v in sources['gym'].items()if k<=31.05}
sources['gym']={k:v for k,v in sources['gym'].items()if k>31.05}
w={}
for tag in ['store','bc','cw','ride']:w.update(byframe(tag+'-walk'))
# Last few steps into the recessed storefront are estimated from the threshold.
def turn(a):return np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
door=np.array([-144.60204506,-49.74810944])+turn(np.deg2rad(-82.198))@np.array([19.53,95.2])
for k,y in [(86,-1.97),(87,-.93),(88,.096),(89,1.193)]:
    w[k]=np.r_[door+turn(np.deg2rad(-134.398))@np.array([3.765,y]),1.792,134.398,-3.168,0,67.315]
w[958]=w[951].copy()
# At the swimming pool the actor looks through the glass. Stay outside and interpolate only within each shot.
segments=[(0,89),(191,958),(959,1150)]
sub={a:{k:v for k,v in w.items()if a<=k<=c}for a,c in segments}
def point(clip,t):
    if clip=='a':
        if t in (0,211):return None,'黑场','—',''
        until,n,name=next(row for row in aerial if t<=row[0])
        if t<=31 and n=='gym':n='front'
        return sources[n],name,'C',n
    if t>1150:return None,montage(t),'D',''
    name=next(n for last,n in walk if t<=last)
    if 90<=t<=190:return None,name,'D',''
    a=next(k for k,c in segments if k<=t<=c)
    return sub[a],name,'D'if 86<=t<=89 or 350<t<477 or 545<=t<=750 or 952<=t<=958 else 'C','w'+str(a)
def web(p):
    x,y,z,yaw,pitch,roll,fov=p
    return np.round([x,z,-y,-np.deg2rad(wrap(yaw)),np.deg2rad(pitch),np.deg2rad(wrap(roll)),fov],5).tolist()
# First sample of the incoming shot (fifths of a second). Dissolves are cut
# at the midpoint, including the two very different heights above the radar.
changes={6:4,21:3,26:2,31:1,41:1,51:3,72:4,78:5,96:2,106:1,120:2,135:2,142:5,153:5,166:1,179:1,191:5,203:1}
def write():
    # Ease the camera around the signpost, lakeside lamp and support stakes. Blender metres.
    corrections={}
    for start,dx,dy in [(31,.02,-.13),(781,.27,-.45),(1108,.24,0)]:
        for j,k in enumerate([.25,.75,1,1,.75,.25]):
            corrections['w'+str(start+j-2)]=[dx*k,dy*k,0]
    with (dest/'seconds.csv').open('w',encoding='utf-8-sig',newline='')as f:
        rows=csv.writer(f);rows.writerow(['片段','秒','位置或内容','机位可信度','镜头段','x_m','y_m','z_m','方位角_deg','仰角_deg','滚转_deg','垂直视场角_deg','备注'])
        for clip,duration in [('a',212),('w',1211)]:
            track=[]
            for t in range(duration):
                key=clip+str(t)
                src,name,grade,seg=point(clip,t)
                if not src:
                    rows.writerow([clip,t,name,grade,'',*['']*7,'不生成漫游机位'])
                    continue
                next_src,_,_,next_seg=point(clip,t+1)
                end=next_seg!=seg or (clip=='a' and t==72)
                cut_at=changes.get(t,5) if clip=='a' else 3 if t==958 else 5
                poses=[]
                for j in range(5):
                    shift=np.array(corrections.get(key,[0,0,0]))
                    delta=np.array(corrections.get(clip+str(t+1),[0,0,0]))
                    active=next_src if end and next_src and j>=cut_at else src
                    p=sample(active,t+j*.2 if not end or next_src else t)
                    # Initial lift at Reading is too close to the road for the drone sphere.
                    if key=='a41' and j:p[2]=max(p[2],-9.451)
                    p[:3]+=shift if end else shift+(delta-shift)*j*.2
                    if j==0:rows.writerow([clip,t,name,grade,seg,*p.round(5),'调整净空' if key in corrections else '镜头末' if end else ''])
                    poses.append(web(p))
                entry=dict(id=key,name=name+' '+str(t)+' 秒',pose=poses[0],between=poses[1:],cut=end)
                if end:entry['cutAt']=cut_at
                track.append(entry)
            print(clip,len(track))
            (dest/(clip+'.json')).write_text(json.dumps(track,ensure_ascii=False,separators=(',',':')),encoding='utf8')
if __name__=='__main__':write()

