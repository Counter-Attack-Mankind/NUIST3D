"""Tower signage, podium setbacks and both courtyards, A179.4-191.8."""
from lens import *
# Paired tie points on the main tower, stepped pedestal, wings A and B.
pix=np.array([
[[838,37],[1090,30],[778,345],[1103,536],[1181,499],[755,509],[897,464],[561,439],[550,612],[224,704],[684,621],[882,553],[1080,572]],
[[818,41],[1026,36],[769,312],[1030,469],[1087,441],[747,430],[862,403],[583,376],[587,495],[378,552],[703,513],[858,493],[1010,496]],
[[787,49],[947,49],[747,272],[948,389],[997,368],[727,345],[812,327],[601,313],[599,381],[472,408],[693,414],[797,392],[947,408]]
],float)
def anchors(t):
    za=t[0];zd=t[1]
    return np.array([[48.415,3.51,68.8],[48.42,-31.1,68.8],[48.948,11.849,24.15],[48.77,-38.228,9.81],[70.141,-38.23,9.81],[1.272,-23.64,za],[23.583,-23.64,za],[1.39,6.886,za],[-23.332,-23.244,za],[-47.52,-23.245,za],[-1.011,-20.118,zd+6.11],[23.606,-23.441,zd+5.521],[49,-35.431,zd+1.17]])
def err(t):
    pts=anchors(t[19:])
    res=np.stack([proj([*t[i:i+6],t[18],.015],pts)for i in [0,6,12]])-pix
    return np.r_[np.delete(res[:,:10],8,axis=1).ravel(),t[:18].reshape(3,6)[:,5]*18,np.diff(t[:18].reshape(3,6)[:,3])*12,np.diff(t[:18].reshape(3,6)[:,4])*15,(t[18]-997)*.087,(t[19]-24)*4,(t[20]-9.18)*5]
t=solve(err,[-68,-100,64,36,-16,0,-82,-125,71,36,-16,0,-101,-154,81,36,-16,0,997,24,9.18],scale=5)

O=np.array([-626.2452737658867,-339.41909986742195,0])
A=119.872
if __name__=='__main__':
    print(t.round(4))
    # Flow on the face supplies the non-linear fraction along the receding camera line.
    m=Model('stable/179.3-191.8/0')
    ref=m.idx(185);img=cv.cvtColor(m.frame(185),cv.COLOR_BGR2GRAY)
    mask=np.zeros_like(img);mask[65:308,804:1036]=255
    p0=cv.goodFeaturesToTrack(img,180,.018,7,mask=mask)
    track={ref:p0}
    for step in (-1,1):
        prev=img
        for i in range(ref+step,len(m.t) if step>0 else -1,step):
            curr=cv.cvtColor(m.frame(m.t[i]/30),cv.COLOR_BGR2GRAY)
            p,ok,e=cv.calcOpticalFlowPyrLK(prev,curr,track[i-step],None,winSize=(19,19))
            track[i]=p
            prev=curr
    vals=[]
    for i in range(len(m.t)):
        H,ok=cv.findHomography(p0,track[i],cv.RANSAC,1.7)
        a,b0=cv.perspectiveTransform(np.float32([[[834.,88],[962,292]]]),H)[0]
        vals.append(1/np.linalg.norm(a-b0))
    from scipy.interpolate import PchipInterpolator
    p=PchipInterpolator([vals[m.idx(x)]for x in [180,185,191]],t[:18].reshape(3,6))
    views={str(k):pose([*p(vals[i]),t[18],.015],O,A) for i,k in enumerate(m.t)}
    (b/'tech-keyframes.json').write_text(json.dumps(views))
    v={'a'+str(k):views[str(m.t[m.idx(k)])] for k in range(180,192)}
    for j,cam in enumerate([[-10,-31,6,36,6,0,74],[-62,-68,15,34,3,0,67],[9,-66,5,29,17,0,73],
            [22,-90,66,12,-17,0,62],[81,-57,4,-40,10,0,80],[74,-43,1.7,-90,7,0,66],
            [-43,-41,6,-6,11,0,74],[-65,-41,1.7,4,12,0,72],[26,-53,29,45,23,0,65],
            [92,-7,4,-90,7,0,68],[47,89,31,157,-4,0,72],[45,-112,1.7,9,11,0,56],
            [-13,-19,14,13,-7,0,76],[-39,-71,56,23,-27,0,64],[33,-44,9,-5,1,0,69],[54,-42,7.17,-62,0,0,76],[-2,-38,1.7,0,12,0,68],[0,-29,1.7,0,6,0,75],[14,-34,9,0,7,0,72],[26,-32,8,58,-4,0,64]]):
        v['tec'+str(j)]=np.r_[O+R(A)@cam[:3],cam[3]-A,cam[4:]].round(4).tolist()
    (b/'techviews.json').write_text(json.dumps(v))
