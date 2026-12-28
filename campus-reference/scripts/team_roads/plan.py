"""W01 D-grade alternative in metres. Requires NumPy and Shapely 2.1+."""
import json
import sys
import numpy as np
import shapely as sh
from glb import NAV

BRIDGE = 'V9 bridge approach'
SIDEWALK = 'R11 · 中苑干道 · 路缘与人行道'
STREET = 'R586028697_0 service'
AVENUE = 'R11 · 中苑干道 · 车道'
INLET = 'R682188152_0 service'
LAWN = 'Central · 草坪'
EDIT = (BRIDGE, STREET, AVENUE, INLET, LAWN, '交通 · 中心黄线', '交通 · 边缘白线')
AXIS = sh.LineString([(x, -z) for x, z in NAV[12]['pts']])
KERB = 'NUIST_Kerbstone'
TARMAC = 'NUIST_VTarmac'
WALK = 'NUIST_VWalk'
# Full E12 GLB sections from south edge to north edge. The two adjacent
# strips of identical material deliberately share the same profile coordinate.
WEST = np.array([
    [-436.392344, -160.365066], [-437.207052, -158.641871],
    [-437.289653, -158.467161], [-438.054391, -156.849658],
    [-438.114231, -156.723091], [-439.491031, -153.811010],
    [-439.549878, -153.686542], [-440.926916, -150.773957],
    [-440.986405, -150.648133], [-441.751209, -149.030488],
    [-441.833742, -148.855923], [-442.648326, -147.132989]])
EAST = np.array([
    [-336.550507, -117.824501], [-337.562500, -115.206497],
    [-337.621559, -115.054356], [-337.709711, -114.826361],
    [-337.757046, -114.703935], [-338.577543, -112.581820],
    [-338.627392, -112.452892], [-339.448018, -110.330443],
    [-339.495240, -110.208309], [-339.583388, -109.980326],
    [-339.642487, -109.828003], [-340.654510, -107.209999]])


def centre(s):
    return np.asarray(AXIS.interpolate(s).coords[0])


def profile(s):
    if s == 140:
        return WEST
    if s == 249.06:
        return EAST
    tangent = centre(s + 1.) - centre(s - 1.)
    normal = tangent[::-1] * [-1, 1] / np.linalg.norm(tangent)
    # Keep the V9 face envelope until the taper starts. Narrow just the
    # outer edges at existing tree bases, with no change to the driving lanes.
    half = np.interp(s, [140, 142.6, 150, 237, 249.06], [5.211, 5.224, 3.9, 3.9, 2.72])
    stripe = np.interp(s, [140, 164, 237, 249.06], [3.41, 3.38, 3.38, 2.45])
    kerb = np.interp(s, [237, 249.06], [.193, .164])
    def edge(trees):
        width = np.interp(s, [140, 142.6, 150, 237, 249.06], [7.318, 7.34, 6, 6, 5.69])
        for station in trees:
            width -= .73 * max(0., min(1., (1.7-abs(s-station))/1.1))
        return width
    right, left = edge([193., 205.3]), edge([191.57])
    offset = [-right, -half-kerb, -half, -stripe-.068, -stripe+.068, -.069,
              .069, stripe-.068, stripe+.068, half, half+kerb, left]
    shift = np.interp(s, [140, 142.6, 164, 237, 249.06], [.028, .022, 0, 0, .044])
    return centre(s) + np.outer(np.array(offset)+shift, normal)


