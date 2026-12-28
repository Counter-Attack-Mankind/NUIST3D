from align import *
O=np.array([458.45679476,86.76060773,-10.])
A=99.448
def register():
    m=Model('stable/79-96.2/0')
    Y=unit(np.array([.009,-.415,.91]));X=unit(np.cross(Y,[-.006,-.911,-.412]));Z=np.cross(X,Y)
    m.transform(np.stack([X,Y,Z]),np.zeros(3))
    # East face of centre block. Scale fixed on the 62 m between the north and south courtyards.
    return m.transform(np.eye(3),np.array([-1.785,6.92+1.552,-4.773]),10.)
if __name__=='__main__':
    m=register()
    m.transform(R(A),-R(A).T@O)
    (b/'wen-keyframes.json').write_text(json.dumps({str(k):m.pose(k/30) for k in m.t}))
    v={'a'+str(t):m.pose(t)for t in [79,81,83,85,87,89,91,93,95,96]}
    for j,p in enumerate([[0,-55.2,1.7,0,15,0,60],[4,-34.8,4,0,22,0,56],[-13.14,-35.21,1.7,3,6,0,62],
        [0,-22,6.18,0,9,0,58],[21,-37,15,12,6,0,58],[64.3,-53,4,0,9,0,69],[-72,-58,15,23,-3,0,57],[73,21,58,-149,-42,0,61]]):
        v['wen'+str(j)]=np.r_[O+R(A)@p[:3],p[3]-A,p[4:]].round(4).tolist()
    (b/'wenviews.json').write_text(json.dumps(v))

