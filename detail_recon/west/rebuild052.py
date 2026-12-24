"""Offline delta and checks. Restore the exact V0.5.1 input from local cache or Git."""
import argparse,os,sys,subprocess,shutil
from pathlib import Path
from hashlib import sha256
from PIL import Image
D=Path(__file__).resolve().parent;root=D.parents[1]
L=D.parent/'local/052';L.mkdir(exist_ok=True,parents=True)
master=root/'NUIST.blend';target=D/'NUIST-West.blend';base=L/'v051.blend'
before='7ef2ca2c4bb9db57eee874bf82eb1bb121ed3a6107e882fe7cd1959f851df69e'
def digest(p):return sha256(p.read_bytes()).hexdigest()
def main():
 args=argparse.ArgumentParser()
 args.add_argument('--blender',default=shutil.which('blender')or 'E:/blender/blender.exe')
 args.add_argument('--release',action='store_true')
 cfg=args.parse_args()
 if not __debug__ or os.environ.get('PYTHONOPTIMIZE'):raise RuntimeError('Run with assertions enabled')
 assert digest(master)=='77c84435754fd6b57067319f3676b471e7682f097c0d37aa9d26674595465890'
 initial=digest(master)
 if not base.exists():
    content=target.read_bytes() if target.exists() and digest(target)==before else subprocess.check_output(['git','show','db9f590:detail_recon/west/NUIST-West.blend'],cwd=root)
    assert sha256(content).hexdigest()==before
    base.write_bytes(content)
 assert digest(base)==before
 def run(*args):subprocess.run(args,cwd=root,check=True)
 def py(n):run(sys.executable,'-B',D/n)
 def blender(p,s,*args):run(cfg.blender,'-b',p,'--python-exit-code','1','-P',D/s,'--',*args)
 py('audit.py');py('trace052.py');py('green052.py')
 blender(base,'delta052.py')
 work=L/'candidate.blend'
 blender(work,'review052.py','render')
 py('verify052.py');py('compare052.py')
 for k in 'West Dorm Link Old Stairs North Alley Avenue Sport Garden Campus Service New Passage'.split():
    with Image.open(D/'renders/052'/(k+'.png'))as im:im.verify()
 assert digest(master)==initial and digest(base)==before
 if cfg.release:
    if target.exists():
        assert not target.samefile(master) and not target.samefile(base)
        if digest(target)!=before:shutil.copy2(target,L/(digest(target)+'.blend'))
    tmp=target.with_suffix('.blend.tmp')
    shutil.copy2(work,tmp)
    assert digest(work)==digest(tmp)
    tmp.replace(target)
    print('Verified West candidate',digest(target))
if __name__=='__main__':main()
