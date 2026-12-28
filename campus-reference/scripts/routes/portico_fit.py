"""Bundle three hand-picked facade observations (1152x648) in a local frame.
Origin at the centre of the gateway at forecourt level. The 18 m opening is
a scale assumption carried over from the old steps. This is not a survey."""
import sys
sys.path[:0]=['.work/six/packages','.work/vref/fit']
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
np.set_printoptions(suppress=True,precision=3)
pix=np.array([
 [[509,203],[718,176],[456,109],[504,101],[714,61],[777,50],[517,363],[677,393],[553,333],[722,325],[553,293],[553,254],[554,241],[403,256],[405,362],[865,205],[883,351],[993,351],[715,133],[457,152]],
 [[294,191],[521,172],[233,85],[288,79],[516,51],[581,43],[300,369],[475,400],[350,337],[528,328],[350,294],[349,251],[349,237],[165,248],[167,368],[669,206],[685,355],[796,354],[518,129],[235,133]],
 [[107,145],[408,120],[32,5],[106,-2],[-1,-1],[-1,-1],[108,382],[296,427],[200,343],[414,333],[200,286],[199,230],[199,213],[-1,-1],[-1,-1],[602,166],[625,371],[772,367],[406,63],[33,70]]])
# f, radial, half-span of portal exterior, roof, cornice, beam bottom, stair height,
# stair run from piers, distance of bridge, first soffit, pitch, wall setback, bay X,
# low opening top, recessed bay top, garage width, visor edge.
guess=[740,-.015,13.6,23.7,21,16.4,2.05,5.,8,4.9,3.85,1.1,18.4,2.92,14.9,6.5,18.8]
sigma=[200,.06,.63,2.5,2,2,.19,1.8,3,.55,.4,1.4,1.2,.6,1.8,1,2.5]
guess.extend([8.0,1.68])
sigma.extend([1.3,.14])
poses=[[21,-62,-16,7,3],[21,-56,-9,7,3],[21,-39,0,6,3]]
def unpack(x):
 f,k,w,z,trim,g,h,run,b,under,step,back,wing,opening,third,l,band,stair,eye=x[:19]
 pts=np.array([[-9,0,g],[9,0,g],[-w,0,z],[-9,0,z],[9,0,z],[w,0,z],[-9,0,h],[stair,-run,0],[-9,b,under],
     [9,0,under],[-9,b,under+step],[-9,b,under+2*step],[-9,b,under+2*step+1.23],
     [-wing,back,third],[-wing,back,opening+1.1],[wing,back,third],[wing+.9,back,opening],[wing+.9+l,back-.18*l,opening],[9,0,band],[-w,0,trim]])
 return pts,x[19:].reshape(-1,5)
def error(x,show=False):
 pts,poses=unpack(x)
 residuals=list((x[:19]-guess)/sigma)
 for i,(u,y,yaw,pitch,roll) in enumerate(poses):
    cam=Rotation.from_euler('ZXY',[-yaw,pitch,roll],degrees=True)
    p=cam.inv().apply(pts-[u,y,x[18]])
    q=p[:,[0,2]]/p[:,1:2]
    proj=q*(1+x[1]*(q*q).sum(axis=1)[:,None])*[x[0],-x[0]]+[576,324]
    diff=(proj-pix[i])*(pix[i][:,:1]!=-1)
    if show:print(i,np.round(diff).astype(int).T)
    residuals.extend((diff/np.array([2]*6+[3,4,3,8,3,3,3,3,4,3,7,5,3,4])[:,None]).ravel())
    residuals.extend([(u-23)/7,roll/4,pitch/12])
    if i:residuals.append((u-poses[0][0])/1.5)
 return np.array(residuals)
if __name__=='__main__':
 sol=least_squares(error,np.r_[guess,np.ravel(poses)],loss='soft_l1',f_scale=1.6,max_nfev=140)
 print(sol.cost,sol.x[:19],2*np.degrees(np.arctan(324/sol.x[0])))
 print(unpack(sol.x)[1])
 error(sol.x,True)

