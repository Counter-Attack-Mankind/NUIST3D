"""Additive P496 / P500 pass. Run on the saved env1 scene. See data/environment/water.md."""
import bpy
import runpy
from pathlib import Path
from math import atan2, hypot
from mathutils import Vector

def install():
    scene = bpy.context.scene
    if scene.get('river_patch') == 'P496-P500':
        return
    assert scene.get('road_patch') == 'env1'
    bridge = next(o for o in scene.objects if o.name.startswith('E-495 '))
    assert (bridge.location-Vector((623.41,407.45,-10))).length < .001
    geo = runpy.run_path(str(Path(__file__).with_name('geometry.py')))
    Kit, rect = geo['Kit'], geo['rect']
    geo['C']['riparian'] = next(o for o in scene.objects if '群英河 · 临水步道平台' in o.name).users_collection[0]
    for key in ('stone','chalk','slate'):
        geo['M'][key] = bpy.data.materials['中苑 · '+key]
    for key,colour in [('River limestone',(.49,.51,.49)),('River steel',(.19,.215,.22)),('River granite',(.24,.255,.25))]:
        mat = bpy.data.materials.get(key) or bpy.data.materials.new(key)
        mat.diffuse_color = (*colour,1)
        mat.metallic = .54 if key.endswith('steel') else 0
        mat.roughness = .37 if mat.metallic else .79
        geo['M'][key] = mat
    pale,metal,dark = 'River limestone','River steel','River granite'

    def place(q,name,x,y,z,a):
        obj = q.finish(name,'riparian')
        obj.location = (x,y,z)
        obj.rotation_euler.z = a
        obj['reference'] = 'data/environment/water.md'
        obj['estimated'] = True
        assert not obj.data.validate()
        return obj

    # Local x follows bank downstream. Keep platform openings and both bridge approaches clear.
    west = lambda y: 613.472 + (403-y)*(657.221-613.472)/(403-241.791)
    for start,end in [(401,340),(326,269)]:
        x = west(start)
        dx,dy = west(end)-x,end-start
        length = hypot(dx,dy)
        count = round(length/2.5)
        q = Kit()
        for j in range(count+1):
            u = j*length/count
            q.box(u,-.22,.13,.22,.22,.14,dark)
            q.loft(rect(u,-.22,.18,.18),rect(u,-.22,.14,.15),.27,.91,pale)
            q.box(u,-.22,1.18,.2,.21,.05,pale)
            q.loft(rect(u,-.22,.2,.21),rect(u,-.22,.15,.16),1.23,.035,pale)
        for j in range(9):
            q.box(length/2,-.22,.29+j*.103,length,.034,.034 if j<8 else .055,metal)
        place(q,'群英河 · 西岸护栏 '+str(start),x,start,-10,atan2(dy,dx))

    # Section across the waterline. Offset positive into the canal on both banks.
    def edge(a,b,side):
        dx,dy=b[0]-a[0],b[1]-a[1]
        length=hypot(dx,dy)
        q=Kit()
        profile=[(-.53,-.14),(.08,-.14),(.08,.035),(-.39,.035),(-.53,-.07)]
        if side<0: profile.reverse()
        q.prism([(v*side,h) for v,h in profile],0,length,dark)
        q.v=[(u,v,h) for v,h,u in q.v]
        n=round(length/1.25)
        for i in range(n):
            u=(i+.5)*length/n
            q.box(u,-.16*side,.035,length/n-.009,.52,.095,pale if i%3 else 'stone')
        place(q,'群英河 · 驳岸 '+str(a[1])+(' 西' if side>0 else ' 东'),*a,-10,atan2(dy,dx))
    for s,e in [(401,340),(326,269)]:
        edge((west(s),s),(west(e),e),1)
    east=[(635.653,400.976),(655.026,326.751),(661.715,302.077),(675.466,253.677)]
    for a,b in zip(east,east[1:]):
        edge(a,b,-1)

    # Improve existing decks without changing deck elevation or footprint.
    for o in list(scene.objects):
        if '群英河 · 临水步道平台' not in o.name: continue
        q=Kit()
        for j in range(6):
            q.box(0,1.4,.29+.136*j,12,.028,.028,metal)
        for j in range(-6,7):
            q.box(j,1.4,.03,.14,.14,.13,metal)
        q.box(0,1.504,-.09,13,.032,.18,dark)
        place(q,'群英河 · 平台横索',*o.location,o.rotation_euler.z)

    q=Kit()
    for sign in [-1,1]:
        y=1.74*sign
        for i in range(-24,25,3):
            x=i*.41
            h=.08+(24-abs(i))*.108
            q.box(x,y,h,.232,.235,1.125,pale)
            q.box(x,y,h+1.125,.254,.255,.057,pale)
            q.loft(rect(x,y,.254,.255),rect(x,y,.194,.2),h+1.182,.045,pale)
            q.box(x,y,h,.278,.266,.17,'stone')
            if i<24:
                rise=.324 if i<0 else -.324
                for offset in [.24,.67,1.05]:
                    q.beam((x,y,h+offset),(x+1.23,y,h+offset+rise),.158,pale)
    # P496 shows the plaque against the south railing.
    q.box(0,-1.594,2.84,1.81,.1,.46,pale)
    for h in [2.84,3.265]:
        q.box(0,-1.534,h,1.84,.04,.035,'stone')
    place(q,'聚贤桥 · 石栏与题名板',*bridge.location,bridge.rotation_euler.z)
    curve=bpy.data.curves.new('聚贤桥题名','FONT')
    curve.font=bpy.data.fonts.load('C:/Windows/Fonts/simhei.ttf',check_existing=True)
    curve.body='聚 贤 桥'
    curve.align_x=curve.align_y='CENTER'
    curve.size=.34
    obj=bpy.data.objects.new('聚贤桥题名',curve)
    scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.curves.remove(curve)
    q=Kit()
    q.v=[(-v.co.x,-1.54,3.07+v.co.y) for v in mesh.vertices]
    for f in mesh.polygons:q.face(tuple(f.vertices),'slate')
    bpy.data.meshes.remove(mesh)
    place(q,'聚贤桥 · 题名',*bridge.location,bridge.rotation_euler.z)
    scene['river_patch']='P496-P500'
    print('River installed',len(q.f))

install()
