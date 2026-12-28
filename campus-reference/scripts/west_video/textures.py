"""Periodic physical material fields. No reference frame or map is used as a texture."""
import numpy as np
from PIL import Image
from pathlib import Path
work=Path('.work/vref')
def bake(key,size,span,base,r,grid=None):
    rng=np.random.default_rng(873+sum(map(ord,key)))
    y,x=(np.indices((size,size))+.5)/size
    def noise(nx,ny=None):
        a=rng.standard_normal((ny or nx,nx))
        return np.asarray(Image.fromarray(np.tile(a,(3,3)).astype('f')).resize((3*size,3*size),Image.Resampling.BICUBIC))[size:2*size,size:2*size]
    fine=noise(size)
    relief=fine*.00013
    grain=fine*4+noise(5)*2
    ao=np.ones_like(x);rough=r+fine*.02
    if grid:
        nx,ny=grid
        b=y*ny;a=x*nx+(.5*(np.floor(b)%2) if key in ('Block','Walk','Boundary') else 0)
        joint=np.minimum(abs(a-a.round())*span/nx,abs(b-b.round())*span/ny)
        edge=np.clip((.006-joint)*size/span,0,1)
        bevel=np.clip((.011-joint)/.011,0,1)
        grain+=rng.normal(0,5,(ny,nx))[(b.astype(int))%ny,a.astype(int)%nx]
        grain+=-22*edge+bevel*6
        relief-=bevel*.006
        rough+=edge*.1
        ao-=edge*.32
        if key in ('Block','Boundary'):
            grain+=noise(44,5)*1.8+fine*1.6
            grain+=np.clip(noise(11,3)-.9,0,2)*9
            relief+=noise(76,44)*.0003
        if key=='Block':
            # Coarse split-face units with a bevel and pale mortar.
            grain+=edge*50+noise(103,97)*3.9+noise(12,15)*2.6
            relief+=noise(80,84)*.00078+noise(25,27)*.001
            ao+=edge*.14
        if key=='Apron':grain-=12*((a.astype(int)+b.astype(int))%2)
        if key=='Porcelain':
            edge2=np.clip((.008-joint)*size/span,0,1)
            grain-=edge2*43+np.maximum(0,noise(44,5))*3
            ao-=edge2*.14
        if key=='Walk':grain+=fine*5
    if key=='Paint':
        # 1.5 m control joints, fine cast finish and minor runoff under each course
        b=(2*y)%1
        seam=np.clip((.004-abs(b-b.round()))*size/2,0,1)
        relief-=.003*seam
        grain+=noise(34,5)*1.1-noise(4)*2-seam*45
        grain-=np.maximum(0,noise(73,3))*6*np.exp(-7*(1-b))
        ao-=.21*seam
    if key in ('Tarmac','Repair'):
        aggregate=noise(450); wear=noise(4)+.6*noise(13)+.25*noise(48)
        grain=aggregate*7+fine*11+wear*3+np.clip(aggregate-1.6,0,1)*41
        relief=fine*.00048+aggregate*.00067+noise(77)*.0003
        rough+=wear*.022-aggregate*.035
        ao+=np.clip(aggregate,-3,0)*.04
        if key=='Repair':
            drift=noise(11,4)+noise(36,17)*.57+noise(126,63)*.31
            pit=np.clip(noise(29,48)+.47*drift-1.38,0,1)
            grain+=drift*8-42*pit+noise(117)*6
            ao-=pit*.19
            relief-=pit*.007
    dx,dy=[(np.roll(relief,-1,k)-np.roll(relief,1,k))*size/(2*span) for k in [1,0]]
    normal=np.stack([-dx,dy,np.ones_like(x)],axis=2)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    orm=np.stack([ao,rough,np.zeros_like(x)],axis=2)
    for suffix,data in [('color',base+grain[:,:,None]),('normal',(normal+1)*127.5),('orm',orm*255)]:
        Image.fromarray(np.clip(data.round(),0,255).astype('uint8')).save(work/f'{key}_{suffix}.png')
bake('Block',512,2.4,[106,121,126],.73,(5,12))
bake('Paint',512,3,[221,221,220],.8)
bake('Tarmac',768,4,[122,120,120],.89)
bake('Walk',512,2.4,[157,148,139],.83,(6,12))
bake('Apron',512,2.4,[190,187,181],.81,(4,4))
bake('Boundary',512,2.4,[132,126,113],.82,(5,12))
bake('Stone',512,2.4,[194,186,180],.57,(4,8))
bake('Repair',512,5,[139,132,126],.91)
bake('Porcelain',512,2.4,[201,204,209],.54,(6,4))
bake('BlueStone',512,2.4,[123,130,141],.81,(6,8))
