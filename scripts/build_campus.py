import bpy,sys,time
from pathlib import Path
start=time.perf_counter()
sys.path.insert(0,str(Path(__file__).resolve().parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
from model import *
if not audit():raise RuntimeError('Check data/processed/audit.json')
setup()
surfaces()
buildings()
venues()
trees()
from studio import studio
studio()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'NUIST-v02.blend'),compress=True)
print('Build seconds',time.perf_counter()-start)
