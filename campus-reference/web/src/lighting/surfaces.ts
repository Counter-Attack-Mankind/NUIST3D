// E12 material names, not mutable GLB indices. New materials have no room or wet
// surface behaviour until their geometry has been inspected.
const glazing=new Set([
  '中苑 · pane','052 Glass','053 BlueGlass','W · Glass','NUIST_Glass_Window','NUIST_Glass_Curtain',
  'E5 · 窗扇','LIB-SOUTH · 04 阅览厅玻璃','D10 pane','D10 green pane','D10 met glass',
  'D10 reefgreen','D10 pine glass','D10 pool glass','D10 coolglass','D10 sxglass',
  'D10 smoke','D10 smoke.001','D10 lin slate','D10 lan green','D10 frost','D10 blue','D10 shade','D10 aqua'
])
export const isRoom=(name:string)=>glazing.has(name)||/^V pane(?:[0-4]| tower [0-5])$/.test(name)

const paving=new Set([
  'NUIST_Asphalt','NUIST_Asphalt_Aged','NUIST_Concrete_Path','NUIST_Granite_Pavement',
  'NUIST_Kerbstone','NUIST_VWalk','NUIST_VTarmac','NUIST_VRepair','NUIST_Paving_Block',
  'West asphalt','West pavement','P8 aggregate','E12 bank timber','E5 · 红色慢行道','E5 · 防腐木'
])
export const isMarking=(name:string)=>/^(NUIST_Road_Marking|V yellow|Yellow11|D10 lane ochre)$/.test(name)
export const isPaving=(name:string)=>paving.has(name)||isMarking(name)
