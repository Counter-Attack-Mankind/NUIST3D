"""Tu Changwang monument. A52–56, qj/nxd379 and the existing footprint. No image input to the asset."""
from carve import *
from scipy.interpolate import PchipInterpolator
def build(model=None):
    step=.0102 if model is None else .0087
    origin=np.array([-.785,-.636,-.053])
    if model is not None:origin=np.array([-.705,-.613,-.081])
    x,y,z=[np.arange(a,c,step,dtype='f').reshape(tuple(-1 if i==k else 1 for i in range(3)))for k,(a,c) in enumerate(zip(origin,[1.096,.8,2.756] if model is None else [.68,.551,3.053]))]
    field=np.ones((len(x),y.size,z.size),'f')*3
    def join(d,w=.018):
        nonlocal field
        if w>0:field=np.minimum(d,field)-np.maximum(0,w-abs(d-field))**2/(4*w)
        else:field=np.minimum(d,field)
    def egg(p,r,w=.018):
        u,v,h=p;du,dv,dh=r
        join((np.sqrt(((x-u)/du)**2+((y-v)/dv)**2+((z-h)/dh)**2)-1)*min(r),w)
    def cap(p,q,r,r2=None,w=.017):
        u,v,h=p;a,e,f=np.subtract(q,p)
        t=np.clip(((x-u)*a+(y-v)*e+(z-h)*f)/(a*a+e*e+f*f),0,1)
        join(np.sqrt((x-u-t*a)**2+(y-v-t*e)**2+(z-h-t*f)**2)-r-t*((r2 or r)-r),w)
    def section(samples,pleats=0,coat=False):
        a=np.array(samples)
        u,v,rx,ry=PchipInterpolator(a[:,0],a[:,1:])(np.clip(z,a[0,0],a[-1,0])).astype('f').transpose(3,0,1,2)
        rad=np.sqrt(((x-u)/rx)**2+((y-v)/ry)**2)
        angle=np.arctan2((y-v)/ry,(x-u)/rx)
        limit=1+pleats*(.049*np.sin(9*angle-.9*z)+.017*np.sin(17*angle+6.1*z)+.023*np.cos(29*z+4*angle))
        d=(rad-limit)*np.minimum(rx,ry)
        if coat:
            d=np.maximum(d,-d-.062)
            d=np.maximum(d,np.minimum(v-y-.008,-np.abs(x-u)+.211+.047*np.cos(z*5)))
        join(np.maximum(d,np.maximum(a[0,0]-z,z-a[-1,0])),.022)
    if model is not None:model(egg,cap,section,join,x,y,z)
    else:
        for s in [-1,1]:
            bx=.026+.198*s
            by=s*.067
            egg((bx,by-.082,.079),(.098,.214,.086))
            egg((bx,by-.17,.052),(.097,.138,.047))
            section([(.103,bx,by,.095,.146),(.27,bx-.018,by,.105,.125),(.58,bx-.031,by+.015,.105,.122),
                     (.758,bx-.069,by-.071,.122,.154),(.87,bx-.076,by-.009,.12,.139),(1.195,bx*.718-.079,-.01,.146,.163),(1.39,bx*.677-.088,.018,.157,.147)],.96)
        section([(1.228,-.067,.022,.234,.145),(1.49,-.107,.012,.261,.185),(1.718,-.13,-.009,.259,.195),(1.97,-.149,-.012,.31,.191),(2.08,-.152,-.018,.288,.175),(2.16,-.152,.003,.109,.127)],.67)
        section([(.72,.076,.09,.39,.227),(1.13,-.004,.042,.39,.254),(1.56,-.124,.022,.293,.254),(1.814,-.119,.028,.307,.238),
               (2.004,-.149,.011,.361,.224),(2.107,-.148,.016,.304,.19),(2.166,-.147,.022,.126,.142)],1,True)
        # Separate coat tails extend to the right of the image and hang behind the knees.
        cap((.053,.215,1.263),(.645,.258,.574),.221,.154,.065)
        cap((.217,.164,.98),(.564,.241,.645),.187,.164)
        egg((.611,.282,.602),(.135,.189,.167))
        cap((-.297,.125,1.13),(-.225,.122,.55),.095,.055)
        for s in [-1,1]:
            shoulder=(-.137+.294*s,.014,2.026)
            elbow=(-.066+.398*s,.004,1.642)
            wrist=(-.035+.396*s,-.098,1.39)
            cap(shoulder,elbow,.118,.121,.04)
            cap(elbow,wrist,.113,.078,.028)
            cap(wrist,(-.016+.4*s,-.125,1.271),.064,.062,.01)
            cap((-.119+.179*s,-.172,2.068),(-.082+.069*s,-.207,1.613),.039,.036)
            cap((-.159+.102*s,-.119,2.156),(-.14+.15*s,-.181,2.005),.026)
        # Folder, spine, folded sleeve, hand.
        u=(x-.383)+.32*(z-1.41)
        join(np.maximum(np.maximum(abs(u)-.071,abs(y+.007)-.212),abs(z-1.407)-.176),.005)
        cap((-.131,-.193,2.071),(-.084,-.204,1.716),.029,.051,.006)
        cap((-.14,-.02,2.06),(-.168,-.023,2.294),.104,.096)
        # Head, swept hairline, forehead and chin. Keep the weathered, faceted surface.
        section([(2.172,-.156,-.116,.054,.059),(2.267,-.17,-.062,.097,.129),(2.354,-.171,-.048,.121,.158),
                 (2.483,-.183,-.037,.117,.148),(2.534,-.18,-.013,.069,.087)],.06)
        egg((-.183,.021,2.438),(.132,.134,.133))
        egg((-.207,-.047,2.495),(.127,.116,.061))
        egg((-.14,-.069,2.499),(.093,.097,.056))
        for s in [-1,1]:
            egg((-.169+.122*s,-.016,2.328),(.028,.032,.057),.005)
            cap((-.163+.018*s,-.213,2.388),(-.159+.081*s,-.176,2.385),.013,.019,.003)
            egg((-.156+s*.047,-.189,2.327),(.046,.022,.043),.004)
        cap((-.161,-.199,2.379),(-.148,-.222,2.305),.017,.024,.006)
        cap((-.187,-.187,2.268),(-.115,-.189,2.261),.012,.011,.002)
    field+=.0041*(np.sin(x*74+y*36)*np.cos(z*83-y*64)+np.sin(x*127+z*39)*np.cos(z*48-y*95))
    field=np.maximum(field,-z)
    v,f,_,_=marching_cubes(field,0,allow_degenerate=False)
    v=origin+v*step
    import scipy.sparse as sp
    edges=np.vstack([f[:,[0,1]],f[:,[1,2]]])
    graph=sp.coo_matrix((np.ones(len(edges)),edges.T),shape=(len(v),len(v)))
    nc,cc=sp.csgraph.connected_components(graph,directed=False)
    keep=cc==np.argmax(np.bincount(cc))
    f=np.cumsum(keep)[f[np.all(keep[f],axis=1)]]-1;v=v[keep]
    v,f=fs.simplify(v,f,target_count=12760,agg=6)
    a,b,c=v[f].transpose(1,0,2)
    if (a*np.cross(b,c)).sum()<0:f=f[:,::-1].copy()
    from weld import clean
    v,f=clean(v,f)
    e=np.sort(np.vstack([f[:,[j,(j+1)%3]]for j in range(3)]))
    hist=np.unique(e,axis=0,return_counts=True)[1]
    print(v.min(0),v.max(0),len(f),np.bincount(hist),np.min(np.linalg.norm(np.cross(b-a,c-a),axis=1)))
    if model is not None:return v,f
    np.savez_compressed('data/reconstruction/dual/monument.npz',v=v.astype('f'),f=f.astype('i'))
if __name__=='__main__':build()
