"""Create *separate* Blender candidate from validated local geometric descriptions.

Invoke:
  blender -b NUIST.blend -P detail_recon/blender_detail.py -- --features file.json --out detail_recon/local/candidate.blend
Test-only:
  ... --allow-synthetic

Neither the original .blend nor V0.4 source scripts are edited.
"""
import argparse
import json
import math
import pathlib
import sys

import bpy

ROOT = pathlib.Path(__file__).resolve().parent


def parse_args():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--features", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--allow-synthetic", action="store_true")
    return parser.parse_args(args)


def rotate_pt(point, origin, angle, z):
    x, y, local_z = point
    c, s = math.cos(angle), math.sin(angle)
    return (origin[0] + c * x - s * y, origin[1] + s * x + c * y, z + local_z)


def material(name, color):
    material = bpy.data.materials.get(name)
    if material is None:
        material = bpy.data.materials.new(name)
        material.diffuse_color = (*color, 1)
    return material


def prism(vertices, faces, name, collection, origin, angle, zbase, mat):
    verts = [rotate_pt(v, origin, angle, zbase) for v in vertices]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def box(name, collection, center, dims, origin, angle, zbase, mat):
    cx, cy, cz = center
    w, d, h = dims
    if min(w, d, h) <= 0:
        raise ValueError("box dimensions must be positive: " + name)
    x1, x2 = cx - w / 2, cx + w / 2
    y1, y2 = cy - d / 2, cy + d / 2
    z1, z2 = cz - h / 2, cz + h / 2
    vertices = [(x1,y1,z1), (x2,y1,z1), (x2,y2,z1), (x1,y2,z1),
                (x1,y1,z2), (x2,y1,z2), (x2,y2,z2), (x1,y2,z2)]
    faces = [(3,2,1,0), (4,5,6,7), (0,1,5,4),
             (1,2,6,5), (2,3,7,6), (3,0,4,7)]
    return prism(vertices, faces, name, collection, origin, angle, zbase, mat)


def ramp(name, collection, width, length, z0, z1, thickness, origin, angle, mat):
    if min(width, length, thickness) <= 0:
        raise ValueError("ramp dimensions must be positive")
    rise = z1 - z0
    w = width / 2
    # Local base z is z0, upper surface is linearly graded along local +Y.
    vs = [(-w,0,-thickness), (w,0,-thickness),
          (w,length,rise-thickness), (-w,length,rise-thickness),
          (-w,0,0), (w,0,0), (w,length,rise), (-w,length,rise)]
    fs = [(3,2,1,0), (4,5,6,7), (0,1,5,4),
          (1,2,6,5), (2,3,7,6), (3,0,4,7)]
    return prism(vs, fs, name, collection, origin, angle, z0, mat)


def require_number(feature, key, minval=None):
    value = feature.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(str(feature.get("id")) + ": invalid numeric " + key)
    value = float(value)
    if minval is not None and value <= minval:
        raise ValueError(str(feature.get("id")) + ": " + key + " must be > " + str(minval))
    return value


def make_feature(feature, collection, mat):
    uid = feature["id"]
    xy = feature["origin_xy"]
    if len(xy) != 2 or any(not isinstance(x,(int,float)) or not math.isfinite(x) for x in xy):
        raise ValueError(uid + ": origin_xy must be 2 finite numbers")
    angle = math.radians(require_number(feature, "heading_deg"))
    z0 = require_number(feature, "z0")
    kind = feature["type"]
    created = []
    if kind == "stairs":
        width = require_number(feature, "width_m", 0)
        riser = require_number(feature, "riser_m", 0)
        tread = require_number(feature, "tread_m", 0)
        count = feature["count"]
        if not isinstance(count, int) or isinstance(count, bool) or not 1 <= count <= 100:
            raise ValueError(uid + ": count must be an integer 1..100")
        for i in range(count):
            h = riser * (i + 1)
            created.append(box(uid + "_step_" + str(i + 1), collection,
                               (0, tread * (i + .5), h / 2),
                               (width, tread, h), xy, angle, z0, mat))
    elif kind == "platform":
        width = require_number(feature, "width_m", 0)
        depth = require_number(feature, "depth_m", 0)
        thickness = require_number(feature, "thickness_m", 0)
        created.append(box(uid, collection, (0, depth / 2, -thickness / 2),
                           (width, depth, thickness), xy, angle, z0, mat))
    elif kind == "ramp":
        width = require_number(feature, "width_m", 0)
        length = require_number(feature, "length_m", 0)
        z1 = require_number(feature, "z1")
        thickness = require_number(feature, "thickness_m", 0)
        created.append(ramp(uid, collection, width, length, z0, z1, thickness, xy, angle, mat))
    else:
        raise ValueError(uid + ": unsupported feature type " + str(kind))
    for obj in created:
        obj["detail_id"] = uid
        obj["evidence_status"] = feature["status"]
        obj["source_ids"] = ",".join(feature.get("sources", []))
        obj["measurement_method"] = feature.get("measurement_method", "")
        obj["reference_z0_m"] = z0
    return created


def validate_features(features, valid_sources, allow_synthetic=False):
    """Shared validation for the trial CLI and regional builds."""
    ids=set()
    for f in features:
        uid=f.get("id")
        if not uid or uid in ids:
            raise ValueError("missing/duplicate detail ID: " + str(uid))
        ids.add(uid)
        status=f.get("status")
        if status not in ("supported","estimated","unknown","synthetic"):
            raise ValueError("invalid evidence status: " + str(status))
        if not f.get("enabled",False) or status=="unknown":continue
        if status=="synthetic" and not allow_synthetic:continue
        refs=f.get("sources",[])
        if status!="synthetic" and (not refs or set(refs)-valid_sources):
            raise ValueError(uid+": non-synthetic feature needs valid evidence source IDs")
        yield f


def main():
    args = parse_args()
    outfile = pathlib.Path(args.out).resolve()
    base = pathlib.Path(bpy.data.filepath).resolve() if bpy.data.filepath else None
    if base and outfile == base:
        raise ValueError("refusing to overwrite input Blender file")
    if not base or not base.is_file():
        raise ValueError("load the original NUIST.blend first with blender -b NUIST.blend")
    if outfile.exists():
        raise ValueError("candidate already exists; do not overwrite by default: " + str(outfile))
    data = json.loads(pathlib.Path(args.features).read_text(encoding="utf-8"))
    valid_sources = {s["id"] for s in json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))["sources"]}
    features = data.get("features", [])
    todo = list(validate_features(features, valid_sources, args.allow_synthetic))
    if not todo:
        print("No approved feature geometry. Nothing written; no fake high-precision geometry generated.")
        return
    col = bpy.data.collections.new("05 · Ground Detail Candidate — NOT VERIFIED")
    bpy.context.scene.collection.children.link(col)
    mats = {
        "supported": material("Recon · source supported", (.22,.62,.38)),
        "estimated": material("Recon · estimated", (.9,.62,.12)),
        "synthetic": material("Recon · synthetic test", (.42,.45,.86)),
    }
    made = []
    for f in todo:
        made.extend(make_feature(f, col, mats[f["status"]]))
    outfile.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(outfile), compress=True)
    print("Saved", outfile, "new detail meshes:", len(made), "features:", len(todo))
    print("Original project unchanged:", base)


if __name__ == "__main__":
    main()
