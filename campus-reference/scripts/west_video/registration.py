"""Register the lower image onto model roads. Input coordinates in metres, x east, y north.
Arc stations from matched turns, junctions, crosswalks, stairs and walls. The cartoon icon
provides section order only. Solve orientation separately from edited travel speed.
"""
from verticals import *
from scipy.interpolate import PchipInterpolator
from shapely import LineString
from math import cos,sin,radians
data=Path('data/reconstruction/west_video')
prior=json.loads((work/'prior.json').read_bytes())
lines={k:LineString(a) for k,(a,r) in json.loads((work/'lines.json').read_bytes()).items()}
def at(x,y,angle,t,d=0):
    a=radians(angle)
    return (x+cos(a)*t-sin(a)*d,y+sin(a)*t+cos(a)*d)
def bridge(t,d):
    return at(-602.28,-236.2,30.08,t,d)
def lin(t,d):
    shift=3.35*max(0,min(1,(t+98)/13,-t/29))
    return at(-602.28,-236.2,28.2,t,d+shift)
def lake(t,d):
    return at(-643.2,-258.4,97.87,t,d)
lines['bridge']=LineString(json.loads((work/'approach.json').read_bytes())[0])
def station(key,t,d):
    l=lines[key]
    t=min(max(0,t),l.length)
    p,a,b=[np.array(l.interpolate(max(0,t+i)).coords[0])for i in (0,-.13,.13)]
    x,y=unit(b-a)
    return p+np.array([-y,x])*d
control={}
def follow(k,*knots):
    for t,s,d in knots:
        control[t]=station(k,s,d) if isinstance(k,str) else k(s,d)
follow('bridge',(0,136,1.41),(1.5,108,1.21),(3,80,1.12),(6,24,1.34),(7,5,1.19))
follow(bridge,(7.4,45.2,1.08),(8,35.4,1.04),(10,22.9,1.07),(12,10.99,1.16),(13.8,.27,1.11))
follow(lin,(15,-6.36,1.09),(16,-11.91,1.08),(17,-17.34,1.1),(18,-22.36,.93),(19,-27.22,1.22),
       (20,-31.85,1.47),(21,-36.1,2.43))
follow(lake,(22,8.74,-3.97),(23,11.57,-1.57),(24,15.61,-.71),(25,20.08,-.49),
       (26.2,25.74,-.58),(27.1,34.65,-.74),(29,53.82,-.63),(31,74.69,-.65),(34,105.42,-.74),
       (37,135.45,-.61),(40,165.07,-.74))
follow('lake',(41,.2,-.75),(42,8.49,-.78),(43,15.06,-.65),(44,21.06,-.22))
control[45]=(-671.59,-60.41)
follow('field',(46,184.71,-.46),(47.5,179.28,-.39),(50,167.22,-.21),(53,154.41,-.14),
       (57,134.75,-.32),(61,114.77,.04),(63,105.17,.41),(64,101.04,.31))
control[65]=(-758.6,-61.55)
follow('south',(66,4.26,-.24),(68,11.21,.18),(71,24.18,.32),(75,43.15,.42),(80,68.8,.34),
       (85,93.1,.41),(89,111.68,.42),(92,123.11,.46),(93,126.44,.52),(94,129.73,.57))
control.update({95:(-773.41,68.13),96:(-774.89,69.12),97:(-776.15,69.57),
                98:(-776.39,69.61),100:(-776.48,69.63),101:(-776.95,69.74),102:(-778.25,70.32)})
follow('food',(103,244.74,-3.13),(104,242.28,-1.96),(106,235.29,-.14),(109,225.15,-1.41),
       (114,203.85,-1.49),(120,171.92,-1.63),(124,148.55,-1.41),(129,120.72,-1.53),
       (131,110.34,-1.23),(132,105.85,-.38),(133,101.61,.71))
