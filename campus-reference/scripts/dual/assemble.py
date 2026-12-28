"""Run only on a verified copy. blender -b ... -P scripts/dual/assemble.py -- tag tower pool ..."""
import sys,importlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from kit import *
base='dfc3db3e0b1c5998fbbf91054c7ab460079919bbf9926776323f9c7945230720'
tag,*modules=sys.argv[sys.argv.index('--')+1:]
assert tag.isalnum() and modules
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==base
prepare()
import pack
pack.load()
for mod in modules:
    print('PATCH',mod,flush=True)
    importlib.import_module(mod).run()
    bpy.context.view_layer.update()
for o in S.objects:
    if o.get('dualOrigin') is not None:
        target=Matrix.Translation(Vector(o['dualOrigin']))@Matrix.Rotation(radians(o['dualAngle']),4,'Z')
        if o.parent:o.matrix_world=target
bpy.context.view_layer.update()
for o in S.objects:
    if o.get('dualOrigin') is not None:
        target=Matrix.Translation(Vector(o['dualOrigin']))@Matrix.Rotation(radians(o['dualAngle']),4,'Z')
        assert max((a-b).length for a,b in zip(o.matrix_world,target))<.002,o.name
from applyplan import apply_all
apply_all()
S['dualFilm']='D10 '+','.join(modules)
S['dualSource']=base
bpy.context.preferences.filepaths.save_version=0
save(ROOT/(tag+'-edits.json'),effects)
print('Affected',len(effects),'objects',flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/(tag+'.blend')),compress=True)

