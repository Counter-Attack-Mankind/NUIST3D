from lens import *
O=np.array([593.95275465,188.63970206,-10.])
A=8.333
def register():
    m=Model('stable/51.6-78.7/0')
    Y=unit(np.array([-.008,.001,1]));X=unit(np.cross(Y,[0,-1,0]));Z=np.cross(X,Y)
    m.transform(np.stack((X,Y,Z)),np.zeros(3))
    m.transform(np.eye(3),np.array([-.215,7.82,-3.75]),8.38)
    return m
def survey(m):
    print('Radome pixels',m.stereo({72:[[672,121],[670,218],[672,285],[673,189]],
       74:[[633,379],[636,475],[638,544],[634,445]],78:[[796,361],[793,459],[793,519],[794,424]]}).round(3))
    print('Plinth',m.stereo({52:[[612,458],[724,458],[611,355],[724,355],[658,132],[661,341]],
         55:[[550,649],[711,649],[550,501],[711,501],[617,181],[626,471]]}).round(3))
    m.transform(np.eye(3),np.array([1.,14.35,0.]))
    # Keep the historical centre of the roundabout. Anchor the low views on the statue and its upper landing.
    for i,k in enumerate(m.t):
        blend=np.clip((60.-k/30)/4.,0.,1.)
        m.centres[i]+=[-.59*blend,-8.36*blend,.158-1.228*blend]
    m.transform(R(A),-R(A).T@O)
    (b/'met-keyframes.json').write_text(json.dumps({str(k):m.pose(k/30)for k in m.t}))
    v={'a'+str(t):m.pose(t)for t in [52,55,56,58,60,62,66,68,70,72,73,74,76,78]}
    for j,p in enumerate([[-2.3,-88.4,2.13,0,4,0,62],[3.62,-84.1,2.15,-62,5,0,49],
        [-1,-38,1.7,0,15,0,61],[-4.48,-33.3,4,0,10,0,65],[-15.6,-20.91,2.1,73,1,0,61],
        [-1,-22,6.35,0,6,0,72],[29,-65,15,-27,2,0,54],[39,-53,60,-36,0,0,59],[20,1,80,-113,-33,0,61]]):
        v['met'+str(j)]=np.r_[O+R(A)@p[:3],p[3]-A,p[4:]].round(4).tolist()
    (b/'metviews.json').write_text(json.dumps(v))
if __name__=='__main__':survey(register())
