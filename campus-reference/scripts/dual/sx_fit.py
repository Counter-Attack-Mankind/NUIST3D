from align import *
O=np.array([217.526839893,138.583787813,0.])
A=9.105
def model():
    m=Model('stable/96.4-106.1/0')
    Y=unit(np.array([-.049,-.023,.999]));X=unit(np.cross(Y,[.012,-1,-.023]));Z=np.cross(X,Y)
    m.transform(np.stack([X,Y,Z]),np.zeros(3))
    m.transform(np.eye(3),np.array([.328,11.586,-3.022]),6.07)
    m.transform(np.eye(3),np.array([0.,8.91,0.]))
    return m
if __name__=='__main__':
    m=model()
    print(m.hit(97,[[846,616],[847,668],[834,682],[862,684],[848,695]],1,-54.18).round(3))
    m.transform(R(A),-R(A).T@O)
    (b/'sx-keyframes.json').write_text(json.dumps({str(k):m.pose(k/30) for k in m.t}))
    v={'a'+str(t):m.pose(t)for t in [96,97,98,99,100,102,103,104,105,106]}
    for j,p in enumerate([[8.97,-63.7,1.7,0,6,0,57],[4.01,-58.1,2.86,44,7,0,47],[12,-45.6,4,2,14,0,54],
          [9.36,-22,1.7,0,11,0,61],[5.45,-14.16,1.7,39,4,0,66],[-27,-34,15,35,0,0,57],
          [35,-51,56,-25,-14,0,45],[31,14,62,-125,-24,0,53]]):
        v['sx'+str(j)]=np.r_[O+R(A)@p[:3],p[3]-A,p[4:]].round(4).tolist()
    (b/'sxviews.json').write_text(json.dumps(v))

