"""Check both shared end profiles after exporting an uncompressed D trial GLB."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts/team_roads'))
from glb import groups
from plan import BRIDGE, AVENUE, SIDEWALK, EAST, WEST, seam_points
from screen import surfaces, measure


def common_edges(triangles):
    for line, count in [(WEST, 27), (EAST, 20)]:
        pairs = seam_points({BRIDGE: {0: triangles}}, {}, line, [BRIDGE])
        uses = Counter(tuple(map(tuple, edge)) for edge in pairs)
        assert len(uses) == count and set(uses.values()) == {2}, (count, Counter(uses.values()))
        print('shared edges', count)


def inspect(glb, original=False):
    samples = list(s+delta for s in (140, 249.06)
                   for delta in (-.05, -.001, -.000005, 0, .000005, .001, .05))
    rows = list(measure(surfaces(glb), 12, np.array(samples), .05))
    for s, row in zip(samples, rows):
        values = row['mesh_width'], row['left_walk'], row['right_walk']
        print(f'{s:.6f}', *values, sep=',')
        if not original:
            expected = (10.4, 2.1, 2.1) if s < 200 else (5.45, 2.95, 2.95)
            assert values == expected, (s, values, expected)
            step = .135 if s < 200 else .142
            assert abs(row['left_step']-step)<.0002 and abs(row['right_step']-step)<.0002
    if not original:
        triangles = []
        for node, _, load in groups(glb):
            if node['name'] in (BRIDGE, AVENUE, SIDEWALK):
                tri = load()
                triangles.extend(tri[(tri[:, :, 0].min(1)<-334) & (tri[:, :, 0].max(1)>-446)])
        common_edges(triangles)


if __name__ == '__main__':
    inspect(Path(sys.argv[1]), '--report-only' in sys.argv[2:])
