"""Small fillets closing the triangular notches in older road-end joins."""
from boulevard import *
def run():
    s=Site('R11-T','道路接点外弧测算，按旧路两端半宽与高程收圆，范围与材料为推定',(0,0),0)
    applygrid(s,'corners_plan')
