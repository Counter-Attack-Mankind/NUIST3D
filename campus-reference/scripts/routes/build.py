"""Run in an isolated Blender process using local-backup/routes-00013c3a.blend."""
import sys,importlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from model import *
tag,*modules=sys.argv[sys.argv.index('--')+1:]
assert tag.isalnum() and modules and all(k.isidentifier() for k in modules)
prepare_routes()
for k in modules:
    print('Patch',k,flush=True)
    importlib.import_module(k).run()
    bpy.context.view_layer.update()
S['routes']='R11 '+','.join(modules)
S['routesBase']=BASE
bpy.context.preferences.filepaths.save_version=0
save(ROOT/(tag+'-edits.json'),effects)
print('Affected',len(effects),'objects',flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/(tag+'.blend')),compress=True)

