"""00:40–00:45. The rail-side gap reveals the WY8 corner. Reuse the existing
Tevy plant meshes, preserving object names and anchors on this side of the turn.
"""
from model import *
from landscape import hazel,beech
# The earlier overlapping 8–10 m crowns almost hid the entire white facade.
# The foreground here is a clipped low hedge, with a rounded mid-height crown behind.
def reshape(name,mesh,width,height,base):
    o=O[name]
    assert not o.hide_render and o.type=='MESH'
    o.data=mesh
    # Object.bound_box may still describe the old data until a depsgraph update.
    x=[v.co.x for v in mesh.vertices]
    z=[v.co.z for v in mesh.vertices]
    k=width/(max(x)-min(x))
    o.scale=(k,k,height/(max(z)-min(z)))
    o.location.z=base-min(z)*o.scale.z
    for key in ('species_variant','asset_source'):
        if key in o:
            o['previous_'+key]=o[key]
            del o[key]
    o['asset_source']='https://tevy.dev/models.json'
    o['species_verified']=False
    o['plant_proxy']=mesh.name
    o['V9']='00:41-00:45 corner opening'
    o['collision']=False
reshape('西苑 · 行道.008',hazel,3.14,1.64,.018)
reshape('西苑 · 行道.010',beech,4.76,4.29,-.035)
reshape('T0829',hazel,4.02,2.58,-.028)
reshape('V9 track hedge crown',beech,4.16,4.53,-.042)
reshape('T0961',hazel,2.43,1.29,-.038)
# The two-door stainless litter bin is clear at 00:43 and the left edge of 00:44.
# The metal frame, opening, rain cap, door seam and bases are visible. No guessed lettering.
g=Front(-674.56,-66.87,96.9)
q=g.box
for s in [-1,1]:
    q('V ink',s*.381,0,.16,.174,.338,.086)
    q('V rim',s*.264,-.015,.243,.521,.41,.665)
    q('V faded',s*.264,.199,.269,.48,.022,.594,'M')
    q('V seal',s*.264,.213,.775,.108,.019,.023,'F')
    q('V seal',s*.264,-.124,.908,.468,.131,.163,'M')
    q('V rim',s*.507,.005,.893,.053,.439,.207)
q('V ink',0,.196,.249,.017,.021,.643,'M')
q('V rim',0,0,.903,.047,.397,.187,'M')
q('V rim',0,0,1.09,1.149,.528,.047)
q('V ink',0,.267,1.091,1.125,.012,.017,'F')
save(g,'WY8 corner bin')
