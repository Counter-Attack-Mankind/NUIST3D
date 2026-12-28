from siteplan import *
g=Plan([-434.188,-266.9555],98.355)
src=json.loads((root/'base/surfaces.json').read_bytes())
field='中苑田径场 1057165401'
aisle='Central · 看台进出通道'
lawn='Central · 草坪'
def shape(k):
    polys=[]
    for i,m,v,uv in src[k]:
        p=np.array(v)
        if np.ptp(p[:,2])>.001 or p[0,2]<-.16:continue
        coords=(p[:,:2]-g.origin)@g.B
        if coords[:,0].max()<-137 or coords[:,0].min()>130 or coords[:,1].max()<-150 or coords[:,1].min()>18:continue
        polys.append(Polygon(coords))
    return sh.union_all(polys,grid_size=.002)
def join(*items):return clean(sh.union_all(items))
raw=max(pieces(shape(field)),key=lambda e:e.area)
print('Nontrivial holes',[(p.bounds,Polygon(p).area)for p in raw.interiors if Polygon(p).area>.075])
outline=clean(Polygon(raw.exterior,[p for p in raw.interiors if Polygon(p).area>.075]))
axis=LineString([(-44.64,-62.749),(42.36,-62.749)])
def oval(r):return clean(axis.buffer(r,quad_segs=40))
radius=35.111
# Show individual lanes. Old mesh represented each pair of lanes with one band.
curbs=join(*[oval(radius+.025+i*1.22)-oval(radius-.025+i*1.22)for i in range(9)])
track=oval(radius+9.825)
inner=oval(radius-.026)
g.cut(src,track,[aisle])
outline=clean(outline|track)
assert (track-outline).area<.002
# At the crossing use the existing mouths in the lawn up to the track, no buried second deck.
assert outline.is_valid
entry=join(box(62.482,-122,68.29,-106.15),box(-46.554,-115.41,66.98,-114.04))
straight=box(-64.44,-111.757,67.674,-106.911)
extra=box(-57.69,-118.471,62.24,-115.176)
run=box(-58.117,-106.921,67.715,-97.669)
lane=clean(box(-49.11,-107.29,-49.053,-98.44)|box(-58.117,-107.124,67.715,-107.078))
shell=clean(outline)
for mat,patch in [('chalk',curbs),('turf',inner),('chalk',lane&run),('cinder',track|run),('runup',entry|straight),('cinder',extra),('grass',outline)]:
    use=clean(shell&patch)
    g.surface(field,use,mat,.029)
    shell=clean(shell-patch)
for a,b in sides(outline):g.wall(field,[a,b],'curb',-.181,.029)
# Keep aisle openings at the base of the grandstand. Eastern access strip is cut out of the original roadside lawn.
verge=shape(lawn)
back=clean(join(box(-71.84,3.06,71.84,7.17),box(-43.96,-5.91,-42.04,5.931),box(42.04,-5.91,43.96,5.931))&verge)
east=clean((box(-42.94,-126.49,88.51,-121.919)|box(62.482,-127.81,68.29,-120.09))&verge)
strip=clean(back|east)
g.cut(src,strip,[lawn])
g.surface('主田径场 · 看台背面铺地',back,'aggregate',.042,-.171)
g.surface('主田径场 · 东口人行道',clean(east-box(62.482,-127.8,68.29,-120.09)),'brick',.056,-.142)
g.surface('主田径场 · 东口接跑道',clean(east&box(62.482,-127.8,68.29,-120.09)),'runup',.04,-.139)
g.save('field')
for file in root.glob('*.json'):
    if file.name=='field.json' or file.stat().st_size>16000000:continue
    if 'patches' not in file.read_text(encoding='utf8')[:100]:continue
    for k,(ids,_)in json.loads(file.read_bytes())['patches'].items():
        if k in g.edits and set(ids)&set(g.edits[k][0]):print('overlap',file.name,k,set(ids)&set(g.edits[k][0]))

