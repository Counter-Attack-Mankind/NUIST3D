"""Visible court on the second-storey roof, then four planted setbacks."""
from kit import *
from pool_detail import place
def parapet(d,path,z,m='satin',h=1.06):
    for a,b in seg(path):
        n=ceil(dist(a,b)/1.488)
        for i in range(n):
            x,y=np.array(a)+(np.array(b)-a)*i/n
            d.box(x,y,z,.049,.049,h,m)
            d.box(x,y,z,.106,.1,.13,'graphite')
        d.beam((*a,z+h),(*b,z+h),.052,m)
        d.beam((*a,z+.138),(*b,z+.138),.028,m)
        v=Vector((a[1]-b[1],b[0]-a[0],0)).normalized()*.016
        d.panel([(*a,z+.146),(*b,z+.146),(*b,z+h),(*a,z+h)],tuple(v),'clear')
    d.box(*path[-1],z,.048,.048,h,m)
def border(s,u,v,z,w,h,red=False):
    # The same alpha-cut leaf atlas is shared by green and copper hedges.
    if red and 'D10 · 铜色叶篱' not in bpy.data.meshes:
        mesh=bpy.data.meshes['Tevy · hazel-shrub'].copy()
        mesh.name='D10 · 铜色叶篱'
        m=mesh.materials[0].copy()
        mesh.materials[0]=m
        m.name='D10 · 铜色叶篱 leaves'
        mat=m.node_tree
        bs=next(n for n in mat.nodes if n.type=='BSDF_PRINCIPLED')
        image=next(n for n in mat.nodes if n.type=='TEX_IMAGE' and n.image and n.image.colorspace_settings.name=='sRGB')
        mul=mat.nodes.new('ShaderNodeMixRGB')
        mul.blend_type='MULTIPLY'
        mul.inputs[0].default_value=1
        mul.inputs[2].default_value=(2.76,.059,.19,1)
        mul.location=(bs.location[0]-214,bs.location[1]+401)
        mat.links.new(image.outputs[0],mul.inputs[1])
        mat.links.new(mul.outputs['Color'],bs.inputs['Base Color'])
        mat.links.new(mul.outputs['Color'],bs.inputs['Emission Color'])
        m['gltf_ready']=True
    N=max(2,ceil(dist(u,v)/(.638*w)))
    theta=degrees(atan2(v[1]-u[1],v[0]-u[0]))
    for i,(x,y) in enumerate(np.linspace(u,v,N)):
        place(s,'D10 · 铜色叶篱' if red else 'Tevy · hazel-shrub','D10 · 藕舫楼台地植栽',x,y,z,theta+179*i+7*cos(i),[w*.936,w*.782,h*1.17*(1+.097*cos(i*4))])
def parasol(p,x,y,z,colour):
    p.loft(rect(x,y,.53,.53),rect(x,y,.49,.49),z,.156,'graphite')
    p.round(x,y,z+.149,.027,2.131,'silver',n=8)
    # Gathered cloth, eight folded ribs.
    lo=[];hi=[]
    for i in range(16):
        a=i*pi/8;r=.43 if i%2 else .183
        lo.append((x+cos(a)*r,y+sin(a)*r))
        hi.append((x+cos(a)*.069,y+sin(a)*.069))
        if i%2:p.line((*lo[-1],z+.799),(*hi[-1],z+2.172),.009,'rail',5)
    p.loft(lo,hi,z+.797,1.378,colour)
    p.round(x,y,z+2.175,.067,.073,'satin',n=7)
def seat(d,x,y,z,ang):
    i=len(d.v)
    d.box(0,0,0,1.914,.438,.049,'graphite')
    for a in [-.891,.891]:d.box(a,0,-.416,.066,.438,.421,'graphite')
    d.rotate(i,ang,x,y,z+.416)
def patio(q,d,x,y,z):
    # A white open frame on each landing, with alternating curtains and dark panes.
    q.box(x-1.202,y,z+3.527,2.512,8.472,.326,'porcelain')
    for a in [-4.094,4.094]:q.box(x-1.196,y+a,z,2.506,.269,3.57,'porcelain')
    for a in [-2.73,-1.34,0,1.34,2.73]:
        d.box(x-1.218,y+a,z+3.843,2.497,.021,.018,'joint')
    for i in range(8):
        b=y+(i-3.5)*.989
        d.box(x-.064,b,z+.024,.134,.964,3.504,'pane' if i<5 else 'ivory')
        d.box(x-.164,b-.475,z+.031,.087,.067,3.509,'graphite')
        if i>=5:
            for j in range(4):d.box(x-.134,b+(j-1.5)*.214,z+.103,.026,.111,3.213,'shell')
    for h in [.122,2.586]:d.box(x-.123,y,z+h,.147,7.999,.063,'rail')
    for i in range(6):
        d.box(x-2.477,y-4.071,z+.538*(i+1),.011,.241,.015,'joint')
    seat(d,x-1.049,y-1.153,z,90)
