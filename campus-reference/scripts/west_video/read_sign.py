"""Local inspection of occluded or pixelated facade letters via short frame stacks.
No external OCR, generated pixels or redistributed frames.
"""
from frames import *
def average(t,box,name,r=12):
    x,y,w,h=box
    c=cv.VideoCapture(str(video))
    c.set(cv.CAP_PROP_POS_FRAMES,t*30-r)
    imgs=[c.read()[1][420:960]for i in range(r*2+1)]
    c.release()
    greys=[cv.cvtColor(a,cv.COLOR_BGR2GRAY)for a in imgs]
    s=5
    m=cv.getPerspectiveTransform(np.float32([[x,y],[x+w,y],[x+w,y+h],[x,y+h]]),np.float32([[0,0],[s*w,0],[s*w,s*h],[0,s*h]]))
    def rect(a,H):return cv.warpPerspective(a,m@H,(w*s,h*s),flags=cv.INTER_LANCZOS4)
    out=[rect(imgs[r],np.eye(3))]
    for step in [-1,1]:
        pts=np.float32([(u,v)for u in range(x-3,x+w+3,6) for v in range(y-4,y+h+4,6)])
        start=pts.copy()
        for j in range(r+step,r+step*(r+1),step):
            pp,ok,e=cv.calcOpticalFlowPyrLK(greys[j-step],greys[j],pts,None,winSize=(19,19),maxLevel=2)
            a=(ok[:,0]>0)&(e[:,0]<14)
            start,pts=start[a],pp[a]
            if len(pts)<10:break
            u,inliers=cv.findHomography(pts,start,cv.RANSAC,1.1)
            if u is None:break
            out.append(rect(imgs[j],u))
    v=np.mean(out,axis=0).astype('float32')
    s=cv.GaussianBlur(v,(0,0),4.)
    cv.imwrite(str(base/(name+'.png')),np.clip(v*2.7-s*1.7,0,255).astype('uint8'))
if __name__=='__main__':
    for row in [(224,(79,97,54,108),'newtower'),(213,(117,136,78,49),'oldgreen'),(135,(530,156,71,49),'oldred'),(223,(110,212,102,47),'rednew')]:
        average(*row)

