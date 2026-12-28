"""Extract horizontal planes from the final candidate. Use with review.py locally."""
from pathlib import Path
import bpy,json
from mathutils import Vector
s=bpy.context.scene
assert s.get('westVideo')
rows={'roof':[],'paving':[],'water':[],'sport':[]}
for o in s.objects:
    if o.type!='MESH' or o.hide_render:continue
    if o.name.startswith(('V9 road','P8 road','V9 bridge approach','V9 high path','V9 apron','West avenues','R971','R682','R11')):category='paving'
    elif o.name.startswith(('W862','W12454','W11148','LIN · 临','A02','CW-','WY-02','WY1-','WY2-','WY8-','WY9-','WY6-','WY5-','WY16-','WY19-','WY3-','WY15-','WY13-')):category='roof'
    elif o.name=='Lake':category='water'
    elif o.name.startswith('西苑田径场 '):category='sport'
    else:continue
    bb=[o.matrix_world@Vector(p) for p in o.bound_box]
    lo,hi=[Vector([f(n) for n in zip(*bb)])for f in (min,max)]
    if hi.x<-1050 or hi.y<-317 or lo.x>-377 or lo.y>328:continue
    vs=[o.matrix_world@p.co for p in o.data.vertices]
    for p in o.data.polygons:
        if category=='roof' and p.area<1:continue
        pts=[vs[i] for i in p.vertices]
        if category=='roof' and max(v.z for v in pts)<3.3:continue
        if max(v.x for v in pts)<-1050 or min(v.x for v in pts)>-377 or max(v.y for v in pts)<-317 or min(v.y for v in pts)>328:continue
        a=[(round(v.x,3),-round(v.y,3)) for v in pts]
        if len(set(a))>=3:rows[category].append(a)
print('Outline faces', {k:len(v) for k,v in rows.items()})
Path('.work/vref/plan_layers.json').write_text(json.dumps(rows))

