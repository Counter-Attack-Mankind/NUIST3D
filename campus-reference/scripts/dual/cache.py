"""Save or verify model-only assembly inputs. Never collect images, videos or SfM databases."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from hashlib import sha256
import sys
src=Path('.work/dual')
archive=Path('data/reconstruction/dual/layouts.zip')
names='ac court cw field garden gate gym lake meteorology north oufang reading store sx wen west avenue parked lakeshore north-trees avenue-tree'.split()
entries=[key+'.json' for key in names]+['pixiu.npz']
if sys.argv[1:]==['save']:
    with ZipFile(archive,'x')as z:
        for key in entries:
            z.writestr(ZipInfo(key),(src/key).read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
elif sys.argv[1:] not in [[],['restore']]:
    raise SystemExit('Use save, restore or no arguments for verification')
src.mkdir(exist_ok=True,parents=True)
with ZipFile(archive)as z:
    assert sorted(z.namelist())==sorted(entries)
    assert z.testzip() is None
    for name in entries:
        p=src/name
        payload=z.read(name)
        if not p.exists() and sys.argv[1:]==['restore']:
            with p.open('xb')as f:f.write(payload)
        assert p.read_bytes()==payload,name
print('Matched',len(entries),'layout and geometry files',sha256(archive.read_bytes()).hexdigest())
