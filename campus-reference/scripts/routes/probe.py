"""Write temporary local coordinates for Chrome collision-world measurements."""
import sys,json
from pathlib import Path
import numpy as np
b=Path('.work/routes')
src=sys.argv[1]if len(sys.argv)>1 else'camp11'
v=np.load(b/src/'adjusted-sections.npz')
assert list(v['fields'][:6])==['i','t','x','y','z','cls']
data=v['data'][:,:6].copy()
for i in np.unique(data[:,0]):
    rows=np.flatnonzero(data[:,0]==i)
    z=data[rows,4]
    ok=np.isfinite(z)
    assert ok[1:-1].all()
    if not ok.all():data[rows,4]=np.interp(rows,rows[ok],z[ok])
assert np.isfinite(data).all()
data.astype('<f4').tofile(b/'probe.bin')
source=json.loads(Path('data/verification-current.json').read_bytes())['sha256']
assert source==json.loads((b/src/'verification.json').read_bytes())['sha256']
(b/'probe.json').write_text(json.dumps(dict(source=source,rows=len(data),roads=len(np.unique(data[:,0])))))
print(len(data),'stations')
