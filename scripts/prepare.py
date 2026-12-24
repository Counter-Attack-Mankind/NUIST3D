from pathlib import Path
from math import *
import cmath,csv,json
root=Path(__file__).resolve().parents[1]
out=root/'data/processed'
raw=root/'data/raw'
out.mkdir(exist_ok=True)
def save(n,v):
    (out/(n+'.json')).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
lon,lat=118.711,32.205
d=1-.00669438*sin(radians(lat))**2
k=6378137*pi/180
controls=list(csv.DictReader((raw/'controls.csv').open(encoding='utf-8-sig')))
def pair(c):
    return complex(float(c['u']),-float(c['v'])),complex((float(c['lon'])-lon)*k*cos(radians(lat))/sqrt(d),(float(c['lat'])-lat)*k*.99330562/d**1.5)
fit=[pair(c) for c in controls if c['role']=='fit']
x,y=[sum(t)/len(t) for t in zip(*fit)]
a=sum((u-x).conjugate()*(v-y) for u,v in fit)/sum(abs(u-x)**2 for u,v in fit)
b=y-a*x
def xy(u,v):
    z=a*complex(u,-v)+b
    return [round(z.real,3),round(z.imag,3)]
for c in controls:
    u,v=pair(c)
    c['error_m']=round(abs(a*u+b-v),2)
save('registration',dict(origin=[lon,lat],scale=abs(a),rotation=degrees(cmath.phase(a)),offset=xy(0,0),controls=controls))
def rows(n):
    for l in (raw/(n+'.txt')).read_text(encoding='utf-8-sig').splitlines():
        if l.strip() and not l.startswith('#'):yield l.split()
shapes=dict(R='00909909',L='003036969909',H='002023737090997976262909',T='2070729297070222',O='00909909',B='00909909',U='0020277770909909',C='0090922227979909',E='009092222484852527979909')
B=[]
def block(u,v,w,h,t=0,shape='R',levels=6,name=None,kind='教学或配套'):
    def ring(s):
        result=[]
        for i in range(0,len(s),2):
            p=complex((int(s[i])/9-.5)*w,(int(s[i+1])/9-.5)*h)*cmath.exp(1j*radians(t))
            result.append(xy(u+p.real,v+p.imag))
        return result
    zone='West' if u<210 else 'Central' if u<630 else 'East'
    step=3.2 if kind=='宿舍候选' else 3.8
    src='A'+('+B/C' if name else '')+('+D' if name=='明德楼' else '')
    B.append(dict(id=f'B{len(B)+1:03}',zone=zone,name=name,kind=kind,source=src,status='估算待核验',confidence='低',centre=xy(u,v),angle_deg=round(degrees(cmath.phase(a))-t,3),footprint=ring(shapes[shape]),holes=[ring(s) for s in {'O':['22727727'],'B':['22727424','25757727']}.get(shape,[])],levels_est=levels,height_m=16 if name=='东苑体育馆' else round(step*levels+1,1),basis='大跨假设' if name=='东苑体育馆' else ('照片估层' if name=='明德楼' else '类型假设')+f'{levels}×{step}+1'))
for r in rows('blocks'):block(*map(float,r[:5]),r[5],int(r[6]),*r[7:])
def grid(xs,ys,w,h,levels=6,kind='宿舍候选'):
    for u in xs:
        for v in ys:block(u,v,w,h,levels=levels,kind=kind)
grid([48,86],[232,251],28,8)
grid([125],[196,215,235],27,8)
grid([162],[199,215,235],27,7)
grid([308,336],[150,166,183],21,8,4,'住宅候选')
grid([391,423,462],[142,158,188],27,7,4,'住宅候选')
grid([345],[295,314,332,349,381],27,7)
grid([398,435],[295,314,332,349],26,7)
grid([521],[215,233],26,8)
grid([651],[136,154,173,190],30,8)
grid([744],[112,132,151,171,189],31,8)
grid([699],[112],37,12,3,'配套候选')
save('buildings',B)
def path(pts):return [xy(*map(float,p.split(','))) for p in pts]
save('roads',[dict(id=f'R{i+1:03}',name=n,width_m=float(w),line=path(p),source='A+B',status='宽度和线位估算') for i,(w,n,*p) in enumerate(rows('routes'))])
areas={
'Ground':'-2500,-2500 3500,-2500 3500,3000 -2500,3000',
'Campus':'72,53 200,77 353,78 550,100 759,81 990,83 884,355 799,324 743,313 653,323 488,364 412,385 172,469 113,483 48,312 25,285 13,222',
'Reserve':'497,298 594,292 600,282 642,282 653,323 488,364',
'Lake':'202,118 210,125 196,188 210,206 236,205 251,212 248,225 243,239 232,270 219,289 209,319 222,376 228,433 222,435 211,379 197,327 184,304 189,282 199,268 211,277 223,280 236,266 241,239 223,217 201,227 192,242 185,241 188,193 191,159',
'Pond':'360,154 367,149 372,156 373,184 369,189 359,186 357,175',
'Canal':'765,92 774,90 787,191 793,253 799,276 825,284 881,307 879,315 820,294 791,282 784,260',
'Pool':'543,153 561,153 561,165 543,165',
'Library plaza':'337,229 391,229 391,280 337,280',
'East plaza':'710,248 740,248 740,225 752,225 752,248 781,248 781,262 752,262 752,306 740,306 740,262 710,262',
'Garden':'209,138 289,138 289,194 203,185','Garden East':'789,143 820,143 820,190 789,190','Garden West':'135,407 175,397 186,438 149,454'}
save('environment',dict(source='A/B/C 概化',areas={n:path(s.split()) for n,s in areas.items()},tracks=[xy(*p) for p in [(150,291),(300,353),(895,146)]],courts=[(xy(u,v),w,h,t) for u,v,w,h,t in [(81,318,80,149,19),(699,160,78,132,0),(482,240,34,126,0)]],gates={n:xy(u,v) for n,u,v in [('东苑东门',937,203),('东苑北门',609,97),('东苑南门',791,322),('中苑南门',397,390),('西苑南门',172,469)]}))
print(len(B),abs(a),[c['error_m'] for c in controls])
