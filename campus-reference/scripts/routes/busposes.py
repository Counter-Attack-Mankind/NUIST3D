from shapely.ops import substring
from stage import *
def path(parts):
 pts=[]
 for p in parts:
    g=substring(axis(p[0]),*p[1:]) if type(p)==tuple else axis(p) if type(p)==int else p
    for q in g.coords:
        if not pts or math.dist(pts[-1],q)>.001:pts.append(q)
 return LineString(pts)
def poses():
    shots={}
    def section(g,z,stations,di=1):
        for key,c in stations.items():
            distance=g.project(Point(*c))
            u,v=(np.array(g.interpolate(min(g.length,max(0,distance+di*t))).coords[0])for t in (0,22))
            if dist(v,u)<1.4:
                v=2*u-np.array(g.interpolate(min(g.length,max(0,distance-di*8))).coords[0])
            b=v-u
            theta=degrees(math.atan2(*b))
            shots[key]=[*u,z,theta,-4.15,0,52]
    section(path([55]).reverse(),-8.12,{'b20':(797,113),'b24':(796,122),'b28':(794,134),'b34':(791,186),'b41':(786,236)},-1)
    section(path([101,100,64]),-8.17,{'b46':(777,246),'b49':(756,244),'b54':(727,242),'b58':(704,237),'b62':(659,235),'b67':(632,232),'b74':(574,224),'b79':(537,217),'b84':(501,215),'b90':(472,209),'b99':(429,206),'b104':(398,201),'b112':(370,196)})
    section(path([5]),1.91,{'b136':(240,178),'b146':(212,171),'b152':(167,164),'b160':(130,159)})
    section(path([(83,axis(83).length,0),(15,0,95.7751124273648),84]),1.85,{'b164':(123,139),'b169':(129,98),'b174':(133,59),'b180':(138,25),'b184':(141,3),'b187':(142,-14)})
    section(path([12]),1.76,{'b195':(104,-30),'b205':(48,-34),'b220':(1,-40),'b232':(-58,-47),'b239':(-136,-62),'b251':(-211,-78),'r622':(-145,-65),'r648':(75,-23),'r664':(236,-6)})
    section(path([12]),1.76,{'b262':(-288,-98),'m012':(28,-38),'m020':(95,-33)},-1)
    shots.update(quad=[832,102,-7.9,-7.44,4,0,55],flagmap=[804,102,31,42,-58,0,53],qclose=[819,134,-8.2,123,7,0,62],park=[931,126,25,4,-42,0,49],bmap=[706,238,61,272,-55,0,52],cmap=[93,54,94,24,-64,0,52],cMap2=[34,-16,43,251,-49,0,51],bwr=[671,285,16,190,-24,0,50],bws=[658,210,-8.07,12,-4,0,50])
    return shots
if __name__=='__main__':(base/'busroutes.json').write_text(json.dumps(poses()))
