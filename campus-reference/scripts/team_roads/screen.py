"""Screen road sections in the full E12 GLB. No Blender or scene writes."""
import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import shapely as sh
from glb import NAV, ROOT, groups

TABLES = ROOT / 'data/reconstruction/routes'
PAVED = {'West asphalt', 'NUIST_Asphalt', 'NUIST_Asphalt_Aged', 'Road', 'NUIST_VTarmac', 'NUIST_VRepair', 'P8 aggregate'}
WALK = {'Walk', 'West pavement', 'NUIST_VWalk', 'NUIST_Concrete_Path', 'E5 · 红色慢行道', 'E5 · 桥面细石',
        'NUIST_Paving_Block', 'NUIST_Granite_Pavement', 'LIB-SOUTH · 04 斑点灰花岗岩', 'E5 · 前庭拼砖',
        'E5 · 芝麻灰', 'NUIST_VApron', 'D10 guide', 'D10 dressed', 'D10 parking'}
PAINT = {'NUIST_Road_Marking', 'V yellow', 'V ink', 'Yellow11', '中苑 · chalk', 'D10 lane ochre'}
GRASS = {'Grass', 'Lawn', '052 Grass52', 'E5 · 地被', '中苑 · 春草', 'NUIST_Grass', 'NUIST_Soil', '052 Turf'}


def records(name):
    with (TABLES / (name+'.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def surfaces(glb):
    groups_by_kind = []
    kinds = []
    for node, mat, parts in groups(glb):
        name = node['name']
        if mat in PAVED or mat in PAINT and (
                name.startswith(('交通', 'V9', 'R11', 'E12', 'P8')) or name.split()[0].startswith('R')):
            kind = 1
        elif mat in WALK or name.startswith('R1424977471_0') and mat == 'D10 graphite':
            kind = 2
        elif mat in GRASS:
            kind = 3
        elif 'Kerbstone' in mat or name.startswith('KERB-'):
            kind = 4
        else:
            continue
        tri = parts()
        n = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0])
        tri = tri[(n[:, 2]>.65*np.linalg.norm(n, axis=1)) & (tri[:, :, 2].min(1)<3)]
        if len(tri):
            groups_by_kind.append(tri)
            kinds.append(np.full(len(tri), kind, 'i1'))
    tri = np.concatenate(groups_by_kind)
    tree = sh.STRtree(sh.polygons(tri[:, :, :2]))
    plane = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0])
    slope = -plane[:, :2]/plane[:, 2:]
    return tree, np.concatenate(kinds), tri[:, 0], slope


