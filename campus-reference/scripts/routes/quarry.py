"""Small procedural PBR maps. No camera texture, panorama pixels or online assets."""
from model import *

def pattern(key,scale,pixels,h,rough):
    m=bpy.data.materials.new('R11 · '+key)
    m.use_nodes=True
    m['dualSpan']=scale
    m['gltf_ready']=True
    M[key]=M[m.name]=m
    tree=m.node_tree
    bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value=rough
    avg=tuple((pixels.mean((0,1))**2.2).tolist())+(1,)
    bs.inputs['Base Color'].default_value=m.diffuse_color=avg
    def connect(data,channel):
        ny,nx=data.shape[:2]
        tex=tree.nodes.new('ShaderNodeTexImage')
        tex.label=m.name
        tex.location=(-630,230 if channel=='Base Color' else -110)
        image=bpy.data.images.new(m.name+' '+channel,nx,ny,alpha=False)
        if channel=='Normal':image.colorspace_settings.name='Non-Color'
        rgba=np.ones((ny,nx,4),'f');rgba[:,:,:3]=np.clip(data,0,1)
        image.pixels.foreach_set(rgba.ravel())
        image.update();image.pack()
        tex.image=image
        out=tex.outputs[0]
        if channel=='Normal':
            node=tree.nodes.new('ShaderNodeNormalMap')
            node.location=(-327,-113)
            tree.links.new(out,node.inputs['Color']);out=node.outputs[0]
        tree.links.new(out,bs.inputs[channel])
    connect(pixels,'Base Color')
    if h is not None:
        v=np.stack([np.roll(h,1,i)-np.roll(h,-1,i) for i in [1,0]]+[np.ones_like(h)],-1)
        connect(.5+.5*v/np.linalg.norm(v,axis=2,keepdims=True),'Normal')
    return m

class Tile:
    def __init__(self,n=512,seed=11):
        self.n=n
        self.y,self.x=np.indices((n,n))
        self.rng=np.random.default_rng(seed)
    def noise(self,width,height=None):
        r=self.rng.normal(size=(height or width,width))
        x=self.x*(width/self.n);y=self.y*((height or width)/self.n)
        i=x.astype(int);j=y.astype(int)
        u=x-i;v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v)
        return sum(r[(j+dy)%r.shape[0],(i+dx)%width]*a*b for dx,a in enumerate([1-u,u])for dy,b in enumerate([1-v,v]))
def marble():
    t=Tile()
    grain=t.noise(512)
    crust=.49*t.noise(16,6)+.43*t.noise(64,26)+.32*t.noise(168,72)+.21*grain
    rain=np.maximum(0,crust+.71*t.noise(146,5)-.91)
    lichen=np.clip(crust-.83,0,1)
    value=.972 + .045*grain + .067*t.noise(172) + .041*t.noise(38) - .21*rain - .34*lichen
    rgb=value[:,:,None]*[.774,.764,.736] - lichen[:,:,None]*[.042,.016,.052]
    pattern('风化汉白石',2.42,rgb,.029*grain+.024*crust-.15*lichen,.85)
    x,y=t.x,t.y
    # Quarter-metre to metre dressed blocks, staggered beds and recessed joints.
    row=y//64;u=(x+64*(row%2))%512
    h=t.rng.normal(size=(8,4))[row,u//128]
    seam=np.minimum(np.minimum(u%128,128-u%128),np.minimum(y%64,64-y%64))
    joint=np.maximum(0,1-(seam+.24*grain)/2.18)
    tone=1+.084*h+.067*grain+.08*t.noise(64)+.075*t.noise(18)-.35*joint-.11*rain
    pattern('桥拱灰石',3.53,tone[:,:,None]*[.55,.52,.47],.044*grain-.48*joint+.044*crust,.88)



def riprap():
    t=Tile(768,213)
    def scatter(fx,fy):
        cells=t.rng.uniform(.057,.943,(fy,fx,2))
        u=(t.x+3.6*t.noise(27)+.8*t.noise(123))*(fx/t.n)
        v=(t.y+3.1*t.noise(19)+.9*t.noise(145))*(fy/t.n)
        col=np.int32(np.floor(u));row=np.int32(np.floor(v))
        least=np.full_like(u,10.);second=least.copy();shade=np.zeros_like(u)
        brightness=t.rng.normal(size=(fy,fx))
        for a in [-1,0,1]:
            for b in [-1,0,1]:
                i=(row+a)%fy;j=(col+b)%fx
                p=cells[i,j]
                d=((u-col-b-p[:,:,0])**2+(v-row-a-p[:,:,1])**2)**.5
                shade=np.where(d<least,brightness[i,j],shade)
                second=np.minimum(second,np.maximum(least,d))
                least=np.minimum(least,d)
        return second-least,shade
    d,tint=scatter(14,18)
    grit=t.noise(768);crack=t.noise(168);grain=t.noise(36)
    cement=np.clip((.069+grit*.013-d)*28,0,1)
    edge=np.clip(d*6-.21,0,1)
    height=.814*edge+.048*crack+.095*grain+.052*grit-.082*cement+.037*tint
    hue=.478+.062*tint+.048*grit+.041*crack+.035*grain+.023*t.noise(9)
    rgb=hue[:,:,None]*[1.04,.993,.941]+(.238*cement-.08*(1-edge))[:,:,None]+cement[:,:,None]*[.061,.064,.081]
    dry=pattern('岸石',5.134,rgb,height,.88)
    wet=dry.copy()
    wet.name='R11 · 水位潮痕'
    bs=next(n for n in wet.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    tex=next(n for n in wet.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.name.endswith('Base Color'))
    im=tex.image.copy()
    im.name='R11 · 深水线 Base Color'
    rgba=np.ones((t.n,t.n,4),'f')
    rgba[:,:,:3]=np.clip(rgb*[.61,.659,.592],0,1)
    im.pixels.foreach_set(rgba.ravel());im.update();im.pack();tex.image=im
    bs.inputs['Roughness'].default_value=.44
    M['潮痕']=wet

