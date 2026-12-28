from align import *
from scipy.ndimage import gaussian_filter1d as blur
groups=['330-513','483-668','642-818','785-905','895-929','918-958','959-993','977-1030/1','992-1150']
def fit(part):
    m=Model('stable/'+part+(''if '/' in part else '/0'),'w')
    C=m.centres;old=np.mean(-m.cams[:,1],axis=0)
    # Resolve slow roll drift by finding the plane best fitting successive camera centres.
    Z=unit(old)
    X=unit(C[m.idx(m.t[0]/30+24)]-C[0]);Y=unit(np.cross(Z,X));X=np.cross(Y,Z)
    m.transform(np.stack([X,Y,Z]),C[0].copy())
    t=m.t/30
    path=blur(m.centres,1.8,axis=0)
    u,v=np.gradient(path[:,:2],axis=0).T
    d=np.hypot(u,v)
    return m,t,path,np.cumsum(d),np.degrees(np.arctan2(u,v))
if __name__=='__main__':
    for part in groups:
        m,t,path,s,a=fit(part)
        out=np.c_[t,s,a,[m.pose(j)[3]for j in t]]
        print(part,len(t),round(t[0],2),round(t[-1],2))
        print(' '.join('%d:%.2f/%d/%d'%tuple(row)for row in out[::15]))
        np.savez(b/('r-'+part.split('-')[0]+'.npz'),t=t,s=s,a=a,p=path,view=np.array([m.pose(j)for j in t]))
