"""The two tagged bridge ways on the eastern margin. Vertical dimensions inferred."""
from model import *
from levels import grade
def bridge(way,name):
    site=Site(way['id'],'OSM bridge=yes / layer=1, R11 高度为估算',(0,0),0)
    deck=Shape();rail=Shape()
    line=np.array(sorted(way['line'],key=lambda p:p[1]))
    delta=np.diff(line,axis=0)
    stations=np.r_[0,np.cumsum(np.linalg.norm(delta,axis=1))]
    tangent=delta/np.linalg.norm(delta,axis=1)[:,None]
    n=tangent[:,::-1]*[-1,1]
    normals=np.vstack([n[0],(n[:-1]+n[1:])/2,n[-1]])
    normals/=np.sum(normals**2,axis=1)[:,None]
    length=stations[-1]
    width=way['width_m']/2
    def sample(t,d,h=0):
        p=[np.interp(t,stations,line[:,i]+normals[:,i]*d) for i in range(2)]
        return (*p,-9.95366+6.92*grade(t,115.,12.)+h)
    # Shared patch boundaries for the inlaid markings and the deck soffit.
    ticks=sorted(set([*stations,*np.arange(0,length,3)]))
    def slab(a,b,d,e,m):
        deck.plate([sample(a,d),sample(b,d),sample(b,e),sample(a,e)],m)
    for a,b in seg(ticks):
        stripe='中苑 · chalk' if int((a+b)/6)%3==1 else 'asphalt'
        edges=[-width,-5.28,-5.135,-1.858,-1.716,1.716,1.858,5.135,5.28,width]
        for i,(d,e) in enumerate(seg(edges)):
            slab(a,b,d,e,'中苑 · chalk' if i in (1,7) else stripe if i in (3,5) else 'asphalt')
        def bottom(t):return -1.14 if a>=81 else -10.18-sample(t,0)[2]
        if a==81:
            deck.plate([sample(a,width,-1.14),sample(a,-width,-1.14),
                        sample(a,-width,-10.18-sample(a,0)[2]),sample(a,width,-10.18-sample(a,0)[2])],'aggregate')
        for d in [-width,width]:
            side=[sample(a,d),sample(b,d),sample(b,d,bottom(b)),sample(a,d,bottom(a))]
            deck.plate(side if d>0 else side[::-1],'aggregate')
            # Cast barriers follow the grade with a recessed top rail.
            d*=.968
            
            ring=[(d-.15,0),(d+.15,0),(d+.096,.64),(d-.096,.64)]
            if a==0:deck.plate([sample(a,x,z) for x,z in ring[::-1]],'tile')
            if b==length:deck.plate([sample(b,x,z) for x,z in ring],'tile')
            for (u,h),(x,z) in seg(ring,True):
                deck.plate([sample(a,u,h),sample(a,x,z),sample(b,x,z),sample(b,u,h)],'tile')
            rail.beam(sample(a,d,.79),sample(b,d,.79),.105,'rail')
            rail.box(*sample(a,d,.63),.085,.085,.15,'rail')
        deck.plate([sample(a,width,bottom(a)),sample(b,width,bottom(b)),sample(b,-width,bottom(b)),sample(a,-width,bottom(a))],'aggregate')
    # Leave the crossing of R1423475405 unobstructed. Supports are estimates.
    end_first,end_last=(125.,163.) if way['id']=='R656927784_0' else (115.,151.)
    supports=[(81+end_first)/2,end_first,*np.linspace(end_last,length-23,1+ceil((length-23-end_last)/29))]
    for t in supports:
        x,y,z=sample(t,0)
        assert not (end_first<t<end_last)
        i=min(len(delta)-1,np.searchsorted(stations,t)-1)
        theta=degrees(atan2(delta[i,1],delta[i,0]))
        h=z+10.2-1.14
        q=Shape()
        q.prism(clipped(1.36,2.44,.31),-10.2,h-.85,'aggregate')
        q.loft(rect(0,0,1.36,2.44),rect(0,0,1.54,7.8),z-1.99,.77,'tile')
        q.box(0,0,z-1.22,1.56,8.06,.08,'joint')
        deck.join(q,x,y,a=theta)
    deck.plate([sample(length,-width),sample(length,width),sample(length,width,-1.14),sample(length,-width,-1.14)],'aggregate')
    deck.part(site,'高架 '+way['id'],target=name,scale=5.4)
    rail.part(site,'R11.M 高架栏杆 '+way['id'],False)

