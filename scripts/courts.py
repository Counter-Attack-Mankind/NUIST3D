"""Bilinear local court frames, registered to the existing three West footprints."""
from shapely import Polygon,LineString,union_all,set_precision
def repaint(groups,sports):
    for s in sports:
        code=s['id']
        if code not in ('1057165400','1245982405','1245982406','478389350'):continue
        rows=[k for k in groups if k[0].endswith(' '+code)]
        name=rows[0][0]
        for k in rows:del groups[k]
        a,b,c,d=s['ring']
        def point(u,v):
            return tuple((1-v)*((1-u)*a[i]+u*b[i])+v*((1-u)*d[i]+u*c[i]) for i in range(2))
        areas={}
        def add(m,g):areas.setdefault(m,[]).append(g)
        def bay(x,y,w,h,kind):
            def p(u,v):return point(x+u*w,y+v*h)
            def rect(u,v,r,t):return Polygon([p(u,v),p(r,v),p(r,t),p(u,t)])
            def line(u,v,r,t):add('Chalk',LineString([p(u,v),p(r,t)]).buffer(.047,cap_style='flat'))
            basketball=kind=='Basket'
            along=kind in ('Volley','TennisSide')
            margin=.071 if basketball else .125
            g=rect(margin,margin,1-margin,1-margin)
            add(kind,g)
            add('Chalk',g.boundary.buffer(.048,join_style='mitre'))
            if along:line(.5,margin,.5,1-margin)
            else:line(margin,.5,1-margin,.5)
            if basketball:
                if code=='478389350':
                    from math import cos,sin,pi
                    for v,r,t in [(.5,.095,.052),(.25,.123,.068),(.75,.123,.068)]:
                        add('Chalk',LineString([p(.5+r*cos(i*pi/16),v+t*sin(i*pi/16)) for i in range(33)]).buffer(.05))
                    for v,s in [(.12,1),(.88,-1)]:
                        add('Chalk',LineString([p(.5+.36*cos(i*pi/24),v+s*.21*sin(i*pi/24)) for i in range(25)]).buffer(.05))
                for v,t in [(margin,.25),(.75,1-margin)]:
                    key=rect(.34,v,.66,t)
                    add('Paint',key);add('Chalk',key.boundary.buffer(.045,join_style='mitre'))
            elif kind=='Volley':
                for u in [.375,.625]:line(u,margin,u,1-margin)
            else:
                for u in [.215,.785]:
                    if along:line(margin,u,1-margin,u)
                    else:line(u,margin,u,1-margin)
                for t in [.29,.71]:
                    if along:line(t,.215,t,.785)
                    else:line(.215,t,.785,t)
                if along:line(.29,.5,.71,.5)
                else:line(.5,.29,.5,.71)
        if code=='478389350':
            base='Pitch'
            for i in range(4):
                for j in range(4):bay(i/4,j/4,.25,.25,'Basket')
        elif code=='1057165400':
            base='Paint'
            for i in range(5):
                for j in range(2):bay(i/5,j/2,.2,.5,'Basket')
        elif code=='1245982405':
            base='VolleyRim'
            for j in range(5):bay(0,j/5,1,.2,'Volley')
        else:
            base='TennisRim'
            for i in range(2):
                for j in range(2):bay(i/3,j/2,1/3,.5,'Tennis')
            for j in range(4):bay(2/3,j/4,1/3,.25,'TennisSide')
        # Each colour is a partition of one slab, including the lines.
        whole=set_precision(Polygon(s['ring']),.001)
        remaining=whole
        for mat in ['Chalk','Paint','Basket','Volley','Tennis','TennisSide']:
            if mat not in areas:continue
            g=union_all(areas[mat],grid_size=.001).intersection(remaining)
            groups[name,mat,.01]=g
            remaining=remaining.difference(g)
        groups[name,base,.01]=union_all([remaining,groups.get((name,base,.01),Polygon())])
        assert abs(sum(g.area for (k,m,z),g in groups.items() if k==name)-whole.area)<.1
