from align import *
O=np.array([-144.60204506,-49.74810944,0]);A=-82.198
m=Model('stable/0-85/0','w')
Z=unit(-np.mean(m.cams[:,1,:],axis=0));Y=m.centres[170]-m.centres[0];X=unit(np.cross(Y,Z));Z=unit(np.cross(X,Y))
m.transform(np.stack([X,np.cross(Z,X),Z]),m.centres[0].copy(),7.45)
m.transform(R(2.),np.array([0,0,-1.706]))
m.transform(R(A),-R(A).T@O)
(b/'store-walk.json').write_text(json.dumps({str(k):m.pose(k/30)for k in m.t}))
(b/'storeviews.json').write_text(json.dumps({'w'+str(t):m.pose(t) for t in [0,8,26,40,56,62,64,69,71,73,77,80,82,84,85]}))

