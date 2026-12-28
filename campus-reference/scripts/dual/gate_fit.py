"""Local gate datum at the outer animal pillars. Relative scale tied to the old wall gap."""
from align import *
O=np.array([1016.048,293.127,-10])
A=84.25
def model():
    m=Model('stable/0.3-6.3/0')
    Z=unit(np.array([.002,-.987,-.162]));X=unit(np.cross([0,0,1],Z));Y=np.cross(Z,X)
    m.transform(np.stack([X,Y,Z]),np.zeros(3))
    m.transform(R(3.123),np.array([3.53,44.48,-12.287]),.479)
    return m
if __name__=='__main__':
    m=model()
    m.transform(R(A),-R(A).T@O)
    (b/'gt-keyframes.json').write_text(json.dumps({str(k):m.pose(k/30)for k in m.t}))
    v={'a'+str(t):m.pose(t)for t in range(1,7)}
    for i,p in enumerate([[0,-38,5.94,0,-3,0,43],[19,-9,1.7,-41,11,0,74],[-19,-10,1.7,45,9,0,72],
      [0,-9,1.7,0,13,0,66],[6,-5.68,1.7,-42,8,0,83],[12,6,4,-123,2,0,69],[0,-32,15,0,-21,0,61],
      [0,1,67,0,-89,0,66],[-11,53,15,161,-17,0,68],[3,17,1.7,189,5,0,67],[-6,1,9.45,22,-6,0,61],
      [12,-3,9.8,-41,-6,0,53],[3,-42,1.7,-3,4,0,39],[17,3,2.5,26,2,0,66],[-17,3,1.7,-12,3,0,65]]):
        v['gt'+str(i)]=np.r_[O+R(A)@p[:3],p[3]-A,p[4:]].round(4).tolist()
    (b/'gtviews.json').write_text(json.dumps(v))
