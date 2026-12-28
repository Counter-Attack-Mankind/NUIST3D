"""R11 incremental modelling, based on existing campus material and geometry libraries."""
import sys, gzip
from pathlib import Path
location=Path(__file__).resolve().parent
sys.path[1:1]=[str(location.parent/'dual'),str(location.parent)]
from kit import *
ROOT=R/'.work/routes'
BASE='00013c3af2d666212b9f8413cc23ff375d7a4ca18562e6deb83bd324c28cceeb'
def prepare_routes():
    assert S.get('dualFilm') and not S.get('routes')
    assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==BASE
    C['route']=bpy.data.collections.new('R11 · 三苑道路、水系与建筑')
    S.collection.children.link(C['route'])
    for k,mat in list(M.items()):
        if k.startswith('D10 '):M[k[4:]]=mat
    for k,m in {'stone':'Granite_Grey','paving':'Granite_Pavement','wall':'Wall_Ivory','plaster':'VPaint',
                'walk':'VWalk','asphalt':'Asphalt_Aged','block':'Paving_Block','brick':'VBlock','grass':'Grass',
                'aggregate':'Concrete_Path','curb':'Kerbstone','soil':'Soil','yellow':'Road_Marking'}.items():
        if 'NUIST_'+m in M:M[k]=M['NUIST_'+m]

def log(o,s,op,solid=None):
    if solid is not None:o['collision']=solid
    o['routesEvidence']=s.ref
    if not o.get('id') and not o.get('source_id'):o['source_id']=s.key
    effects.append([s.key,o.name,s.ref,op])
    return o

def place(o,site):
    # Set the world matrix after any parent change. Preserve unedited children.
    if o.parent:o.matrix_world=site.matrix()
    else:
        o.location=site.p
        o.rotation_euler=(0,0,radians(site.angle))
        o.scale=(1,1,1)
    if o.get('dualOrigin') is not None:
        o['dualOrigin']=site.p
        o['dualAngle']=float(site.angle)

class Shape(Parts):
    def part(self,site,label=None,solid=True,scale=3.6,target=None):
        assert self.f
        name=label if label and label.startswith(('R11.M','R11.F')) else 'R11 · '+(label or site.key)
        o=self.finish(name,'route')
        mesh=o.data
        assert not mesh.validate(),name
        area=np.empty(len(mesh.polygons),'f')
        mesh.polygons.foreach_get('area',area)
        assert np.min(area)>1e-10,(name,area.min(),area.argmin())
        uvmap(mesh,scale)
        if target is not None:
            dest=S.objects[target]
            old=dest.data
            assert old.users==1,(dest.name,old.users)
            dest.data=mesh
            bpy.data.objects.remove(o,do_unlink=True)
            bpy.data.meshes.remove(old)
            o=dest
        children=[(c,c.matrix_world.copy()) for c in o.children]
        place(o,site)
        if children:
            bpy.context.view_layer.update()
            for child,world in children:child.matrix_world=world
            bpy.context.view_layer.update()
        log(o,site,'replace' if target else 'create',solid)
        return o
    def pane(self,x,y,z,w,h,m):
        # Flush in a frame, facing local -Y.
        self.plate([(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h)],m)
    def segment(self,a,b,width,z,h,m):
        i=len(self.v)
        self.box(dist(a,b)*.5,0,z,dist(a,b),width,h,m)
        self.rotate(i,degrees(atan2(b[1]-a[1],b[0]-a[0])),*a)

def hidden(s,name,why):
    o=S.objects[name]
    assert not o.hide_render
    o.hide_render=True
    o.hide_viewport=True
    log(o,s,'retire '+why,False)
    return o

def instance(s,mesh,p,yaw,label,scale=1,solid=False):
    obj=bpy.data.objects.new('R11 · '+label,mesh)
    C['route'].objects.link(obj)
    if mesh.name.startswith(('Tevy ·','Kiln ')):obj['routesPlant']=mesh.name
    obj.location=p
    obj.rotation_euler.z=radians(yaw)
    obj.scale=(scale,scale,scale) if isinstance(scale,(int,float)) else scale
    return log(obj,s,'instance',solid)

def layout(s,file,targets=None,scales=None,decor=()):
    from applyplan import splice
    with gzip.open(ROOT/(file+'.json.gz'),'rt',encoding='utf8')as f:data=json.load(f)
    loc=Site(s.key,s.ref,data['origin'],s.angle)
    for k,(ids,added) in data['patches'].items():
        obj=S.objects[k]
        if k in data.get('expected',{}):
            count,prior=data['expected'][k]
            assert (len(obj.data.polygons),obj.get('routesCut'))==(count,prior),(k,len(obj.data.polygons),count)
        else:assert obj.get('routesCut') is None,k
        if obj.matrix_world!=Matrix.Identity(4):
            inv=obj.matrix_world.inverted()
            for a in added:a[1]=[tuple(inv@Vector(p))for p in a[1]]
        splice(obj,ids,added)
        obj['routesCut']=file
        log(obj,s,'cut')
    for k,faces in data['faces'].items():
        q=Shape()
        for mat,points in faces:q.plate(points,mat)
        q.part(loc,k,solid=k not in decor,scale=(scales or {}).get(k,3.6),target=(targets or {}).get(k))
    return loc

