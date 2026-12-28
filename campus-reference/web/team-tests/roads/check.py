"""Offline tests on original export and trial mesh. No asset or scene writes."""
from pathlib import Path
import sys

import numpy as np
import shapely as sh

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts/team_roads'))
from plan import EDIT, WALK, KERB, AXIS, SIDEWALK, patch, strip
from glb import groups
from screen import surfaces, measure, records
from seams import common_edges


def top(tri):
    p = np.asarray(tri)
    n = np.cross(p[1]-p[0], p[2]-p[0])
    if n[2] > .5*np.linalg.norm(n):
        yield sh.Polygon(p[:, :2])


def verify(glb):
    assert len(records('roads')) == 184
    assert len(records('sections')) == 66
    index = surfaces(glb)
    samples = np.array([140, 150, 156.326, 160, 164, 179, 200, 236.789, 262.77, 280])
    expected = [10.4, 8.55, 6.9, 5.9, 5., '', 5., 5., '', 7.75]
    old = list(measure(index, 12, samples, .05))
    assert [r['mesh_width'] for r in old] == expected
    assert old[2]['left_step'] == old[2]['right_step'] == .135
    assert old[6]['left_walk'] == old[6]['right_walk'] == 0
    mask, _ = strip()
    rows = {k: {} for k in (*EDIT, SIDEWALK)}
    roots = []
    for n, m, t in groups(glb):
        k = n['name']
        if 'translation' in n and 'bark' in m.lower():
            x, h, z = n['translation']
            if h < 1:
                roots.append(mask.distance(sh.Point(x, -z)))
        if k not in rows:
            continue
        p = t()
        q = p[:, :, :2]
        p = p[(q[:, :, 0].max(1)>-446) & (q[:, :, 0].min(1)<-334) &
              (q[:, :, 1].max(1)>-162) & (q[:, :, 1].min(1)<-105)]
        rows[k].update({len(rows[k])+i: [a.tolist()] for i, a in enumerate(p)})
    assert min(roots)>.45
    changes = patch(rows)
    assert set(changes['cuts']) == set(EDIT)
    additions = changes['new']
    before, after, inserts = [], [], []
    ties = []
    for k, faces in rows.items():
        for i, triangles in faces.items():
            for tri in triangles:
                before.extend(top(tri))
            for tri in changes['cuts'].get(k, {}).get(i, triangles):
                after.extend(top(tri))
                ties.append(tri)
    for m, points in additions:
        p = np.array(points)
        exported = p.astype('f').astype(float)
        ties.append(exported[:3])
        if len(p) > 3:
            ties.append(exported[[0, 2, 3]])
        area = sh.Polygon(p[:, :2]).area
        if area > 1e-7:
            assert sh.is_ccw(sh.LinearRing(p[:, :2]))
            inserts.append(sh.Polygon(p[:, :2]))
    common_edges(ties)
    cover = sh.union_all(inserts)
    assert cover.symmetric_difference(mask).area < .001
    assert sum(x.area for x in inserts)-cover.area < .0001
    assert (sh.union_all(before)-sh.union_all(after+[cover])).area < .001
    assert (sh.union_all(after)&cover).area < .001
    road = sh.union_all([sh.Polygon(np.array(p)[:, :2]) for m, p in additions if m not in (WALK, KERB)])
    for s in [151, 156.326, 164, 192, 200, 236.789]:
        p = np.array(AXIS.interpolate(s).coords[0])
        tangent = np.array(AXIS.interpolate(s+.5).coords[0])-np.array(AXIS.interpolate(s-.5).coords[0])
        offset = tangent[::-1]*[-9, 9]/np.linalg.norm(tangent)
        cut = sh.LineString([p-offset, p+offset])
        assert abs((road&cut).length-7.8)<.025
    print('D trial, square metres', round(cover.area, 4), 'faces', len(additions),
          'minimum model bark origin setback', round(min(roots), 4))


if __name__ == '__main__':
    verify(Path(sys.argv[1]))
