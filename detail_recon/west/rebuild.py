"""Run from the repository root. The Blender master is read only."""
from pathlib import Path
from hashlib import sha256
import argparse,os,sys,subprocess,shutil,json
from PIL import Image,ImageFont,ImageDraw
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
L=D.parent/'local/west'
R=D/'renders'
master=ROOT/'NUIST.blend'
candidate=L/'candidate.blend'
target=D/'NUIST-West.blend'
def digest(p):return sha256(p.read_bytes()).hexdigest()
def compare():
    labels={'YUE':'阅江楼','LAN':'揽江楼','BIN':'滨江楼','LIN':'临江楼','NEW':'西苑新食堂','OLD':'西苑老食堂'}
    font=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/msyh.ttc'
    face=ImageFont.truetype(str(font) if font.exists() else 'DejaVuSans.ttf',30)
    for k,name in labels.items():
        panel=Image.new('RGB',(2240,782),'#132636')
        draw=ImageDraw.Draw(panel)
        for i,(path,title) in enumerate([(L/(k+'_old.png'),'V0.4'),(R/(k+'.png'),'V0.5.1  WEST')]):
            with Image.open(path) as im:
                panel.paste(im.convert('RGB').resize((1100,688),Image.Resampling.LANCZOS),(14+i*1112,80))
            draw.text((24+i*1112,19),f'{name if font.exists() else k}    /    {title}',font=face,fill='#f4f8ff' if not i else '#9de5ce')
        panel.save(R/(k+'-pair.jpg'),quality=93)
def main():
    a=argparse.ArgumentParser()
    a.add_argument('--blender',default=shutil.which('blender') or 'E:/blender/blender.exe')
    a.add_argument('--release',action='store_true',help='copy validated model into west/, backing up any previous candidate')
    args=a.parse_args()
    if not __debug__ or os.environ.get('PYTHONOPTIMIZE'):raise RuntimeError('Run with assertions enabled')
    expected='77C84435754FD6B57067319F3676B471E7682F097C0D37AA9D26674595465890'.lower()
    if digest(master)!=expected:raise ValueError('Expected original V0.4 master')
    def run(*cmd):subprocess.run(cmd,cwd=ROOT,check=True)
    def blender(source,script,*opts):run(args.blender,'-b',source,'--python-exit-code','1','-P',D/script,'--',*opts)
    run(sys.executable,'-B',D/'prepare.py')
    blender(master,'build.py')
    blender(candidate,'check.py')
    run(sys.executable,'-B',D/'validate.py')
    blender(master,'check.py','before')
    compare()
    assert digest(master)==expected
    if args.release:
        if target.exists():
            if target.samefile(master):raise RuntimeError('Refusing to overwrite master')
            shutil.copy2(target,L/(digest(target)+'.blend'))
        tmp=target.with_suffix('.blend.tmp')
        shutil.copy2(candidate,tmp)
        assert digest(tmp)==digest(candidate)
        tmp.replace(target)
        print(target,digest(target))
if __name__=='__main__':main()
