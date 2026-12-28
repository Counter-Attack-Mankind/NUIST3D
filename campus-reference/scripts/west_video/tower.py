"""LIN tower. The north-face split and glazing grid follow local nxd307/260,
not the generic ribbon window. The visible east return has six lights across
in 00:08. Geometry respects the 24/77 m levels and existing raised school sign.
"""
from model import *
from residences import wall_window
def upgrade(o,remove,body):
    frames={i:frame(o,i) for i in (2943,2944)}
    assert 21<frames[2943][1]<22 and 57<frames[2944][1]<58
    remove.update(frames)
    # Original generic bands and jambs are separate from the roof, logo and name.
    for p in o.data.polygons[2959:4341]:
        c=o.matrix_world@p.center
        for i,(g,L) in frames.items():
            u,v=local(g,c.x,c.y)
            if .057<u<L-.057 and abs(v)<.46:
                remove.add(p.index)
                break
    for i,col in enumerate(['385465','485e79','3e5869','45647e','546774','577589']):
        color('V pane tower '+str(i),col,.208,.257)
    steel=color('V tower mullion','526672',.34,.49).name
    stone=color('V tower limestone','d2ccc4',.745).name
    shade=color('V shadow joint','929293').name
    # Narrow vertical reveal and paired aluminium lights on the bridge-facing elevation.
    east,E=frames[2943]
    q=east.box
    a=5.8;b=E-1.74
    pitch=(b-a)/6
    for j in range(13):
        lo=24+j*4
        hi=lo+4
        panel(east,'VStone',0,a,0,lo,4)
        panel(east,'VStone',b,E,0,lo,4)
        for i in range(6):
            x=a+(i+.5)*pitch
            wall_window(east,stone,x-pitch*.5,x+pitch*.5,0,lo,hi,x,1.31,lo+.784,2.581,17*j+i,small=True)
            q('VStone',x+pitch*.5,.082,lo,.387,.164,4,'M')
            q(steel,x,-.061,lo+2.814,1.348,.083,.063,'M')
            q('V enamel',x,.031,lo+.741,1.56,.19,.055,'M')
        panel(east,shade,0,E,.005,lo,.027,'M')
    panel(east,'VStone',0,E,0,76,1)
    # Looking from the playing field, the glazed band is to the east.
    f,L=frames[2944]
    q=f.box
    left=.83
    end=39.37
    panel(f,'VStone',0,left,0,24,42)
    panel(f,'VStone',end,L,0,24,1.1)
    for i in range(24):
        pitch=(end-left)/24
        x=left+(i+.5)*pitch
        for j in range(10):
            lo=24.0+j*4.2
            key='V pane tower '+str((3*i+j+j//2)%6)
            panel(f,key,x-pitch*.5,x+pitch*.5,.145,lo,4.2)
            q(steel,x,.169,lo+.036,pitch,.074,.114,'M')
            q(steel,x,.179,lo+2.94,pitch,.066,.063,'M')
            q(steel,x,.176,lo+3.481,pitch,.057,.051,'M')
            if (i*8+j*29)%23==1:
                # A few tilted top-hung lights visible in the reflected sky.
                f.face('V pane tower 0',[(x+u,d,lo+z)for u,d,z in [
                    (-.674,.192,2.89),(.674,.192,2.89),(.674,.372,.69),(-.674,.372,.69)]],'M')
    for i in range(25):
        x=left+i*(end-left)/24
        q(steel,x,.187,24,.095,.263,42)
        q(stone,x,.337,24,.183,.269,42)
        if not i%2:q('V pale',x,.479,24,.055,.023,42,'M')
    q(steel,(left+end)*.5,.195,65.94,end-left,.383,.19)
    for j in range(10):
        lo=25.1+j*4.09
        panel(f,'VStone',end,40.02,0,lo,4.09)
        panel(f,'VStone',51.9,L,0,lo,4.09)
        for i in range(4):
            a=40.02+i*2.97
            wall_window(f,stone,a,a+2.97,0,lo,lo+4.09,a+1.485,1.77,lo+.707,2.647,i+j,small=True)
            q(steel,a+1.485,-.072,lo+2.103,1.784,.033,.068,'M')
        panel(f,shade,end,L,.005,lo,.025,'M')
    # Upper window rows sit behind the original independent sign.
    for j in range(2):
        z=66+3.82*j
        panel(f,'VStone',0,5.97,0,z,3.82)
        panel(f,'VStone',52,L,0,z,3.82)
        for i in range(10):
            a=5.97+i*4.603
            wall_window(f,'VStone',a,a+4.603,0,z,z+3.82,a+2.3015,3.13,z+.512,2.612,17*i+j)
    panel(f,'VStone',0,L,0,73.64,3.36)
    for i in range(6):
        panel(f,'V pane tower '+str(i),i*.802,(i+1)*.802,.177,66.01,10.74)
        q(steel,i*.802,.19,66,.086,.232,10.749,'M')
    q('VStone',L*.5,.195,76.39,L,.39,.334)
    for g in [east,f]:
        body.extend(g.rows.pop('B'))
        save(g,'tower returns',False)

