"""Fit walk poses to the reconstructed features and keep reprojection error per point."""
from pool_fit import *
from pool_plan import origin as ground
def estimate(t,obs,start):
    q=np.array(obs)
    def residual(x):
        z=np.r_[x[:6],x[6]*1.4,.032]
        xy=proj(z,np.c_[q[:,:2],q[:,2]+.846])/1.4
        return np.r_[((xy-q[:,3:])/7).ravel(),(x[6]-422)/26,(x[2]-start[2])/.15,x[5]/3]
    x=solve(residual,[*start,0,422])
    print(t,np.round(x,2), 'abs px median/p95',np.percentile(abs(residual(x)[:-3])*7,[50,95]).round(2))
    return pose([*x[:6],x[6]*1.4,.032],[*ground,0],angle)
def shots():
    m=Model('refit-pool')
    d,P,r=fit();p=P[0]
    scale=np.linalg.norm(p[:3]-P[1][:3])/np.linalg.norm(m.centres[m.idx(171)]-m.centres[m.idx(167)])
    m.transform(basis(p)@m.cams[m.idx(167)],m.centres[m.idx(167)].copy(),scale)
    m.transform(R(angle),-p[:3]-R(angle).T@[*ground,.846],1.)
    views={'a'+str(t):m.pose(t)for t in range(167,180)}
    # Coordinates of the corners relative to the raised forecourt
    a=[-22.35,-16.34,4.51];b=[-17.87,-16.34,4.51];c=[-17.87,-7.51,4.51];d=[-17.87,-7.51,0]
    u=[-22.35,-24.8,5.38];v=[-18.71,-.13,5.38]
    l=[-18.16,-.086,2.91];r=[-15.96,-.086,2.91]
    g=[-15.54,-6.55,.445]
    views['w890']=estimate(890,[[*u,644,177],[*a,731,184],[*b,772,177],[*c,861,175],[*d,861,226],[-8.69,-34.57,1.065,629,225],[-5.64,-45.25,-.81,193,301],[-20,-45.24,-.81,322,265]],[4,-43.2,1.54,-90,-2])
    views['w895']=estimate(895,[[*u,525,164],[*a,625,185],[*b,667,177],[*c,747,183],[*d,747,234],[-8.69,-34.57,1.065,492,220],[-1.14,-29.35,0,937,300]],[-1.1,-39.74,1.65,-57,-1])
    views['w919']=estimate(919,[[*u,7,97],[*a,351,200],[*b,412,185],[*c,561,217],[*d,561,311],[*v,633,227],[*l,645,262],[*r,677,262],[*g,643,314],[-22.35,-16.1,0,351,309]],[-8,-21.5,2.52,-55,4])
    views['w935']=estimate(935,[[*a,217,98],[*b,287,56],[*c,552,154],[*d,547,280],[*v,635,165],[*l,659,216],[*r,720,214],[*g,668,282],[-22.35,-16.1,0,216,279]],[-11,-16.4,2.52,-58,0])
    views['w944']=estimate(944,[[*l,552,142],[*r,640,137],[-15.96,-.086,.26,640,255],[-18.16,-.086,.26,553,251],[-17.92,-7.89,.06,100,456],[-18.01,-3.1,.17,469,276],[-18,-3.1,3.43,464,42],[-18.71,-3.1,3.43,392,46]],[-16.9,-8.73,2.49,-11,-5])
    views['w951']=pose([-16.67,-.64,2.48,-5,0,0,591,.032],[*ground,0],angle)
    views['w962']=pose([-1.7,-43.55,1.7,145,16,0,615,.032],[*ground,0],angle)
    views['w978']=pose([-2.7,-42.99,1.7,153,11,0,595,.032],[*ground,0],angle)
    for t,z in [(122,15.7),(127,33),(131,39.9)]:views['a'+str(t)]=[34,250.5,z,-10.2,0,0,57.4]
    return views
if __name__=='__main__':
    (b/'court-views.json').write_text(json.dumps(shots(),indent=1))

