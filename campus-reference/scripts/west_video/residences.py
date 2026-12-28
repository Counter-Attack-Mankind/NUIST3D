"""Dormitory modules. Reference windows 45–94, 149–205, 249–337 s."""
from model import *
import south_block
import north_block
import field_block
import terrace
import re
from collections import defaultdict
from itertools import chain
docs=json.loads((root/'data/west/review.json').read_bytes())['north_to_south']
buildings={int(re.search(r'文园(\d+)',a['name'])[1]):a['id'] for a in docs if re.search(r'文园(\d+)',a['name'])}
def window(g,x,d,sill,w,h,seed,bars=False,small=False,depth=.16):
    a=x-w/2;b=x+w/2;t=sill+h
    back=d-depth
    glass='V pane'+str((seed*19+seed//5)%6)
    panel(g,glass,a,b,back,sill,h)
    # Reveal returns, metal window frames and projecting stone drip.
    for v,sg in ((a,1),(b,-1)):
        g.face('V faded',[(v,k,z) for k,z in [(d,sill),(d,t),(back,t),(back,sill)]][::sg])
        panel(g,'V enamel',v if sg>0 else v-.052,v+.052 if sg>0 else v,back+.021,sill,h,'M')
    g.face('Granite_Grey',[(a,d,t),(b,d,t),(b,back,t),(a,back,t)])
    g.face('V enamel',[(a,back,sill),(b,back,sill),(b,d+.042,sill),(a,d+.042,sill)])
    panel(g,'V enamel',a-.04,b+.04,d+.042,sill-.047,.047,'M')
    for y in [sill,t-.047]:
        panel(g,'V enamel',a,b,back+.026,y,.047,'M')
    n=2 if small else 3 if w<2.16 else 4
    for i in range(1,n):
        u=a+w*i/n
        panel(g,'V enamel',u-.022,u+.022,back+.033,sill,h,'M')
    if not small:
        panel(g,'V enamel',a,b,back+.039,t-.37,.04,'M')
        if seed%4==1:
            panel(g,'V frosted',a+.064,a+w*.23,back+.004,sill+.04,h-.42,'M')
    if bars:
        for i in range(1,int(w/.116)):
            u=a+w*i/int(w/.116)
            panel(g,'Metal_Railing',u-.011,u+.011,d-.025,sill,h,'F')
        for y in (.22,h-.2):
            panel(g,'V enamel',a,b,d-.018,sill+y,.029,'F')
def wall_window(g,mat,a,b,d,lo,hi,center,w,sill,h,seed,bars=False,small=False):
    l,r=center-w*.5,center+w*.5
    assert a<=l<r<=b and lo<sill<sill+h<hi,(lo,sill,h,hi)
    panel(g,mat,a,b,d,lo,sill-lo)
    panel(g,mat,a,b,d,sill+h,hi-sill-h)
    panel(g,mat,a,l,d,sill,h)
    panel(g,mat,r,b,d,sill,h)
    window(g,center,d,sill,w,h,seed,bars,small)
def unit(g,x,z,i):
    g.box('V enamel',x,.235,z,.78,.336,.52,'M')
    # Condenser fan guard, compressor cover and standoff brackets
    u=x-.10;t=z+.26
    fan=[(u+.211*cos(tau*j/16),.407,t+.211*sin(tau*j/16)) for j in range(16)]
    g.face('V seal',fan[::-1],'M')
    for j in range(-4,5):
        a=sqrt(.205**2-(.043*j)**2)
        panel(g,'Metal_Railing',u-a,u+a,.411,t+.043*j-.005,.01,'F')
    panel(g,'V faded',x+.18,x+.19,.408,z+.01,.49,'M')
    panel(g,'V navy' if i%3 else 'Sign_Red',x+.25,x+.345,.409,z+.32,.039,'F')
    for v in [x-.288,x+.288]:
        g.box('Metal_Railing',v,.21,z-.044,.042,.42,.044,'F')
        g.box('Metal_Railing',v,.022,z-.18,.039,.045,.18,'F')
def core(g,L,num):
    if num in (1,2,3,19):return south_block.stair_core(g,L,num)
    if num in (12,13,14,15,16) and abs(local(north_block.f,*g.point(L*.5,0,0)[:2])[0])<15:
        return north_block.end(g,L,num)
    # Set-back main wall and the projecting end stair bay with small high-level lights.
    c=L*.51; w=min(6.55,L*.39)
    a=c-w*.5;b=c+w*.5
    depth=1.02 if num not in (4,8,12,18) else .42
    slit=num in [5,6,7,8,9,10,13,14,15,16,17]
    for j in range(6):
        lo=3*j if j else -.08;hi=3*(j+1)+(.20 if j==5 else 0)
        mat='VBlock' if j==0 else 'VPaint'
        panel(g,mat,0,a,0,lo,hi-lo)
        panel(g,mat,b,L,0,lo,hi-lo)
        for x,sg in [(a,-1),(b,1)]:
            g.face(mat,[(x,d,z) for d,z in [(0,lo),(depth,lo),(depth,hi),(0,hi)]][::sg])
        if slit or not j:
            wall_window(g,mat,a,b,depth,lo,hi,c,1.21,3*j+1.84,.39,j+num,j==0,True)
        else:panel(g,mat,a,b,depth,lo,hi-lo)
    g.box('VPaint',c,depth*.5,18.2,w,depth,1.82)
    g.box('V enamel',c,depth*.5,20.02,w+.1,depth+.14,.106)
    if num in (1,2,3,4,5,6,7,8,9,10,12,13,14,15,16,17,18,19):
        x=a*.57 if num not in (4,19) else b+(L-b)*.5
        g.box('V navy',x,.046,3.21,1.27,.09,.59,'M')
        g.box('V white',x+.374,.096,3.21,.512,.018,.59,'M')
        letters(g,'文园',x-.247,.105,3.53,.62,.32)
        letters(g,str(num),x+.375,.114,3.52,.43,.4,'Sign_Red')
def longwall(g,L,num,side):
    if num in (20,21) and side==3:
        terrace.core(g,L,num)
        L-=7.36
    n=max(7,round((L-1.6)/3.80))
    width=(L-1.6)/n
    base='V cream' if num in (20,21) else 'VPaint'
    for j in range(6):
        lo=3*j if j else -.08;hi=3*(j+1)+(.2 if j==5 else 0)
        mat=base if j else 'VBlock'
        panel(g,mat,0,.8,0,lo,hi-lo)
        panel(g,mat,L-.8,L,0,lo,hi-lo)
        for i in range(n):
            a=.8+width*i;b=a+width
            if num==18 and side==1 and j==0 and i==1:
                north_block.stair18(g,a,b)
                continue
            x=a+width*.495
            s=num*131+i*23+j*17+side
            # Pairs of short bathroom vents between alternating main bays.
            gap=min(.88,.205*width)
            v=a+gap if i%2==0 else b-gap
            left,right=(v,b) if i%2==0 else (a,v)
            x=(left+right)/2
            w=min(2.24,(right-left)*.72)
            wall_window(g,mat,left,right,0,lo,hi,x,w,j*3+.87,1.56,s,bars=not j)
            l,r=(a,v) if i%2==0 else (v,b)
            wall_window(g,mat,l,r,0,lo,hi,(l+r)/2,gap*.8,j*3+2.01,.38,s+5,bars=not j,small=True)
            if j or i%3==0:
                unit(g,x+(.34 if i%2 else -.34)*w,j*3+.275,i+j)
        if not j:panel(g,'V faded',0,L,.012,2.97,.047,'M')
    for i in range(1,n,4):
        x=.8+i*width
        rod(g,'V enamel',(x,.076,.08),(x,.076,18.42),.055,'M')
        for j in range(6):g.box('Metal_Railing',x,.068,j*3+.6,.144,.146,.043,'F')
    for a,b in [(0,.8),(L-.8,L)]:g.box('VPaint',(a+b)*.5,0,18.18,b-a,.28,.56)
    g.box('VPaint',L*.5,0,18.74,L,.29,.16)

def dorms():
    # Only elevations with a sight line from the recorded route. Preserve their reverse sides and WY17 north.
    targets={1:[2,1,3],2:[2,1,3],3:[0,1,3],4:[0,3],5:[1,2,3],6:[2,1,3],7:[2,1,3],
             8:[0,1,3],9:[0,1,3],10:[0,1,3],11:[1],12:[2,1,3],13:[0,1,3],14:[0,1,3],
             15:[2,1,3],16:[2,1,3],17:[0,2],18:[0,1],19:[0,1,3],20:[0,3],21:[0,3]}
    for num,sides in targets.items():
        o=find(buildings[num]); detail=find('WY%02d'%num)
        frames={i:frame(o,i) for i in sides}
        # Drop original ribbon panels on the selected elevations only; preserve stair roofs.
        def affected(obj,poly):
            v=obj.matrix_world@poly.center
            if v.z>18.15:return False
            if num==17 and obj==o and poly.index>=557:return False
            for i,(g,L) in frames.items():
                a,d=local(g,v.x,v.y)
                if -.5<a<L+.5 and abs(d)<.82:return True
            return False
        keep(detail,lambda p:not affected(detail,p))
        remove={p.index for p in o.data.polygons if p.index in sides or p.index>7 and affected(o,p)}
        rows=[];bins=defaultdict(list)
        for side,(g,L) in frames.items():
            if side in [0,2]:core(g,L,num)
            else:longwall(g,L,num,side)
            for tier,rr in g.rows.items():
                if tier=='B':rows.extend(rr)
                else:bins[tier].extend(rr)
        make(o.name,rows,o,remove)
        for t,rr in bins.items():
            make(f'V9.{t} WY{num:02d}',rr,collision=False)
        print('Dorm',num,len(rows),flush=True)
def inset_wy17():
    # The camera solve along the lane gives ~12 m between the two walls, not the
    # old 9 m. Anchor the unseen south wall and the 16/17 link to their W6 positions.
    # Move all northern W6 reveals and AC units as one piece. Absorb the depth
    # difference in the blank return panels and the roof pitches, not the stair core.
    axis=Front(-902.9365,276.683,-3.285,1)
    inset=3.173
    for o in [find('W862959378'),find('WY17'),O['Ridge-17'],O['W6.M WY17 north'],
              O['W6.F WY17 north'],O['V9.M WY17'],O['V9.F WY17']]:
        if o.data.users>1:o.data=o.data.copy()
        m=o.matrix_world
        inv=m.inverted()
        moved=0
        for v in o.data.vertices:
            pt=m@v.co
            x,d=local(axis,*pt.xy)
            if d< -9.23:continue
            weight=.5+.5*copysign(min(1,max(0,(abs(d)-3.98)/5.25)),d)
            v.co=inv@Vector(axis.point(x,d-inset*weight,pt.z))
            moved+=1
        if moved:
            o.data.update()
            o['V9']='05:11–05:25 · fitted northern setback'
            if o.name.startswith('W862959378'):
                for i,m in enumerate(list(o.data.materials)):
                    alt={'NUIST_Skirting':'NUIST_VBlock','NUIST_Wall_Ivory':'NUIST_VPaint'}.get(m.name)
                    if alt:o.data.materials[i]=materials[alt]
                uv(o)
def links():
    for label in ['1-2','19-3','3-4','8-9','9-10','13-14','15-16']:
        # Existing stair assets, entrance landings and WY9-10 double doors remain independent.
        name='WY'+label
        side=0 if label in ['1-2','15-16','16-17'] else 2
        bodies=[o for o in O if o.name.startswith(name+'-body')]
        for o in bodies:
            g,L=frame(o,side)
            if L<9:
                if label=='19-3':
                    for i in range(3):
                        a=i*L/3;b=a+L/3
                        panel(g,'VBlock',a,b,0,-.12,1.16)
                        wall_window(g,'VPaint',a,b,0,1.04,4.15,(a+b)/2,b-a-.22,1.07,2.19,i,True)
                    south_block.terrace(g,L,4.15,label)
                    make(o.name,g.rows.pop('B'),o,{p.index for p in o.data.polygons if p.index==side or p.index>=8 and abs(local(g,*(o.matrix_world@p.center)[:2])[1])<.44})
                    save(g,name,False)
                continue
            high=max((o.matrix_world@v.co).z for v in o.data.vertices)
            if label in ('1-2','19-3','3-4','13-14','15-16'):
                south_block.terrace(g,L,high,label)
            door=L*.5
            if label in ('13-14','15-16'):north_block.lobby(g,L,door)
            if label=='19-3':door=L*.42
            width=4.36
            for a,b in [(0,door-width/2),(door+width/2,L)]:
                n=max(1,round((b-a)/2.85))
                for j in range(n):
                    left=a+(b-a)*j/n;right=left+(b-a)/n
                    panel(g,'VBlock',left,right,0,-.12,1.16)
                    wall_window(g,'VPaint',left,right,0,1.04,min(4.22,high),(left+right)/2,(right-left)-.184,1.07,2.18,j+2,True)
            panel(g,'VPaint',door-width/2,door+width/2,0,-.12,.613)
            panel(g,'VPaint',door-width/2,door+width/2,0,3.34,.88)
            panel(g,'VPaint',0,L,0,4.22,high-4.22)
            if label in ('1-2','13-14','9-10'):
                panel(g,'Glass_Curtain',door-width/2,door+width/2,-.09,.493,2.847)
            else:
                g.opening(door,.085,.497,width,2.843,.31,'V enamel',4,True)
                g.box('V enamel',door,.06,3.29,5.26,.32,min(1.18,high-3.29))
                g.box('Glass_Window',door,1.05,3.22,5.26,2.11,.076)
                for i in range(-2,3):g.box('Metal_Railing',door+1.26*i,1.05,3.188,.062,2.12,.09,'M')
                for j in range(3):g.box('Granite_Grey',door,1.78-j*.348,-.08,4.72,.348,.287+.145*j)
                g.box('Granite_Pavement',door,.42,-.07,4.72,.99,.567)
            for sign in [-1,1]:g.box('VPaint',door+sign*(width/2+.117),.075,.04,.24,.203,3.42)
            remove={p.index for p in o.data.polygons if p.index==side or p.index>=8 and abs(local(g,*(o.matrix_world@p.center)[:2])[1])<.44}
            make(o.name,g.rows.pop('B'),o,remove)
            save(g,name,False)
south_block.prepare(buildings)
north_block.prepare(buildings)
field_block.prepare(buildings)
terrace.prepare(buildings)
dorms()
inset_wy17()
links()
