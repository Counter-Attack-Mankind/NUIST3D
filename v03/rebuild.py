"""Offline build and validation. Publishing is explicit and keeps a content-addressed backup."""
from pathlib import Path
import argparse,hashlib,os,subprocess,shutil,sys
here=Path(__file__).resolve().parent
project=here.parent
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(*cmd):
 subprocess.run([str(i) for i in cmd],cwd=project,check=True)
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--blender',default=r'E:\blender\blender.exe')
 parser.add_argument('--publish',action='store_true')
 parser.add_argument('--baseline',type=Path,help='V0.2 blend for optional comparison plates')
 args=parser.parse_args()
 master=project/'NUIST.blend'
 before=digest(master) if master.exists() else None
 candidate=here/'candidate.blend'
 if args.baseline:
    baseline=args.baseline.resolve(strict=True)
    if baseline in (candidate,master):parser.error('Provide a separate V0.2 file')
 def py(name):run(sys.executable,'-B',here/name)
 def render(path,*options):
    run(args.blender,'-b',path,'--python-exit-code','1','-P',here/'render.py','--',*options)
 py('prepare.py')
 run(args.blender,'-b','--factory-startup','--python-exit-code','1','-P',here/'build.py')
 render(candidate)
 py('ground.py')
 if args.baseline:
    render(candidate,'plates',baseline)
    py('compare.py')
 if args.publish:
    if (digest(master) if master.exists() else None)!=before:raise RuntimeError('Master changed during rebuild')
    if before:
        archive=project/'local-backup'/before/'NUIST.blend'
        archive.parent.mkdir(exist_ok=True,parents=True)
        if not archive.exists():shutil.copy2(master,archive)
        if digest(archive)!=before:raise RuntimeError('Backup verification failed')
    os.replace(candidate,master)
 print('Verified',master if args.publish else candidate)
if __name__=='__main__':main()
