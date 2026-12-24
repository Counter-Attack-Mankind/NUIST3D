#!/usr/bin/env python3
"""NUIST3D local detail reconstruction helpers; standard library only.

audit  - validate source evidence and list unresolved feature targets
frames - extract frames from a locally licensed video using installed ffmpeg
align  - planar similarity transform between local feature/image coordinates
"""
import argparse
import csv
import datetime
import json
import math
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent


def save_json(path, value):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def audit(args):
    data = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))
    issues = []
    sources = data["sources"]
    ids = set()
    for src in sources:
        sid = src.get("id")
        if not sid or sid in ids:
            issues.append("duplicate or missing source ID: " + str(sid))
        ids.add(sid)
        if not str(src.get("url", "")).startswith("https://"):
            issues.append("source must have HTTPS URL: " + str(sid))
        if not src.get("license") or not src.get("period_note"):
            issues.append("missing licensing or historical provenance: " + str(sid))
    print("Evidence sources:", len(sources))
    print("Unresolved targets:")
    for target in data.get("targets", []):
        print("  -", target["id"], target["label"], "[", target["status"], "]")
    for issue in issues:
        print("ERROR:", issue, file=sys.stderr)
    return 1 if issues else 0


def extract_frames(args):
    source = pathlib.Path(args.input).resolve()
    dest = pathlib.Path(args.out).resolve()
    if not source.is_file():
        raise ValueError("video does not exist: " + str(source))
    if args.fps <= 0 or args.fps > 5:
        raise ValueError("select an extraction rate within (0, 5] fps")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is not on PATH")
    if dest.exists() and any(dest.iterdir()):
        raise ValueError("output folder must be empty; do not overwrite prior frames")
    dest.mkdir(parents=True, exist_ok=True)
    cmd = [ffmpeg, "-hide_banner", "-loglevel", "error", "-i", str(source),
           "-vf", "fps=" + str(args.fps), "-q:v", "3", str(dest / "frame_%05d.jpg")]
    subprocess.run(cmd, check=True)
    count = len(list(dest.glob("frame_*.jpg")))
    save_json(dest / "extraction.json", {
        "source_video_path": str(source),
        "fps": args.fps,
        "frames": count,
        "extracted_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "rights": "User must independently verify source/license; extracting frames does not grant redistribution rights.",
        "camera_motion_checked": False,
        "sfm_compatible": "unknown",
    })
    print("Extracted", count, "frames to", dest)
    return 0


def solve_4x4(matrix, values):
    a = [list(row) + [v] for row, v in zip(matrix, values)]
    for col in range(4):
        pivot = max(range(col, 4), key=lambda r: abs(a[r][col]))
        a[col], a[pivot] = a[pivot], a[col]
        if abs(a[col][col]) < 1e-12:
            raise ValueError("degenerate control point configuration")
        f = a[col][col]
        a[col] = [z / f for z in a[col]]
        for row in range(4):
            if row == col:
                continue
            f = a[row][col]
            a[row] = [a[row][j] - f * a[col][j] for j in range(5)]
    return [a[i][4] for i in range(4)]


def solve_similarity(records):
    if len(records) < 3:
        raise ValueError("at least 3 non-collinear control points are required")
    if not all(math.isfinite(x) for row in records for x in row):
        raise ValueError("non-finite control")
    # A similarity can be algebraically fitted to a line. The field protocol
    # additionally requires two-dimensional distribution on both sides.
    for j in (0, 2):
        x,y = records[0][j:j+2]
        offsets = [(r[j]-x,r[j+1]-y) for r in records]
        u,v = max(offsets, key=lambda p: math.hypot(*p))
        if max(abs(u*dy-v*dx) for dx,dy in offsets) <= 1e-9*(u*u+v*v):
            raise ValueError("collinear or coincident controls")
    # xdst=a*xsrc-b*ysrc+tx; ydst=b*xsrc+a*ysrc+ty
    ata = [[0.0] * 4 for _ in range(4)]
    atb = [0.0] * 4
    for sx, sy, dx, dy in records:
        for row, target in [([sx, -sy, 1, 0], dx), ([sy, sx, 0, 1], dy)]:
            for i in range(4):
                atb[i] += row[i] * target
                for j in range(4):
                    ata[i][j] += row[i] * row[j]
    a, b, tx, ty = solve_4x4(ata, atb)
    scale = math.hypot(a, b)
    rotation_deg = math.degrees(math.atan2(b, a))
    errors = []
    for sx, sy, dx, dy in records:
        ex = (a * sx - b * sy + tx) - dx
        ey = (b * sx + a * sy + ty) - dy
        errors.append(math.hypot(ex, ey))
    return {
        "model": "2D_similarity_only_no_height",
        "matrix": [[a, -b, tx], [b, a, ty]],
        "scale": scale,
        "rotation_deg": rotation_deg,
        "rmse_dst_units": math.sqrt(sum(v * v for v in errors) / len(errors)),
        "max_error_dst_units": max(errors),
        "control_point_count": len(records),
        "each_error_dst_units": errors,
        "caution": "Control-point residual is not independent absolute accuracy; source Z/stairs height is not reconstructed.",
    }


def align(args):
    path = pathlib.Path(args.anchors)
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    records = []
    for row in rows:
        records.append(tuple(float(row[k]) for k in ("src_x", "src_y", "dst_x", "dst_y")))
    result = solve_similarity(records)
    result["anchors_file"] = str(path.resolve())
    result["destination_unit"] = args.unit
    if "synthetic" in path.name.lower():
        result["status"] = "synthetic_only_do_not_publish"
    else:
        result["status"] = "unverified_control_points"
    save_json(args.out, result)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("audit")
    frames = sub.add_parser("frames")
    frames.add_argument("--input", required=True)
    frames.add_argument("--out", required=True)
    frames.add_argument("--fps", type=float, default=0.5)
    registration = sub.add_parser("align")
    registration.add_argument("--anchors", required=True)
    registration.add_argument("--out", required=True)
    registration.add_argument("--unit", choices=["m", "px"], default="m")
    args = parser.parse_args()
    try:
        return {"audit": audit, "frames": extract_frames, "align": align}[args.command](args)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as e:
        print("ERROR:", e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
