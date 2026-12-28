"""Periodic physical surface maps, authored for this project. No video pixels are sampled."""
from pathlib import Path
import sys
sys.path.insert(0,'.work/six/packages')
import numpy as np,cv2 as cv
folder=Path('.work/dual/finishes')
folder.mkdir(exist_ok=True,parents=True)
rng=np.random.default_rng(1023)
def field(n,r):
    src=rng.standard_normal((r,r)).astype('f')
    t=np.arange(n,dtype='f')*r/n
    return cv.remap(src,*np.meshgrid(t,t),cv.INTER_CUBIC,borderMode=cv.BORDER_WRAP)
def save(name,data):
    cv.imwrite(str(folder/(name+'.png')),np.uint8(np.round(np.clip(data[:,:,::-1],0,255))),[cv.IMWRITE_PNG_COMPRESSION,8])
def material(name,N,metres,cols,rows,base,w,rough,s,variation,metal=0,bands=None,stagger=False):
    # w and relief s in mm. A tapered groove also reduces occlusion and specular response.
    Y,X=np.mgrid[:N,:N].astype('f')+.5
    u,v=X*cols/N,Y*rows/N
    if stagger:u=(u+(np.floor(v)%2)*.5)%cols
    d=np.minimum(abs((u+.5)%1-.5)/cols,abs((v+.5)%1-.5)/rows)*metres*1000
    bevel=max(1.05*metres*1000/N,w*.42)
    seal=np.clip((w*.52-d)/bevel+.5,0,1)
    g=np.clip((w*.72+bevel-d)/(1.35*bevel),0,1)
    g=g*g*(3-2*g)
    large=field(N,6)
    medium=field(N,52)
    grain=field(N,N//2)
    dust=field(N,N)
    flat=rng.standard_normal((rows,cols)).astype('f')[v.astype(int),u.astype(int)]
    noise=variation*(.36*large+.21*medium+.34*grain+.78*dust+.68*flat)
    rgb=base+noise[:,:,None]
    if bands:
        a,b,c=bands
        band=(np.floor(u)%a==0)|(np.floor(v)%b==0)
        rgb[band]=c+noise[band,None]
    rgb*=1-seal[:,:,None]*(.62 if metal>.1 else .33)
    save(name+'-color',rgb)
    rgh=rough+variation*(.002*medium+.0026*dust+.001*grain)
    orm=np.stack((1-.23*g,rgh*(1-seal)+.86*seal,metal*(1-seal)),axis=2)
    save(name+'-orm',orm*255)
    height=-s*g+variation*(.016*grain+.01*dust+.023*medium)
    def gradient(k):return (np.roll(height,-1,k)-np.roll(height,1,k))/(2*metres*1000/N)
    n=np.stack((-gradient(1),gradient(0),np.ones_like(height)),axis=2)
    save(name+'-normal',127.5*(1+n/np.linalg.norm(n,axis=-1,keepdims=True)))
material('rose',768,6.4,32,16,[189,167,155],4.6,.71,2.6,6.5,bands=(16,8,[146,113,104]))
material('alu',512,4.8,4,3,[167,175,180],16,.45,5,1.1,.27)
material('pearl',512,3.6,6,12,[205,202,196],6,.69,1.9,2.5)
material('porcelain',512,2.4,12,24,[208,208,204],4,.64,1.4,1.6)
material('standing',512,4.8,1,10,[129,124,125],14,.58,7,1.75,.24)
material('dressed',512,3.6,4,8,[148,141,135],5.5,.79,2.1,6.2)


material('travertine',512,3.6,4,7,[164,141,113],7,.79,2.7,5.21)
material('quartz',512,3.6,4,4,[185,179,160],2.4,.85,.78,4.05)
material('slate',512,3.84,4,12,[70,80,92],4,.61,6.1,3.3,.067)
def polished():
    # Fine golden inclusions in dark polished granite. No joints on the monolithic pedestal.
    n=384
    rock=field(n,14)*1.6+field(n,65)*2.1+field(n,n)*4.44
    fleck=np.maximum(field(n,185)-1.74,0)**1.3
    mica=np.maximum(field(n,n)-1.97,0)
    rgb=[36,33,37]+rock[:,:,None]+fleck[:,:,None]*[67,45,19]+mica[:,:,None]*[83,73,59]
    save('black sand-color',rgb)
    save('black sand-orm',np.stack((np.ones_like(rock),.245+.064*fleck+.002*rock,.045+.146*mica),2)*255)
    save('black sand-normal',np.stack((127.5+np.diff(rock,axis=1,append=rock[:,:1])*.17,127.5+np.diff(rock,axis=0,append=rock[:1])*.17,np.full_like(rock,255)),axis=2))
polished()


# Many of the teaching blocks use large format panels. Smaller joints on the east gym use the original porcelain setting.
material('chalk panels',512,3.96,4,6,[219,215,212],13,.61,4.15,2.14)
material('wood deck',512,3.6,22,1,[133,90,79],9,.79,3.4,6.11)



material('canteen',512,2.4,30,30,[174,156,135],6.6,.73,2.8,4.36)



def ridge():
    n=512
    v,u=np.mgrid[:n,:n].astype('f')/n
    x=(u*16)%1
    y=(v*12)%1
    crest=np.maximum(0,np.cos(x*2*np.pi))**.67
    lip=np.exp(-((y-.903)/.063)**2)
    occlusion=np.exp(-((y-.014)/.051)**2)
    f=field(n,16)*3+field(n,57)*3.78+field(n,n)*5.7
    tone=(.841+crest*.266+lip*.21-.167*occlusion)
    save('indigo tile-color',np.array([61,80,104])*tone[:,:,None]+f[:,:,None])
    save('indigo tile-orm',np.stack([1-.245*occlusion,.533+.04*crest+.006*f,.061+0*y],2)*255)
    h=.022*crest+.021*lip+.00011*f+.016*y
    grad=lambda k:(np.roll(h,1,k)-np.roll(h,-1,k))*n/6.72
    norm=np.stack([grad(1),grad(0),1+0*y],2)
    save('indigo tile-normal',127.5*(1+norm/np.linalg.norm(norm,axis=2,keepdims=True)))
ridge()



def carved(cloud):
    # Periodic granite and stylised ruyi scrolls. The motif is drawn here, not extracted.
    n=768 if cloud else 512
    name='cloud' if cloud else 'stele'
    g=field(n,7)*4+field(n,37)*3.4+field(n,129)*4.1+field(n,n)*13.3
    fleck=np.maximum(0,abs(field(n,n//2))-1.36)**1.21
    rgb=np.array([182,161,152] if cloud else [176,134,115])+(g-43*fleck)[:,:,None]
    relief=np.zeros((n,n),'f')
    if cloud:
        line=np.zeros((n,n),np.uint8)
        for i in range(7):
            for j in range(6):
                x=(.22+j+.41*i+rng.uniform(-.112,.112))*n/6
                y=(.51+i+rng.uniform(-.216,.216))*n/7
                direction=(-1)**i
                for dx,dy,r,flip,ph in [(0,0,45,1,0),(45,32,24,-1,2.62),(-47,42,27,1,1.4)]:
                    a=np.linspace(0,8.65,68)
                    radius=(.12+.116*a)*r*rng.uniform(0.803,1.216)
                    u=x+direction*(dx+radius*np.cos(a*flip+ph))
                    v=y+dy+.864*radius*np.sin(a*flip+ph)
                    for w in [-n*2,-n,0,n]:
                        for h in [-n,0,n]:cv.polylines(line,[np.int32(np.c_[u+w,v+h])],False,255,5,cv.LINE_AA)
        blur=lambda s:cv.GaussianBlur(np.tile(line,(3,3)).astype('f'),(0,0),s)[n:n*2,n:n*2]/255
        relief=.521*blur(1.86)+.921*blur(5.123)
        rgb=rgb*(1-.079*relief[:,:,None])
    height=.000068*g-.016*relief-.003*fleck
    grad=lambda k:(np.roll(height,1,k)-np.roll(height,-1,k))*n/(7.8 if cloud else 4.6)
    normal=np.stack([grad(1),-grad(0),1+0*g],2)
    save(name+'-normal',127.5*(1+normal/np.linalg.norm(normal,axis=2,keepdims=True)))
    save(name+'-color',rgb)
    save(name+'-orm',np.stack([1-.163*relief,.72+g*.004+relief*.09,0*g],2)*255)
carved(False)
carved(True)


material('kiln',768,1.92,8,24,[162,91,73],8.5,.815,3.9,8.24,stagger=True)
material('grate',512,1.85,48,48,[120,118,111],14,.618,7.1,3.41,.35)
material('guide',512,1.6,20,4,[153,148,132],22,.76,6.8,3.2)

def sport(name,base,grain,dust,wear,spread):
    n=768
    u,v=np.meshgrid(np.arange(n)/n,np.arange(n)/n)
    gr=field(n,512);fleck=field(n,n)
    worn=np.clip((field(n,7)*.72+field(n,12)*.54+.71*gr-1.31),0,1)
    noise=field(n,22)*2.3+field(n,6)*3.5+gr*grain+fleck*dust
    rgb=base+noise[:,:,None]+worn[:,:,None]*wear
    if spread:
        rgb+=np.clip(field(n,5)[:,:,None]+.21*gr[:,:,None]+.6,0,1)*spread
    save(name+'-color',rgb)
    save(name+'-orm',np.stack((.962+.042*gr,.76+.048*fleck+worn*.087,np.zeros_like(gr)),2)*255)
    save(name+'-normal',np.stack((127.5+np.diff(gr,axis=1,append=gr[:,:1])*8,127.5+np.diff(gr,axis=0,append=gr[:1])*8,np.full_like(gr,255)),2))
sport('cinder',[145,74,72],11.2,8.74,[82,74,68],None)
sport('turf',[93,116,51],12.41,13.31,[19,14,1],[47,11,22])
sport('runup',[68,97,82],7.2,8.74,[23,17,11],None)
