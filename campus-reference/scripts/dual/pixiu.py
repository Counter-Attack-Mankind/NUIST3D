"""Stylised animal finial. Only its silhouette and approximate scale are supported."""
from carve import *
def shape():
    step=.012
    X,Y,Z=np.mgrid[-.48:.48:step,-1:.9:step,-.1:1.37:step].astype('f')
    surf=np.full_like(X,3)
    def join(s,width):
        nonlocal surf
        surf=np.minimum(s,surf)-np.maximum(0,width-abs(s-surf))**2/(4*width)
    def cap(a,b,r,k=.024):
        A,B,C=a;l,m,n=np.subtract(b,a)
        u,v,w=X-A,Y-B,Z-C
        t=np.clip((l*u+m*v+n*w)/(l*l+m*m+n*n),0,1)
        join(((u-t*l)**2+(v-t*m)**2+(w-t*n)**2)**.5-r,k)
    def egg(a,b,c,u,v,w,k=.027):
        join((((X-a)/u)**2+((Y-b)/v)**2+((Z-c)/w)**2)**.5*min(u,v,w)-min(u,v,w),k)
    egg(0,.047,.55,.263,.55,.247)
    egg(0,-.274,.659,.296,.26,.368,.094)
    egg(0,-.373,.865,.266,.25,.246)
    egg(0,-.565,.841,.209,.15,.083)
    egg(0,-.611,.896,.111,.104,.076)
    egg(0,-.53,.717,.19,.152,.08)
    cap((0,-.303,1.03),(0,-.049,1.149),.064)
    for side in [-1,1]:
        x=.172*side
        egg(x,-.242,.493,.148,.169,.252)
        cap((x,-.29,.46),(x,-.342,.112),.093,.048)
        egg(x,.354,.478,.136,.202,.273,.04)
        cap((x,.262,.427),(x,.441,.244),.109,.05)
        cap((x,.441,.244),(x,.462,.088),.084)
        for y in [-.38,.412]:
            egg(x,y,.081,.119,.146,.079)
            for i in range(3):egg(x+(i-1)*.069,y-.1,.058,.047,.082,.052,.009)
        cap((x,-.252,.99),(x*1.38,-.16,1.065),.072)
        egg(x,-.564,.933,.061,.05,.052,.009)
        cap((x*.279,-.61,.969),(x*1.11,-.526,1.01),.044,.016)
        for j in range(5):
            cap((x*1.4,-.36,.653+.065*j),(x*1.67,-.12,.532+.082*j),.051)
        for j in range(4):
            cap((x*1.44,-.123,.56+j*.051),(x*1.54,.205,.451+.077*j),.043,.012)
    cap((0,.455,.641),(-.049,.667,.55),.075)
    cap((-.049,.667,.55),(.047,.716,.273),.067)
    egg(.072,.668,.217,.088,.091,.142)
    v,f,_,_=marching_cubes(surf,0,allow_degenerate=False)
    v,f=fs.simplify(v,f,target_count=4750,agg=5)
    a,c,d=v[f].transpose(1,0,2)
    if (a*np.cross(c,d)).sum()<0:f=f[:,::-1]
    v=(v*step+[-.48,-1,-.1])*[1,.904,.942]
    v[:,2]-=v[:,2].min()
    print(v.min(0),v.max(0))
    np.savez_compressed(b/'pixiu.npz',v=v,f=f)
if __name__=='__main__':shape()
