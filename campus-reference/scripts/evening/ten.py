"""Raise both entrances on the original link axes. Preserve the two shared instances."""
from core import *
site=Site('E12-W10','用户更正；参考视频 79.35–81.63 s；西门影像，东门对称推算。',origin,0)
FLOOR=.062
N=6
RISE=.156
HIGH=FLOOR+N*RISE
A='WY9-10-stairs'
B='WY9-10 · 西门与三级台阶'
def steps(q):
    # 1.6 m clear upper landing and six risers down to the pavement.
    q.box(0,-.8775,-.171,4.904,1.541,HIGH+.171,'stone')
    for j in range(5):
        y=-3.61+.3924*(j+.5)
        h=FLOOR+RISE*(j+1)
        q.box(0,y,-.127,4.681,.3924,h+.087,'stone')
        q.box(0,y-.008,h-.04,4.701,.4084,.04,'paving')
    for x in (-2.39,2.39):
        outline=[(x-.062,-3.61,-.147),(x-.062,-1.648,-.147),
                 (x-.062,-1.648,HIGH+.036),(x-.062,-3.61,FLOOR+.113)]
        q.panel(outline,(.124,0,0),'tile')
        q.beam((x,-3.61,FLOOR+.118),(x,-1.648,HIGH+.043),.132,'paving',.051)
    # Full-height painted metal frames with lower opaque infill and four glazed fanlights.
    for j in range(4):
        x=(j-1.5)*.937
        q.box(x,-.216,HIGH,.931,.119,2.736,'lin slate')
        if j in (1,2):
            q.box(x,-.288,HIGH,.877,.049,.843,'porcelain')
    for x in [-1.885,-.937,0,.937,1.885]:
        q.box(x,-.297,HIGH,.071 if x else .105,.106,2.748,'V enamel')
    for z,h in [(HIGH,.098),(HIGH+.836,.068),(HIGH+2.122,.098),(HIGH+2.691,.081)]:
        q.box(0,-.298,z,3.819,.108,h,'V enamel')
    for x in [-2.042,2.042]:
        q.box(x,-.188,HIGH,.233,.302,2.835,'wall')
    q.box(0,-.209,HIGH+2.763,4.313,.325,.137,'wall')
    q.box(0,-1.23,HIGH+2.904,5.423,2.491,.052,'pane')
    for y in [-2.47,-.028]:q.box(0,y,HIGH+2.876,5.482,.069,.106,'graphite')
    for x in [-2.684,-1.822,-.923,0,.923,1.822,2.684]:
        q.box(x,-1.247,HIGH+2.815,.058,2.441,.089,'rail')
    for x in [-1.827,0,1.827]:
        q.line((x,-2.097,HIGH+2.938),(x,-.028,HIGH+3.739),.021,'rail')
        q.box(x,-.052,HIGH+3.679,.097,.074,.149,'graphite')
def hardware(q):
    for x in (-.175,.175):
        for z in [HIGH+.971,HIGH+1.408]:
            q.line((x,-.41,z),(x,-.321,z),.021,'satin',8)
        q.line((x,-.412,HIGH+.941),(x,-.412,HIGH+1.438),.022,'silver',8)
        q.box(x,-.324,HIGH+.923,.047,.044,.547,'frame')
    for x in (-1.76,-.107,.107,1.76):
        q.box(x,-.357,HIGH+.028,.087,.04,.049,'silver')
    for i in range(6):
        z=FLOOR+RISE*(i+1)
        y=-3.61+i*.3924
        for d in [.027,.048,.069]:q.box(0,y+d,z-.0004,4.592,.009,.0021,'joint')
    # A compact soffit luminaire. Separate warm core for the night pass.
    q.box(0,-.893,HIGH+2.788,.733,.136,.046,'frame')
    q.box(0,-.893,HIGH+2.779,.641,.109,.011,'chalk')
def swap(pair,q,solid):
    src,dest=[S.objects[n]for n in pair]
    a=q.add(site,'文园九十幢 · '+('白框玻璃门与六级台阶' if solid else '执手及防滑刻槽'),solid,3.55)
    for o in [src,dest]:
        o.data=a.data
        o['collision']=solid
        o['estimated']=True
        if solid:
            o['steps']=N;o['riser_m']=RISE;o['threshold_m']=HIGH
        record(o,site,'raise entrance')
    bpy.data.objects.remove(a,do_unlink=True)
    effects.pop()
def run():
    patch(site.key,site.ref,'ten12')
    q=E();detail=E()
    steps(q);hardware(detail)
    swap([A,B],q,True)
    swap(['WY9-10-east-hardware','WY9-10-west-hardware'],detail,False)
    # Rounded groups flanking the west door, set back from the edge of the north walkway.
    form=bpy.data.meshes['Tevy · hazel-shrub']
    for i,(x,y,w,h)in enumerate([(-751.65,24.09,2.28,1.48),(-749.59,24.09,2.36,1.68),(-751.43,34.65,2.72,1.48),
                                 (-752.91,35.97,2.193,1.367),(-749.19,35.92,2.97,1.8)]):
        clone(site,form,(x,y,-.069),72+i*121,'九十幢 · 门前灌木',(w,w*.868,h))
