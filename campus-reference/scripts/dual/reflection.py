"""Prepare Cycles camera locations, then assemble the D10 window reflection textures."""
from pathlib import Path
import sys,json
import numpy as np
from PIL import Image
work=Path('.work/dual')
links={
'views':'tower2 pool2','jsviews':'j1 j4 w895 w935 w978','gymviews':'gym0 gym1 gym2 gym6',
'readviews':'rd0 rd1 rd2 rd3 rd7','metviews':'met0 met2 met3 met4 met5',
'wenviews':'wen0 wen1 wen2 wen3 wen5','sxviews':'sx0 sx2 sx3 sx4','ofviews':'of0 of1 of2 of3',
'cwviews':'cw0 cw1 cw3 cw4 cw5 cw7','libviews':'li0 li2 li3 li9 li10 li14',
'acviews':'ac0 ac1 ac2 ac4 ac5 ac8 ac13','techviews':'tec2 tec5 tec7 tec9 tec16',
'yueviews':'yu0 yu2 yu3 yu4 yu7','lanviews':'lan0 lan1 lan4 lan5 lan6 lan9',
'gtviews':'gt2 gt5 gt9','panviews':'pan0 pan10','bcviews':'w209 w252',
'storeviews':'w77 w82','fieldviews':'w863 w1009'}
sites=[]
for file,keys in links.items():
    points=json.loads((work/(file+'.json')).read_bytes())
    for k in keys.split():
        x,y,z=points[k][:3]
        sites.append([x,y,z+.91,0,0,0,57])
# The earlier pool probe fell inside the reconstructed pool. Shift that probe into the forecourt.
sites[1]=json.loads((work/'court-views.json').read_bytes())['w944'][:3]+[0,0,0,57]
(work/'reflection-fix.json').write_text(json.dumps({'1':sites[1]}))
print('sites',len(sites))
assert len(sites)<=80
(work/'reflection.json').write_text(json.dumps(dict(enumerate(sites))))
if len(sys.argv)>1:
    atlas=Image.new('RGB',(4096,2560))
    for i in range(len(sites)):
        folder=Path(sys.argv[2]) if len(sys.argv)>2 and i==1 else Path(sys.argv[1])
        with Image.open(work/folder/f'{i}.png')as image:
            atlas.paste(image.convert('RGB').resize((512,256),Image.Resampling.LANCZOS),(512*(i%8),256*(i//8)))
    dst=Path('web/src')
    atlas.save(dst/'dual-glazing.webp',quality=89,method=6)
    sys.path.insert(0,".work/vref/fit")
    from scipy.spatial import cKDTree
    y,x=np.mgrid[:1152,:2048]
    xy=np.stack([x-959.5,575.5-y],axis=-1)
    dist,ids=cKDTree(np.array(sites)[:,:2]).query(xy,k=2,workers=4)
    a,b=dist.transpose(2,0,1)
    fade=np.clip((50.-a)/24.,0,1)
    blend=np.clip(.5-(b-a)*.048,0,.5)
    texture=np.round(np.dstack([ids,blend*255,fade*255])).astype('uint8')
    texture[fade==0]=0
    Image.fromarray(texture).save(dst/'dual-probes.png',compress_level=9)

