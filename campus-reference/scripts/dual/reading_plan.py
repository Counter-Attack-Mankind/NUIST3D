from siteplan import *
from reading_fit import O,A
base=-9.9643
src=json.loads((root/'base/surfaces.json').read_bytes())
s=Plan(O,A)
mask=box(-15.88,-34,15.89,5.17)
lawn=sh.union_all([Polygon((np.array(ps)[:,:2]-O[:2])@s.B).buffer(0) for i,m,ps,uv in src['Campus589632384'] if max(abs(h+10.08)for x,y,h in ps)<.0002])
# Keep the old road edge and the grass on each flank of the western walk.
grass=(box(-12.69,-29.26,-5.62,-16.69)|box(6.0,-29.26,13.74,-16.69))
court=clean((lawn & mask)-grass)
s.cut(src,mask-grass.buffer(-.16),['Campus589632384'])
green=box(7.26,-16.71,15.95,.65)
lines=sh.union_all([r-r.buffer(-.084) for r in [box(x,-15.6,x+2.34,-.72) for x in (7.75,11.38)]])
pavers=box(-5.73,-35,6.15,-13.58)
s.surface('雷丁 · 入院铺地',court-green-pavers,'aggregate',base)
s.surface('雷丁 · 入院铺地',court&pavers,'paving',base)
s.surface('雷丁 · 入院铺地',(court & green)-lines,'parking',base)
s.surface('雷丁 · 入院铺地',court&lines,'chalk',base)
for a,c in sides(court):s.wall('雷丁 · 入院铺地',[a,c],'curb',-10.18,base)
for g in sh.get_parts(grass):
    kerb=g-g.buffer(-.16)
    # Cut away the curb width from the lawn first.
    s.surface('雷丁 · 院内侧石',kerb,'curb',base+.096,-10.08)
s.save('reading')
print('Ground polygon intersections',set(s.edits['Campus589632384'][0])&set(json.loads((root/'gym.json').read_bytes())['patches']['Campus589632384'][0]))

