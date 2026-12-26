"""Build a local, offline review page. Originals and decisions stay outside Git."""
from pathlib import Path
from urllib.parse import quote
import hashlib, json, shutil

ROOT=Path(__file__).resolve().parents[1]
base=ROOT/'references/校园实景'
catalog=json.loads((ROOT/'references/review-catalog.json').read_bytes())
areas=['00_待定位','东苑/01_气象楼南入口与前庭','东苑/02_文德楼与银杏友谊林',
       '东苑/03_群英河与聚贤桥','东苑/04_晖园与硕园','东苑/05_厚善园与北门',
       '东苑/06_信大藕遇商业街','东苑/07_气象楼至文德楼沿途','中苑/01_图书馆南广场',
       '中苑/02_风云赛场','西苑/01_文园','跨区/01_文达与文畅地下通道']
areas.extend(sorted({s['area'] for s in catalog['sources']}-set(areas)))
for area in areas:
    for name in ['个人原片','公开参考','测量与记忆','模型对照']:
        (base/area/name).mkdir(parents=True,exist_ok=True)
pano='https://map.nuist.edu.cn/qj/nxd{}/index.html'
sources=[
(1,'pilot/local/metfront.png','气象楼南入口',pano.format(115),'日期未知，辨认台阶、铺地、球墩和花池','met'),
(1,'v04/local/499.png','涂长望像与前庭',pano.format(379),'日期未知，辨认像座、种植边界和前庭关系',''),
(1,'.work/library/spring.gif','春景与雷达球','https://www.nuist.edu.cn/info/1171/63015.htm','2025-05-07 发布，仅供季相及远景参考',''),
(2,'pilot/local/wenfront.png','文德楼东入口',pano.format(82),'日期未知，核对台阶宽度、平台和树位','wen'),
(3,'v04/local/496.png','聚贤桥桥顶',pano.format(419),'日期未知，核对石栏和桥面铺装','summit'),
(3,'v04/local/500.png','沿河慢行道',pano.format(378),'日期未知，核对红色路面、侧石和岸栏，岸别待核','westTrail')]
videos=[
(1,'详拍大学校园·第115集：南京信息工程大学（上），气象学名校','BV13u4y1A7BL','杨荣清202312','2023-11-29',
 '抽看 00:12–00:57。00:20–24 树列与停车，00:27 正立面，00:30 球罩，00:33–36 雕像铺地，00:38–39 楼侧，00:42 路口方向，00:45–48 文德楼题名与宽阶。中间有剪辑，不能连成步行轨迹。',[20,27,33,38,42,45,48],[2,7]),
(0,'秋意渐浓！南信大开启“秋日调色盘”，一起来解锁校园限定浪漫','BV1uHyMBjEKo','南京信息工程大学','2025-11-21',
 '00:10、00:13–14 地面秋色和停车，位置待核。00:15–18 气象楼轴线航拍，有季相切换。00:19–22 另一树列，不能认作友谊林。',[10,13,15,18,21],[1]),
(0,'【南信大校园vlog】跟随主包看看从学校宿舍走到健身房需要多久！','BV1dnkSBgEXg','南信大电子通信考研','2025-11-09',
 '抽看 00:02–03:14。00:08–18 宿舍外停车，00:25–50 沿街店铺，01:06–22 车行道、斑马线与扶手，01:30 停车，01:54 岗亭。苑区别待核，不归东苑。',[8,25,41,66,82,90,114],[]),
(0,'南京信息工程大学（Nanjing University of Information Science and Technology），简称“南信大”，位于江苏','BV1tD4y157CA','苏柏亚黑康','2022-12-31',
 '00:07 东大门校名石及柱群，00:17 夜景航拍、00:22 林荫道属于其他机位。仅参考校门，不作北门证据。',[7,17,22],[])]
def copy(src,to):
    if src.is_file() and not to.exists():shutil.copy2(src,to)
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def link(p):return quote(p.relative_to(base).as_posix())
items=[]
for i,src,title,url,note,view in sources:
    dest=base/areas[i]/'公开参考'/(title+Path(src).suffix)
    copy(ROOT/src,dest)
    if not dest.is_file():continue
    shot=base/areas[i]/'模型对照'/(title+'.jpg')
    if view:
        folder='river/final' if i==3 else 'flora/verified'
        copy(ROOT/'.work'/folder/(view+'.jpg'),shot)
    items.append(dict(area=areas[i],name=title,src=link(dest),key=digest(dest),url=url,note=note,
                      model=link(shot) if shot.exists() else ''))
    items[-1].update(kind='实景',publisher='南信大官网' if src.endswith('.gif') else '校园 GIS',grade='C')
    if src.endswith('.gif'):
        items[-1].update(published='2025-05-07',original='https://www.nuist.edu.cn/__local/C/B6/EE/FA87B3CDBDA942333C0AA268A11_248FA6F7_308241.gif')
