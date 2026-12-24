"""Offline V0.3 -> V0.4. Never use the V0.4 master as an input."""
import argparse,hashlib,os,subprocess,sys,shutil
from pathlib import Path
D=Path(__file__).resolve().parent
root=D.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(*args):subprocess.run(list(map(str,args)),cwd=root,check=True)
def main():
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('--blender',default=r'E:\blender\blender.exe')
 a.add_argument('--base',type=Path,help='Optional saved V0.3')
 a.add_argument('--publish',action='store_true')
 args=a.parse_args()
 folder=D/'local';folder.mkdir(exist_ok=True)
 master=root/'NUIST.blend';before=sha(master) if master.exists() else None
 candidate=folder/'candidate.blend'
 if args.base:
    base=args.base.resolve(strict=True)
    if base==candidate:a.error('Use a separate V0.3 file')
 else:
    base=folder/'v03.blend'
    run(args.blender,'-b','--factory-startup','--python-exit-code','1','-P',root/'v03/build.py','--',base)
 run(args.blender,'-b',base,'--python-exit-code','1','-P',D/'build.py')
 run(args.blender,'-b',candidate,'--python-exit-code','1','-P',D/'verify.py')
 run(sys.executable,'-B',D/'contacts.py')
 if args.publish:
    if before:
        dest=root/'local-backup'/before/master.name
        dest.parent.mkdir(exist_ok=True,parents=True)
        if not dest.exists():shutil.copy2(master,dest)
        if sha(dest)!=before:raise RuntimeError('Backup verification failed')
    if before!=(sha(master) if master.exists() else None):raise RuntimeError('Master changed during rebuild')
    os.replace(candidate,master)
 print('Verified',master if args.publish else candidate)
if __name__=='__main__':main()
