"""Fit only orthographic plan points. Oblique and Pano2VR views are qualitative."""
from prepare import *
import numpy as np
L=HERE.parent/'local/052'
D=OUT/'052'
dorm={int(b['name'][2:-1]):b for b in B if b['name'].startswith('文园')and b['id']!='A02'}
# flat1 viewport coordinates of plan centres and NW/SE eaves
centres={1:(86,1147),2:(70,1032),3:(282,1002),4:(262,884),5:(520,978),6:(512,855),7:(498,736),8:(784,949),9:(750,827),10:(741,706),11:(344,493),12:(493,347),13:(705,238),14:(707,110),15:(496,220),16:(506,92),17:(242,78),18:(727,545),19:(290,1128),20:(216,319),21:(239,195)}
corners={2:((5,1013),(130,1050)),4:((190,871),(332,897)),5:((451,965),(590,993)),7:((423,721),(570,750)),8:((706,935),(843,961)),10:((668,686),(806,718)),11:((274,466),(423,521)),12:((420,317),(563,376)),13:((630,208),(780,267)),15:((424,195),(565,245)),16:((437,62),(580,121)),18:((641,520),(815,570)),20:((76,285),(350,357)),21:((123,159),(351,226))}
def fit(ns):
 pairs=[(centres[i],dorm[i]['centre'])for i in ns]
 pairs.extend((p,dorm[i]['footprint'][j*2])for i in ns if i in corners for j,p in enumerate(corners[i]))
 a,b=zip(*pairs)
 x=np.c_[a,np.ones(len(a))]
 m=np.linalg.lstsq(x,b,rcond=None)[0]
 return dict(matrix=m.tolist(),rms_m=float(np.sqrt(np.mean(np.sum((x@m-b)**2,axis=1)))),count=len(a))
north=fit([*range(11,19),20,21])
south=fit([*range(1,11),19])
def world(p,zone=None):
 return np.round(np.array([*p,1])@(zone or (north if p[1]<613 else south))['matrix'],3).tolist()
if __name__=='__main__':
 print(north,south)
 for i,p in centres.items():print(i,world(p),np.round(np.subtract(world(p),dorm[i]['centre']),1))

