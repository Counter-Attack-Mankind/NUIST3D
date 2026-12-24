"""One local build and verification entry point. No Git writes or remote publication."""
from pathlib import Path
import argparse,hashlib,json,os,shutil,subprocess,sys,urllib.request
R=Path(__file__).resolve().parents[1]
work=R/'.work'
BASE='e9b6aff2ffe2cf195adb017356e9acc9dfe2cc50'
SOURCE='5686a15288e6769e3a557b143f54b3fa039a30668b562934ecaf4b26fbec42c9'
LOGO='c7c33862902e10350f3648252d9b145a1ecf5430312a48335793e8ef7fd9a687'
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def publish(file):
    dest=R/'NUIST.blend'
    if dest.exists():
        if digest(file)==digest(dest):return
        directory=R/'backup';directory.mkdir(exist_ok=True)
        index=max([int(p.stem[1:])for p in directory.glob('V*.blend')if p.stem[1:].isdigit()],default=0)
        if not index or digest(directory/f'V{index}.blend')!=digest(dest):
            previous=directory/f'V{index+1}.blend'
            with previous.open('xb')as out:out.write(dest.read_bytes())
            if digest(previous)!=digest(dest):raise IOError('Backup verification failed')
    os.replace(file,dest)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--blender',default=os.environ.get('BLENDER') or shutil.which('blender') or 'E:/blender/blender.exe')
    p.add_argument('--source',type=Path,help='Original West candidate at e9b6aff')
    p.add_argument('--unbranded',action='store_true',help='Omit Linjiang VI')
    p.add_argument('--publish',action='store_true',help='Update the local root blend after verification')
    args=p.parse_args()
    os.chdir(R);work.mkdir(exist_ok=True);(R/'renders/local').mkdir(exist_ok=True,parents=True)
    src=args.source or work/'source.blend'
    if not args.source and not src.exists():
        data=subprocess.check_output(['git','show',BASE+':detail_recon/west/NUIST-West.blend'])
        if hashlib.sha256(data).hexdigest()!=SOURCE:raise ValueError('Git source mismatch')
        src.write_bytes(data)
    if digest(src)!=SOURCE:raise ValueError('Unexpected source. Check --source or .work/source.blend')
    if not args.unbranded:
        logo=work/'logo.png'
        if not logo.exists():
            url=json.loads((R/'data/west/corrections.json').read_bytes())['LIN']['logo']
            with urllib.request.urlopen(url,timeout=20) as resp:data=resp.read(500000)
            if hashlib.sha256(data).hexdigest()!=LOGO:raise ValueError('Changed VI. Review or use --unbranded')
            logo.write_bytes(data)
        if digest(logo)!=LOGO:raise ValueError('Unexpected cached logo')
    def blender(path,script,*flags):
        subprocess.run([args.blender,'-b',path,'--python-exit-code','1','-P',R/'scripts'/script,'--',*flags],check=True)
    mode=[] if args.publish else ['--preview']
    blender(src,'scene.py',*mode,'snapshot')
    subprocess.run([sys.executable,R/'scripts/surfaces.py'],check=True)
    candidate=work/'ready.blend'
    blender(src,'scene.py','build',*mode,*(['--unbranded']if args.unbranded else []))
    blender(candidate,'check_scene.py')
    qa=json.loads((work/'reopened.json').read_bytes())
    qa.update(source=BASE,source_bytes=src.stat().st_size,bytes=candidate.stat().st_size,sha256=digest(candidate))
    if args.publish:publish(candidate)
    path=R/'data/verification.json' if args.publish else work/'verification.json'
    path.write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding='utf8')
    if args.publish:subprocess.run([sys.executable,R/'scripts/views.py'],check=True)
    print('Verified',path,flush=True)
if __name__=='__main__':main()
