"""Flag quadrangle south of the Reading wings. Source and uncertainties in the evidence table."""
from model import *

def textiles():
    mat=bpy.data.materials.new('R11 · 旗阵织物')
    mat.use_nodes=True
    mat.use_backface_culling=False
    nodes=mat.node_tree.nodes
    principled=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    tex=nodes.new('ShaderNodeTexImage')
    img=bpy.data.images.load(str(ROOT/'R11_flags.png'))
    img.pack()
    tex.image=img
    tex.location=(-410,210)
    mat.node_tree.links.new(tex.outputs[0],principled.inputs['Base Color'])
    principled.inputs['Roughness'].default_value=.86
    mat['credit']='Panayiotis Lipiridis · flag-icons 7.3.2 · MIT · web/public/flag-icons-LICENSE.txt'
    M['flags11']=mat

def flags(s):
    textiles()
    cloth=Shape();poles=Shape();stone=Shape()
    uv=[]
    def standard(x,y,z,h,pattern,width=1.76):
        r=.071 if h<10 else .118
        poles.round(x,y,z-.09,r*2.74,.165,'silver',r*2.56,10)
        poles.round(x,y,z+.073,r*1.78,.12,'rail',r*1.22,10)
        poles.round(x,y,z+.163,r,h-.16,'silver',r*.66,9)
        poles.round(x,y,z+h,r*.92,.11,'gold',r*1.43,8)
        poles.round(x,y,z+h+.11,r*1.43,.078,'gold',r*.19,8)
        # Same prevailing wind, slightly different phase and sag for each sheet.
        phase=x*.5+y*.202
        turn=.184+.093*sin(phase+.5)
        first=len(cloth.v)
        for i in range(9):
            u=i/8
            for j in range(4):
                v=j/3
                r0=width*u
                w=u*(.103*sin(9.27*u+phase+1.67*v)+.059*cos(13*u+phase-2*v))
                cloth.v.append((x+.034+r0*cos(turn)-w*sin(turn),y+r0*sin(turn)+w*cos(turn),
                                z+h-.13-v*width*.66-u*(.298+.078*sin(phase+4*u+v))))
                uv.append(((pattern%16*128+4.35+u*119.3)/2048,1-(pattern//16*102+4.38+v*93.2)/1024))
                if i and j:
                    n=first+i*4+j
                    cloth.face((n-5,n-4,n,n-1),'flags11')
    i=0
    for sign in [-1,1]:
        for col in range(11):
            for row in range(7):
                standard(sign*(5.62+1.965*col),-8.426+row*2.13,0,8.24,i*43%154)
                i+=1
        for y in [-7.66,-4.63,-1.61,1.41,4.43]:
            x=sign*3.446
            for offset in [-.817,.817]:
                stone.prism(move(clipped(.538,.402,.035),x,y+offset),.154,.387,'stone')
            for dx in [-.15,0,.15]:stone.box(x+dx,y,.541,.138,2.05,.066,'bronze')
    stone.prism(move(clipped(5.8,1.98,.097),0,-.7),.135,.172,'basalt')
    stone.prism(move(clipped(5.55,1.75,.055),0,-.7),.307,.761,'stone')
    stone.prism(move(clipped(5.63,1.82,.074),0,-.7),1.068,.111,'paving')
    for j in range(3):standard((j-1)*2.36,-.7,1.179,10.34+(j==1)*1.018,154+j,2.09)
    poles.part(s,'旗阵广场 · 旗杆')
    stone.part(s,'旗阵广场 · 旗台与长凳')
    obj=cloth.part(s,'旗阵广场 · 两翼与主旗',False)
    m=obj.data
    v=np.empty(len(m.loops),'i')
    m.loops.foreach_get('vertex_index',v)
    m.uv_layers.active.data.foreach_set('uv',np.array(uv,'f')[v].ravel())
    m.update()
    obj['flagsEvidence']='157 依据校方图文和字幕，阵列、旗面与顺序为示意'
    # Leave the low hedge open at the central axis (M175–186).
    for side in [-1,1]:
        for i in range(19):
            p=s.point((5.41+1.195*i)*side,6.69,.011)
            instance(s,bpy.data.meshes['Tevy · hazel-shrub'],p,i*83,'旗阵 · 侧篱',(1.55,1.36,.716+.048*sin(i)))

def reading(s,b,spec):
    quad=Site('R11-Q','旗阵广场 B20–44 / M165–187 / 雷丁楼南。排列为近似',(829.184,123.046),8.154,-10.078)
    # The comparison at B24 needs a tree line south of the junction,
    # and B41 has shade on the west edge. Move original instances out of the flag rows.
    for name in spec['reserve']:
        if name.startswith('Tree '):
            x=[777.9,786.3,794.7,803.6,814,843,851,857][spec['reserve'].index(name)]
            xy=(x,85+.126*(x-800))
        elif name=='东苑 · 灌木.002':xy=b.at(22.6,-6.75)[:2]
        elif name=='东苑 · 林下.071':xy=b.at(18.7,-7.71)[:2]
        else:xy=b.at({'东苑 · 行道.015':84,'东苑 · 行道.038':96,'东苑 · 林带.109':121,
                       '东苑 · 林带.138':132,'东苑 · 林带.223':73}[name],10.73)[:2]
        obj=S.objects[name]
        obj['r11FormerXYZ']=list(obj.location)
        obj.location=(*xy,-10.085)
        log(obj,quad,'旗阵退界与路侧遮荫')
    flags(quad)
    for i,name in [(0,'pewter0'),(2,'shell white0'),(4,'inkblue0'),(5,'shell white1'),(7,'pewter0'),
                   (9,'lacquer0'),(11,'shell white0'),(12,'pewter0')]:
        x,y,angle=b.at(spec['parking'][i],6.68+.04*sin(i))
        for solid in [True,False]:
            m=bpy.data.meshes['D10 · 停靠轿车'+('' if solid else '细部')+' '+name]
            instance(s,m,(x,y,-9.948),angle+90+(180 if i in [0,4,5,7] else 0)+.7*sin(i),
                     '雷丁西 · 停车'+(''if solid else '细部'),solid=solid)

