"""Local convention +X south across the court, +Y towards the eastern lawn."""
from lens import *
O=np.array([823,202,-10.])+R(-82.8)@np.array([1.14,1.2,0])
A=-82.8
def model():
    m=Model('stable/41.2-51.4/0')
    Y=unit(np.array([-.035,-.093,.995]))
    X=unit(np.cross(Y,[0,-1,-.093]))
    Z=np.cross(X,Y)
    m.transform(np.stack((X,Y,Z)),np.zeros(3))
    x,y,z=m.xyz.T
    mask=(x>-6)&(x<7)&(z>-2.55)&(z<5.5)&(y<23)&(m.track>=4)&(y<16+.21*(x-.55)**2)&(y>14+.13*(x-.55)**2)
    def res(p):
        cx,y0,W,L,a=p
        dx=(x[mask]-cx)*np.cos(a)+(y[mask]-y0)*np.sin(a)
        dy=-(x[mask]-cx)*np.sin(a)+(y[mask]-y0)*np.cos(a)
        d=((dx/W)**2+((dy-L)/L)**2-1)*L/2
        return np.r_[d/.09,(cx-.55)/.13,(y0-15.54)/.1,(W-8.1)/.37,(L-15.1)/.8,a/.025]
    p=solve(res,[.59,15.56,8.1,15.2,0],scale=1)
    print('hall',mask.sum(),p,'local origin',O)
    m.transform(R(.45),np.array([.60,30.09,-5.34]),1.17)
    m.transform(R(A),-R(A).T@O)
    return m
if __name__=='__main__':
    m=model()
    (b/'reading-keyframes.json').write_text(json.dumps({str(k):m.pose(k/30)for k in m.t}))
    v={'a'+str(t):m.pose(t)for t in [42,43,45,48,49,51]}
    for j,p in enumerate([[0,-28.6,1.7,0,20,0,55],[-8,-24,4,22,18,0,65],[12,-26,2,-13,16,0,75],[-10.6,-14,1.7,16,4,0,72],
         [-5.76,-15.4,1.7,23,4,0,72],[10,-30,15,-13,-10,0,68],[14,91,73,188,-37,0,51],[1,32,5,180,7,0,63]]):
        v['rd'+str(j)]=np.r_[O+R(A)@p[:3],p[3]-A,p[4:]].round(4).tolist()
    (b/'readviews.json').write_text(json.dumps(v))
