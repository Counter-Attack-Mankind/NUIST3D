"""Apply corrected lane envelopes to the staged campus."""
from model import *
s=Site('R11-lanes','历史路网与模型立面净距内插。视频 R1816、M12 等支持道路构造，校模平移为估算',(0,0),0)
def run():
    layout(s,'reset_lanes',scales={'校内支路 · '+zone:4.19 for zone in ['中苑','东苑','西苑']})
    obj=S.objects['樱花大道南 · 57']
    assert obj.get('plant_asset')=='cherry-blossom-tree'
    obj.location.xy=(-201.95,-81.48)
    log(obj,s,'verge setback')

