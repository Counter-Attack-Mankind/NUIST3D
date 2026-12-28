"""Convert local text to visible faces. The fonts are not embedded."""
from kit import *
fonts={}
glyphs={}
def glyph(char,font):
    if font not in fonts:fonts[font]=bpy.data.fonts.load('C:/Windows/Fonts/'+font)
    key=(font,char)
    if key not in glyphs:
        curve=bpy.data.curves.new('D10 temporary','FONT')
        curve.font=fonts[font];curve.body=char;curve.align_x='CENTER';curve.align_y='CENTER'
        curve.resolution_u=4
        o=bpy.data.objects.new('D10 glyph',curve)
        C['dual'].objects.link(o)
        bpy.context.view_layer.update()
        mesh=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        verts=[tuple(v.co) for v in mesh.vertices]
        xs,ys,z=zip(*verts)
        cx=(min(xs)+max(xs))/2;cy=(min(ys)+max(ys))/2
        size=max(max(xs)-min(xs),max(ys)-min(ys))
        glyphs[key]=([( (x-cx)/size,(y-cy)/size) for x,y,z in verts],[tuple(p.vertices)for p in mesh.polygons if p.area>1e-8])
        bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(mesh);bpy.data.curves.remove(curve)
    return glyphs[key]
def words(q,text,x,y,z,h,step,mat,theta=0,font='msyhbd.ttc',radius=None):
    start=len(q.v)
    for j,c in enumerate(text):
        if c==' ':continue
        v,f=glyph(c,font)
        at=(j-(len(text)-1)/2)*step
        n=len(q.v)
        for u,t in v:
            dx=at+u*h
            q.v.append((dx,0,z+t*h) if radius is None else (radius*sin(dx/radius),radius*(1-cos(dx/radius)),z+t*h))
        for face in f:q.face(tuple(n+i for i in face),mat)
    q.rotate(start,theta,x,y,0)

