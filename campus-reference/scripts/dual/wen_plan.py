from siteplan import *
src=json.loads((root/'base/surfaces.json').read_bytes())
g=Plan([458.45679476,86.76060773],99.448)
# Existing drive retained from -53 to -40. Integrate the widened foot of the stair.
lobby=box(-12.16,-40,12.16,-15.41)
trails=[]
for side in [-1,1]:
    walk=box(9.969,-37,18.09,-3.42)
    trails.append(scale(walk,side,1,origin=(0,0)))
pods=[]
for sign,c in [(-1,64.1),(1,64.35)]:
    pods.append(scale(box(c-9.87,-45.31,c+9.87,-27),sign,1,origin=(0,0)))
mask=clean(sh.union_all([lobby,*trails,*pods]))
g.cut(src,mask,['Campus589632384'])
for plan in ['meteorology','reading','gym']:
    old=json.loads((root/(plan+'.json')).read_bytes())
    for k,(ids,add) in g.edits.items():
        if k in old['patches']:print(plan,k,'shared',set(ids)&set(old['patches'][k][0]))
key='文德楼 · 两院铺地与双排踏石'
p=box(-10.11,-40,10.11,-33.3)
g.surface(key,p,'asphalt',-9.93,-10.17)
g.surface(key,box(-5.7,-53,5.7,-40),'asphalt',lambda x,y:-9.93+(y+40)*.0251/13,-10.17)
# Side gates under the bridges connect with paired square stepping stones.
openings=sh.union_all([scale(box(10,-16.1,16.41,-3.42),s,1,origin=(0,0)) for s in [1,-1]])
g.surface(key,openings,'walk',-9.947,-10.18)
lawn=clean(mask-(p|openings|box(-10.06,-33.3,10.06,-15.41)|sh.union_all(pods)))
parts=[]
for s in [-1,1]:
    for u in [12.42,13.06]:
        for y in np.arange(-16.523,-34.606,-.682):
            parts.append(box(s*u-.239,y-.24,s*u+.239,y+.24))
    for x,y in [(12.34,-35.03),(11.778,-35.42),(11.14,-35.54),(10.49,-35.54)]:
        parts.append(box(s*x-.24,y-.24,s*x+.24,y+.24))
stones=clean(sh.union_all(parts))
g.surface(key,lawn-stones,'grass',-10.08)
g.surface(key,lawn&stones,'paving',-9.99,-10.169)
for fore,c in zip(pods,[-64.1,64.35]):
    z=-9.961
    for x in [c+3.61,c-3.61]:
        pad=fore&box(x-1.53,-44.51,x+1.53,-30.31)
        parts=sh.union_all([box(t-.046,-45,t+.046,-30) for t in np.arange(x-1.45,x+1.51,1.46)]+[box(x-2,t-.062,x+2,t+.062) for t in np.arange(-44.39,-30.41,1.62)])
        g.surface(key,pad-parts,'paving',z)
        g.surface(key,pad&parts,'joint',z)
        fore=fore-pad
    g.surface(key,fore,'walk',z,-10.171)
g.save('wen')