def plaza(s):
    m=finish_material('clear','9ac8bf',.268,.21)
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Alpha'].default_value=.265
    m.diffuse_color=(*color('9ac8bf'),.265)
    m.surface_render_method='BLENDED'
    q,d=Parts(),Parts()
    z=8.186
    parapet(d,[(-31.92,2.664),(-31.92,-22.859),(-23.284,-22.859)],z,'umber')
    for j in range(2):
        for k in range(4):
            x=-21.0925+j*1.875;y=-1.7925-2.111*k
            q.loft(rect(x,y,1.823,2.061),rect(x,y,.079,.083),z,.439,'roofglass')
            for corner in rect(x,y,1.836,2.062):d.line((*corner,z+.008),(x,y,z+.442),.02,'graphite',5)
    for a,c,w,h,r in [
        ((-23.263,-1.216),(-23.412,-8.841),1.155,.593,False),((-22.822,-3.61),(-22.839,-7.838),.991,.659,True),
        ((-17.12,-1.251),(-17.131,-8.874),1.996,.839,True),((-14.893,-1.236),(-14.85,-8.818),2.067,.711,False),
        ((-26.78,1.97),(-23.842,1.676),1.276,1.037,False),((-22.417,1.623),(-19.882,1.754),1.219,.756,True),
        ((-18.96,1.792),(-12.671,1.667),1.044,.701,False),((-11.345,1.199),(-7.332,.99),1.857,.646,False),
        ((-6.346,1.481),(2.624,1.887),1.472,.756,False),((2.929,.931),(2.948,-6.811),1.445,.763,False)]:
        border(s,a,c,z,w,h,r)
    parapet(d,[(-17.092,.782),(-13.777,1.843),(-13.776,-9.391),(-16.982,-10.994)],z,'umber')
    for i in range(3):
        q.box(-13.561+i*.414,-4.127,z,.414,9.923,.151*(3-i),'dressed')
    seat(d,-24.027,-5.315,z,90)
    seat(d,-9.446,-3.774,z,16)
    seat(d,-8.391,-4.458,z,-57)
    parasol(d,-23.624,-7.824,z,'redcloth')
    parasol(d,-25.522,-16.487,z,'redcloth')
    for x,y in [(-2.825,-2.965),(-4.76,-2.631)]:
        d.round(x,y,z,.064,1.68,'bronze',.033,7)
        for k in range(4):
            a=x+.673*cos(k*1.572);c=y+.619*sin(k*1.572)
            d.line((x,y,z+.962),(a,c,z+1.944),.039,'bronze',6,.015)
            place(s,'Tevy · hazel-shrub','D10 · 藕舫楼台地小乔',a,c,z+1.516,99*k,[1.003,.821,1.215+.222*sin(k)])
        place(s,'Tevy · hazel-shrub','D10 · 藕舫楼台地小乔',x,y,z+1.02,90,[1.423,1.426,2.139])
    for j in range(5):
        x=-23.17+9*j;y=-18.583;h=z if not j else 12.213+(j-1)*4.02
        patio(q,d,x,y,h)
        if j==0:continue
        parapet(d,[(x-.154,-22.882),(x-8.791,-22.882),(x-8.791,-14.236),(x-.106,-14.236)],h)
        for yy,ss in [(-21.97,1),(-15.136,-1)]:
            border(s,(x-7.99,yy+.233*ss),(x-6.334,yy-.238*ss),h,1.122,.522)
            border(s,(x-5.574,yy-.461*ss),(x-3.972,yy-.527*ss),h,.627,.294,j==1)
        if j%2:seat(d,x-5.439,y+.156,h,90)
        else:
            parasol(d,x-5.861,y+1.028,h,'ivory')
            d.round(x-5.433,y,h,.048,.77,'graphite',n=8)
            d.round(x-5.433,y,h+.766,.523,.046,'graphite',n=16)
            for k in range(4):
                a=x-5.433+.883*cos(k*pi/2+.456);b=y+.858*sin(k*pi/2+.456)
                d.round(a,b,h+.439,.206,.044,'coated',n=9)
                for i in range(4):
                    u=.132*cos(i*pi/2);v=.132*sin(i*pi/2)
                    d.line((a+u,b+v,h+.456),(a+1.281*u,b+1.281*v,h),.016,'graphite',5)
    for i in range(8):
        x=-11.519+4.404*i
        border(s,(x-.498,-24.786),(x+.512,-24.79),.31,.894,.49,True)
        border(s,(x-.436,-23.862),(x+.464,-23.821),.31,1.291,.733)
    q.create(s,'藕舫楼 · 天窗、层间门廊及内院台阶')
    d.create(s,'藕舫楼 · 玻璃护栏和庭院家具',False)

