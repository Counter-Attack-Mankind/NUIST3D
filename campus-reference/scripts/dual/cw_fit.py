from lens import *
O=np.array([28.001,284.082,0.])
A=9.482
def model(verbose=False):
    m=Model('stable/120.5-135.2/0')
    Z=unit(np.array([.014,-.999,-.036]));X=unit(np.cross([0,0,1],Z));Y=np.cross(Z,X)
    m.transform(np.stack((X,Y,Z)),np.zeros(3))
    obs=[
        [[0,-3.16,z],{121:(646,578),126:(630,753)}] for z in [1.93]]
    for s in [-1,1]:
        obs+=[
        [[2.128*s,-2.751,25.9],{121:(649+42*s,121),126:(633+41*s,284),128:(628+41*s,401)}],
        [[2.128*s,-2.751,3.94],{121:(646+42*s,545),126:(633+41*s,711)}],
        [[3.245*s,-4.465,30.45],{121:(647+66*s,13),126:(630+65*s,186),128:(626+65*s,311),134:(608+65*s,688)}],
        [[3.245*s,-4.465,33.85],{126:(630+65*s,120),128:(626+65*s,246),134:(608+65*s,622)}],
        [[3.985*s,-5.455,35.82],{126:(628+79*s,77),128:(626+79*s,204),134:(606+79*s,587)}],
        [[3.985*s,-5.455,36.95],{126:(628+79*s,55),128:(626+79*s,182),134:(606+79*s,565)}],
        [[3.985*s,-5.455,39.16],{126:(628+79*s,11),128:(626+79*s,139),134:(606+79*s,522)}]]
    pos=np.array([p for p,_ in obs])
    pts=[(i,m.idx(t),q)for i,(_,o) in enumerate(obs)for t,q in o.items()]
    def err(u):
        r=Rotation.from_euler('xyz',u[3:6]).as_matrix()
        p=(pos/u[6])@r+u[:3]
        cam=np.array([m.cams[j]@(p[i]-m.centres[j])for i,j,_ in pts])
        e=m.camera.img_from_cam(cam)-np.array([q for _,_,q in pts])
        return np.r_[e.ravel(),u[5]*30]
    t=solve(err,[-.73,17.7,-9.1,0,0,0,3.14],scale=2)
    if verbose:print(t.round(5),np.mean(abs(err(t))).round(2))
    m.transform(Rotation.from_euler('xyz',t[3:6]).as_matrix(),t[:3],t[6])
    if verbose:print(m.pose(128))
    return m
if __name__=='__main__':
    m=model(True)
    m.check(126,[[306,421,433,559],[108,488,282,564],[815,418,938,532],[1212,464,1342,552]],3)
    print(m.stereo({121:[[319,299],[452,304],[370,263],[109,320]],126:[[305,401],[436,400],[356,369],[90,440]],128:[[294,491],[431,474],[350,442],[82,527]]}).round(2))
    m.planes(4,.167,(m.xyz[:,1]>11)&(m.xyz[:,1]<42)&(m.xyz[:,0]<-6)&(m.track>=3))



def aerial():
    m=model()
    return m.transform(R(A-45.876),-R(45.876-A)@O)
def walk():
    m=Model("stable/191-365/0","w")
    Z=unit(np.array([-.057,-.998,.009]));X=unit(np.array([-1,.057,.121]));Y=unit(np.cross(Z,X));X=np.cross(Y,Z)
    m.transform(np.stack([X,Y,Z]),m.centres[m.idx(309)].copy(),33.)
    m.transform(R(.774),np.array([-42.96,3.232,-2.42]),.692)
    return m
def streetpose(n,t):
    p=np.array(n.pose(t))
    # Anchor each stretch to visible turns. Correct slow action-camera drift below the trees.
    keys=np.array([[266,137,1,0],[274,135.48,.3,0],[286,103.6,2.9,0],[294,78.3,1.09,0],
        [305,42.55,-.62,0],[310,26.55,-2.4,0],[315,13.31,-12.09,-2],[318,9.321,-22.439,-7],
        [321,7.843,-32.71,-9],[325,6.318,-47.56,-10],[328,5.148,-58.239,-9],
        [331,5.024,-70.073,-6],[334,5.93,-83.708,-7],[337,5.697,-96.409,-6],[340,5.044,-107.008,-3],
        [343,3.305,-117.443,-1],[346,-.815,-129.857,-6],[350,-5.571,-141.452,3]])
    h=min(1,max(0,(t-309)/9))
    if t>310:
        a=np.array([n.pose(v)[:2] for v in keys[:,0]])
        for i in range(2):p[i]+=np.interp(t,keys[:,0],keys[:,i+1]-a[:,i])
        p[2]+=h*(1.665-np.mean([n.pose(t+w)[2] for w in [-.65,0,.65]]))
        p[3]+=np.interp(t,keys[:,0],keys[:,3])
        p[5]+=np.interp(t,[310,316,328,342,350],[0,0,3,3.7,0])
    p[:3]=O+R(A)@p[:3];p[3]-=A
    return p.round(5).tolist()
def save_views():
    m=aerial()
    (b/'cw-keyframes.json').write_text(json.dumps({str(k):m.pose(k/30) for k in m.t}))
    v={'a'+str(t):m.pose(t)for t in [121,123,126,128,130,134,135]}
    n=walk()
    (b/'cw-walk.json').write_text(json.dumps({str(k):streetpose(n,k/30) for k in n.t if 273<=k/30<=350}))
    for t in [274,280,281,284,285,286,289,294,297,301,304,305,307,310,314,318,322,326,331,335,338,341,345]:
        v['w'+str(t)]=streetpose(n,t)
    for j,p in enumerate([[100,2.6,1.7,180,1,0,55],[100,-12,1.7,0,6,0,68],[100,-4.82,2.08,-116,2,0,74],
             [16,0,1.7,-90,6,0,51],[4,2,2.6,0,6,0,54],[26,-8,1.7,118,5,0,66],[96,-5,1.7,1,15,0,62],
             [17,-18,4,24,11,0,55],[-31,-69,61,21,-36,0,58],[51,9,96,179,-73,0,73],[2,-50,49,0,-46,0,53],
             [92,17,32,168,-54,0,63],[31,-18,51,-29,-36,0,53],[103,4.13,1.7,-158,3.6,0,42]]):
        v['cw'+str(j)]=np.r_[O+R(A)@p[:3],p[3]-A,p[4:]].round(4).tolist()
    (b/'cwviews.json').write_text(json.dumps(v))
if __name__=='__main__':save_views()