def strip():
    stations = sorted({140, 142.6, 249.06, *range(144, 249, 2), 163.57, 178.43,
                       174.5, 175.5, 183.5, 184.5, 185.5, 237,
                       *(s+d for s in [193., 205.3, 191.57] for d in [-1.7, -.6, .6, 1.7])})
    rows = [profile(s) for s in stations]
    mask = sh.Polygon([r[0] for r in rows] + [r[-1] for r in reversed(rows)])
    assert mask.is_valid
    faces = []

    def surface(mat, xy, h, reverse=False):
        v = np.column_stack([xy, h])
        if reverse:
            v = v[::-1]
        if np.linalg.norm(np.cross(v[1]-v[0], v[2]-v[0])) > 1e-7:
            faces.append((mat, v.tolist()))

    def deck(s):
        return np.interp(s, [140, 164, 174, 186, 249.06], [.02968, .02968, .0336, .0336, .033])
    def rise(s, north):
        if north:
            return np.interp(s, [174, 175.5, 183.5, 185.5, 237, 249.06], [.135, 0, 0, .135, .135, .142])
        return np.interp(s, [237, 249.06], [.135, .142])

    for a, b, start, end in zip(rows, rows[1:], stations, stations[1:]):
        entry = start >= 175.5 and end <= 183.5
        base = np.array([deck(start), deck(end), deck(end), deck(start)])
        mats = [WALK, KERB, TARMAC, 'NUIST_Road_Marking', TARMAC, 'V yellow',
                TARMAC, 'NUIST_Road_Marking', TARMAC, KERB, WALK]
        for i, mat in enumerate(mats):
            if entry and i in (5, 7, 9, 10):
                mat = TARMAC
            h = base.copy()
            if i in (0, 1, 9, 10):
                h += [rise(s, i > 5) for s in (start, end, end, start)]
            surface(mat, [a[i], b[i], b[i+1], a[i+1]], h)
        # Only external faces and actual steps. Close the outer edge to below
        # the adjacent lawn. No lateral caps across either original junction.
        for i in (0, 2, 9, 11):
            lo = base if i in (2, 9) else [-.21, -.21]
            h0, h1 = deck(start)+rise(start, i > 5), deck(end)+rise(end, i > 5)
            if i == 11 and entry:
                # Edge faces below the road are trimmed at the actual branch limits.
                mouth = sh.Polygon([(-406.879, -138.471), (-401.913, -137.891),
                                    (-405.076, -110.8), (-410.032, -111.468)])
                for segment in sh.get_parts(sh.LineString([a[i], b[i]]) - mouth):
                    if segment.length > 1e-4:
                        x, y = segment.coords[0], segment.coords[-1]
                        surface(KERB, [x, y, y, x], [-.21, -.21, h1, h0], True)
                continue
            xy = [a[i], b[i], b[i], a[i]]
            z = [lo[0], lo[1], h1, h0]
            corners = [0, 1] + ([2] if h1 > lo[1] else []) + ([3] if h0 > lo[0] else [])
            if len(corners) > 2:
                surface(KERB, np.array(xy)[corners], np.array(z)[corners], i in (2, 11))
    return mask, faces


def remainder(q, mask):
    """Return outside triangles, retaining a vertical face's independent height."""
    xy = q[:, :2]
    v = xy[1:] - xy[0]
    if abs(np.linalg.det(v)) > 1e-9:
        shape = sh.Polygon(xy)
        if not shape.intersects(mask):
            return None
        keep = shape - mask
        if keep.area >= shape.area - 1e-11:
            return None
        inv = np.linalg.inv(v)
        def project(t):
            return q[0] + (t - xy[0]) @ inv @ (q[1:] - q[0])
    else:
        direction = v[np.linalg.norm(v, axis=1).argmax()]
        if np.linalg.norm(direction) < 1e-9:
            return None
        direction /= np.linalg.norm(direction)
        uv = np.column_stack([(xy-xy[0]) @ direction, q[:, 2]])
        x0, x1 = uv[:, 0].min(), uv[:, 0].max()
        edge = sh.LineString([xy[0]+x0*direction, xy[0]+x1*direction])
        keep = sh.Polygon(uv)
        for line in sh.get_parts(edge & mask):
            if line.length > 1e-8:
                t = (np.array(line.coords)-xy[0]) @ direction
                keep = keep - sh.box(t.min(), -2, t.max(), 2)
        if keep.area >= sh.Polygon(uv).area - 1e-11:
            return None
        def project(t):
            return np.column_stack([xy[0]+np.outer(t[:, 0], direction), t[:, 1]])
    normal = np.cross(q[1]-q[0], q[2]-q[0])
    out = []
    for part in sh.get_parts(sh.constrained_delaunay_triangles(keep)):
        p = project(np.asarray(part.exterior.coords)[:3]).astype('f').astype(float)
        n = np.cross(p[1]-p[0], p[2]-p[0])
        if np.linalg.norm(n) > 1e-8:
            out.append((p if np.dot(n, normal)>0 else p[::-1]).tolist())
    return out


