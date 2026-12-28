from gym_fit import *
O=np.array([803.57182233,348.600913,-10.])
angle=9.121
def derive():
    res=fit()
    g=Model('stable/26.7-31.05/0')
    poses=[np.r_[res[6*i:6*i+6],res[12:14]]for i in (0,1)]
    anchors=[27,31]
    def convert(m,p,t,p2,t2):
        Q=basis(p)@m.cams[m.idx(t)]
        k=np.linalg.norm(p2[:3]-p[:3])/np.linalg.norm(m.centres[m.idx(t2)]-m.centres[m.idx(t)])
        return m.transform(Q,m.centres[m.idx(t)]-Q.T@p[:3]/k,k)
    convert(g,poses[0],27,poses[1],31)
    g.transform(R(angle),-R(angle).T@O)
    s=Model('stable/31.7-41/0')
    Z=unit(np.array([.004,-.920,-.392]));X=unit(np.cross([-.046,-.412,.91],Z));Y=np.cross(Z,X)
    s.transform(np.stack([X,Y,Z]),np.zeros(3))
    s.transform(R(.2),np.array([-6.38,28.94,-14.68]),3.79)
    s.transform(R(angle+90),-R(angle+90).T@O)
    table={str(k):g.pose(k/30)for k in g.t}
    table.update({str(k):s.pose(k/30)for k in s.t})
    (b/'gym-keyframes.json').write_text(json.dumps(table))
    v={'a'+str(t):table[str(t*30)]for t in [27,29,31,32,35,38,41]}
    for j,p in enumerate([[0,-49,1.7,0,15,0,60],[0,-32,4,0,22,0,76],[35,-7,1.7,-90,0,0,67],
       [-1,-7.3,8,2,13,0,75],[33,-51,15,-21,-8,0,56],[63,-63,88,-37,-35,0,56],[43,49,3,-122,11,0,68]]):
        v['gym'+str(j)]=np.r_[O+R(angle)@p[:3],p[3]-angle,p[4:]].round(4).tolist()
    return v
if __name__=='__main__':
    views=derive()
    print(views)
    (b/'gymviews.json').write_text(json.dumps(views))
