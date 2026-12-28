"""Refine the poorly observed depth of the carved figures with drapery and posture priors.
Sculptures are approximations of visible massing, without identity assignments."""
from carve import *
from scipy.interpolate import PchipInterpolator
H=[4.21,2.79,1.64,2.04,2.11,1.91,3.77,4.16,2.18]
# Relative heights, centre and radii of the garment sections (rolls of drapery at the feet).
COATS=[
 [(0,.31,.36,.44),(.08,.33,.37,.4),(.25,.35,.43,.39),(.4,.27,.45,.46),(.58,.19,.52,.49),(.7,.19,.47,.405),(.784,.15,.37,.234),(.826,.13,.214,.162)],
 [(0,.08,.21,.51),(.24,.11,.29,.49),(.5,.07,.31,.5),(.7,.02,.32,.41),(.788,-.04,.294,.3),(.819,-.09,.16,.15)],
 [(0,.18,.56,.66),(.21,.132,.51,.56),(.45,-.06,.366,.36),(.60,-.15,.37,.306),(.68,-.16,.30,.233),(.73,-.159,.22,.18)],
 [(0,.06,.48,.45),(.21,.023,.42,.49),(.47,-.092,.32,.34),(.63,-.165,.34,.277),(.706,-.22,.25,.17),(.77,-.22,.16,.148)],
 [(0,.09,.171,.18),(.08,.15,.177,.17),(.36,.135,.186,.191),(.53,.105,.21,.19),(.71,-.029,.205,.155),(.815,-.121,.175,.118),(.859,-.165,.092,.09)],
 [(0,.045,.51,.54),(.26,.069,.47,.48),(.44,-.051,.34,.321),(.61,-.147,.321,.307),(.69,-.188,.252,.164),(.724,-.22,.183,.13)],
 [(0,.18,.44,.33),(.17,.22,.36,.359),(.43,.23,.38,.47),(.6,.2,.36,.41),(.7,.216,.394,.387),(.79,.231,.28,.23),(.836,.281,.177,.12)],
 [(0,-.59,1.04,.81),(.12,-.71,1.14,.96),(.36,-.75,1.158,1.02),(.57,-.702,.887,.767),(.70,-.63,.828,.596),(.81,-.635,.498,.375),(.84,-.65,.32,.242)],
 [(0,.138,.241,.23),(.11,.168,.22,.21),(.31,.167,.199,.182),(.49,.106,.263,.211),(.67,.024,.26,.193),(.757,-.04,.216,.154),(.81,-.087,.118,.101)]]