control[134]=(-927.64,81.29)
follow('west',(135,193.4,-.91),(136,188.87,-.47),(139,174.53,-.12),(141,164.22,.21),
       (145,143.77,.45),(148,128,.57),(150,117.01,.52),(153,103.28,.51),
       (157,85.08,.51),(161,67.24,.61),(165,49.33,.52),(168,36.82,.41),
       (171,25.69,-1.07),(172,22.27,-1.29),(173,19.31,-1.21),(174,16.88,-.47),(175,16.23,1.2),
       (176.1,16.54,1.88),(177,16.29,1.48),(178,16.31,.74),(179.4,16.19,.12),
       (180.2,16.23,-.12),(182,19.02,-.07),(185,27.31,-.63),(188,39.62,-.54),(191,54.31,-.54),
       (195,71.16,-.31),(198,84.16,-.32),(201,96.72,-.36),(205,112.94,-.47),
       (207,123.39,-.54),(210,140.27,-.68),(214,160.42,-.61),(218,178.69,-.49),
       (221,190.18,-.21),(222,192.86,-.34),(223,195.46,-.53))
control[224]=(-927.76,81.54)
follow('food',(225,100.93,1.32),(226,105.09,1.54),(228,116.04,1.69),(232,141.07,1.62),
       (236,168.15,1.71),(240,195.86,1.75),(243,216.26,1.65),(245,228.21,.81),(246,233.15,-.17))
control[247]=(-788.81,76.18)
follow('north',(248,6.14,-.26),(249,11.33,-.52),(252,24.67,-.97),(257,47.84,-.93),
       (262,70.27,-.92),(267,94.19,-.76),(272,114.37,-.66),(277,137.57,-.51),
       (282,163.86,-.39),(287,189.21,-.16),(290,202.72,-.21),(291,206.14,-.04))
control[292]=(-769.17,281.31)
follow('drying',(293,84.71,-.18),(294,80.54,.01),(297,65.91,-.29),
       (301,45.43,-.53),(306,21.14,-.48),(309,7.17,.42))
follow('shop',(311,91.929,1.76),(314,73.89,2.39),(318,49.42,2.56),(322,26.54,2.52),(325,12.68,2.14),
       (326,8.43,1.66),(327,4.67,1.37),(328,1.49,.08))
control[329]=(-949.17,292.28)
follow('alley',(330,30.34,.96),(331,25.86,.71),(333,17.17,.36),(335,9.35,.52),(336,6.07,.55),
       (337,3.21,.71))
control[338]=(-954.51,259.48)
follow('turn',(339,28.81,.11),(340,25.45,-.13),(341,21.63,-.29),
       (343,13.12,-.28),(345,4.97,-.18),(346,1.84,-.58))
follow('rim',(347,1.88,.79),(348,6.13,.56),(350,15.08,.23),(353,28.73,.03),
       (358,51.67,-.14),(363,74.94,-.23),(368,98.78,-.31),(373,123.16,-.42),
       (378,147.94,-.31),(381,161.53,.02),(382,165.21,.47))
control[383]=(-1022.33,97.72)
follow('food',(384,4.55,.21),(385,7.29,-.33),(386,10.08,-.793),(387,12.53,-1.079),
       (388,14.47,-1.213),(389,15.74,-1.237),(390,16.04,-1.243),(391,16.04,-1.243))
def path(t):
    knots=np.array(sorted(control))
    return PchipInterpolator(knots,np.array([control[v]for v in knots]))(t)


# Focal-locked solutions selected for overlap and absence of trajectory collapse.
# Azimuth residuals are local road-azimuth corrections in degrees. The two shorter
# stretches with no reliable translation still provide usable camera rotations.
intervals=[
 ('fast','0-12/0',0,10,-.75),
 ('fixed','0-27/0',7,26,3.8),
 ('fixed','16-50/0',21,47.6,1),
 ('sparse','40-99/1',46.2,62,-.1),
 ('fixed','57-102/0',59,92,1.5),
 ('fast','88-109/0',88,109,-15.1),
 ('fixed','89-139/0',103,128,-10.1),
 ('sparse','120-163/1',122,159,1.2),
 ('fixed','148-175/0',151,175,3.2),
 ('fast','172-182/0',172,182,-35.7),
 ('fixed','177-204/0',179,204,-.7),
 ('fixed','185-224/1',196,219,-.7),
 ('fixed','206-236/1',211,235,1),
 ('fixed','227-258/0',229,258,.7),
 ('fixed','252-302/0',254,297,3.2),
 ('sparse','288-346/1',288,346,-1.6),
 ('sparse','337-391/0',340,380,3.3),
 ('fast','374-391/0',374,391,-23.17)]
