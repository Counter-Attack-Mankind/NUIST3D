"""Oblique view of Lanjiang, anchored to Yuejiang and the lane."""
from lens import *
a=np.array([[-56.87,-22.95,24.82],[-58.3,26.92,24.82],[-176.15,-24.17,27.97],[-179.05,31.23,27.97]])
obs=np.array([[[767,490],[1373,317],[340,91],[634,57]],[[786,404],[1473,261],[351,60],[653,29]]])
def err(t):
 e=np.stack([proj([*t[i:i+6],t[12],.018],a)for i in [0,6]])-obs
 e[:,1]*=.07
 e[:,3]*=.46
 return np.r_[e.ravel(),t[[5,11]]*9,(t[12]-1014)*.07,(t[3:6]-t[9:12])*5,(t[:2]-t[6:8])*3]
t=solve(err,[12,-70,67,-62,-28,0,11,-70,73,-62,-28,0,1014],scale=4)

O=np.array([-813.48592744,-405.26658395,0])
A=120.001
if __name__=='__main__':
    print(t.round(3))
    m=Model('subset-lan1/203.4-210.6/1')
    anchor=m.centres[m.idx(204)]
    v=m.centres[m.idx(209)]-anchor
    frac=(m.centres-anchor)@v/(v@v)
    p=t[:6]+frac[:,None]*(t[6:12]-t[:6])
    views={str(k):pose([*p[i],t[12],.018],O,A) for i,k in enumerate(m.t)}
    (b/'lan-keyframes.json').write_text(json.dumps(views))
    v={'a'+str(k):views[str(m.t[m.idx(k)])] for k in range(204,211)}
    for i,p in enumerate([[-43,-16,1.7,-48,13,0,79],[-45,3.413,1.7,-90,12,0,83],
          [-40,-35,15,-54,1,0,53],[-51,3.23,6.9,-90,10,0,76],[-60,-39,1.7,-57,15,0,74],
          [-113,-39,1.7,-11,10,0,69],[-143,-39,4,37,8,0,63],
          [-68,-53,93,-52,-45,0,61],[-191,4,6,85,14,0,72],[-96,-5,2.4,24,13,0,64],
          [-80,-6,46,-82,-34,0,65],[-145,35,12,168,4,0,70],[-38,-35,8,-30,3,0,75],[-20,-37,3,-77,6,0,62]]):
        v['lan'+str(i)]=np.r_[O+R(A)@p[:3],p[3]-A,p[4:]].round(4).tolist()
    (b/'lanviews.json').write_text(json.dumps(v))
