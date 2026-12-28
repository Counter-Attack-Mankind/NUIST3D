"""Audit the local review frames. When present, merge the re-rendered close shots.
The first EXR-free pass was taken before small changes at the stairs, lamps and WY8.
Keep earlier images in the review's own backup directory and record their exact hashes.
"""
from pathlib import Path
import json,hashlib,shutil,sys
from PIL import Image
import numpy as np

b=Path('.work/vref')
def digest(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def examine(p,size):
    with Image.open(p)as i:
        assert i.size==size and i.mode=='RGB',(p,i.size,i.mode)
        thumb=np.array(i.resize((96,72)).convert('L'))
    assert thumb.std()>7 and 12<thumb.mean()<242,p
    return [digest(p),round(float(thumb.mean()),2),round(float(thumb.std()),2)]
source=json.loads(Path('web/public/campus.json').read_bytes())['source']
assert source==digest(Path('NUIST.blend'))
ids=sorted(set(range(8,21))|set(range(37,51))|set(range(63,97)))
if '--merge' in sys.argv:
    initial=b/'offline'
    change=b/'corrected'
    archive=b/'older'
    assert source=='dfc3db3e0b1c5998fbbf91054c7ab460079919bbf9926776323f9c7945230720'
    assert sorted(int(p.stem) for p in change.glob('*.png'))==ids
    archive.mkdir(exist_ok=True)
    checks={i:examine(change/f'{i}.png',(1600,1200)) for i in ids}
    for i in ids:
        path=initial/f'{i}.png'
        before=archive/path.name
        if digest(path)==checks[i][0]:continue
        if not before.exists():shutil.copy2(path,before)
        assert digest(before)==digest(path)
        shutil.copy2(change/path.name,path)
        assert digest(path)==checks[i][0]
    print('Corrected',len(checks),'samples',int((b/'corrected-samples.txt').read_bytes()),flush=True)
records={}
for key in ('previous','cloudbase','after','offline'):
    suffix='png' if key=='offline' else 'jpg'
    size=(1600,1200) if key=='offline' else (960,720)
    stats=[examine(b/key/f'{i}.{suffix}',size)for i in range(392)]
    records[key]=stats
    print(key,len(stats),len({s[0] for s in stats}),'distinct',np.percentile([s[1] for s in stats],[1,50,99]).round(1),flush=True)
(b/'checks.json').write_text(json.dumps(dict(source=source,frames=records),indent=1))