def sculpt(i,level=1):
    x,y,dx,dy,h,t,base=limits[i];height=H[i]-base
    seated=i in [2,3,5]
    step=max(.012,height*.009/level)
    bands=np.array(COATS[i])
    west,east=dx,dy
    f=np.arange(-west,west+step,step,dtype='f')[:,None,None]
    g=np.arange(-east,east+step,step,dtype='f')[None,:,None]
    z=np.arange(-.012,height+.1,step,dtype='f')[None,None,:]
    u=z/height
    pos,rx,ry=PchipInterpolator(bands[:,0],bands[:,1:],extrapolate=False)(np.clip(u,0,bands[-1,0])).astype('f').transpose(3,0,1,2)
    bend=.06*height*np.sin(1.4*u+.5*i)*np.sin(2.8*u)
    xx=f-bend
    theta=np.arctan2((g-pos)/ry,xx/rx)
    # Broad folds and smaller alternating facets. No surface colours are sampled.
    ripple=1.+.071*np.cos(7*theta+2.8*u+i)+.031*np.sin(16*theta-2*u+2.*i)+.019*np.sin(28*theta+4*u+i)
    ripple+=.023*np.cos(26*u+theta*1.87+i)
    field=np.maximum(((xx/rx)**2+((g-pos)/ry)**2)**.5-ripple, -10)*np.minimum(rx,ry)
    field=np.maximum(field,z-bands[-1,0]*height)
    def join(s,width):
        nonlocal field
        field=np.minimum(s,field)-np.maximum(0,width-abs(s-field))**2/(4*width)
    def cap(a,b,r,k=.024):
        A,B,C=a;l,m,n=np.subtract(b,a)
        a1=f-A;a2=g-B;a3=z-C
        t=np.clip((l*a1+m*a2+n*a3)/(l*l+m*m+n*n),0,1)
        join(((a1-t*l)**2+(a2-t*m)**2+(a3-t*n)**2)**.5-r,k)
    def egg(center,r,k=.024):
        a,c,d=center;l,m,n=r
        join((((f-a)/l)**2+((g-c)/m)**2+((z-d)/n)**2)**.5*min(r)-min(r),k)
    xh=float(bend[0,0,np.argmin(abs(u-.82))]);yh=bands[-1,1]-.026*height
    head=(.111 if seated else .071)*height
    if i==4:yh-=.055
    if i==6:yh+=.108
    zh=height-head
    cap((xh,bands[-1,1],height*bands[-1,0]-.03),(xh,yh,zh),head*.62,.045)
    egg((xh,yh,zh),(head*.76,head*.83,head))
    egg((xh,yh-.31*head,zh-.48*head),(head*.627,head*.62,head*.69))
    egg((xh,yh-.916*head,zh-.28*head),(head*.18,head*.235,head*.262),.006)
    for side in [-1,1]:
        egg((xh+side*.687*head,yh+.052*head,zh-.26*head),(head*.118,head*.124,head*.228),.006)
    if i in (0,4,6,8):egg((xh,yh+.476*head,zh+.701*head),(.48*head,.412*head,.33*head),.014)
    if i in (0,3,7):cap((xh,yh-.58*head,zh-.82*head),(xh,yh-.8*head,zh-1.9*head),head*.224,.01)
    if seated:
        for s in (-1,1):
            knee=(s*.31,-.174,height*.37)
            cap((.236*s,-.065,height*.478),knee,.164,.067)
            cap(knee,(s*.32,-.284,.132),.113,.064)
            cap((s*.243,-.17,height*.654),(s*.373,-.113,height*.46),.095)
            cap((s*.373,-.113,height*.46),(s*.138,-.373,height*.39),.102)
        if i==2:
            cap((.164,.075,.41),(.21,.708,.19),.169,.059)
    if i==0:
        for s in (-1,1):
            cap((s*.29,.094,2.68),(s*.409,.118,1.797),.15,.094)
            cap((s*.409,.118,1.797),(s*.164,-.364,2.173),.131,.093)
        cap((0,-.38,2.2),(0,-.29,1.28),.15,.052)
    if i==1:
        for s in (-1,1):
            cap((s*.25,.009,1.57),(s*.346,-.286,1.095),.122)
            cap((s*.346,-.286,1.095),(s*.09,-.414,.859),.093)
    if i==4:
        cap((.119,-.136,1.19),(.23,-.097,.74),.079)
        cap((.23,-.097,.74),(.152,-.29,.51),.067)
        cap((.127,-.307,.52),(.066,-.307,.024),.023,.01)
    if i==6:
        for s in (-1,1):
            cap((s*.25,.205,1.99),(s*.36,.119+s*.44,2.55),.125)
            cap((s*.36,.119+s*.44,2.55),(s*.32,.084+s*.35,2.86),.076)
            egg((s*.32,.084+s*.35,2.9),(.077,.085,.147),.028)
        cap((.32,-.304,1.34),(.294,.944,2.85),.048,.01)
    if i==7:
        cap((.376,-1.13,2.18),(.795,-1.35,1.37),.264,.121)
        cap((-.381,-1.02,2.29),(-.781,-1.51,1.4),.21)
    if i==8:
        for s in [-1,1]:
            cap((s*.181,-.1,1.194),(s*.236,-.223,.945),.089)
            cap((s*.236,-.223,.945),(s*.119,-.429,1.022),.069)
        egg((0,-.438,1.0),(.214,.173,.221))
    # Use the carved solid as a soft surface constraint and retain plausible depth where parallax is small.
    cache=np.load(b/'carve'/f'{i}.npz')
    raw=cache['frac'].astype('f')
    axis=np.broadcast_arrays(f+x,g+y,z+base)
    support=ndi.map_coordinates(raw,[(axis[k]-cache['p'][k])/cache['step']for k in range(3)],order=1,mode='nearest')
    field+=height*(.011-.014*support)+(.012*height)*np.maximum(0,.65-support)
    rough=.00235*height
    field+=rough*(np.sin(f*91+g*41)*np.cos(g*58-z*37)+.6*np.sin(f*31+g*27+z*73))
    field=np.maximum(field,-z)
    v,faces,_,_=marching_cubes(np.pad(field,2,constant_values=1.),0,allow_degenerate=False)
    v=(v-2)*step+[f.flat[0],g.flat[0],z.flat[0]]
    labels,n=ndi.label(field<0)
    # Preserve the largest connected surface, removing tiny detached specks.
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    edges=np.vstack([faces[:,[0,1]],faces[:,[1,2]]])
    graph=coo_matrix((np.ones(len(edges)),edges.T),shape=(len(v),len(v)))
    nc,cc=connected_components(graph,directed=False)
    keep=cc==np.argmax(np.bincount(cc))
    faces=np.cumsum(keep)[faces[np.all(keep[faces],axis=1)]]-1
    v=v[keep]
    count=4900 if i in [0,1,6,7]else 3140
    v,faces=fs.simplify(v,faces,target_count=min(count,len(faces)),agg=5)
    a,b1,c=v[faces].transpose(1,0,2)
    if (a*np.cross(b1,c)).sum()<0:faces=faces[:,::-1]
    v[:,2]-=v[:,2].min()
    print(i,len(v),n,round(float(v[:,2].max()),3),flush=True)
    return v+[x,y,base],faces
if __name__=='__main__':
    values=[]
    for i in range(9):
        v,f=sculpt(i)
        np.savez(b/'carve'/f'statue-{i}.npz',v=v,f=f)
        values.append((v,f))
    inspect(values)

