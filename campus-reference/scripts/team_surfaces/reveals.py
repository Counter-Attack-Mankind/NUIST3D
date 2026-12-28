"""E12 optional close-range frame returns. Imported by the controller on a candidate copy.
No save, export, selection, GPU or main-file operation. Dimensions are model-relative.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Sample:
    node: str
    glass: str
    finish: str
    corner: tuple
    label: str


TOWER = Sample('D10 · 逸夫楼 · 原钟盘与尖顶、东侧通高窗', 'D10 shade',
               'D10 graphite', (.5195, -4.717, 5.022), '逸夫楼通高窗')
HOUSING = Sample('W862959356 · 窗列与阳台', '中苑 · pane',
                 '中苑 · grout', (1.165, -.215, .21), '沁园35南北窗')
LOBBY = Sample('E12 · 滨江楼北 · 短带窗、石脚和压顶', 'D10 pane',
               'D10 silver', (.036, -12.127, 2.21), '滨江穿堂内门')
HALL = Sample('WY9-10-stairs', 'D10 lin slate', 'V enamel',
              (1.871, -.2755, .998), '文园九十幢东门')
PAIRS = [(TOWER, ''), (HOUSING, '.001'), (LOBBY, ''), (HALL, 'WY9-10 · 西门与三级台阶')]


def runs(sample):
    # x0, x1 are the inside edges of existing uprights. Split at existing transoms.
    if sample == TOWER:
        low = 5.022
        for j in range(8):
            high = 5.1 + 2.97 * j
            for quarter in range(4):
                yield -.516, .516, low, high, quarter
            low = high + .083
        for quarter in range(4):
            yield -.516, .516, low, 26.442, quarter
    elif sample == HOUSING:
        for j in range(2):
            for x in (1, 2, 4, 5, 7, 8, 10, 11, 13, 14):
                for lo, hi in ((.214, .640), (.665, .825)):
                    yield x + .165, x + .835, j + lo, j + hi, 0
    elif sample == LOBBY:
        transom = 2.21 + 2.44 * .813 - .073 / 2
        for i in range(6):
            x = (i - 2.5) * 2.862
            for lo, hi in ((2.283, transom), (transom + .073 * .86, 4.577)):
                yield x - 1.322, x + 1.322, lo, hi, 0
    elif sample == HALL:
        posts = [-1.885, -.937, 0, .937, 1.885]
        for a, b in zip(posts, posts[1:]):
            for lo, hi in ((1.902, 3.120), (3.218, 3.689)):
                yield a + (.0355 if a else .0525), b - (.0355 if b else .0525), lo, hi, 0


def geometry(sample):
    """Open L profile, short chamfer. No double faces on the glass or existing frame."""
    vertices, faces = [], []
    y = sample.corner[1]

    def vertex(x, z, depth, quarter):
        u, v = x, y + (depth if sample == LOBBY else -depth)
        for _ in range(quarter):
            u, v = -v, u
        return (u, v, z)

    for x0, x1, low, high, quarter in runs(sample):
        # Housing shares its local module across two differently scaled instances.
        width = .006 if sample == HOUSING else .022
        for x, sign in ((x0, 1), (x1, -1)):
            # Housing has no existing upright at the outer edge. Close the back
            # of the return against the glass there.
            points = [(width, 0), (width, .014), (.69 * width, .021), (0, .021)]
            if sample == HOUSING:
                points.append((0, 0))
            start = len(vertices)
            for s, depth in points:
                for h in (low, high):
                    vertices.append(vertex(x + sign * s, h, depth, quarter))
            for k in range(len(points) - 1):
                j = start + k * 2
                face = (j, j + 1, j + 3, j + 2)
                faces.append(face if (sign == 1) != (sample == LOBBY) else face[::-1])
    return vertices, faces


def apply_candidate():
    """Controller-only. Validate every anchor and slot before linking any new meshes."""
    import bpy
    from mathutils import Vector
    scene = bpy.context.scene
    if not bpy.app.background or not scene.get('evening') or scene.unit_settings.scale_length != 1:
        raise ValueError('Requires a background E12 candidate in metres')
    plan = []
    for sample, sibling in PAIRS:
        node = scene.objects[sample.node]
        pair = [node]
        if sibling:
            other = scene.objects[sample.node + sibling if sibling.startswith('.') else sibling]
            if other.data != node.data:
                raise ValueError('Shared mesh changed: ' + sample.label)
            pair.append(other)
        mesh = node.data
        glass = mesh.materials.find(sample.glass)
        if glass < 0 or mesh.materials.find(sample.finish) < 0:
            raise ValueError('Unknown slot: ' + sample.label)
        corner = Vector(sample.corner)
        if not any((mesh.vertices[v].co - corner).length < .0002
                   for f in mesh.polygons if f.material_index == glass for v in f.vertices):
            raise ValueError('Glass geometry changed: ' + sample.label)
        name = 'D10.F SF ' + sample.label
        if bpy.data.objects.get(name) or bpy.data.meshes.get(name):
            raise ValueError('Already applied: ' + sample.label)
        plan.append((sample, name, pair))
    for sample, name, objects in plan:
        vertices, faces = geometry(sample)
        data = bpy.data.meshes.new(name)
        data.from_pydata(vertices, [], faces)
        data.materials.append(bpy.data.materials[sample.finish])
        data.update()
        for j, obj in enumerate(objects):
            strip = bpy.data.objects.new(name + (' B' if j else ''), data)
            strip.matrix_world = obj.matrix_world.copy()
            strip['collision'] = False
            strip['estimated'] = True
            strip['surfaceSource'] = obj.name
            obj.users_collection[0].objects.link(strip)
    return [item[1] for item in plan]


if __name__ == '__main__':
    # This path only reports CPU geometry. It never applies changes.
    for sample, _ in PAIRS:
        vertices, faces = geometry(sample)
        print(sample.label, len(vertices), len(faces) * 2)
