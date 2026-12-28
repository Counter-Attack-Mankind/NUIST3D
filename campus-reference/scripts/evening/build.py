from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import *
tag,*modules=sys.argv[sys.argv.index('--')+1:]
assert tag.isalnum() and modules and all(k.isidentifier() for k in modules)
perform(modules)
save(HOME/(tag+'-edits.json'),effects)
print('E12 changes',len(effects),flush=True)
if tag!='dry':
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HOME/(tag+'.blend')),compress=True)
