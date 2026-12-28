"""West campus inventory and evidence-constrained road geometry candidate.
Run from repository root: python -B detail_recon/west/audit.py
Requires existing Shapely. Does not change the source campus.
"""
import json
from pathlib import Path
from shapely.geometry import Polygon, LineString, mapping
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))

def main():
    evidence = read(HERE / "evidence.json")
    buildings = [b for b in read(ROOT / "v03/data/buildings.json") if b["zone"] == "West" and b.get("active", True)]
    roads = read(ROOT / "v03/data/roads.json")
    details = read(ROOT / "v04/details.json")
    by_id = {b["id"]: b for b in buildings}
    missing = set(evidence["preserve"]) - {d["id"] for d in details}
    if missing:
        raise ValueError("Existing manual details missing: " + str(missing))
    footprints = {b["id"]: Polygon(b["footprint"], b.get("holes", [])).buffer(0) for b in buildings}
    obstacles = unary_union(list(footprints.values()))
    # Spatial search envelope, NOT an administrative campus boundary.
    envelope = obstacles.convex_hull.buffer(35)
    features = []
    report = []
    for r in roads:
        line = LineString(r["line"])
        if not line.intersects(envelope):
            continue
        clipped = line.intersection(envelope)
        if clipped.is_empty or clipped.length < 0.1:
            continue
        width = float(r["width_m"])
        if width <= 0:
            continue
        surface = clipped.buffer(width / 2, cap_style=2, join_style=2)
        contact = surface.intersection(obstacles).area
        report.append({"id":r["id"],"name":r.get("name"),"highway":r.get("tags",{}).get("highway"),"width_m_est":width,"length_in_search_envelope_m":round(clipped.length,2),"footprint_contact_m2":round(contact,3),"source":r.get("source"),"source_date":r.get("source_date")})
        # Diagnostic polygons only. Do not replace the existing V0.4 roads.
        clean = surface.difference(obstacles)
        if not clean.is_empty:
            features.append({"type":"Feature","geometry":mapping(clean),"properties":{"id":r["id"],"width_m_est":width,"status":"derived_existing_osm_not_new_survey"}})
    groups = {}
    for g in evidence["groups"]:
        ids = g.get("ids", [])
        if "name_prefix" in g:
            ids = [b["id"] for b in buildings if b["name"].startswith(g["name_prefix"]) and b["id"] not in g.get("exclude",[])]
        groups[g["id"]] = [{"id":i,"name":by_id[i]["name"],"centre":by_id[i]["centre"]} for i in ids]
    out = ROOT / "detail_recon/local/west"
    out.mkdir(parents=True, exist_ok=True)
    def write(name, obj):
        (out/name).write_text(json.dumps(obj, ensure_ascii=False, indent=2)+"\n",encoding="utf-8")
    write("audit.json", {"zone":"West","building_count":len(buildings),"groups":groups,"roads":report,"road_count":len(report),"preserved_detail_ids":evidence["preserve"],"confirmed_entrances":evidence["confirmed_entrances"],"route_checks":evidence["route_checks"],"limits":"Road envelope is approximate. No independent width, elevation, stairs or new route geometry inferred."})
    write("road_candidates.geojson", {"type":"FeatureCollection","features":features,"coordinate_note":"Existing campus local metric XY, not WGS84"})
    print("West buildings:",len(buildings),"road candidates:",len(report),"output:",out)
if __name__ == "__main__":
    main()
