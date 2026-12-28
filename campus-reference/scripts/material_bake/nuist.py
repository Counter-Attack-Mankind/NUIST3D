"""Deterministic, periodic metric PBR maps. No campus pixels are embedded."""
from pathlib import Path
import json
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'assets/materials/nuist'
# sRGB, perceptual roughness, metallic, repeat span in metres, courses (x,y)
recipes={
 'Wall_Ivory':('dedbd0',.77,0,2),
 'Wall_Tile':('c4b9ab',.59,0,2.4,4,8),
 'Wall_Concrete':('aba9a3',.85,0,2),
 'Brick_Red':('924f41',.82,0,1.2,5,16),
 'Granite_Grey':('777575',.69,0,2),
 'Glass_Window':('405565',.23,.12,1),
 'Glass_Curtain':('354956',.16,.18,1),
 'Frame_Aluminium':('403d3b',.38,.65,1),
 'Metal_Railing':('929799',.34,.8,1),
 'Roof_Tile':('974e3a',.8,0,2,8,8),
 'Asphalt':('606166',.9,0,2.8),
 'Asphalt_Aged':('757477',.94,0,2.8),
 'Concrete_Path':('a9a6a0',.89,0,2,1,1),
 'Paving_Block':('9b9792',.81,0,1.6,8,16),
 'Granite_Pavement':('a5a4a1',.77,0,2.4,4,4),
 'Kerbstone':('aaa69e',.83,0,2),
 'Road_Marking':('e1dfd4',.78,0,1),
 'Grass':('617838',.94,0,2),
 'Soil':('74604b',.93,0,2),
 'Tree_Bark':('655547',.93,0,1),
 'River_Stone':('777469',.92,0,2),
 'Water':('235254',.18,0,2),
 'Wood':('865638',.68,0,1),
 'Skirting':('526067',.46,0,1.2,6,12),
 'Sign_Red':('a02621',.53,.05,1),
 'Sign_Blue':('16538c',.53,.05,1),
 'Clay':('765449',.81,0,1.2,5,16)
}

def bake(key,row):
    color,r,m,span,*grid=row
    spec=dict(srgb=color,roughness=r,metallic=m,metres=span,grid=grid,grade='D')
    if key.startswith('Glass') or m or key=='Water':return spec
    size=512 if grid or key.startswith('Asphalt') else 256
    spec['pixels']=size
    rng=np.random.default_rng(150+sum(map(ord,key)))
    y,x=(np.indices((size,size))+.5)/size
    fine=rng.normal(0,1,x.shape)
    def noise(nx,ny):
        a=rng.standard_normal((ny,nx))
        # Wrap before interpolation and crop a central repeat.
        return np.asarray(Image.fromarray(np.tile(a,(3,3)).astype('f')).resize((3*size,3*size),Image.Resampling.BICUBIC))[size:2*size,size:2*size]
    hue=np.array(list(bytes.fromhex(color)))
    grain=noise(6,6)*2+fine*(11 if 'Stone' in key or 'Granite' in key else 4)
    relief=.00008*fine
    joint=0
    if grid:
        nx,ny=grid
        u=x*nx+(.5*(np.floor(y*ny)%2) if key in ('Brick_Red','Clay','Paving_Block','Wall_Tile') else 0)
        dist=np.minimum(abs(u-u.round())*span/nx,abs(y*ny-(y*ny).round())*span/ny)
        spec['joint_m']=.006
        joint=np.clip((.003+span/size*.5-dist)*size/span,0,1)
        grain+=rng.normal(0,4,(ny,nx))[(y*ny).astype(int),u.astype(int)%nx]-43*joint
        relief-=.002*joint
    if key in ('Wood','Tree_Bark','Grass','Soil','River_Stone'):
        strata=noise(*{'Wood':(9,120),'Tree_Bark':(85,9)}.get(key,(70,70)))
        grain+=13*strata
        relief+=strata*.0006
    rough=r+fine*.022+joint*.09
    if key.startswith('Asphalt'):
        def sample(channel):
            return np.asarray(Image.open(ROOT/f'assets/west/asphalt_01_{channel}_1k.jpg').convert('L').resize((size,size)),float)
        asphalt=sample('diff')
        grain=(asphalt-asphalt.mean())*.93+fine*4
        relief=grain*.000035
        rough=sample('rough')/255*.55+r*.45
    dx,dy=[(np.roll(relief,-1,k)-np.roll(relief,1,k))*size/(2*span) for k in [1,0]]
    normal=np.stack([-dx,dy,np.ones_like(x)],axis=2)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    orm=np.stack([np.ones_like(x)-joint*.25,rough,np.full_like(x,m)],axis=2)
    for suffix,data in [('color',hue+grain[:,:,None]),('normal',(normal+1)*127.5),('orm',orm*255)]:
        Image.fromarray(np.clip(data.round(),0,255).astype('uint8')).save(OUT/f'{key}_{suffix}.png')
    return spec

if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    specs={'NUIST_'+k:bake(k,v) for k,v in recipes.items()}
    (OUT/'library.json').write_text(json.dumps(specs,indent=2)+'\n')
