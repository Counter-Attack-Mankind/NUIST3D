"""Constrain the otherwise ambiguous forward-motion focal length by the actual mullion rhythm
and orthogonal end wall. Dimensions of the long side and depth use the 2024 OSM model."""
from lens import *
L=63.65
W=42.15
origin=np.array([-471.8743112,-379.65264676,.846])
angle=97.524
mullions=[
[200.9,213.5,228.9,244.3,260.4,276.5,292.6,308.7,326.2,343.7,361.9,380.1,399,418.6,438.9,460.6,480.9,502.6,525,548.8,572.6,597.1,622.3,648.9,676.2,704.2,732.9,762.3,793.1,826,859.6,894.6,931,968.1,1007.3],
[144.9,158.9,175.7,191.1,209.3,226.1,243.6,261.1,280,299.6,319.2,339.5,360.5,381.5,403.9,427.7,451.5,476,501.2,527.8,555.1,583.1,611.8,641.9,674.1,706.3,739.9,774.9,811.3,851.2,891.1,933.1,977.2,1023.4,1071.7]]
corner=[
[[178,191],[182,244],[1030,171],[1026,231],[1024,258],[1021,313],[1020,367],[1150,247],[1149,280],[1158,182]],
[[121,188],[125,246],[1101,160],[1095,234],[1091,267],[1087,334],[1084,399],[1194,249],[1192,282],[1208,182]]]
def fit():
    def residual(v):
        f,k,ht,z2,z3,z4,t0,t1,depth,base=v[:10]
        # end glass may be obscured at the back, so the rear corner is downweighted
        pts=[[-L,0,ht],[-L,0,z3],[0,0,ht],[0,0,z2],[0,0,z3],[0,0,z4],[0,0,base],
             [0,W,z3],[0,W,z4],[0,W,depth]]
        r=[(f-985)/120,k/.045,(base-.46)/.18,(depth-ht-1)/1.5,(t0-.5)/.24,(t1-.5)/.24]
        xs=np.linspace(-L+L/36*t0,-L/36*t1,36)[1:]
        for i in range(2):
            p=np.r_[v[10+6*i:16+6*i],f,k]
            r.extend(((proj(p,pts)-corner[i])/np.array([[2,2],[3,2],[2,2],[2,1],[2,1],[2,1],[3,3],[6,3],[5,5],[9,8]])).ravel())
            lines=proj(p,[[x,0,z]for x in xs for z in (ht,z3)]).reshape(-1,2,2)
            X=lines[:,0,0]+(219-lines[:,0,1])*np.diff(lines[:,:,0],axis=1)[:,0]/np.diff(lines[:,:,1],axis=1)[:,0]
            r.extend((X-mullions[i])/1.1)
        return r
    x0=[975,0,10,7.1,5.7,3.1,.5,.5,11,.5,9,-49,8,-14,-9,0,7,-43,8,-14,-9,0]
    v=solve(residual,x0)
    return v[:10],[np.r_[v[10+6*i:16+6*i],v[:2]] for i in range(2)],np.array(residual(v))
if __name__=='__main__':
    d,P,r=fit()
    print(d.round(3),'residual',np.percentile(abs(r),[50,95,100]))
    print(np.round(P,3))
    for p in P:print(pose(p,origin,angle))