def orientations(ts):
    db=dict(np.load(work/'verticals.npz'))
    spans={str(s.file.relative_to(work/'sfm').with_suffix('')).replace(chr(92),'/'):s
            for folder in ('sparse','fixed','fast')for s in segments(folder)}
    angles=[]
    rows=[]
    for folder,key,start,end,offset in intervals:
        s=spans[folder+'/'+key]
        alt=s.angles.copy()
        align(s,db)
        a=s.angles.copy()
        # Very long straight paths have a weakly constrained vertical vanishing point.
        # Constrain low-frequency pitch using the motion plane; keep rapid banking.
        if key not in ('0-27/0','16-50/0','40-99/1','337-391/0'):
            a[:,1]=.65*alt[:,1]+.35*a[:,1]
        a[:,0]+=radians(offset)
        if key=='16-50/0':
            a[:,2]-=np.deg2rad(np.interp(s.t,[44,47,50],[0,2,7]))
        if key=='40-99/1':
            a[:,1]-=np.deg2rad(np.interp(s.t,[46,49,58,62],[0,3.7,3.8,2.8]))
        z=np.array([np.interp(ts,s.t,q) for q in a.T]).T
        if not angles:
            poses=z.copy()
            prev=end
        u=np.clip((ts-start)/max(.01,prev-start),0,1)
        if not angles:u*=0
        u=u*u*(3-2*u)
        u=np.where(ts>end,1,u)
        delta=z-poses
        delta[:,0]=np.arctan2(np.sin(delta[:,0]),np.cos(delta[:,0]))
        poses+=u[:,None]*delta
        prev=end
        angles.append(z)
        row=s.report()
        row.update(selected=[start,end],folder=folder,yaw=offset,verticals=s.support)
        rows.append(row)
    poses[:,0]=np.unwrap(poses[:,0])
    (work/'alignment.json').write_text(json.dumps(rows,indent=1,ensure_ascii=False),encoding='utf8')
    return smooth(poses,.42,axis=0)
def write(track):
    # Keep speculative fits out of the Vite import graph until explicitly selected.
    target=data if '--install-track' in sys.argv else work
    (target/'track.json').write_text('[\n'+',\n'.join(json.dumps(v,ensure_ascii=False,separators=(',',':')) for v in track)+'\n]\n',encoding='utf8')
if __name__=='__main__':
    ts=np.arange(391*5+1)/5
    plan=path(ts)
    ang=orientations(ts)
    ground=np.interp(np.arange(len(prior)),[0,6,7,8,14,15,16,17,18,22,23,24,25,26,40,41,42,43],
           [.03,.03,.062,.072,.072,.114,.213,.309,.392,.392,.365,.265,.16,.072,.072,.071,.05,.046])
    args=[arg for arg in sys.argv[1:] if arg!='--install-track']
    if args:ground=np.array(json.loads((work/args[0]/'report.json').read_bytes())['ground'])[:,1]
    for i in range(45,len(ground)):ground[i]=.046
    cam=1.075
    full=np.c_[plan[:,0],np.interp(ts,np.arange(len(ground)),ground)+cam,-plan[:,1],ang]
    full[:,:3]=np.round(full[:,:3],3)
    full[:,3:]=np.round(full[:,3:],6)
    (work/'trajectory.json').write_text(json.dumps(full.tolist(),separators=(',',':')))
    for i,key in enumerate(prior):
        key['pose']=full[i*5].tolist()
        key['between']=full[i*5+1:i*5+5].tolist()
    write(prior)
    print(len(prior),'seconds; arc m',np.linalg.norm(np.diff(plan,axis=0),axis=1).sum())
    print('extremes',np.rad2deg(ang).min(axis=0).round(1),np.rad2deg(ang).max(axis=0).round(1))
    diff=np.abs(np.diff(ang,axis=0))
    print('max rotations deg/0.2s',ts[diff.argmax(axis=0)],np.rad2deg(diff).max(axis=0).round(2))

