"""U-shaped teaching buildings, east to west flyby. Datum keyed to the underpass."""
from align import *
O=np.array([-444.216,-9.359,0])
A=98.785
def model():
    m=Model('stable/143.1-153.8/0')
    Z=unit(np.array([-.005,-.909,-.416]));X=unit(np.cross([0,0,1],Z));Y=np.cross(Z,X)
    m.transform(np.stack([X,Y,Z]),np.zeros(3))
    Z=unit(np.array([.016,-.008,1.]));Y=unit(np.array([-.060,1,.009]));X=unit(np.cross(Y,Z));Y=np.cross(Z,X)
    m.transform(np.stack([X,Y,Z]),np.array([1.97,21.612,-8.577]),7.244)
    
    return m
if __name__=='__main__':
    m=model()
    m.transform(R(A),-R(A).T@O)
    (b/'ac-keyframes.json').write_text(json.dumps({str(k):m.pose(k/30)for k in m.t}))
    v={'a'+str(t):m.pose(t)for t in range(144,154)}
    for i,p in enumerate([[0,-108,1.7,0,7,0,57],[0,-37,1.7,0,8,0,74],[-2,-69,4,0,4,0,66],
          [-19,-104,1.7,-10,14,0,74],[18,-105,1.7,-7,17,0,67],[-98,-62,4,-6,15,0,59],
          [-33,-148,15,12,2,0,49],[17,-118,91,-7,-44,0,65],[-6,-20,1.7,19,4,0,69],
          [-44,-41,10,179,6,0,73],[-58,-103,35,24,-23,0,66],[1,-49,36,0,-20,0,58],
          [-25,33,37,-71,-17,0,65],[0,-2,1.72,0,1,0,68],[-93,-49,13,-4,13,0,65]]):
        v['ac'+str(i)]=np.r_[O+R(A)@p[:3],p[3]-A,p[4:]].round(4).tolist()
    (b/'acviews.json').write_text(json.dumps(v))
