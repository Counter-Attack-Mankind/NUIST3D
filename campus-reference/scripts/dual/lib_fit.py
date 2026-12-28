from lens import *
O=np.array([-254.8664225,18.38149786,0.])
A=7.369
def fit():
    # Anchor the flanking wings and the gap between them. Allow the heights and effective lens to vary.
    obs=[[[-26,-21,'e'],[338,227],[222,228]],[[26,-21,'e'],[1021,228],[1110,229]],
        [[-26,-21,'g'],[363,568],[262,666]],[[26,-21,'g'],[992,567],[1070,666]],
        [[-25.94,-34,'e'],[279,247],[118,253]],[[25.94,-34,'e'],[1088,248],[1220,254]],
        [[-26,-34,'g'],[310,646],None],[[26,-34,'g'],[1047,647],None],
        [[-44.53,-34,'e'],[15,246],None],[[44.53,-34,'e'],[1345,246],None],
        [[-44.53,-34,'g'],[74,647],None],[[44.53,-34,'g'],[1281,649],None],
        [[-14.63,-21,'m'],[491,381],[425,422]],[[14.63,-21,'m'],[869,381],[910,422]],
        [[-26,-34,'m'],[303,431],[149,496]],[[26,-34,'m'],[1067,431],[1197,497]],
        [[-26,-34,'b'],[309,597],[166,711]],[[26,-34,'b'],[1054,598],[1172,711]],
        [[-44.53,-34,'b'],[62,597],None],[[44.53,-34,'b'],[1297,598],None],
        [[-26,-21,'b'],[359,523],[252,606]],[[26,-21,'b'],[995,523],[1081,606]],
        *[[[u*3.606,-21,'s'],[k,554],[h,639]]for u,k,h in zip([-3,-2,-1,1,2,3],[544,589,635,727,772,816],[500,555,615,728,786,841])],
        [[0,-21,'t'],[681,146],[668,132]]]
    data=np.array([[i,k,*p]for i,(_,p1,p2) in enumerate(obs)for k,p in enumerate([p1,p2])if p is not None])
    def res(t):
        f=t[12]
        zz=dict(zip('egmbst',t[13:]));vv=np.array([[x,y+(1.921 if z=='t' else 0),zz[z]]for (x,y,z),*q in obs])
        errs=np.stack([proj([*t[i:i+6],f,.015],vv)for i in [0,6]])
        return np.r_[(errs[data[:,1],data[:,0]]-data[:,2:]).ravel(),(f-997)*.077,zz['g']*14,(zz['s']-1.44)*10]
    t=solve(res,[-.6,-93.57,46,0,-21,0,0,-83.77,29,0,-9,0,997,30.2,.05,17.736,5.48,1.44,35.611],scale=4)
    return t,res(t),obs
def model():
    t,e,obs=fit()
    m=Model('stable/135.7-142.9/0')
    m.f=t[12];m.camera.params=[t[12],672,378,.015]
    # Tracked feature position on the main stone facade blends the endpoints.
    anchor=m.idx(136)
    init=cv.cvtColor(m.frame(136),cv.COLOR_BGR2GRAY)
    filt=np.zeros_like(init);filt[231:515,360:990]=255
    p0=cv.goodFeaturesToTrack(init,160,.005,13,mask=filt)
    track={anchor:p0}
    for step in [-1,1]:
        prev=init
        for i in range(anchor+step,len(m.t) if step>0 else -1,step):
            frame=cv.cvtColor(m.frame(m.t[i]/30),cv.COLOR_BGR2GRAY)
            p,ok,err=cv.calcOpticalFlowPyrLK(prev,frame,track[i-step],None,winSize=(27,27),maxLevel=3)
            track[i]=p
            prev=frame
    width=[]
    for i in range(len(m.t)):
        H,mask=cv.findHomography(p0,track[i],cv.RANSAC,1.2)
        a,b0=cv.perspectiveTransform(np.float32([[[360.,320.],[990.,320.]]]),H)[0]
        width.append(1/np.linalg.norm(a-b0))
    fractions=(np.array(width)-width[anchor])/(width[m.idx(142)]-width[anchor])
    for i,u in enumerate(fractions):
        view=t[:6]+u*(t[6:12]-t[:6])
        m.centres[i]=view[:3]
        m.cams[i]=basis(view).T
    return m
if __name__=='__main__':
    t,e,obs=fit()
    print(t.round(4),np.mean(abs(e)))
    m=model()
    print(m.hit(136,[[489,380],[681,380],[869,381],[509,222],[542,555],[817,554],[596,203]],1,-21).round(3))
    print(m.hit(136,[[468,657],[875,657],[569,649],[390,681]],2,.015).round(3))
    m.transform(R(A),-R(A).T@O)
    (b/'lib-keyframes.json').write_text(json.dumps({str(k):m.pose(k/30)for k in m.t}))
    v={'a'+str(t):m.pose(t)for t in range(136,143)}
    for j,p in enumerate([[0,-50,1.7,0,14,0,62],[0,-38,1.7,0,8,0,72],[-11,-29,3.14,37,7,0,76],
          [-22,-54,4,-26,16,0,65],[14,-63,15,-7,-3,0,57],[-44,-57,38,41,-21,0,61],
          [-2,-85,81,0,-40,0,59],[42,-96,20,-17,-4,0,57],[0,-41,6,0,3,0,73],
          [17,-30,2.9,295,6,0,63],[35,-48,1.7,-12,10,0,64],[58,-12,47,-109,-35,0,54],
          [-8,-25,40,27,-16,0,61],[-14,-32,2,53,2,0,78],[0,-27,3.14,0,1,0,65],[10,-53,9,-82,0,0,62]]):
        v['li'+str(j)]=np.r_[O+R(A)@p[:3],p[3]-A,p[4:]].round(4).tolist()
    (b/'libviews.json').write_text(json.dumps(v))

