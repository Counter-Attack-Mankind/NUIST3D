"""Vertical dolly on the west campus. In-plane x toward the corner sign."""
from align import *
O=np.array([-813.48592744,-405.26658395,0])
A=120.001
def model():
    m=Model('stable/192-203.2/0')
    Z=unit(np.array([-.005,-.897,-.443]));Y=unit(np.array([.889,-.196,.414]));X=unit(np.cross(Y,Z));Y=np.cross(Z,X)
    m.transform(np.stack([X,Y,Z]),np.zeros(3))
    m.transform(np.eye(3),np.array([-20.246,19.562,-15.105]),2.16)
    return m
if __name__=='__main__':
    m=model()
    m.transform(R(A),-R(A).T@O)
    (b/'yue-keyframes.json').write_text(json.dumps({str(k):m.pose(k/30)for k in m.t}))
    v={'a'+str(t):m.pose(t)for t in range(192,204)}
    for i,p in enumerate([[36,-39,1.7,-63,10,0,66],[16,-39,1.7,0,11,0,72],[7,-32,2.9,43,4,0,73],
          [3,-22,2.47,72,2,0,62],[-21,-39,4,37,14,0,68],[41,-40,15,-39,1,0,67],[-1,-63,78,-18,-47,0,71],
          [-9,0,1.7,-53,7,0,69],[0,-9,15,-11,5,0,74],[-9,-44,32,12,-21,0,76],[-5,-32,1.71,73,5,0,68],
          [24,-33,4,8,35,0,64],[24,-5,48,-76,-35,0,65],[28,-33,3,-132,6,0,68]]):
        v['yu'+str(i)]=np.r_[O+R(A)@p[:3],p[3]-A,p[4:]].round(4).tolist()
    (b/'yueviews.json').write_text(json.dumps(v))
