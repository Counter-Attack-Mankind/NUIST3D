"""Relief between the east shore, studio, laboratory and swim centre."""
from lin_plan import *
def build():
    sc=Scene('wet2');p=Grid(sc)
    green='Central · 草坪'
    old=clean(sc.outline(green))
    # The long cross slope can be seen behind the planted edge in R1771–1784.
    # Ease it down into all three existing walkways and before the two buildings.
    outline=clean(Polygon([(-556,-229),(-519,-229),(-523,-307),(-505,-309),(-509,-357),(-520,-400),
                            (-520.91,-417),(-537,-419),(-544,-292)]))
    structures=merge([sc.outline(k)for k in ['JS-W · 见山园西侧临水馆','N01 · 海洋科学实验楼',
                 'W1114843838 · 水云方（游泳馆）','水云方 · 西苑红色步行桥','R11 · 见山园 · 湖边栈道']])
    relief=compact((outline&old)-structures.buffer(.333))
    print('east bank',round(relief.area,2),len(list(pieces(relief))))
    p.add(green,relief)
    def level(x,y):
        # A wide, shallow hump towards the eastern ridge. The height is an estimate.
        distance=sh.distance(sh.points(x,y),relief.boundary)
        rise= .284+1.741*smooth((-y-296)/60)*smooth((y+419)/47)
        return -.08+rise*smooth(distance/5.873)
    hills='见山园 · 游泳馆北坡与沿水绿地'
    add_layer(p.plan,hills,relief,'中苑 · 春草',level,-.164,regions=[(outline.envelope,(1.24,1.06))])
    # Do not fill the open studio courtyard. Match tree groups in the corner of
    # campus2/4 and the short row visible through the far railing in R1783.
    plants=[]
    for code,row in [('plane',[(-514.83,-315.274,11.13),(-514.66,-325.156,11.276),(-511.619,-335.583,12.469),
                   (-519.646,-336.74,10.6),(-521.287,-327.159,11.286),(-520.93,-317.694,10.77)]),
                  ('beech',[(-533.6,-315.648,9.2),(-530.45,-321.6,10.85),(-529.33,-331.716,11.23),(-530.73,-339.921,8.94),
                    (-523.834,-237.21,10.5),(-531.175,-232.604,9.55),(-539.81,-235.22,10.85),(-547.99,-241.39,9.122),
                    (-521.341,-356.424,11.84),(-529.114,-362.646,8.921),(-524.91,-375.997,11.38),
                    (-527.935,-390.931,9.721),(-525.406,-404.764,9.46)]),
                  ('willow',[(-536.75,-352.631,8.211),(-535.821,-373.62,9.8),(-532.95,-408.86,8.838)])]:
        safe=relief.buffer(-.716)
        for x,y,h in row:
            loc=nearest_points(Point(x,y),safe)[1]
            if loc.distance(Point(x,y))>2.2:continue
            x,y=loc.coords[0]
            plants.append([code,x,y,float(level(x,y))-.071,h])
    for y in [-317,-323,-329,-335,-339,-358,-365,-372,-375,-390,-399,-414]:
        for i in range(4):
            t=y-.763*i
            seg=LineString([(-550,t),(-506,t)])&relief
            if not seg.length:continue
            x=seg.bounds[0]+2.4+.61*math.sin(t*4.441)
            if Point(x,t).distance(relief.boundary)<.49 or not relief.contains(Point(x,t)):continue
            plants.append(['hedge',x,t,float(level(x,t))-.068,.736+.22*math.cos(x+y*.72)])
    p.specs['slopePlants']=plants
    print(Counter(x[0]for x in plants))
    # Actual water edges rather than the original environment polygon. Bounded
    # patches of low rough stone on the side visible in the later cycling shots.
    wet=clean(sc.outline('Lake'))
    shore=[]
    for side,runs in [(1,[(-358,-350),(-375,-364),(-391,-379),(-412,-396)]),(-1,[(-310,-303),(-387,-382)])]:
        for start,end in runs:
            for i,y in enumerate(np.arange(start,end,.553)):
                cut=LineString([(-616,y),(-511,y)])&wet
                x=cut.bounds[2 if side==1 else 0]
                radius=.312+.095*math.cos(y*4.175)
                shore.append([x+side*(.121+.094*math.sin(i*2.82)),y,-1.127+.043*math.sin(i*1.824),radius])
    p.specs['rock']=shore
    p.complete('bluff_plan')
if __name__=='__main__':build()

