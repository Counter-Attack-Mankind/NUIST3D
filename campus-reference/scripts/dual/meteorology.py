from kit import *
from applyplan import insert
import met_face,met_entry,monument,radar
def run():
    s=Site('W478390591','a52–78 / NXD115 / film13 · 气象楼',z=-10)
    insert(s,'meteorology')
    radar.run(s)
    met_face.front(s)
    met_entry.stairs(s)
    met_entry.portal(s)
    met_entry.grounds(s)
    monument.run(s)
