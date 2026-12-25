"""One local build and verification entry point. No Git writes or remote publication."""
from pathlib import Path
import argparse,hashlib,json,os,shutil,subprocess,sys,urllib.request
R=Path(__file__).resolve().parents[1]
work=R/'.work'
BASE='e9b6aff2ffe2cf195adb017356e9acc9dfe2cc50'
SOURCE='5686a15288e6769e3a557b143f54b3fa039a30668b562934ecaf4b26fbec42c9'
LOGO='c7c33862902e10350f3648252d9b145a1ecf5430312a48335793e8ef7fd9a687'
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def publish(file, expected):
    dest=R/'NUIST.blend'
    if dest.exists():
        if digest(dest)!=expected:
            raise RuntimeError('Root blend changed during reconstruction')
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
    p.add_argument('--central',action='store_true',help='Render Central reviews and spring views; preserve existing West images')
    p.add_argument('--replace-sha256',help='Explicitly acknowledge the saved blend to replace with the historical rebuild')
    args=p.parse_args()
    dest=R/'NUIST.blend'
    if args.publish and dest.exists() and args.replace_sha256!=digest(dest):
        p.error('Historical rebuild omits manual/MCP edits. Review .work/ready.blend before using --publish --replace-sha256 HASH.')
    os.chdir(R);work.mkdir(exist_ok=True);(R/'renders/local').mkdir(exist_ok=True,parents=True)
    os.environ.setdefault('OPTIX_CACHE_PATH',str(work))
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
    if args.central:
        reference=R/'backup/V3.blend'
        refhash='489192db9f1204fa328b52014300596536dc12f6a92495ce5a684ed5844a342d'
        if not reference.exists() or digest(reference)!=refhash:
            reference=work/'central-reference.blend'
            reference.write_bytes(subprocess.check_output(['git','show','3ddfafc38a8e9e5981df415f061bf0b4270424a9:NUIST.blend']))
        if digest(reference)!=refhash:raise ValueError('Central reference mismatch')
        blender(reference,'central_scene.py','central-before')
    mode=[] if args.publish else ['--preview']
    if args.central:mode.append('--central')
    blender(src,'scene.py',*mode,'snapshot')
    subprocess.run([sys.executable,R/'scripts/surfaces.py'],check=True)
    candidate=work/'ready.blend'
    blender(src,'scene.py','build',*mode,*(['--unbranded']if args.unbranded else []))
    blender(candidate,'check_scene.py')
    qa=json.loads((work/'reopened.json').read_bytes())
    qa.update(source=BASE,source_bytes=src.stat().st_size,bytes=candidate.stat().st_size,sha256=digest(candidate))
    if args.central:
        blender(candidate,'central_scene.py','central-after')
        from central_audit import run
        run(work/'audit')
        from sections import plot
        plot(work/'audit'/'sections.svg')
        from perimeter_plan import diagram
        diagram(work/'audit'/'perimeter.svg')
        blender(candidate,'lakeside_views.py')
        blender(candidate,'detail_views.py')
        blender(candidate,'spring_views.py')
        qa['before']=json.loads((work/'central-before.json').read_bytes())['stats']
        qa['comparison']='3ddfafc / V3'
        qa['comparison_bytes']=reference.stat().st_size
    if args.publish:
        publish(candidate,args.replace_sha256)
        if args.central:
            for name in ['fengyun','farm','library','library-west','colleges','clock','auto','platform','wang',
                         'cherry-walk','blossom','qinyuan','talent','qinyuan-east','talent-detail',
                         'old-gate','theatre','lizheng','centres','jijia','shangxian','changwang',
                         'mingde','oufang','mingyuan','beichen','nanqi','wenda','wenchang',
                         'wenda-road','wenchang-road','oufang-garden','changwang-door','shangxian-roof','mingde-stairs',
                         'east-hoops','east-tech','east-bird','east-radar', 'east-halls', 'east-courts', 'east-street', 'east-hotel', 'east-wende', 'east-admin', 'east-bridge', 'east-overview', 'east-river', 'east-logo', 'east-garden',
                         'flowers','gate-courts','ginkgo','valley','east-wall','west-wall','road-lines','campus-edge','east-woods']:
                shutil.copy2(work/(name+'.png'),R/'renders'/(name+'.png'))
            for name in ['central-before.png','central-after.png','ls-bin.png','ls-bridge.png','ls-garden.png','ls-stand.png','ls-apartments.png','ls-apt-sw.png','ls-apt-s.png']:
                shutil.copy2(work/name,R/'renders'/name)
            shutil.copy2(work/'audit/perimeter.svg',R/'data/perimeter/perimeter.svg')
            for name in ['buildings.csv','footprints.json','audit.json','overlay.svg','sections.svg']:
                shutil.copy2(work/'audit'/name,R/'data/central'/name)
    path=R/'data/verification.json' if args.publish else work/'verification.json'
    path.write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding='utf8')
    if args.publish and not args.central:subprocess.run([sys.executable,R/'scripts/views.py'],check=True)
    print('Verified',path,flush=True)
if __name__=='__main__':main()