for i,name,vid,publisher,published,note,times,related in videos:
    url='https://www.bilibili.com/video/'+vid+'/'
    dest=base/areas[i]/'公开参考'/(vid+'.url')
    if any(url in f.read_text('utf8',errors='replace') for f in dest.parent.glob('*.url')):
        dest=None
    if dest and not dest.exists():dest.write_text('[InternetShortcut]\nURL='+url+'\n',encoding='utf8')
    items.append(dict(area=areas[i],name=name,key=vid,url=url,note=note,kind='视频链接',
                      publisher=publisher,published=published,times=times,related=[areas[j] for j in related],grade='C'))
parents={}
for item in json.loads((ROOT/'references/east-sources.json').read_text('utf-8-sig'))+catalog['sources']:
    if 'parent' in item:
        parent=base/item['parent']
        if not parent.resolve().is_relative_to(base.resolve()):raise ValueError(parent)
        if parent.is_file():
            if parent not in parents:parents[parent]=digest(parent)
            if parents[parent]!=item['parentSHA256']:raise ValueError(parent)
            item['attachment']=link(parent)
    if 'file' in item:
        p=base/item['file']
        if not p.resolve().is_relative_to(base.resolve()):raise ValueError(p)
        if p.is_file():
            if digest(p)!=item['key']:raise ValueError(f'资料摘要改变，未替换审核页 {p}')
            item['attachment' if item['kind']=='工程' else 'src']=link(p)
        else:
            item['note']='本机缺少文件。'+item['note']
    items.append(item)
for item in items:
    item.setdefault('captured','')
    item.setdefault('published','')
    if item['area']==areas[1] and item['kind']=='实景':
        name=item['name']
        if name.startswith(('涂长望','雕像','后期对照')):
            item['topic']='前庭与雕像'
        elif name.startswith(('研学','春花','春景')):
            item['topic']='楼周道路与绿化'
        else:
            item['topic']='南入口与立面'
    item['rights']='本机研究，不随项目公开或用作贴图。地图另见署名和许可。'
for area in areas:
    for p in sorted((base/area/'个人原片').rglob('*')):
        if not p.is_file() or p.is_symlink() or not p.resolve().is_relative_to(base.resolve()):continue
        ext=p.suffix.lower()
        if ext not in {'.jpg','.jpeg','.png','.gif','.webp','.heic','.mp4','.mov','.webm'}:continue
        items.append(dict(area=area,name=p.name,key=digest(p),src=link(p),video=ext in {'.mp4','.mov','.webm'},
                          kind='个人原片',note='个人原片，拍摄日期与位置待确认'))
unique={}
for item in items:
    previous=unique.setdefault(item['key'],item)
    if previous is not item:
        previous.setdefault('duplicates',[]).append(item)
        if item['area']!=previous['area']:
            previous.setdefault('related',[]).append(item['area'])
items=list(unique.values())
glb=ROOT/'web/public/campus.glb'
current=glb.exists() and digest(glb)==catalog['glbHash']
for item in items:
    view=catalog['bindings'].get(item['key'])
    if not view:continue
    record=catalog['views'][view]
    shot=base/record['image']
    if not shot.is_file():continue
    if digest(shot)!=record['sha256']:raise ValueError(shot)
    item.update(viewId=view,objectId=record['objectId'],pose=record['pose'],glbHash=catalog['glbHash'],
                current=current,comparison=link(shot),fov=75)
    if 'before' in record and (base/record['before']).is_file():item['before']=link(base/record['before'])
    if current and 'live' in record:item['live']=record['live']
(base/'来源索引.json').write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding='utf8')
template=(ROOT/'references/review.html').read_text(encoding='utf8')
template=template.replace('/*AREAS*/[]',json.dumps(areas,ensure_ascii=False))
(base/'打开审核.html').write_text(template.replace('/*ITEMS*/[]',json.dumps(items,ensure_ascii=False).replace('<',r'\u003c')),encoding='utf8')
print(len(items),'references',len(areas),'areas')
