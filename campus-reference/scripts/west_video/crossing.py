"""Through-lobby at the 16/17 link. 05:05–05:09 and local annotation group 2.
Keep the W6 south canopy, lower flights, jambs, entrance hardware and object IDs.
"""
from model import *
from residences import wall_window
from mathutils import Matrix
g=Front(-852,268.5,-5.04245)
def rotate(p):
    x=(p.x-g.x)*g.c+(p.y-g.y)*g.s
    y=(p.x-g.x)*g.s-(p.y-g.y)*g.c
    return x,y
def opposite(r):
    x,d=rotate(r)
    return g.point(-x,-d,r.z)
def south():
    for k in ('WY16-17-stairs','W6.M WY16-17','W6.F WY16-17'):
        o=O[k]
        skip=set()
        for p in o.data.polygons:
            m=o.data.materials[p.material_index].name
            x,d=rotate(o.matrix_world@p.center)
            if m=='NUIST_Glass_Curtain' or (m=='NUIST_Frame_Aluminium' and abs(x)<.045
                and 2.613<d<2.775 and .563<p.center.z<2.62):skip.add(p.index)
        make(k,[],o,skip)
        rows=[]
        for p in o.data.polygons:
            m=o.data.materials[p.material_index].name
            rows.append((m,[opposite(o.matrix_world@o.data.vertices[i].co) for i in p.vertices]))
        tier='B' if k=='WY16-17-stairs' else k[3]
        make('V9.'+tier+' WY16-17 north',rows,collision=tier=='B')
south()
# Original body had flat walls and decorative strips on both faces.
o=O['WY16-17-body-0-0']
remove={p.index for p in o.data.polygons if p.index in (0,2) or p.index>=8}
q=g.box
for sign in [-1,1]:
    front=Front(g.x,g.y,-5.04245 if sign==1 else 174.95755)
    for j in (-1,1):
        for i in range(5):
            a=2.17+i*2.978;b=a+2.978
            x=j*(a+b)*.5
            lo,hi=min(a*j,b*j),max(a*j,b*j)
            panel(front,'VBlock',lo,hi,2.60,-.12,1.14)
            wall_window(front,'VPaint',lo,hi,2.60,1.02,4.19,x,2.65,1.091,2.192,i+sign,True)
            panel(front,'VPaint',lo,hi,2.60,4.19,2.66)
        # Fixed fanlights and side panes. Two centre door leaves pivoted into the lobby.
        front.box('V pane3',j*1.406,2.666,.521,.876,.025,2.111)
        front.box('V pane1',j*.936,2.666,2.64,1.84,.031,.59)
        front.box('V enamel',j*.943,2.704,.513,.068,.116,2.141)
        front.box('V pane2',j*.913,2.218,.546,.027,.852,2.041)
        for depth in (1.809,2.601):front.box('V enamel',j*.915,depth,.539,.073,.063,2.087)
        for z in (.538,2.558):front.box('V enamel',j*.915,2.204,z,.074,.817,.064)
        rod(front,'V rim',(j*.835,1.914,1.33),(j*.835,1.914,1.986),.019,'F')
    panel(front,'VPaint',-2.17,2.17,2.60,3.32,3.53)
    front.box('V pale',0,2.693,3.47,6.9,.268,1.17)
    front.box('V faded',0,2.652,4.627,34.14,.153,.076)
    if sign<0:letters(front,'南京信息工程大学',0,2.834,4.185,5.19,.334,'V slate')
    letters(front,'文园  16  17',0,2.834,3.786,3.76,.263,'V slate')
    for tier,rr in front.rows.items():g.rows[tier].extend(rr)
q('Granite_Pavement',0,0,.018,4.31,5.226,.479)
q('V pale',0,0,3.266,4.261,5.197,.11)
for sgn in [-1,1]:
    q('VStone',sgn*2.048,0,.49,.247,5.183,2.776)
    q('V slate',sgn*1.916,0,.497,.031,5.18,.177,'M')
    q('V enamel',0,sgn*1.311,3.214,1.43,.281,.052,'M')
make(o.name,g.rows.pop('B'),o,remove)
save(g,'WY16-17 through',False)
# Brown enclosure east of the 17 entrance. The annotated rectangle shows its solid back to the road.
lane=Front(-948.8,294.8,-3.98,1)
o=O['P8 WY lane']
def avoid(p):
    x,d=local(lane,*(o.matrix_world@p.center)[:2])
    return not (88<x<96 and -6<d<-3.1)
keep(o,avoid)
q=lane.box
for x,d,w,length in ((105.18,-7.19,6.41,.128),(102.04,-8.15,.13,2.03),(108.32,-8.15,.13,2.03)):
    q('V umber',x,d,.088,w,length,1.854)
for i in range(9):
    x=102.535+.661*i
    q('V seal',x,-8.26,.088,.59,.752,.913)
    q('V slate',x,-8.26,1.001,.635,.794,.094)
    q('V faded',x,-8.645,.719,.224,.022,.146,'M')
for i in range(47):
    q('V bronze',102.09+.134*i,-7.103,.105,.095,.049,1.797,'M')
for i in range(14):q('V bronze',102.036,-7.267-.134*i,.032,.178,.073,1.811,'M')
save(lane,'WY17 bins')
for i,k in enumerate(['T0917','西苑 · 行道.191','P8 tree.033']):
    o=O[k]
    x,y,z=lane.point(66.7+i*7.23,-4.87,-.09)
    o.location=(x,y,z)
    o['V9']='relocated from annotated WY17 forecourt to 05:12 south tree row'

