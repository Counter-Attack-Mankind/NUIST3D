"""Metric camera estimates from correspondences. Local +X right, +Y forward, +Z up."""
from align import *
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
def basis(p):
    yaw,pitch,roll=p[3:6]
    return Rotation.from_euler('ZXZ',[-yaw,90+pitch,roll],degrees=True).as_matrix()@np.diag([1,-1,-1])
def proj(p,points):
    cam=(np.array(points)-np.array(p[:3]))@basis(p)
    q=cam[:,:2]/cam[:,2:]
    return q*(1+p[7]*np.sum(q*q,1,keepdims=True))*p[6]+[672,378]
def hit(p,pixels,i,h):
    q=(np.array(pixels)-[672,378])/p[6]
    rays=q.copy()
    for _ in range(6):rays=q/(1+p[7]*(rays*rays).sum(1,keepdims=True))
    d=np.c_[rays,np.ones(len(q))]@basis(p).T
    return np.array(p[:3])+d*((h-p[i])/d[:,i])[:,None]
def pose(p,origin=(0,0,0),angle=0):
    return np.r_[np.array(origin)+R(angle)@p[:3],p[3]-angle,p[4:6],np.rad2deg(2*np.arctan(378/p[6]))].round(5).tolist()
def solve(res,x0,loss='soft_l1',scale=2):
    return least_squares(res,x0,loss=loss,f_scale=scale,x_scale='jac',max_nfev=1000,ftol=1e-10).x

