from align import *
O=np.array([209.038030424,274.783617954,0.])
A=9.754
def model():
    m=Model('stable/106.3-120.3/0')
    Y=unit(np.array([-.548,-.461,.698]));Z=unit(np.array([-.034,-.852,-.522]));X=unit(np.cross(Y,Z));Z=np.cross(X,Y)
    m.transform(np.stack([X,Y,Z]),np.zeros(3))
    Z=unit(np.array([.038,.016,1.]));Y=unit(np.cross(Z,[1,.012,0]));X=np.cross(Y,Z)
    m.transform(np.stack((X,Y,Z)),np.zeros(3))
    m.transform(np.eye(3),np.array([12.39-3.78/2.81,12.84-2.77/2.81,-11.28]),2.81)
    return m
if __name__=='__main__':
    m=model()
    m.transform(R(A),-R(A).T@O)
    (b/'of-keyframes.json').write_text(json.dumps({str(k):m.pose(k/30) for k in m.t}))
    v={'a'+str(t):m.pose(t)for t in [107,108,110,112,113,114,115,117,119,120]}
    for j,p in enumerate([[-45.5,-5.23,1.7,90,5,0,55],[-39.75,-5.18,1.7,90,9,0,65],
        [-35.91,-29.84,4,74,4,0,63],[-20.12,-28.87,1.7,9,6,0,77],
        [-28.68,-16.76,9.91,31,6,0,69],[-21.15,-20.92,13.87,59,10,0,72],
        [-12.12,-19.4,18.01,59,5,0,77],[2.08,-5.21,13.8,-82,-11,0,61],
        [-39.134,-38.98,53.26,40,-35,0,62],[47.72,29.3,72,-127,-38,0,53]]):
        v['of'+str(j)]=np.r_[O+R(A)@p[:3],p[3]-A,p[4:]].round(4).tolist()
    (b/'ofviews.json').write_text(json.dumps(v))

