from align import *
def run():
    O=np.array([28.001,284.082,0])
    B=R(9.482)
    m=Model('stable/191-365/1','w')
    Z=unit(np.array([-.1,-.995,-.016]));Y=unit(m.centres[m.idx(221)]-m.centres[0]);X=unit(np.cross(Y,Z));Y=np.cross(Z,X)
    m.transform(np.stack([X,Y,Z]),m.centres[m.idx(270)].copy(),9.71)
    m.transform(np.eye(3),np.array([-136.63,.2,-1.706]))
    markers=np.array([[191,135.22,-76.014],[198,135.02,-64.51],[206,135.14,-48.43],[209,135.14,-42.89],[217,135.03,-22.67],[220,134.797,-15.34],[224,134.49,-10.48],[241,134.26,-3.407],[252,134.195,1.928],[270,134.21,1.91],[272,135.83,1.32]])
    data={}
    orig=np.array([m.pose(t)[:2]for t in markers[:,0]])
    n=Model('stable/191-365/0','w')
    # Solve the overlap by matching orientation rather than assuming an instantaneous 90-degree turn.
    from cw_fit import walk,streetpose
    n=walk()
    for k in m.t:
        t=k/30
        p=np.array(m.pose(t))
        for j in [0,1]:p[j]=p[j]*.636+np.interp(t,markers[:,0],markers[:,j+1]-.636*orig[:,j])
        p[2]=1.675+(p[2]-np.mean([m.pose(t+i)[2]for i in [-.667,0,.667]]))*.72
        p[4]+=np.interp(t,[191,216,233,252,266,272],[1.15,-.35,-3.988,-4.191,1.58,2.89])
        p[5]+=np.interp(t,[191,216,233,252,266,272],[.894,3.224,2.92,1.72,3.646,5.37])
        p[3]+=np.interp(t,[191,209,220,241,252,267,272],[1.827,-1.361,1.303,-1.224,-2.691,-3.27,-10.814])
        p[:3]=O+B@p[:3];p[3]-=9.482
        if t>=267:
            a=np.array(streetpose(n,t))
            if t%1==0:print(t,p.round(2),a.round(2))
            w=np.clip((t-267)/5,0,1)
            p[3:6]+=((a[3:6]-p[3:6]+180)%360-180)*w
            p[:3]+=w*(a[:3]-p[:3])
        data[str(k)]=p.round(5).tolist()
    (b/'bc-walk.json').write_text(json.dumps(data))
    v={'w'+str(t):data[str(t*30)]for t in [191,196,199,202,206,209,213,217,220,224,229,241,249,252,255,268,270,272]}
    for j,p in enumerate([[134.02,4.11,1.72,0,12,0,65],[135,-12,4,177,-12,0,61],[108,-33,15,89,-22,0,66],[151,-54,75,-26,-68,0,56]]):
        v['bc'+str(j)]=np.r_[O+B@p[:3],p[3]-9.482,p[4:]].round(5).tolist()
    (b/'bcviews.json').write_text(json.dumps(v))
if __name__=='__main__':run()