def measure(index, number, sta, dw):
    """Use R11 layer seeds for the two underpasses, then follow the local surface."""
    tree, kind, origin, slope = index
    line = sh.LineString([(x, -z) for x, z in NAV[number]['pts']])
    def point(s):
        return sh.get_coordinates(sh.line_interpolate_point(line, s.clip(0, line.length)))
    pos = point(sta)
    tangent = point(sta+.42)-point(sta-.42)
    normal = tangent[:, ::-1]*[-1, 1] / np.linalg.norm(tangent, axis=1)[:, None]
    radius = max(10, NAV[number]['width']*.8+3)
    k = int(np.ceil(radius/dw))
    p = pos[:, None, :] + np.arange(-k, k+1)[None, :, None]*dw*normal[:, None, :]
    xy = p.reshape(-1, 2)
    i, j = tree.query(sh.points(xy), predicate='intersects')
    z = origin[j, 2] + ((xy[i]-origin[j, :2])*slope[j]).sum(1)
    east, north = xy[i].T
    top = 3.
    if number in (1, 141, 156, 112, 113, 114):
        top = -7.03 if number == 141 else -5.82
    elif number == 4:
        top = np.where(east>953, -6.5, 3.)
    elif number in (10, 28, 32, 134):
        top = np.where((east>940)&(north<28), -6.5, 3.)
    elif number == 5:
        top = np.where((east>307)&(east<349), -.35, 3.)
    h = np.full(len(xy), -np.inf)
    np.maximum.at(h, i, np.where(z<=top, z, -np.inf))
    ids = np.zeros(len(xy), 'i1')
    take = z==h[i]
    ids[i[take]] = kind[j[take]]
    h[~np.isfinite(h)] = np.nan
    h = h.reshape(p.shape[:2])
    ids = ids.reshape(h.shape)
    centre = h[:, k]
    road = ids==1
    flag = road[:, k]
    delta = np.abs(np.diff(h, axis=1)) < .24

    def side(sign):
        idx = np.arange(k+sign, len(ids[0]) if sign>0 else -1, sign)
        same = np.minimum.accumulate(delta[:, idx-(sign>0)], axis=1)
        n = np.minimum.accumulate(road[:, idx] & same, axis=1).sum(1)
        strip = (np.isin(ids[:, idx], [2, 4]) & same)
        prefix = np.arange(k)[None, :] < n[:, None]
        linked = np.minimum.accumulate(strip|prefix, axis=1) & ~prefix
        w = linked.sum(1)
        step = h[np.arange(len(sta)), k + sign*np.minimum(n+1, k)]-centre
        return n, w, np.where(w>0, step, np.nan)
    left, lw, ls = side(1)
    right, rw, rs = side(-1)
    cap = (left==k) | (right==k)
    for a in range(len(sta)):
        valid = flag[a] and not cap[a]
        def val(x):
            return round(float(x), 4) if np.isfinite(x) else ''
        width = val((left[a]+right[a]+1)*dw) if valid else ''
        yield dict(chainage=val(sta[a]), east=val(pos[a, 0]), north=val(pos[a, 1]), up=val(centre[a]),
                   mesh_width=width, left_walk=val(lw[a]*dw) if valid else '',
                   right_walk=val(rw[a]*dw) if valid else '', left_step=val(ls[a]) if valid else '',
                   right_step=val(rs[a]) if valid else '', before=width, after='', clear_width='',
                   reason='window' if cap[a] and flag[a] else 'paving' if valid else
                   {2:'walk', 3:'grass', 4:'kerb'}.get(ids[a, k], 'unclassified'))


def write(path, rows):
    with path.open('x', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def screen(glb, out):
    index = surfaces(glb)
    out.mkdir(parents=True, exist_ok=True)
    history = [Counter(int(r['i']) for r in records(n)) for n in ('sections', 'trees', 'clearance')]
    result, summary, probes = [], [], []
    for i, row in enumerate(records('roads')):
        nav = NAV[i]
        assert row['id'] == nav['id']
        length = sh.LineString(nav['pts']).length
        sta = np.r_[np.arange(0, length, 2.), length]
        if i in (12, 48, 61):
            probes_i = [140, 150, 156.326, 160, 164, 179, 200, 236.789, 249, 262.77, 280] if i==12 else [length-s for s in (20, 50)]
            sta = np.unique(np.r_[sta, probes_i, np.arange(130, 285, .5) if i==12 else np.arange(length-65, length, .5)])
        rows = list(measure(index, i, sta, .05 if i in (12, 48, 61) else .2))
        values = [r['mesh_width'] for r in rows if r['mesh_width']]
        prev = None
        for r in rows:
            x = r['east']
            zone = 'west' if x < -500 else 'east' if x>350 else 'central'
            r.update(road_id=row['id'], zone=zone, source_width=nav['width'], evidence='E12 mesh',
                     grade='model', status='review', **{'class': row['kind']})
            width = r['mesh_width']
            if width and prev and width < .85*prev:
                r['reason'] = 'drop>15%'
            prev = width
            if i in (12, 48, 61) and min(abs(r['chainage']-s) for s in probes_i)<.0001:
                probes.append(r)
        result.extend(rows)
        summary.append(dict(i=i, road_id=row['id'], kind=row['kind'], stations=len(rows), paved=len(values),
                            median=round(float(np.median(values)), 2) if values else '',
                            windows=sum(r['reason']=='window' for r in rows),
                            drops=sum(r['reason']=='drop>15%' for r in rows),
                            historic_issues=history[0][i], historic_trees=history[1][i], historic_clearance=history[2][i]))
    assert len(summary)==len(NAV)==184
    write(out/'stations.csv', result)
    write(out/'summary.csv', summary)
    write(out/'probes.csv', probes)
    print(len(summary), len(result), Counter(r['reason'] for r in result))


if __name__=='__main__':
    screen(Path(sys.argv[1]), Path(sys.argv[2]))
