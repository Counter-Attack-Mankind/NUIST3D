"""Emit the six optional frame trims in web axes without renumbering E12 nodes."""
import sys, json
from pathlib import Path
base=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(base/'scripts/team_surfaces'))
from reveals import geometry,PAIRS

rows=[]
for sample,sibling in PAIRS:
    names=[sample.node]
    if sibling:
        names.append(sample.node+sibling if sibling.startswith('.') else sibling)
    verts,faces=geometry(sample)
    # Split corners per face as in the flat-shaded Blender export.
    quads=[[round(v,6) for i in face for v in (verts[i][0],verts[i][2],-verts[i][1])] for face in faces]
    rows.append(dict(names=names,finish=sample.finish,label=sample.label,quads=quads))
assert sum(len(r['names'])*len(r['quads'])*2 for r in rows)==2048
(base/'data/team_surfaces/returns.json').write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')
