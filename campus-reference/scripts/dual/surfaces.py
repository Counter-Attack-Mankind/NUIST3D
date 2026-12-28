"""Read-only extraction of the actual faces. No regenerated road baselines."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from kit import *
out={}
for o in S.objects:
    if o.hide_render or o.type!='MESH' or o.name not in ['R971602102_0 service','Central · 公寓门口铺装','风云赛场 · 入口0','R682188174_0 footway','R682188178_0 footway','R1245446547_0 service','R404874360_0 service','Campus93553391','J1 桥头连接','R971606033_0 service','R971602103_0 service','R682188152_0 service','R586028701_0 service','R682188163_0 footway','R682188145_0 footway','Footways plaza','Observatory','PATH-R971606043_0','R682188146_0 service','Central · 看台进出通道','中苑田径场 1057165401','R682188175_0 service','R682188171_0 service','R682188160_0 service','Central · 园路','R1316305736_0 service','R971602080_0 service','R586028697_0 service','交通 · 斑马线','Garden West','R682188372_0 service','R590302085_0 service','R404874362_0 service','R971602094_0 service','R682188154_0 service','R971602099_0 service','R682188157_0 service','R682188171_0 service','交通 · 中心黄线','交通 · 边缘白线','Central · 草坪','Central · 见山园庭院通路','Ground','East · 校门、楼前与庭院','Campus589632384','Gym plaza','Garden','East plaza','R682188151_0 service','R682188169_0 service','Central · 老校门与公共楼前庭','Central · 南气园与藕舫园步道','R586029344_0 service','R594682482_0 service','West-lawn','WY-WALK','PATH-R682188164_0','KERB-R682188164_0','R682188164_0 service']:continue
    m=o.data
    uv=m.uv_layers.active
    verts=[tuple(o.matrix_world@p.co) for p in m.vertices]
    polys=[]
    for p in m.polygons:
        polys.append([p.index,p.material_index,[verts[i] for i in p.vertices],[tuple(uv.data[i].uv)for i in p.loop_indices] if uv else []])
    print(o.name,len(polys),[l.name for l in m.uv_layers],[l.name for l in m.color_attributes],len(m.materials))
    out[o.name]=polys
save(ROOT/'base/surfaces.json',out)
