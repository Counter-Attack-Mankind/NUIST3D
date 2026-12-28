"""Complete the gate apron, the PanCheng boundary seam and the service-lane verge."""
from boulevard import *
def run():
    s=Site('R11-R','中苑北门 #87、88、177、178 与 1960 南边界 #149，2025 道路与围墙原图，本站地坪及支距为校模假设',(0,0),0)
    applygrid(s,'apron_plan')
    o=S.objects['中西苑联围 · 05']
    route=json.loads(o['route'])
    assert route[-2]==[35.,-226.] and o.data.users==1 and o.matrix_world==Matrix.Identity(4)
    # The old penultimate corner lies in the actual 2024 way. Move the
    # corner but preserve the adjacent anchors and every vertical railing.
    a,b,c=map(Vector,route[-3:])
    new=Vector((36.84,-229.43))
    for v in o.data.vertices:
        p=v.co.xy
        if p.y>-217.69 or p.x>51.32:continue
        left,right=(a,b) if p.x>35 else (c,b)
        f=max(0.,min(1.,(p-left).dot(right-left)/(right-left).length_squared))
        if (p-left).length<.46:f=0.
        if (p-b).length<.46:f=1.
        v.co.xy=p+(new-b)*f
    o.data.update()
    route[-2]=list(new)
    o['r11AsBuiltModel']=json.dumps(route)
    o['r11Plan']='保留原估绘折线 route 与门端点。倒数第二折点调整至服务车道外侧，实际围墙位置待测。'
    log(o,s,'05 南折角车道退让')
    # Match the original road edge at both ends of the 13 m outer cap.
    rim=S.objects['R11 · 场地外缘']
    lane=S.objects['R1056191463_0 盘城新街']
    assert rim.matrix_world==lane.matrix_world==Matrix.Identity(4)
    selected=[v.co.xy.copy()for v in lane.data.vertices if v.co.z>.07 and (v.co.xy-Vector((466.196,-302.089))).length<7.7]
    count=0
    for v in rim.data.vertices:
        if (v.co.xy-Vector((466.196,-302.089))).length>7.7:continue
        p=min(selected,key=lambda u:(u-v.co.xy).length_squared)
        assert (p-v.co.xy).length<.001
        v.co.xy=p;count+=1
    assert count>=2
    rim.data.update()
    log(rim,s,'盘城新街南端共边')
