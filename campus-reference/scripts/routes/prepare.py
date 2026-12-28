"""Restore the fixed R11 cut plans without recalculating or overwriting work in progress."""
from pathlib import Path
import json,hashlib
root=Path(__file__).resolve().parents[2]
source=root/'data/reconstruction/routes/patches'
dest=root/'.work/routes'
def digest(file):return hashlib.sha256(file.read_bytes()).hexdigest()
def main():
    manifest=json.loads((source/'hashes.json').read_bytes())
    dest.mkdir(parents=True,exist_ok=True)
    for k,want in manifest.items():
        if Path(k).name!=k or digest(source/k)!=want:raise ValueError(k)
        target=dest/k
        if target.exists() and digest(target)!=want:
            raise FileExistsError(f'{target} contains a different cut plan. Preserve or rename it before replay.')
    for k,want in manifest.items():
        if not (dest/k).exists():
            with (dest/k).open('xb') as f:f.write((source/k).read_bytes())
        assert digest(dest/k)==want
    print('Verified',len(manifest),'local inputs')
if __name__=='__main__':main()
