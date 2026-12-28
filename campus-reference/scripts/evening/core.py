"""Local Blender operations for the E12 walk. Always start from the verified R11 copy."""
import sys, importlib, gzip
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'routes'))
import model as old
from model import *
import applyplan
sys.path.insert(0,str(Path(__file__).resolve().parent))
HOME=R/'.work/evening'
BASE_SHA='7e920fbedd04bf3df86f396bd21ffb9c488f19a29079561eb9ca4e41396fbd62'
origin=(0,0)
def prep():
    HOME.mkdir(parents=True,exist_ok=True)
    assert bpy.app.background and S.get('routes') and not S.get('evening')
    assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==BASE_SHA
    C['route']=bpy.data.collections.new('E12 · 校园漫步')
    C['dual']=C['route']
    S.collection.children.link(C['route'])
    for k,mat in list(M.items()):
        if k.startswith('D10 '):M[k[4:]]=mat
    for k,m in {'stone':'Granite_Grey','paving':'Granite_Pavement','wall':'Wall_Ivory','plaster':'VPaint',
                'walk':'VWalk','asphalt':'Asphalt_Aged','block':'Paving_Block','brick':'VBlock','grass':'Grass',
                'aggregate':'Concrete_Path','curb':'Kerbstone','soil':'Soil','yellow':'Road_Marking'}.items():
        if 'NUIST_'+m in M:M[k]=M['NUIST_'+m]
    old.ROOT=HOME
def record(obj,site,action):
    obj['eveningEvidence']=site.ref
    effects.append([site.key,obj.name,site.ref,action])
    return obj
def refresh(o):
    if 'WestVisibility' in o.data.color_attributes:
        o.data.color_attributes.remove(o.data.color_attributes['WestVisibility'])
        o['eveningBake']=True
def omit(o,site,begin,end):
    m=o.data
    assert m.users==1 and end<=len(m.polygons) and begin<end
    bm=bmesh.new()
    bm.from_mesh(m)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i]for i in range(begin,end)],context='FACES')
    bm.to_mesh(m);bm.free();m.update()
    assert not m.validate()
    record(o,site,'cut '+str(begin)+' to '+str(end-1))

class E(Shape):
    def add(self,site,label,solid=True,scale=3.6,bake=False):
        o=self.part(site,label,solid,scale)
        o.name='E12 · '+label
        o.data.name=o.name
        o['eveningEvidence']=site.ref
        if bake:o['eveningBake']=True
        effects[-1]=[site.key,o.name,site.ref,'new']
        return o
def patch(label,ref,file,decor=()):
    s=Site(label,ref,origin,0)
    name=file+'.json.gz'
    pinned=R/'data/reconstruction/evening/patches'
    path=pinned/name
    if path.exists():
        expected=json.loads((pinned/'sha256.json').read_text())[name]
        assert hashlib.sha256(path.read_bytes()).hexdigest()==expected,name
    else:path=HOME/name
    with gzip.open(path,'rt',encoding='utf8')as f:data=json.load(f)
    for k,(ids,added) in data['patches'].items():
        o=S.objects[k]
        assert [len(o.data.polygons),o.get('routesCut')]==data['expected'][k],k
        if len(ids)==len(o.data.polygons) and not added:
            assert len(set(ids))==len(ids)
            hidden(s,k,'incorporated in '+file)
            continue
        refresh(o)
        if o.matrix_world!=Matrix.Identity(4):
            inv=o.matrix_world.inverted()
            for a in added:a[1]=[tuple(inv@Vector(pt))for pt in a[1]]
        applyplan.splice(o,ids,added)
        o['routesCut']=file
        record(o,s,'cut')
    for k,faces in data['faces'].items():
        q=E()
        for mat,points in faces:q.plate(points,mat)
        q.add(s,k,k not in decor,scale=4.31)
    for k,(x,y,z,why) in data['trees'].items():
        o=S.objects[k]
        assert not o.parent,k
        o['preEvening']=list(o.location)
        o.location=(x,y,z)
        record(o,s,why)
    return data['specs']
def clone(site,mesh,xyz,yaw,label,scale=1,solid=False):
    obj=instance(site,mesh,xyz,yaw,label,scale,solid)
    obj.name='E12 · '+label
    obj['eveningEvidence']=site.ref
    effects[-1][1]=obj.name
    return obj

def perform(modules):
    prep()
    for mod in modules:
        print('Apply',mod,flush=True)
        importlib.import_module(mod).run()
        bpy.context.view_layer.update()
    S['evening']='E12 '+','.join(modules)
    S['eveningBase']=BASE_SHA
