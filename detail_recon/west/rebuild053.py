"""Read-only base, checked local candidate, optional publication to the west file."""
from pathlib import Path
import argparse,shutil,sys,subprocess,os
from hashlib import sha256
from PIL import Image
D=Path(__file__).resolve().parent;R=D.parents[1];L=D.parent/'local/053'
L.mkdir(parents=True,exist_ok=True)
def digest(p):return sha256(p.read_bytes()).hexdigest()
def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('--release',action='store_true')
 parser.add_argument('--blender',default=shutil.which('blender')or 'E:/blender/blender.exe')
 cfg=parser.parse_args()
 if not __debug__ or os.environ.get('PYTHONOPTIMIZE'):raise RuntimeError('Assertions required')
 master=R/'NUIST.blend';target=D/'NUIST-West.blend';base=L/'v052.blend'
 start=digest(master)
 assert start=='77c84435754fd6b57067319f3676b471e7682f097c0d37aa9d26674595465890'
 def run(*cmd):subprocess.run(cmd,cwd=R,check=True)
 def py(s):run(sys.executable,'-B',D/s)
 def blend(f,s,*opts):run(cfg.blender,'-b',f,'--python-exit-code','1','-P',D/s,'--',*opts)
 if not base.exists():
    if target.exists() and digest(target)=='4f0b2b5d5b9cc85bac577afc53f34144e563802c5cc1e8554b60dc4194bac306':shutil.copy2(target,base)
    else:
        run(sys.executable,'-B',D/'rebuild052.py','--blender',cfg.blender)
        base=L.parent/'052/candidate.blend'
 else:assert digest(base)=='4f0b2b5d5b9cc85bac577afc53f34144e563802c5cc1e8554b60dc4194bac306'
 base_hash=digest(base)
 py('audit.py')
 blend(base,'blocks053.py')
 py('ground053.py')
 blend(L/'structure.blend','finish053.py')
 work=L/'candidate.blend'
 blend(work,'check053.py','render')
 py('verify053.py')
 for key in 'CW North Dining DiningPlan WY34 WY1112 WYPlan CC Court NEW OLD BIN LAN LIN SouthD SouthFront Wall GateN GateS West'.split():
    with Image.open(D/'renders/053'/(key+'.png'))as im:im.verify()
 assert digest(master)==start and digest(base)==base_hash
 if cfg.release:
    if target.exists():
        assert not target.samefile(master)and not target.samefile(base)
        if digest(target)!=base_hash:shutil.copy2(target,L/(digest(target)+'.blend'))
    temp=target.with_suffix('.blend.tmp');shutil.copy2(work,temp)
    assert digest(temp)==digest(work)
    temp.replace(target)
    print('Verified',target,digest(target))
if __name__=='__main__':main()
