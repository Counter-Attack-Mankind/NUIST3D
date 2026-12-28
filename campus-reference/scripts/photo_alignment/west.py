"""Local-only registration. Input pixels are hand-picked on a 680 px wide preview."""
import json, sys, hashlib, shutil, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'.work/six/packages'))
import numpy as np
import cv2
base=ROOT/'references/校园实景'
area='西苑/06_北门与文园'
records=[]
for code,source,note in [
 ('461',334,'门房、铁栅、门外绿带。门扇闭合状态不用于封堵飞行通道'),
 ('461b',334,'朝校内，石路缘、井盖、右侧双联告示栏。独立反向核验'),
 ('505',340,'联想服务中心、雨棚和深色门框。独立街道斜视核验'),
 ('505b',340,'美食广场入口在电信西侧，浅色分缝、深色门框、落水管'),
 ('396',396,'文园夜景，停车与树列。楼号不明，不能逐株套用'),
 ('396b',396,'同组夜景，窗格与外机、蓝灰色首层，非17幢定位证明')]:
    f=ROOT/('detail_recon/local/052' if code.startswith('396') else 'detail_recon/local/west/')/(code+'.png')
    if source==396:f=f.with_name('nxd'+f.name)
    dest=base/area/'公开参考'/f.name
    dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists():shutil.copyfile(f,dest)
    assert f.read_bytes()==dest.read_bytes()
    records.append(dict(area=area,name={334:'西苑北门',340:'长望西街',396:'文园宿舍群'}[source]+' '+code,
        url=f'https://map.nuist.edu.cn/qj/nxd{source}/index.html',publisher='校园 GIS',kind='实景',
        file=dest.relative_to(base).as_posix(),key=hashlib.sha256(f.read_bytes()).hexdigest(),
        note=note,grade='C',captured='',published=''))
p=ROOT/'references/review-catalog.json'
catalog=json.loads(p.read_bytes())
known={r['key'] for r in catalog['sources']}
catalog['sources'].extend(r for r in records if r['key'] not in known)
p.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n','utf8')
im=cv2.imdecode(np.fromfile(base/records[3]['file'],np.uint8),cv2.IMREAD_COLOR)
h=round(680*im.shape[0]/im.shape[1])
im=cv2.resize(im,(680,h))
edges=cv2.Canny(im,50,125)
lines=cv2.HoughLinesP(edges,1,np.pi/360,50,minLineLength=65,maxLineGap=6)[:,0]
vertical=[l.tolist() for l in lines if abs(l[2]-l[0])<.15*abs(l[3]-l[1])]
# Right, upstage, up. Pinhole equivalent on a 36 mm wide sensor.
f=h/2/math.tan(math.radians(37.5))
K=np.array([[f,0,340],[0,f,h/2],[0,0,1.]])
points=np.float64([[-1.12,0,0],[1.12,0,0],[1.12,0,2.3],[-1.12,0,2.3]])
uv=np.float64([[183,346],[342,365],[346,195],[190,207]])
ok,r,t=cv2.solvePnP(points,uv,K,None,flags=cv2.SOLVEPNP_ITERATIVE)
assert ok
rot=cv2.Rodrigues(r)[0]
eye=(-rot.T@t).flatten()
# Match Three's YXZ camera without roll, minimizing reprojection in preview pixels.
def residual(x):
    ex,ey,ez,yaw,pitch=x
    c,s=math.cos(yaw),math.sin(yaw)
    a,b=math.cos(pitch),math.sin(pitch)
    cam=(points-x[:3])@np.array([[c,s*b,-s*a],[s,-c*b,c*a],[0,a,b]])
    return cam[:,:2]/cam[:,2:]*[f,-f]+[340,h/2]-uv
x=np.array([*eye,math.atan2(-rot[2,0],rot[2,1]),math.asin(rot[2,2])])
for _ in range(24):
    err=residual(x).flatten()
    J=np.stack([(residual(x+v).flatten()-err)*1e5 for v in np.eye(5)*1e-5],axis=1)
    x-=np.linalg.lstsq(J,err,rcond=None)[0]*.55
eye=x[:3]
ang=math.radians(-4.35)
yaw=ang+x[3]
dx,dy=48.1667+eye[0],-.12+eye[1]
pose=[-957+dx*math.cos(ang)-dy*math.sin(ang),.09+eye[2],-301-dx*math.sin(ang)-dy*math.cos(ang),yaw,x[4]]
res=residual(x)
print(pose,res)
data=dict(image='505b',width=680,height=h,verticalFov=75,focalPx=f,equivalent36mm=f*36/680,
    assumedDoorMetres=[2.24,2.30],pixels=uv.tolist(),pose=pose,rmsPx=float(np.sqrt(np.mean(np.sum(res**2,axis=1)))),
    nearVerticalLines=vertical,wallShadowBGR=np.median(im[237:262,146:158],axis=(0,1)).tolist(),
    holdout=['505','461b'],opencv=cv2.__version__)
(ROOT/'data/reconstruction/west/match.json').write_text(json.dumps(data,indent=2)+'\n')
