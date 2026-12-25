"""Vertical sections from the same graded profiles and deck as the Blender build."""
from pathlib import Path
import json
from shapely import LineString
from itertools import accumulate
from math import dist
root=Path(__file__).resolve().parents[1]

def plot(dest):
    spec=json.loads((root/'data/central/relief.json').read_bytes())
    axis=json.loads((root/'.work/relief.json').read_bytes())['street']
    bridge=LineString(axis).buffer(spec['street_width']/2,join_style='mitre')
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 500" width="920" height="500">',
         '<rect width="920" height="500" fill="#fafaf6"/>',
         '<g font-family="Microsoft YaHei, sans-serif" font-size="14" fill="#243947">',
         '<text x="34" y="36" font-size="22">中苑至东苑 · 下穿通道纵断面</text>',
         '<text x="882" y="35" text-anchor="end">模型估算值（米）　竖向放大约 1.75 倍</text>']
    for i,(name,section) in enumerate(spec['crossings'].items()):
        path=section['profile']
        xy=[p[:2] for p in path]
        line=LineString(xy)
        arc=list(accumulate([0]+[dist(a,b) for a,b in zip(xy,xy[1:])]))
        x=lambda d:106+d*5.35
        y=lambda z:115+i*198-z*9.35
        svg.append(f'<text x="33" y="{y(0)-31}" font-size="18" font-weight="bold">{name}地下通道</text>')
        for z in [0,-5,-10]:
            svg.append(f'<path d="M 84 {y(z)} H 878" stroke="#d2d9dd" stroke-dasharray="5 4"/>')
            svg.append(f'<text x="69" y="{y(z)+5}" text-anchor="end">{z}</text>')
        start,end=sorted(x(line.project(p)) for p in line.intersection(bridge).boundary.geoms)
        svg.extend([f'<rect x="{start}" y="{y(.08)}" width="{end-start}" height="{y(spec["soffit"])-y(.08)}" fill="#455567"/>',
                    f'<text x="{(start+end)/2}" y="{y(.08)-9}" text-anchor="middle">盘城新街</text>'])
        points=' '.join(f'{x(d):.1f},{y(p[2]):.1f}' for d,p in zip(arc,path))
        svg.append(f'<polyline points="{points}" fill="none" stroke="#087966" stroke-width="4" stroke-linejoin="round"/>')
        for j,desc,dy in [(0,'中苑',-10),(min(range(len(path)),key=lambda k:path[k][2]),'最低点',24),(-1,'东苑',-13)]:
            u=x(arc[j]);v=y(path[j][2])
            svg.append(f'<circle cx="{u}" cy="{v}" r="4" fill="#087966"/><text x="{u}" y="{v+dy}" text-anchor="middle">{desc} {path[j][2]:.2f}</text>')
    svg.append('<text x="35" y="481">沿通道轴线累计里程，路面含铺装偏移。中苑为相对零点，东苑场地暂估低 10 米。</text></g></svg>')
    dest.write_text('\n'.join(svg),encoding='utf8')

if __name__=='__main__':plot(root/'data/central/sections.svg')

