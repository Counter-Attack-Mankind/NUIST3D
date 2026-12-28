"""Create a reference-free, editable Blender copy, or verify that copy after reopening it."""
from pathlib import Path
from math import pi,atan2,sin,cos,tan,radians
import hashlib, json
import bpy
from mathutils import Matrix, Vector

root=Path(__file__).resolve().parents[2]
source=root/'NUIST.blend'
path=root/'data/reconstruction/west_video/track.json'
chapters={0:'过桥',12:'临江楼',21:'田径场东侧',41:'天鹅湖转弯',45:'文园 8 幢',
    64:'文园 5 至 10 幢',96:'正气路',124:'老食堂',147:'文园南区',174:'掉头',
    204:'新食堂',225:'社区服务楼',249:'文园北区',292:'文园 16、17 幢',
    310:'长望西街',332:'西北台阶',345:'西侧支路',381:'食堂路'}
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def poses(track):
    return [pose for v in track for pose in [v['pose'],*v['between']]]
def curves(o):
    anim=o.animation_data
    for layer in anim.action.layers:
        for strip in layer.strips:
            bag=strip.channelbag(anim.action_slot)
            if bag:yield from bag.fcurves

def make(scene,cam,track,dest):
    filename=dest.parent/'West-Video.blend'
    assert Path(bpy.data.filepath).resolve()==source
    if filename.exists():raise FileExistsError(filename)
    assert not scene.timeline_markers
    scene['V9 master SHA256']=digest(source)
    scene['V9 track SHA256']=digest(path)
    scene['V9 camera']='原片秒数 × 30 + 1。仅供沿线预览。主工程为 NUIST.blend。'
    scene.frame_start=1
    scene.frame_end=11752
    scene.use_preview_range=False
    scene.render.fps=30
    scene.render.fps_base=1
    scene.render.pixel_aspect_x=scene.render.pixel_aspect_y=1
    scene.render.filepath='//'+dest.name+'/frame-'
    scene.render.use_overwrite=False
    scene.sync_mode='FRAME_DROP'
    rig=bpy.data.objects.new('西苑 · 位置和航向',None)
    rig.empty_display_size=.08
    scene.collection.objects.link(rig)
    cam.parent=rig
    cam.name='西苑 · 视频相机 84°'
    cam.data.passepartout_alpha=1
    cam.rotation_mode='ZXY'
    # Rz(yaw) on the parent, then Rx(pi/2+pitch) Rz(roll) on the camera.
    yaw=None
    for i,(x,z,y,a,p,r) in enumerate(poses(track)):
        yaw=a if yaw is None else yaw+atan2(sin(a-yaw),cos(a-yaw))
        rig.location=(x,-y,z)
        rig.rotation_euler.z=yaw
        cam.rotation_euler=(pi/2+p,0,r)
        f=1+6*i
        rig.keyframe_insert(data_path='location',frame=f)
        rig.keyframe_insert(data_path='rotation_euler',index=2,frame=f)
        for j in (0,2):cam.keyframe_insert(data_path='rotation_euler',index=j,frame=f)
    for obj in (cam,rig):
        for curve in curves(obj):
            for key in curve.keyframe_points:key.interpolation='LINEAR'
            curve.update()
    for t,label in chapters.items():
        scene.timeline_markers.new(f'{t//60:02d}:{t%60:02d}  {label}',frame=1+30*t)
    scene.frame_set(1+30*311)
    for o in bpy.context.selected_objects:o.select_set(False)
    bpy.context.view_layer.objects.active=cam
    cam.select_set(True)
    for area in bpy.context.screen.areas:
        if area.type!='VIEW_3D':continue
        v=area.spaces.active
        v.camera=cam
        v.overlay.show_overlays=False
        v.clip_end=2000.
        v.shading.type='SOLID'
        v.shading.light='STUDIO'
        v.shading.color_type='TEXTURE'
        v.shading.show_cavity=True
        v.shading.cavity_type='WORLD'
        v.region_3d.view_perspective='CAMERA'
        v.region_3d.view_camera_zoom=12.
        v.region_3d.view_camera_offset=(0,0)
    bpy.ops.wm.save_as_mainfile(filepath=str(filename),compress=True,copy=True,relative_remap=False)
    print('Made',filename,digest(filename))

def check():
    scene=bpy.context.scene
    assert scene['V9 master SHA256']==digest(source)
    assert scene['V9 track SHA256']==digest(path)
    assert scene.render.fps==30 and scene.render.fps_base==1
    assert scene.frame_start==1 and scene.frame_end==11752 and len(scene.timeline_markers)==len(chapters)
    assert len([i for i in bpy.data.images if not i.packed_file])==0
    cam=scene.camera
    assert cam and cam.parent
    assert abs(cam.data.lens-cam.data.sensor_height/(2*tan(radians(42))))<1e-5
    assert cam.data.sensor_fit=='VERTICAL' and scene.render.resolution_x/scene.render.resolution_y==4/3
    data=poses(json.loads(path.read_bytes()))
    fs=[*curves(cam.parent),*curves(cam)]
    assert len(fs)==6 and all(len(c.keyframe_points)==len(data) for c in fs)
    errors=[0.,0.]
    for f in range(1,11753):
        # Evaluate every curve cheaply and cross-check the composed scene at selected frames.
        idx=min((f-1)/6,len(data)-1)
        j=int(idx)
        a,b=data[j],data[min(j+1,len(data)-1)]
        x,z,y,_,p,r=[v+(w-v)*(idx-j)for v,w in zip(a,b)]
        angle=a[3]+atan2(sin(b[3]-a[3]),cos(b[3]-a[3]))*(idx-j)
        rot=Matrix.Rotation(angle,3,'Z')@Matrix.Rotation(pi/2+p,3,'X')@Matrix.Rotation(r,3,'Z')
        at=Vector((x,-y,z))
        if f in (1,2,307,4000,5228,6701,9331,10122,11731,11752):
            scene.frame_set(f)
            pos=cam.matrix_world.translation
            matrix=cam.matrix_world.to_3x3()
        else:
            look={(c.data_path,c.array_index,c.id_data.name):c.evaluate(f) for c in fs}
            def v(o,key,j):return look[key,j,o.animation_data.action.name]
            pos=Vector([v(cam.parent,'location',k)for k in range(3)])
            matrix=Matrix.Rotation(v(cam.parent,'rotation_euler',2),3,'Z')@Matrix.Rotation(v(cam,'rotation_euler',0),3,'X')@Matrix.Rotation(v(cam,'rotation_euler',2),3,'Z')
        errors[0]=max(errors[0],(pos-at).length)
        errors[1]=max(errors[1],max((u-v).length for u,v in zip(rot,matrix)))
    print('Frames 11752, curves',len(fs),'max position (m), max rotation row errors',errors)
    assert errors[0]<.00025 and errors[1]<.00001

if __name__=='__main__':check()