def seam_points(faces, changes, profile, keys):
    """Collect the retained top edges in their actual float32 order, including
    the diagonal cuts between material boundaries. An ideal line would leave
    microscopic T-junctions when Blender rounds each triangle independently."""
    lateral = profile[-1] - profile[0]
    lateral /= np.linalg.norm(lateral)
    along = lateral[::-1]*[1, -1]
    edges = []
    for key in keys:
        for i, src in faces[key].items():
            for tri in changes.get(key, {}).get(i, src):
                p = np.asarray(tri)
                normal = np.cross(p[1]-p[0], p[2]-p[0])
                if normal[2] <= .8*np.linalg.norm(normal):
                    continue
                edge = p[abs((p[:, :2]-profile[0]) @ along)<.0005]
                if len(edge) == 2:
                    a, b = sorted(edge.tolist(), key=lambda point: point[:2] @ lateral)
                    edges.append((a, b))
    return sorted(edges, key=lambda edge: edge[0][:2] @ lateral)


def stitch(faces, changes, additions):
    for end, objects in [(WEST, [BRIDGE]), (EAST, [AVENUE, SIDEWALK])]:
        if end is EAST:
            # The R11 kerb tops are up to 0.22 mm off the lane cut plane.
            # Snap the two cut lane corners horizontally beneath those tops.
            walkway = seam_points(faces, changes, end, [SIDEWALK])
            lane = seam_points(faces, changes, end, [AVENUE])
            for corner, rim in [(lane[0][0], walkway[2][1]), (lane[-1][1], walkway[3][0])]:
                assert np.linalg.norm(np.subtract(corner[:2], rim[:2])) < .0005
                for parts in changes[AVENUE].values():
                    for tri in parts:
                        for p in tri:
                            if p[:2] == corner[:2]:
                                p[:2] = rim[:2]
        edges = seam_points(faces, changes, end, objects)
        start = 0 if end is WEST else len(additions)-15
        matches = {}
        triangles = []
        for i in range(11):
            mat, quad = additions[start+i]
            a, b, c, d = quad
            p, q = (a, d) if end is WEST else (b, c)
            # Both old kerbs have a vertical discontinuity. Match each band
            # at its own level and do not move the street up to meet the kerb.
            chain = [edges[0][0]]
            assert np.linalg.norm(np.subtract(chain[0], p)) < .0005
            while np.linalg.norm(np.subtract(chain[-1], q)) >= .0005:
                x, y = edges.pop(0)
                assert x == chain[-1], (i, chain[-1], x)
                chain.append(y)
            matches[tuple(p)] = chain[0]
            matches[tuple(q)] = chain[-1]
            if end is WEST:
                triangles.extend((mat, [x, b, y]) for x, y in zip(chain, chain[1:]))
                triangles.append((mat, [b, c, chain[-1]]))
            else:
                triangles.extend((mat, [a, x, y]) for x, y in zip(chain, chain[1:]))
                triangles.append((mat, [a, chain[-1], d]))
        assert not edges
        # Move the endpoint vertices of the four exposed side walls to the
        # identical edge coordinates, keeping their existing lower elevations.
        for _, wall in additions[start+11:start+15]:
            for p in wall:
                if p[2] == -.21:
                    for source, target in matches.items():
                        if tuple(p[:2]) == source[:2]:
                            p[:2] = target[:2]
                elif tuple(p) in matches:
                    p[:] = matches[tuple(p)]
        additions[start:start+11] = triangles


def patch(faces):
    mask, additions = strip()
    # Exclude tiny existing side skirts near V9's west join by extending its
    # cut in the lateral direction only. Keep both tie-in planes fixed.
    changes = {}
    for name in EDIT:
        cuts = {}
        cut = mask
        if name == BRIDGE:
            n = WEST[-1]-WEST[0]
            d = n[::-1]*[1, -1]
            cut = sh.Polygon([WEST[0]-n, WEST[-1]+n, WEST[-1]+n+d*4, WEST[0]-n+d*4])
        for i, triangles in faces[name].items():
            parts = []
            modified = False
            for tri in triangles:
                rest = remainder(np.asarray(tri, dtype=float), cut)
                modified |= rest is not None
                parts.extend([tri] if rest is None else rest)
            if modified:
                cuts[i] = parts
        assert cuts, name
        changes[name] = cuts
    stitch(faces, changes, additions)
    return {'cuts': changes, 'new': additions}


if __name__ == '__main__':
    json.dump(patch(json.load(sys.stdin)), sys.stdout, allow_nan=False)
