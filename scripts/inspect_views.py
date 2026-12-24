"""Optional pairs at a small viewing angle delta. Does not save the scene."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from scene import render, aerial
for k,(eye,target,width) in {
        'full':aerial,
        'west':((-900,-803,1290),(-809,-125,0),1390),
        'street':((-856.7,4,1.86),(-861,43,3.48),0)}.items():
    for j in range(2):
        render(f'local/{k}-{j}',(eye[0]+j*(.25 if width else .002),*eye[1:]),target,width)

